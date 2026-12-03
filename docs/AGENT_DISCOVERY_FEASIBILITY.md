# Agent-native discovery and payments: bounded feasibility findings

HIVE currently supports machine-readable REST discovery, OpenAPI and a credential-free catalog-only MCP bridge. Approved customer agents can use scoped HIVE keys, quotes, exact spending ceilings and idempotent execution against prepaid service credits. Stripe funding, individual US admission and existing lifetime purchase limits remain the commercial boundary.

## Executed nonmonetary experiment

```sh
node examples/check-agent-discovery.mjs
```

This bounded check reads the real public catalog, lists the existing MCP tool, invokes its real catalog operation, locally refuses an unsupported purchase tool, and confirms an unauthenticated quote receives HTTP 401. It creates no account, wallet, quote, payment, signing key or registry listing. It never sends a payment payload. [Recorded result](../evidence/agent-discovery.json).

| Route | Current fit | Remaining work |
| --- | --- | --- |
| Public catalog + OpenAPI | Working credential-free capability/price discovery; explicit authorized REST execution exists | Applications must allowlist tools and preserve source/price/admission checks |
| Existing MCP stdio bridge | Working `hive_catalog` only; no purchase/execution authority | Distribution/publisher eligibility and client-specific installation review; no Official Registry listing claimed |
| [Official MCP Registry](https://modelcontextprotocol.io/registry/about) | Metadata discovery could point to a qualified package/server | Registry authentication/namespace and package eligibility; metadata publishing is not financial authorization; no new listing attempted |
| [A2A](https://a2a-protocol.org/latest/specification/) | Potential agent-to-agent task interoperability | HIVE does not implement the required Agent Card/task transport. Do not relabel the MCP endpoint as A2A. No new host/transport deployed |
| [x402 Bazaar](https://docs.cdp.coinbase.com/x402/seller/get-discovered) | Discovery interest, but current HIVE is not an x402 payment resource | Bazaar expects HTTP 402/payment metadata and a successful facilitator-settled paid call for indexing. Current HIVE correctly requires scoped credentials and returns 401 without them. No payment resource registered |

## Payment compatibility and fees

The [x402 protocol](https://x402.org/) has no protocol fee, but payment-network costs and facilitator terms are separate. Current [CDP Facilitator documentation](https://docs.cdp.coinbase.com/x402/seller/facilitator) describes 1,000 free onchain transactions/month and $0.001 per additional onchain transaction; channel operations can also count. These are provider terms, not verified HIVE costs or spending authority. No facilitator account, credential, wallet, mainnet/testnet transaction or paid tier was created.

Simply mapping a $0.10 HIVE request to a token payment would bypass the approved $5 prepaid package, individual US admission and lifetime order ceilings. A future adapter would have to retain admission, policy acceptance, allowed purpose, spending caps, idempotency, delivery/settlement reconciliation, refunds/disputes and financial auditability. A wallet signature alone does not establish an individually approved US customer or authorize a new financial system.

Security qualification would also need fixed endpoint/network/asset allowlists, signed amount/expiry/destination validation, replay protection, secret isolation, untrusted-metadata handling and failure-safe reconciliation. No production authentication/status response was weakened for discovery.

[FinCEN's virtual-currency guidance](https://www.fincen.gov/system/files/2019-05/FinCEN%20Guidance%20CVC%20FINAL%20508.pdf) distinguishes business models involving convertible virtual currency. No HIVE-specific legal classification, exemption, tax treatment or regulatory readiness has been established. Additional legal/commercial review and explicit owner authorization would be prerequisites to any such activation.

**Current decision:** improve the already working catalog, public MCP discovery and explicitly authorized prepaid REST workflow. Keep cryptocurrency and new payment rails disabled. The experiment establishes present interoperability boundaries; it is not x402/A2A conformance, Bazaar acceptance, revenue or an endorsement.
