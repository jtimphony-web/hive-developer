# HIVE OpenAPI integration

The hosted [OpenAPI 3.1 document](https://hive.jtimphony.workers.dev/v4/openapi.json) describes the live REST contract. Read it without a key:

```sh
node examples/hive-openapi.mjs
```

This dependency-free Node.js 20+ example checks the schema version, fixed HIVE server origin and five client-facing operations, then prints their methods, paths and operation IDs. It performs one public GET with redirects refused, a 15-second timeout and a 256 KiB response ceiling. It never creates a quote, account, research request or purchase.

## Select the smallest useful API surface

| Method and route | Integration purpose |
| --- | --- |
| `GET /v4/catalog` | Credential-free capabilities, current prices, source coverage and freshness |
| `GET /v4/account` | Inspect the scoped agent's role and wallet mode |
| `POST /v4/quotes` | Prepare a normalized request without research execution |
| `POST /v4/research` | Explicitly execute the saved quote within its exact authorized ceiling |
| `GET /v4/requests/{request_id}` | Inspect an authorized request's status |

For API importers or generated clients, resolve references in the live document and verify compatibility with OpenAPI 3.1. The example checks the selected contract shape; it is not a general OpenAPI validator or generated SDK. This repository ships hand-written Python and JavaScript examples, not an automatically generated client package.

The full public schema also documents owner, payment and operator routes. Do not expose that whole surface as autonomous agent tools. Restrict an agent integration to the routes above, use only a scoped agent key and preserve the quote/explicit-execution separation. Documentation of a route grants no permission to call it.

## Authentication and authorization

Protected requests use `Authorization: Bearer <scoped-agent-key>`, provided privately through `HIVE_API_KEY`. Do not place a real key in an OpenAPI file, importer URL, browser query, shared configuration, model prompt or public log. Owner/recovery keys do not belong in these integrations.

Use the [Python or JavaScript client](../README.md#choose-your-integration) for the additional fixed-origin, account-role, price, plan, response-size, redirect and settlement checks. See [API.md](API.md) for unknown outcomes and stable idempotent replay. Commercial execution remains individually approved and restricted at the current qualified price.

## MCP is a separate integration

[The local stdio MCP bridge](EXTERNAL_AI_MCP_EXAMPLE.md) exposes one read-only `hive_catalog` tool. It requires no credentials and cannot run the OpenAPI research workflow. An OpenAPI import does not automatically become an MCP server or confer purchase authority.
