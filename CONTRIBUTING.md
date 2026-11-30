# Contributing to HIVE developer integrations

Useful contributions include clearer sandbox instructions, minimal reproducible client fixes, accessible documentation and safe interoperability examples. Keep descriptions specific to capabilities demonstrated by this public repository and the live catalog.

Before opening an issue or pull request, remove credentials, private plans, account details and confidential queries. Use synthetic fixtures and a short description of the observed behavior. Report possible secrets or vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

Run the existing offline checks from the repository root:

```sh
node --test tests/public-client.test.mjs
python -B -m unittest discover -s tests -p "test_public_client.py"
```

Public discovery examples may read the fixed HIVE catalog or schema without credentials. Preserve scoped-agent authentication, separate quote/execution actions, explicit ceilings, stable idempotency, redirect refusal and bounded response handling. No test should spend real money, purchase credits, use an owner key or depend on a customer account.

Use the free sandbox only when needed for a manual check and clearly label nonmonetary activity. Do not infer commercial demand, completeness or independently verified facts from a successful test.

This repository contains public client examples. Contributions must not copy private backend code, deployment configuration, provider credentials or upstream full-text datasets. Preserve the MIT notices and [license boundaries](NOTICE.md). Pricing, LIVE approval and purchase limits are governed by the hosted service and are outside a documentation contribution's authority.
