# SPDX-License-Identifier: MIT
# Copyright (c) 2026 James Timphony
"""Synthetic standard-library fixtures; no real credentials or network."""
import contextlib
import copy
import importlib.util
import io
import json
from email.message import Message
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).resolve().parents[1] / "src" / "hive_research_api" / "client.py"
spec = importlib.util.spec_from_file_location("public_hive_client", str(SCRIPT))
client_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(client_module)
KEY = "hvk4_" + "a" * 64


class Response(io.BytesIO):
    def __init__(self, value, status=200):
        super().__init__(json.dumps(value).encode("utf-8"))
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = "application/json"

    def getcode(self):
        return self.status


class Opener:
    def __init__(self, mode="sandbox", approved=True):
        self.mode, self.approved, self.calls = mode, approved, []
        self.user_agents = []

    def open(self, request, timeout):
        assert timeout == 15
        assert request.full_url.startswith(client_module.ORIGIN + "/")
        assert request.get_header("User-agent") == client_module.USER_AGENT
        self.user_agents.append(request.get_header("User-agent"))
        path = urlsplit(request.full_url).path
        body = json.loads(request.data) if request.data else None
        self.calls.append((path, body, request.get_header("Authorization")))
        if path == "/v4/catalog":
            return Response({"billing_mode": "live" if self.mode == "live" else "test",
                "live_billing_enabled": True, "services": [{"id": "advanced", "price_units": 10, "qualified": True}],
                "commercial_onboarding": {"enabled": True, "qualified_services": [{"id": "advanced", "price_units": 10}]}})
        assert request.get_header("Authorization") == "Bearer " + KEY
        if path == "/v4/account":
            return Response({"role": "agent", "status": "active", "commercial_access_approved": self.approved,
                             "wallets": [{"mode": self.mode}]})
        if path == "/v4/quotes":
            return Response({"quote_id": "synthetic_quote", "mode": self.mode, "price_units": 10,
                             "maximum_charge_units": 10, "funded": True})
        if path == "/v4/research":
            return Response({"request_id": "synthetic_request", "mode": self.mode,
                             "settlement": "settled", "charged_units": 10})
        raise AssertionError("Unexpected synthetic path")


class PublicClientTests(unittest.TestCase):
    def test_origin_and_endpoint_injection_is_refused_before_transport(self):
        opener = Opener()
        client = client_module.HiveResearchClient(KEY, opener=opener)
        for path in ["@evil.invalid/collect", "//evil.invalid", "/v4/../admin", "/v4/account?x=1", "/forbidden-operator-operation"]:
            with self.assertRaisesRegex(client_module.ClientError, "ENDPOINT_SCOPE_REFUSED"):
                client.call(path, authenticated=True)
        with self.assertRaisesRegex(client_module.ClientError, "ENDPOINT_SCOPE_REFUSED"):
            client.call("/v4/catalog", authenticated=True)
        self.assertEqual(opener.calls, [])

    def test_public_discovery_has_no_credential(self):
        opener = Opener()
        client_module.HiveResearchClient(KEY, opener=opener).catalog()
        self.assertEqual(opener.calls, [("/v4/catalog", None, None)])
        self.assertEqual(opener.user_agents, ["HIVE-Developer-Example/1.0 (+https://github.com/jtimphony-web/hive-developer)"])

    def test_exact_quote_and_stable_deliberate_replay(self):
        opener = Opener()
        client = client_module.HiveResearchClient(KEY, opener=opener)
        plan = client.prepare()
        self.assertFalse(any(p == "/v4/research" for p, _, _ in opener.calls))
        self.assertNotIn(KEY, json.dumps(plan))
        with self.assertRaises(client_module.ClientError):
            client.execute(plan, authorize_units=9)
        client.execute(plan, authorize_units=10)
        client.execute(plan, authorize_units=10)
        bodies = [body for path, body, _ in opener.calls if path == "/v4/research"]
        self.assertEqual(len(bodies), 2)
        self.assertEqual(bodies[0], bodies[1])

    def test_live_invitation_is_required(self):
        opener = Opener(mode="live", approved=False)
        with self.assertRaisesRegex(client_module.ClientError, "LIVE_INVITATION_REQUIRED"):
            client_module.HiveResearchClient(KEY, mode="live", opener=opener).prepare()
        self.assertEqual(len(opener.calls), 1)

    def test_altered_plan_is_refused_before_execution(self):
        opener = Opener()
        client = client_module.HiveResearchClient(KEY, opener=opener)
        plan = client.prepare()
        for field, value in [("mode", "live"), ("authorized_ceiling_units", 11)]:
            altered = copy.deepcopy(plan)
            altered[field] = value
            with self.assertRaisesRegex(client_module.ClientError, "SAVED_PLAN_REFUSED"):
                client.execute(altered, authorize_units=10)
        self.assertFalse(any(p == "/v4/research" for p, _, _ in opener.calls))

    def test_default_cli_is_public_only(self):
        opener, output = Opener(), io.StringIO()
        with patch.object(client_module, "build_opener", return_value=opener), patch.object(sys, "argv", [str(SCRIPT)]), contextlib.redirect_stdout(output):
            client_module.main()
        self.assertEqual(len(opener.calls), 1)
        self.assertIsNone(opener.calls[0][2])
        self.assertNotIn(KEY, output.getvalue())


if __name__ == "__main__":
    unittest.main()

