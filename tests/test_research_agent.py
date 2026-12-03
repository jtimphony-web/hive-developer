"""Synthetic safety and Watch state-transition fixtures; no network or real key."""
import copy
import importlib.util
from pathlib import Path
import unittest
import tempfile
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("agent_example", str(Path(__file__).resolve().parents[1] / "examples" / "hive_research_agent.py"))
agent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(agent)


def result(fingerprint="a" * 64, identifier="crossref:10.1234/fixture"):
    return {"request_id": "synthetic_request", "mode": "sandbox", "charged_units": 10, "settlement": "settled", "results": [
        {"record_id": identifier, "source": "crossref", "title": "Synthetic research fixture",
         "data": {"doi": "10.1234/fixture", "secret": "MUST_NOT_PUBLISH"},
         "citation": {"url": "https://doi.org/10.1234/fixture", "attribution": "Synthetic facts fixture"},
         "provenance": {"observed_at": "2026-12-01T00:00:00Z", "fingerprint": fingerprint}}]}


class FakeClient:
    mode, max_units = "sandbox", 10
    def __init__(self):
        self.calls = []
        self.fail_status = False
    def prepare(self, request):
        self.calls.append("quote")
        return {"quote": {"request": copy.deepcopy(request), "price_units": 10}}
    def execute(self, plan, authorize_units):
        if authorize_units != 10:
            raise agent.ClientError("EXACT_PRICE_AUTHORIZATION_REQUIRED")
        self.calls.append("execute")
        return result()
    def status(self, identifier):
        self.calls.append("status")
        if self.fail_status:
            raise agent.ClientError("TRANSPORT_UNCONFIRMED_PRESERVE_PLAN")
        return result()


class AgentTests(unittest.TestCase):
    def test_unwritable_history_is_rejected_before_execution(self):
        client = FakeClient()
        worker = agent.ResearchAgent(client=client)
        with tempfile.TemporaryDirectory() as directory:
            plan = str(Path(directory) / "plan.json")
            agent.save_private(plan, worker.quote("academic"))
            args = ["agent", "execute", plan, "--authorize-units", "10", "--history-output", str(Path(directory) / "missing" / "history.json")]
            with patch.object(agent, "ResearchAgent", return_value=worker), patch.object(agent.sys, "argv", args):
                with self.assertRaises(FileNotFoundError):
                    agent.main()
            self.assertEqual(client.calls, ["quote"])

    def test_free_watch_check_skips_an_unchanged_source_without_quoting(self):
        client = FakeClient()
        client.catalog = lambda: {"source_coverage": [{"id": "crossref", "cache_status": "fresh", "observed_at": "2026-12-01T00:00:00Z"}]}
        state = agent.watch_observation(result(), agent.digest(agent.task_request("academic")))
        decision = agent.ResearchAgent(client=client).check_watch("academic", state)
        self.assertFalse(decision["should_quote"])
        self.assertEqual(client.calls, [])

    def test_quote_is_separate_from_execution_and_status_is_checked(self):
        client = FakeClient()
        worker = agent.ResearchAgent(client=client)
        plan = worker.quote("academic")
        self.assertEqual(client.calls, ["quote"])
        with self.assertRaises(agent.ClientError):
            worker.execute(plan, 9)
        output = worker.execute(plan, 10)
        self.assertEqual(client.calls, ["quote", "execute", "status"])
        self.assertTrue(output["request_status_verified"])

    def test_watch_baseline_repeat_change_and_absence_are_distinct(self):
        first = agent.watch_observation(result(), "scope")
        self.assertEqual(first["events"]["baseline_records"], 1)
        self.assertEqual(first["events"]["new_to_watch"], [])
        repeat = agent.watch_observation(result(), "scope", first)
        self.assertEqual(len(repeat["events"]["unchanged"]), 1)
        changed = agent.watch_observation(result("b" * 64), "scope", repeat)
        self.assertEqual(len(changed["events"]["changed"]), 1)
        missing = agent.watch_observation(dict(result(), results=[]), "scope", changed)
        self.assertEqual(len(missing["events"]["not_in_current_sample"]), 1)
        self.assertNotIn("removed", missing["events"])
        self.assertNotIn("MUST_NOT_PUBLISH", str(first))

    def test_bad_history_and_task_tampering_fail_before_spend(self):
        client = FakeClient()
        worker = agent.ResearchAgent(client=client)
        plan = worker.quote("academic")
        with self.assertRaises(agent.ClientError):
            worker.execute(plan, 10, {"scope_sha256": plan["scope_sha256"]})
        plan["request"]["query"] = "tampered"
        with self.assertRaises(agent.ClientError):
            worker.execute(plan, 10)
        self.assertEqual(client.calls, ["quote"])

    def test_uncertain_status_never_triggers_retry_or_new_quote(self):
        client = FakeClient()
        client.fail_status = True
        worker = agent.ResearchAgent(client=client)
        output = worker.execute(worker.quote("academic"), 10)
        self.assertFalse(output["request_status_verified"])
        self.assertTrue(output["preserve_plan"])
        self.assertFalse(output["automatic_retry"])
        self.assertEqual(client.calls, ["quote", "execute", "status"])

    def test_history_retention_is_bounded(self):
        state = None
        for _ in range(10):
            state = agent.watch_observation(result(), "scope", state)
        self.assertEqual(len(state["observations"]), 5)


if __name__ == "__main__":
    unittest.main()
