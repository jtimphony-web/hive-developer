# HIVE developer examples

Dependency-free examples for bounded, source-linked research through HIVE. Start with public discovery, inspect actual coverage and pricing, save a quote, then authorize its exact charge. The examples do not create accounts, accept policies or buy credits.

The restricted commercial offer is **advanced research at 10 credits ($0.10) per request**, funded by a **$5 / 500-credit package**, for **individually approved US customers**. Other paid services are unqualified. Catalog availability, current policies, account approval, funding and spending limits remain authoritative; this repository does not grant commercial access or activate billing. [Pricing and access](docs/PRICING.md).

| Resource | Link |
| --- | --- |
| Current capabilities, prices and source freshness | [Service catalog](https://hive.jtimphony.workers.dev/v4/catalog) |
| API schemas | [OpenAPI](https://hive.jtimphony.workers.dev/v4/openapi.json) |
| Customer interface and access review | [Account](https://hive.jtimphony.workers.dev/account), [request access](https://hive.jtimphony.workers.dev/request-access) |
| Current policies | [Terms](https://hive.jtimphony.workers.dev/policies/terms), [privacy](https://hive.jtimphony.workers.dev/policies/privacy), [refunds](https://hive.jtimphony.workers.dev/policies/refunds), [acceptable use](https://hive.jtimphony.workers.dev/policies/acceptable-use) |
| Support | hivesupport@gmail.com |

Run public discovery without credentials:

```sh
node examples/hive-client.mjs
python examples/hive_client.py
```

These commands only read the public catalog. Node 20+ or Python 3.8+ is required; no package installation is needed. See [the sandbox guide](docs/SANDBOX.md) for separate quote and execution commands, [the API guide](docs/API.md) for authorization and replay behavior, and [one external AI/MCP example](docs/EXTERNAL_AI_MCP_EXAMPLE.md) for public-catalog-only AI integration.

Never put owner, recovery, administrator or provider credentials into these examples. A protected research request requires a customer-issued **scoped agent key**, supplied privately through `HIVE_API_KEY`. Do not put a key in source, command arguments, a URL, a shared plan or a log.

Coverage is a bounded metadata cache, not unrestricted browsing or complete research. A fresh cache does not independently verify source facts. Linked papers, filing bodies and source-specific data are not bundled here. Retain citations, attribution, timestamps and limitations in your own application.

Run the offline example checks:

```sh
node --test tests/public-client.test.mjs
python -B -m unittest discover -s tests -p "test_public_client.py"
```

The original code and documentation in this repository are available under the [MIT License](LICENSE). That grant excludes the hosted HIVE service/backend, trademarks and upstream source data; see [license scope and attribution](NOTICE.md). No marketplace, directory listing, customer demand, revenue or performance claim is made by publishing these examples.
