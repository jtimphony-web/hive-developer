# SPDX-License-Identifier: MIT
# Copyright (c) 2026 James Timphony
"""Python3.8+, standard library. Public catalog by default; no automatic spend.
Keep HIVE_API_KEY private. Quote and execution are separate saved-plan actions.
This client never creates accounts, purchases credits or accepts terms for users.
"""
import hashlib
import json
import os
import re
import sys
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ORIGIN = "https://hive.jtimphony.workers.dev"
MAX_BYTES = 262144
USER_AGENT = "HIVE-Developer-Example/1.0 (+https://github.com/jtimphony-web/hive-developer)"


class ClientError(RuntimeError):
    pass


def fail(code):
    raise ClientError(code)


def units(value):
    return type(value) is int and 1 <= value <= 100


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", value)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class HiveResearchClient:
    def __init__(self, key="", mode="sandbox", max_units=10, opener=None):
        if mode not in ("sandbox", "test", "live") or not units(max_units):
            fail("MODE_OR_MAXIMUM_INVALID")
        self.key, self.mode, self.max_units = key, mode, max_units
        self.opener = opener or build_opener(NoRedirect)

    def agent(self):
        if not re.fullmatch(r"hvk4_[a-f0-9]{64}", self.key):
            fail("SCOPED_AGENT_KEY_REQUIRED")

    def call(self, path, body=None, authenticated=False):
        public = path == "/v4/catalog"
        protected = path in ("/v4/account", "/v4/quotes", "/v4/research") or (
            isinstance(path, str) and re.fullmatch(r"/v4/requests/[A-Za-z0-9_-]{1,80}", path))
        if not (public and authenticated is False or protected and authenticated is True):
            fail("ENDPOINT_SCOPE_REFUSED")
        if authenticated:
            self.agent()
        headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
        if authenticated:
            headers["Authorization"] = "Bearer " + self.key
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = Request(ORIGIN + path, data=None if body is None else json.dumps(body).encode("utf-8"),
                          headers=headers, method="GET" if body is None else "POST")
        try:
            response = self.opener.open(request, timeout=15)
        except HTTPError as error:
            response = error
        except (URLError, TimeoutError, OSError):
            fail("TRANSPORT_UNCONFIRMED_PRESERVE_PLAN")
        with response:
            status = response.getcode()
            if 300 <= status < 400:
                fail("REDIRECT_REFUSED")
            if response.headers.get_content_type() != "application/json":
                fail("RESPONSE_TYPE_REFUSED")
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                fail("RESPONSE_LIMIT")
            try:
                value = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeError):
                fail("RESPONSE_SCHEMA_REFUSED")
            if not isinstance(value, dict):
                fail("RESPONSE_SCHEMA_REFUSED")
            if not 200 <= status < 300:
                error = value.get("error")
                code = error.get("code") if isinstance(error, dict) else None
                fail(code if isinstance(code, str) and re.fullmatch(r"[A-Z][A-Z0-9_]{0,79}", code)
                     else "REQUEST_REFUSED_PRESERVE_PLAN")
            return value

    def scope(self, active=True):
        account = self.call("/v4/account", authenticated=True)
        wallets = account.get("wallets")
        if (account.get("role") != "agent" or not isinstance(wallets, list) or len(wallets) != 1
                or wallets[0].get("mode") != self.mode or active and account.get("status") != "active"):
            fail("AGENT_WALLET_SCOPE_REQUIRED")
        if active and self.mode == "live" and account.get("commercial_access_approved") is not True:
            fail("LIVE_INVITATION_REQUIRED")

    def catalog(self):
        return self.call("/v4/catalog")

    def validate(self, plan):
        if not isinstance(plan, dict):
            fail("SAVED_PLAN_REFUSED")
        quote, execution = plan.get("quote"), plan.get("execution")
        if (plan.get("schema_version") != "hive-research-plan-1" or plan.get("origin") != ORIGIN
                or plan.get("mode") != self.mode or plan.get("agent_key_sha256") != hashlib.sha256(self.key.encode()).hexdigest()
                or type(plan.get("authorized_ceiling_units")) is not int
                or plan.get("authorized_ceiling_units") != self.max_units
                or not isinstance(quote, dict) or quote.get("mode") != self.mode
                or not units(quote.get("price_units")) or quote["price_units"] > self.max_units
                or type(quote.get("maximum_charge_units")) is not int
                or quote.get("maximum_charge_units") != quote["price_units"] or quote.get("funded") is not True
                or not identifier(quote.get("quote_id")) or not isinstance(execution, dict)
                or sorted(execution) != ["idempotency_key", "max_units", "quote_id"]
                or execution.get("quote_id") != quote["quote_id"] or type(execution.get("max_units")) is not int
                or execution.get("max_units") != quote["price_units"]
                or not isinstance(execution.get("idempotency_key"), str)
                or not re.fullmatch(r"[A-Za-z0-9_-]{8,80}", execution["idempotency_key"])):
            fail("SAVED_PLAN_REFUSED")

    def prepare(self, request=None):
        self.agent()
        request = request if request is not None else {
            "service": "advanced", "operation": "search", "domains": ["academic"],
            "sources": ["crossref"], "query": "education", "limit": 3}
        if (not isinstance(request, dict) or "mode" in request
                or request.get("service") not in ("basic", "advanced", "verified", "analysis")):
            fail("RESEARCH_INPUT_REFUSED")
        self.scope()
        catalog = self.catalog()
        service = next((s for s in catalog.get("services", []) if s.get("id") == request["service"]), {})
        if not units(service.get("price_units")) or service["price_units"] > self.max_units:
            fail("PRICE_EXCEEDS_AUTHORIZED_CEILING")
        onboarding = catalog.get("commercial_onboarding", {})
        if self.mode == "live" and (
                catalog.get("billing_mode") != "live" or catalog.get("live_billing_enabled") is not True
                or onboarding.get("enabled") is not True or service.get("qualified") is not True
                or not any(s.get("id") == request["service"] and s.get("price_units") == service["price_units"]
                           for s in onboarding.get("qualified_services", []))):
            fail("LIVE_SERVICE_UNAVAILABLE")
        quote = self.call("/v4/quotes", dict(request, mode=self.mode), authenticated=True)
        if quote.get("price_units") != service["price_units"]:
            fail("PRICE_CHANGED_REVIEW_NEW_QUOTE")
        plan = {"schema_version": "hive-research-plan-1", "origin": ORIGIN, "mode": self.mode,
                "agent_key_sha256": hashlib.sha256(self.key.encode()).hexdigest(),
                "authorized_ceiling_units": self.max_units, "quote": quote,
                "execution": {"quote_id": quote.get("quote_id"), "max_units": quote.get("price_units"),
                              "idempotency_key": str(uuid.uuid4())}}
        self.validate(plan)
        return plan

    def execute(self, plan, authorize_units=None):
        self.agent()
        self.validate(plan)
        if type(authorize_units) is not int or authorize_units != plan["execution"]["max_units"]:
            fail("EXACT_PRICE_AUTHORIZATION_REQUIRED")
        self.scope()
        result = self.call("/v4/research", plan["execution"], authenticated=True)
        charge = result.get("charged_units")
        settled = result.get("settlement") == "settled" or result.get("state") == "settled"
        if (result.get("mode") != self.mode or not identifier(result.get("request_id"))
                or type(charge) is not int or not 0 <= charge <= plan["execution"]["max_units"]
                or not (charge == plan["quote"]["price_units"] if settled
                        else result.get("state") == "reserved" and charge == 0)):
            fail("SETTLEMENT_UNCONFIRMED_PRESERVE_PLAN")
        return result

    def status(self, request_id):
        self.agent()
        if not identifier(request_id):
            fail("REQUEST_IDENTIFIER_REFUSED")
        self.scope(active=False)
        return self.call("/v4/requests/" + request_id, authenticated=True)


def main():
    args = sys.argv[1:]
    if not args:
        catalog = HiveResearchClient().catalog()
        print(json.dumps({k: catalog.get(k) for k in ("billing_mode", "live_billing_enabled",
              "services", "source_coverage", "commercial_onboarding")}, indent=2))
        return
    if len(args) != 4 or args[0] not in ("--quote", "--execute") or not re.fullmatch(r"[1-9][0-9]{0,2}", args[3]):
        fail("USE_QUOTE_OR_EXECUTE_WITH_MODE_FILE_MAXIMUM")
    action, mode, filename, maximum = args
    client = HiveResearchClient(os.environ.get("HIVE_API_KEY", ""), mode, int(maximum))
    if action == "--quote":
        plan = client.prepare()
        fd = os.open(filename, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(plan, output, indent=2)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        print(json.dumps({"saved": True, "mode": mode, "quoted_units": plan["quote"]["price_units"],
                          "separate_execution_required": True}))
    else:
        with open(filename, "rb") as source:
            raw = source.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            fail("PLAN_FILE_LIMIT")
        plan = json.loads(raw.decode("utf-8"))
        print(json.dumps(client.execute(plan, authorize_units=plan.get("execution", {}).get("max_units")), indent=2))


def cli():
    try:
        main()
    except ClientError as error:
        sys.exit(str(error))
    except (ValueError, OSError, UnicodeError, TypeError, AttributeError):
        sys.exit("EXAMPLE_FAILED_PRESERVE_PLAN")


if __name__ == "__main__":
    cli()
