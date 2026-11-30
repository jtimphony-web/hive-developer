# Bounded research API

Use the fixed public HIVE origin `https://hive.jtimphony.workers.dev`. The [live OpenAPI document](https://hive.jtimphony.workers.dev/v4/openapi.json) is the current schema reference; this repository does not contain a server or a backend deployment configuration.

| Request | Purpose and authorization |
| --- | --- |
| `GET /v4/catalog` | Public source scope/freshness, current prices, qualified live services and limits |
| `GET /v4/account` | Authenticated agent role, wallet mode and applicable approval scope |
| `POST /v4/quotes` | Authenticated quote for a bounded normalized request; no research execution |
| `POST /v4/research` | Explicit execution of the saved quote with maximum units and an idempotency key |
| `GET /v4/requests/{request_id}` | Authenticated status within the caller's authorized scope |

The examples use a fixed advanced search:

```json
{
  "service": "advanced",
  "operation": "search",
  "domains": ["academic"],
  "sources": ["crossref"],
  "query": "education",
  "limit": 3
}
```

Check source availability before choosing a request. A domain or adapter name does not establish complete or current collection. Responses may contain no matches; retain the result's source URLs, observation times, nullable source/publication timestamps, attribution, confidence basis and explicit limitations. Source grouping is not independent corroboration. Unknown values must not become zero or invented probabilities.

Protected calls require a scoped **agent** key for one wallet mode: sandbox, test or live. Key syntax alone does not prove authority: the examples check `/v4/account`. LIVE additionally requires an individually approved US customer, current consent, funded service credits and a qualified service at its actual server price. The examples do not create or expand that authority.

Keep a private saved plan before executing. It includes the quote, mode, accepted ceiling, exact execution payload, stable idempotency key and a one-way key fingerprint. It contains no plaintext credential, but can include private query and account information. Never commit or share it.

Execution is a separate explicit action. Refused, expired, changed-price or unfunded quotes do not authorize a larger charge. A transport error is an unknown outcome, not proof that execution failed. Preserve the unchanged plan and key; inspect authorized request status/history. A deliberate replay must use the same execution payload and idempotency key, not a new quote. No automatic retry or top-up is provided.

Check settlement before treating a response as complete. A reserved response with zero charged units is pending. A settled replay may later omit expired result content while preserving its original usage audit. Qualifying failures release reservations through the service's reversal procedure; unresolved states need review.

Client requests are pinned to HIVE, reject redirects, use 15-second timeouts and bound responses/plans to 256 KiB. Errors expose bounded machine codes rather than arbitrary provider messages. The clients are examples, not a credential vault, automatic purchasing agent, production queue or unrestricted research engine.
