# Public repository audit — 2026-11-30

Scope: the public `jtimphony-web/hive-developer` repository, all three existing commits reachable at base `2a2691d`, the candidate publication files and credential-free hosted discovery pages. This review did not access private production source or change a production deployment, billing configuration, purchase limit or Noble.

## Integration checks

| Check | Observed result |
| --- | --- |
| Existing JavaScript offline tests | 8 passed |
| Existing Python offline tests | 5 passed |
| Python and JavaScript default commands | Both retrieved the real public catalog without credentials |
| Python sandbox quote and explicit execution | Academic sample settled at 10 nonmonetary units; 3 results with 3 citations |
| JavaScript sandbox quotes and explicit executions | Grants: 3 results; regulatory: 1; economic: 3; corporate: 3. Each settled at 10 nonmonetary units with matching citation counts |
| Authorized JavaScript status lookups | Completed for all four JavaScript research requests |
| MCP stdio subprocess | Tool listing and real catalog retrieval succeeded with both `2026-07-28` metadata and `2025-11-25` legacy initialization; only `hive_catalog` exposed; five source groups returned |
| OpenAPI example | Live OpenAPI 3.1 schema retrieved; catalog, account, quote, research and status operation IDs checked |
| Public HIVE links | Home, account, request access, four policies, catalog and schema returned HTTP 200 |

Sandbox validation created one explicitly labeled nonmonetary test account and one sandbox-only key capped at 10 units per request and 50 daily/total units. Five executions consumed 50 nonmonetary units. The temporary agent key was revoked afterward. Credentials and private plans were not included in the repository or public results. **No real-money purchase or paid model call was made.**

These are dated observations, not ongoing uptime, coverage or result-count guarantees. Claude Desktop's graphical interface was not exercised in this review, and MCP checks are not full protocol certification.

## Secrets and repository boundary

Pattern-based scanning covered every reachable pre-publication Git blob and every candidate public text file. No matched credential values were found for HIVE owner/recovery/agent keys, GitHub tokens, Stripe secret/webhook keys, AWS access keys, Google API keys, private-key blocks, credential-bearing URLs or long assigned secret literals.

The repository contains public client code, synthetic tests and documentation. No private backend implementation, production deployment configuration, customer data, real credential, private quote plan or upstream full-text dataset was found. Ignore rules cover environment files, plans, credential files, key containers and local runtime artifacts. A private security-reporting policy is published in [SECURITY.md](../SECURITY.md).

This is a scoped content review, not a proof that arbitrary secrets cannot exist or a penetration test of the hosted service.

## License and capability accuracy

The existing MIT license and copyright notice remain intact. [NOTICE.md](../NOTICE.md) limits the grant to original public examples, tests and documentation; it excludes the hosted backend, trademarks and upstream source data. New examples use native runtime APIs and vendor no third-party dependency or source dataset.

Documentation states that research is deterministic, bounded cached metadata with indexed-term matching. It does not claim unrestricted web browsing, full papers or filing bodies, complete coverage, independent fact verification, semantic search, official provider endorsement, MCP Registry admission or guaranteed outcomes. The MCP bridge is labeled public-catalog-only. The OpenAPI example is labeled schema discovery, not a generated SDK or full contract validator.

## Price and launch controls

The live catalog was checked before and after publication for the existing qualified offer: **advanced research at 10 credits / $0.10**, funded by **$5 / 500 credits**. Access still requires individual US customer approval, current policy acceptance and funding.

The existing limits remain one `usd_5` purchase per approved account, five orders overall and 2,500 cents maximum gross collections. Creating, open and expired orders count toward the lifetime capacity, with no automatic replenishment. Other catalog packages or unqualified service prices are not advertised as available paid offers.

Repository discovery improvements are descriptive metadata, relevant topics, navigable documentation and working public examples. No paid promotion, fabricated engagement, directory submission or search-ranking guarantee is part of this publication.
