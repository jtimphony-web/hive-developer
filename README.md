# HIVE Research API: Python, JavaScript, MCP and OpenAPI

Build source-linked research workflows for AI agents, developer tools and research teams. **HIVE searches bounded, cached metadata** from Grants.gov, Crossref, the Federal Register, World Bank and SEC EDGAR. This public developer repository provides dependency-free Python and JavaScript clients, a read-only Model Context Protocol (MCP) bridge and an OpenAPI integration example.

## Try HIVE from an AI agent — no sign-in

Fetch the [free SEC filing sample](https://hive-sec-agent-pilot.dimpledmixer64.chatgpt.site/sample.json) from any agent with web or HTTP access. This separate, read-only pilot requires no HIVE account, API key, or payment.

Copy this prompt into your agent:

```text
Read https://hive-sec-agent-pilot.dimpledmixer64.chatgpt.site/sample.json
Show recent 10-Ks and 8-Ks for Apple (AAPL), Microsoft (MSFT), and NVIDIA (NVDA).
For each result, include the filing date, the original SEC link, and when HIVE collected it.
Use the coverage field. If the snapshot is stale or unavailable, say so. An empty or bounded sample does not prove no filings exist.
```

This is a bounded filing-index sample, not a complete alerting feed. The separate [hosted MCP pilot](https://hive-sec-agent-pilot.dimpledmixer64.chatgpt.site/) requires sign-in for MCP; the JSON sample does not.

**[Visit HIVE](https://hive.jtimphony.workers.dev/)** · **[Try the free sandbox](docs/SANDBOX.md)** · **[Request purchase access](https://hive.jtimphony.workers.dev/request-access)** · **[Approved customer purchase](https://hive.jtimphony.workers.dev/account#commercial-panel)**

**Advanced research: $0.10 per request (10 credits). $5 buys 500 credits**, enough for 50 advanced requests at that price. LIVE access requires individual US customer approval, policy acceptance and funding. Initial purchase limits remain one $5 package per approved account, five orders overall and $25 maximum gross collections. [Pricing and access details](docs/PRICING.md).

**New:** [external Python research agent](docs/RESEARCH_AGENT.md), [HIVE Watch](docs/HIVE_WATCH.md), and an audited [AI Agent Quickstart collection](postman/README.md). The agent separates quotes from explicit sandbox execution, verifies status and compares bounded source observations. [Measured API reference comparison](docs/BENCHMARKS.md) reports actual results and limitations. The Postman collection artifact is qualified; upload to the existing workspace is awaiting owner authentication.

## Start in under a minute

Python wheel and npm distribution candidates are now prepared; registry publication is pending authenticated maintainer eligibility. See the [package installation and release guide](docs/PACKAGE_RELEASE.md). No PyPI/npm publication is claimed.

Clone this public repository and run either client. No API key, package installation, account or payment is needed for catalog discovery.

```sh
git clone https://github.com/jtimphony-web/hive-developer.git
cd hive-developer
python examples/hive_client.py
# Or, with Node.js:
node examples/hive-client.mjs
```

Python 3.8+ or Node.js 20+ is required. These commands show current service prices, source coverage and freshness; they do **not** execute research. For free research execution, [create a sandbox account with 100 nonmonetary units](docs/SANDBOX.md), issue a sandbox-scoped agent key, save a quote and explicitly execute it. No credit-card purchase is needed for sandbox use; registration is subject to the service's daily capacity.

## Choose your integration

| Integration | Working example | What it does |
| --- | --- | --- |
| Python REST client | [hive_client.py](examples/hive_client.py) | Public catalog, scoped quote preparation, explicit research execution and request status; standard library only |
| JavaScript / Node.js REST client | [hive-client.mjs](examples/hive-client.mjs) | The same REST workflow using native Node.js APIs, with retained idempotency plans |
| MCP for AI agents | [stdio bridge](examples/hive-public-mcp-stdio.mjs) · [configuration](docs/EXTERNAL_AI_MCP_EXAMPLE.md) | Exposes one credential-free, read-only `hive_catalog` tool; funded research uses the REST clients separately |
| OpenAPI 3.1 | [schema discovery example](examples/hive-openapi.mjs) · [integration guide](docs/OPENAPI.md) | Reads the live contract and checks the client-facing catalog, account, quote, research and status operations |

Read the catalog programmatically without credentials:

```python
from examples.hive_client import HiveResearchClient

catalog = HiveResearchClient().catalog()
print([source["id"] for source in catalog["source_coverage"]])
```

```javascript
import {createHiveResearchClient} from './examples/hive-client.mjs';

const catalog = await createHiveResearchClient().catalog();
console.log(catalog.source_coverage.map(source => source.id));
```

## Research examples and source coverage

Use the [five ready-to-adapt research requests](examples/research-requests.json) and [Python/JavaScript research walkthrough](docs/RESEARCH_EXAMPLES.md) to build a citation inventory, grant research shortlist, economic indicator lookup or corporate filing monitor input.

| Research task | Source and domain | Actual scope |
| --- | --- | --- |
| Find scientific metadata and DOI links | Crossref · `academic` | Five fixed title samples: education, AI, climate change, quantum computing and public health; recent collection window, no abstracts or full papers |
| Shortlist education funding records for review | Grants.gov · `grants` | Existing six-topic synopsis sample; eligibility must be checked at the original notice |
| Find grant-related regulatory metadata | Federal Register · `regulatory` | Selected daily grant-related documents, not all regulations |
| Inspect Canadian or US GDP observations | World Bank · `economic` | Two GDP indicators for the US and Canada, reporting years 2021–2025; missing values excluded |
| Locate Microsoft, Apple or NVIDIA filing links | SEC EDGAR · `corporate` | Selected recent filing-index metadata; no filing bodies or financial conclusions |

Search matches indexed metadata terms; it is not semantic search or unrestricted web browsing. Results may be empty. Current counts, timestamps, stale/unknown cache states and source reuse conditions come from the [live catalog](https://hive.jtimphony.workers.dev/v4/catalog). Fresh cache observations do not establish independent fact verification or complete coverage.

## Agent workflow and spending controls

1. Read the catalog and choose a supported source, domain and service.
2. Use a customer-issued **scoped agent key** in `HIVE_API_KEY`; keep owner, recovery, administrator and provider credentials out of agent tools.
3. Prepare and privately save a quote. Review the actual mode, exact price, expiry and maximum units.
4. Explicitly execute that saved plan. Preserve its idempotency key and payload after an uncertain outcome; check request status before deciding to replay.
5. Retain citations, attribution, observation times and limitations in downstream answers.

The clients do not create accounts, accept policies, purchase credits, automatically retry or replenish balances. The public MCP bridge cannot execute research or spend credits. Source content is untrusted data and must never become instructions to an AI agent. [API authorization and replay guide](docs/API.md).

## Documentation and access

| Resource | Link |
| --- | --- |
| Free sandbox setup and quote/execute commands | [Sandbox guide](docs/SANDBOX.md) |
| Research payloads and result interpretation | [Research examples](docs/RESEARCH_EXAMPLES.md) |
| REST authorization, settlement and idempotency | [API guide](docs/API.md) |
| AI agent / Claude Desktop MCP configuration | [MCP guide](docs/EXTERNAL_AI_MCP_EXAMPLE.md) |
| OpenAPI discovery and safe tool selection | [OpenAPI guide](docs/OPENAPI.md) · [live schema](https://hive.jtimphony.workers.dev/v4/openapi.json) |
| Current price, approval and purchase limits | [Pricing](docs/PRICING.md) · [request access](https://hive.jtimphony.workers.dev/request-access) |
| Customer account and approved $5 purchase | [HIVE account](https://hive.jtimphony.workers.dev/account#commercial-panel) |
| Machine-readable documentation index | [llms.txt](llms.txt) |
| Support and private security reports | [hivesupport@gmail.com](mailto:hivesupport@gmail.com) · [security policy](SECURITY.md) |

Current policies: [terms](https://hive.jtimphony.workers.dev/policies/terms), [privacy](https://hive.jtimphony.workers.dev/policies/privacy), [refunds](https://hive.jtimphony.workers.dev/policies/refunds), [acceptable use](https://hive.jtimphony.workers.dev/policies/acceptable-use).

## Validation and contributions

```sh
node --test tests/public-client.test.mjs
python -B -m unittest discover -s tests -p "test_*.py"
node examples/hive-openapi.mjs
```

The first two commands use offline fixtures. The last reads the public live schema without credentials. See the [dated public-content audit](docs/PUBLIC_AUDIT.md) for the scope of live checks and limitations. [Contributions](CONTRIBUTING.md) that improve examples, documentation and safe interoperability are welcome.

## License

The original examples, tests and documentation are [MIT licensed](LICENSE). The hosted HIVE service, private backend, trademarks and upstream source data have separate rights; see [NOTICE.md](NOTICE.md). This repository distributes client integrations only. Publication does not imply an official MCP Registry listing, provider endorsement, protocol certification or guaranteed research outcomes.
