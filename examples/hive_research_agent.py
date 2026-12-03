# SPDX-License-Identifier: MIT
"""External sandbox research agent + HIVE Watch. Standard library, no model calls.
Discovery/quotation never executes. Execution needs a separate exact-unit approval.
"""
import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from hive_research_api import HiveResearchClient, ClientError

MAX_BYTES = 262144
TASKS = json.loads((Path(__file__).with_name("research-requests.json")).read_text(encoding="utf-8-sig"))
TASKS["science-watch"] = dict(TASKS["academic"], query="artificial intelligence")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def read_private(path):
    with open(path, "rb") as source:
        raw = source.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ClientError("PRIVATE_FILE_LIMIT")
    value = json.loads(raw.decode("utf-8"))
    if not isinstance(value, dict):
        raise ClientError("PRIVATE_FILE_SCHEMA_REFUSED")
    return value


def save_private(path, value):
    encoded = (json.dumps(value, indent=2) + "\n").encode()
    if len(encoded) > MAX_BYTES:
        raise ClientError("PRIVATE_FILE_LIMIT")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as target:
        target.write(encoded)
        target.flush()
        os.fsync(target.fileno())


def task_request(task, since=None):
    if task not in TASKS:
        raise ClientError("TASK_REFUSED")
    request = copy.deepcopy(TASKS[task])
    if since is not None:
        try:
            valid = datetime.strptime(since, "%Y-%m-%d").strftime("%Y-%m-%d") == since
        except (ValueError, TypeError):
            valid = False
        if task != "science-watch" or not valid:
            raise ClientError("WATCH_DATE_REFUSED")
        request["operation"] = "changes"
        request["filters"] = {"from": since}
    return request


def validate_previous(previous, scope):
    if previous is not None and (previous.get("schema") != "hive-watch-1" or previous.get("scope_sha256") != scope
                                 or not isinstance(previous.get("records"), list) or len(previous["records"]) > 5
                                 or not isinstance(previous.get("observations"), list) or len(previous["observations"]) > 5):
        raise ClientError("WATCH_SCOPE_OR_HISTORY_REFUSED")
    if previous is not None and any(not isinstance(r, dict) or not isinstance(r.get("record_id"), str)
                                    or not re.fullmatch(r"[a-f0-9]{64}", r.get("fingerprint", "")) for r in previous["records"]):
        raise ClientError("WATCH_SCOPE_OR_HISTORY_REFUSED")


def watch_observation(result, scope, previous=None):
    """Compare bounded source facts; absence from top-N never means source deletion."""
    validate_previous(previous, scope)
    rows = result.get("results")
    if not isinstance(rows, list) or len(rows) > 5:
        raise ClientError("WATCH_RESULT_LIMIT")
    records = []
    for row in rows:
        citation, provenance = row.get("citation", {}), row.get("provenance", {})
        if not isinstance(row.get("record_id"), str) or not isinstance(citation.get("url"), str) or not citation["url"].startswith("https://"):
            raise ClientError("WATCH_CITATION_REFUSED")
        data = row.get("data", {})
        public_data = {k: data[k] for k in ("doi", "journal", "publication_parts", "country_code", "indicator", "period", "value", "unit", "cik", "company", "form", "filed_at", "report_period") if k in data}
        facts = {"record_id": row["record_id"], "source": row.get("source"), "title": row.get("title"), "data": public_data,
                 "citation": {k: citation.get(k) for k in ("source", "url", "attribution", "rights", "source_timestamp")},
                 "observed_at": provenance.get("observed_at"), "published_at": provenance.get("published_at"), "changed_at": provenance.get("changed_at")}
        fingerprint = provenance.get("fingerprint")
        facts["fingerprint"] = fingerprint if isinstance(fingerprint, str) and re.fullmatch(r"[a-f0-9]{64}", fingerprint) else digest({k: facts[k] for k in ("record_id", "source", "title", "data", "citation")})
        records.append(facts)
    current = {r["record_id"]: r for r in records}
    if len(current) != len(records):
        raise ClientError("WATCH_DUPLICATE_RESULT_REFUSED")
    old = {r["record_id"]: r for r in previous["records"]} if previous else {}
    events = {"baseline_records": len(records) if previous is None else 0,
              "new_to_watch": [uid for uid in current if uid not in old] if previous else [],
              "changed": [uid for uid in current if uid in old and current[uid]["fingerprint"] != old[uid]["fingerprint"]],
              "unchanged": [uid for uid in current if uid in old and current[uid]["fingerprint"] == old[uid]["fingerprint"]],
              "not_in_current_sample": [uid for uid in old if uid not in current]}
    at = datetime.now(timezone.utc).isoformat()
    observations = ((previous or {}).get("observations", []) + [{"observed_at": at, "records": records}])[-5:]
    return {"schema": "hive-watch-1", "scope_sha256": scope, "observed_at": at, "records": records,
            "observations": observations, "events": events, "coverage": result.get("coverage"),
            "source_change_detection": result.get("change_detection"),
            "limitations": ["First observation establishes a baseline; it is not newly published information.",
                            "New-to-watch and fingerprint changes refer to this bounded sample, not independent source truth.",
                            "Missing from a later top-N sample does not establish removal, withdrawal or loss of eligibility.",
                            "Cache retrieval time, source publication time and local observation time are distinct.",
                            "At most five snapshots of at most five results; no complete source revision archive."]}


class ResearchAgent:
    def __init__(self, key="", client=None):
        self.client = client or HiveResearchClient(key, mode="sandbox", max_units=10)
        if self.client.mode != "sandbox" or self.client.max_units != 10:
            raise ClientError("AGENT_DEMO_SANDBOX_SCOPE_REQUIRED")

    def discover(self):
        catalog = self.client.catalog()
        return {"sources": [{k: s.get(k) for k in ("id", "domain", "coverage", "records", "observed_at", "cache_status", "license", "attribution")} for s in catalog.get("source_coverage", [])],
                "advanced": next((s for s in catalog.get("services", []) if s.get("id") == "advanced"), None),
                "sandbox": catalog.get("sandbox"), "task_choices": list(TASKS),
                "execution_requires_separate_approval": True, "automatic_purchases": False}

    def quote(self, task, since=None):
        request = task_request(task, since)
        plan = self.client.prepare(request)
        quoted = plan.get("quote", {}).get("request", {})
        if any(quoted.get(k, {}) != request.get(k, {}) for k in ("service", "operation", "query", "domains", "sources", "limit", "filters")):
            raise ClientError("QUOTED_TASK_SCOPE_REFUSED")
        return {"schema": "hive-agent-plan-1", "task": task, "request": request, "scope_sha256": digest(request), "plan": plan}

    def check_watch(self, task, previous, since=None):
        """Free catalog check; never interprets an observation refresh as changed facts."""
        request = task_request(task, since)
        validate_previous(previous, digest(request))
        catalog = self.client.catalog()
        sources = {s.get("id"): s for s in catalog.get("source_coverage", [])}
        newer = []
        for source_id in request["sources"]:
            current = sources.get(source_id, {})
            if current.get("cache_status") != "fresh":
                return {"should_quote": False, "reason": "source_cache_stale_or_unknown", "paid_calls": 0}
            try:
                current_at = datetime.fromisoformat(current["observed_at"].replace("Z", "+00:00"))
                seen_at = max(datetime.fromisoformat(r["observed_at"].replace("Z", "+00:00")) for r in previous["records"] if r["source"] == source_id)
            except (ValueError, KeyError, TypeError, AttributeError):
                return {"should_quote": None, "reason": "watch_baseline_or_observation_unknown", "paid_calls": 0}
            if current_at > seen_at:
                newer.append(source_id)
        return {"should_quote": bool(newer), "sources_with_new_observations": newer,
                "reason": "new_source_observation_not_proof_of_content_change" if newer else "source_observation_unchanged",
                "execution_requires_separate_approval": True, "paid_calls": 0}

    def execute(self, envelope, authorize_units, previous=None):
        if envelope.get("schema") != "hive-agent-plan-1" or envelope.get("scope_sha256") != digest(envelope.get("request")):
            raise ClientError("AGENT_PLAN_REFUSED")
        expected = task_request(envelope.get("task"), envelope.get("request", {}).get("filters", {}).get("from") if envelope.get("request", {}).get("operation") == "changes" else None)
        if envelope.get("request") != expected:
            raise ClientError("AGENT_TASK_SCOPE_REFUSED")
        validate_previous(previous, envelope["scope_sha256"])
        quoted = envelope.get("plan", {}).get("quote", {}).get("request", {})
        if any(quoted.get(k, {}) != expected.get(k, {}) for k in ("service", "operation", "query", "domains", "sources", "limit", "filters")):
            raise ClientError("QUOTED_TASK_SCOPE_REFUSED")
        result = self.client.execute(envelope["plan"], authorize_units=authorize_units)
        request_id = result["request_id"]
        try:
            status = self.client.status(request_id)
            verified = (status.get("request_id") == request_id and status.get("mode") == "sandbox"
                        and status.get("charged_units") == result.get("charged_units")
                        and (status.get("settlement") == "settled" or status.get("state") == "settled")
                        and isinstance(result.get("results"), list))
        except ClientError:
            verified = False
        if not verified:
            return {"request_id": request_id, "request_status_verified": False, "preserve_plan": True,
                    "automatic_retry": False, "next_action": "Check this request ID; preserve the same quote and idempotency key. Do not authorize another execution."}
        return {"request_id": request_id, "request_status_verified": True, "mode": "sandbox",
                "charged_nonmonetary_units": result.get("charged_units"), "automatic_retry": False,
                "watch": watch_observation(result, envelope["scope_sha256"], previous),
                "processing": result.get("processing"), "limitations": result.get("limitations")}


def langchain_tools(agent, quote_output):
    """Optional adapter. LLM tools cannot grant execution or purchase authority."""
    from langchain_core.tools import StructuredTool

    def discover():
        """Read HIVE public discovery. No execution or spending."""
        return json.dumps(agent.discover())

    def prepare_quote(task: str):
        """Prepare one sandbox quote for a named task, save privately for owner review."""
        if Path(quote_output).exists():
            raise ClientError("REVIEW_EXISTING_QUOTE_FIRST")
        envelope = agent.quote(task)
        save_private(quote_output, envelope)
        return json.dumps({"saved": True, "quoted_units": envelope["plan"]["quote"]["price_units"], "mode": "sandbox", "execution_requires_separate_owner_approval": True})

    return [StructuredTool.from_function(discover, name="hive_discover"),
            StructuredTool.from_function(prepare_quote, name="hive_prepare_quote")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("discover")
    quote = commands.add_parser("quote")
    quote.add_argument("task", choices=list(TASKS))
    quote.add_argument("plan")
    quote.add_argument("--since")
    execute = commands.add_parser("execute")
    execute.add_argument("plan")
    execute.add_argument("--authorize-units", type=int, required=True)
    execute.add_argument("--previous")
    execute.add_argument("--history-output")
    status = commands.add_parser("status")
    status.add_argument("request_id")
    check = commands.add_parser("check")
    check.add_argument("task", choices=list(TASKS))
    check.add_argument("previous")
    check.add_argument("--since")
    args = parser.parse_args()
    agent = ResearchAgent(os.environ.get("HIVE_API_KEY", ""))
    if args.action == "discover":
        print(json.dumps(agent.discover(), indent=2))
    elif args.action == "quote":
        if Path(args.plan).exists():
            raise ClientError("PLAN_EXISTS_REVIEW_OR_REPLAY")
        envelope = agent.quote(args.task, args.since)
        save_private(args.plan, envelope)
        print(json.dumps({"saved": True, "mode": "sandbox", "quoted_units": envelope["plan"]["quote"]["price_units"], "execution_requires_separate_approval": True}))
    elif args.action == "status":
        print(json.dumps(agent.client.status(args.request_id), indent=2))
    elif args.action == "check":
        print(json.dumps(agent.check_watch(args.task, read_private(args.previous), args.since), indent=2))
    else:
        envelope = read_private(args.plan)
        previous = read_private(args.previous) if args.previous else None
        if args.history_output and Path(args.history_output).exists():
            raise ClientError("HISTORY_OUTPUT_EXISTS")
        output = None
        try:
            if args.history_output:
                output = os.fdopen(os.open(args.history_output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w", encoding="utf-8")
                json.dump({"schema": "hive-watch-pending-1", "preserve_plan": True}, output)
                output.flush()
                os.fsync(output.fileno())
            result = agent.execute(envelope, args.authorize_units, previous)
            if output is not None:
                output.seek(0)
                output.truncate()
                json.dump(result.get("watch", {"schema": "hive-watch-pending-1", "execution_outcome": result, "preserve_plan": True}), output, indent=2)
                output.flush()
                os.fsync(output.fileno())
        finally:
            if output is not None:
                output.close()
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    try:
        main()
    except ClientError as error:
        sys.exit(str(error))
    except (ValueError, OSError, UnicodeError, TypeError, KeyError, AttributeError):
        sys.exit("AGENT_FAILED_PRESERVE_PLAN_AND_REQUEST_ID")
