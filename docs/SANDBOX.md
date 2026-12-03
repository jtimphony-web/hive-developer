# Free HIVE sandbox: Python and JavaScript research

The sandbox starts with **100 free, nonmonetary units**. It does not require a credit-card purchase or grant LIVE access. Registration is limited to 20 accounts per day globally, as currently reported by the [public catalog](https://hive.jtimphony.workers.dev/v4/catalog); availability can change.

Requirements: Python 3.8+ or Node.js 20+. Both REST clients use standard runtime APIs and perform no network request when imported.

## 1. Inspect public capabilities without an account

From the cloned repository:

```sh
python examples/hive_client.py
# Or:
node examples/hive-client.mjs
```

These commands only read the catalog. They do not register, quote, execute research or buy credits.

## 2. Create a free sandbox account and scoped key

1. Open [HIVE account](https://hive.jtimphony.workers.dev/account) and use **Create a sandbox account**. Review and acknowledge its sandbox-only notice.
2. Save the one-time owner and recovery credentials privately. They cannot be retrieved later. Do not send them to an AI assistant, commit them or use them in the examples.
3. Authenticate in the customer interface with the owner key and use **Create a scoped research key**.
4. Choose **sandbox** mode. For one advanced example, set 10 maximum units per request and explicit daily/total limits that fit your intended sandbox work (for example, 20 daily and 20 total units).
5. Supply only this scoped agent key as `HIVE_API_KEY` using your credential manager or a private environment. Never put its value in source, command arguments, a URL, logs or an AI prompt.

The account owner issues the key; these clients do not automate account creation or policy consent. Sandbox registration does not approve a commercial purchase or a separate private pilot.

The sandbox wallet defaults to a **50-unit daily spending ceiling**, separate from its 100-unit balance and the agent key's limits. At 10 units per advanced request, that is up to five such executions per UTC day by default. A key with a higher daily limit does not override the wallet. Review any sandbox-only limit change explicitly in the account interface; leave LIVE limits unchanged. A limit response must not trigger an automatic retry, new account or balance purchase.

## 3. Save and review a quote

Choose either implementation:

```sh
python examples/hive_client.py --quote sandbox private-python-plan.json 10
# Or:
node examples/hive-client.mjs --quote sandbox private-node-plan.json 10
```

The default request is an advanced Crossref metadata search for `education`, limited to three results. This step creates no research execution. Each command exclusively creates a new private plan file; an existing plan is not overwritten.

Inspect the plan's actual sandbox mode, funded status, quoted units, expiry and exact execution payload. A ceiling of 10 means **at most 10 units**, not a guarantee of any price or result. Sandbox prices can differ from commercial prices. Protect plan files with appropriate access permissions, including Windows ACLs where applicable. Plans contain query/account context and must not be shared.

## 4. Explicitly execute the reviewed plan

For the Python plan:

```sh
python examples/hive_client.py --execute sandbox private-python-plan.json 10
```

For the JavaScript plan:

```sh
node examples/hive-client.mjs --execute sandbox private-node-plan.json 10
```

Run only the command for the plan you chose. Each deliberately authorizes the saved quote's exact **nonmonetary** charge. The plan is bound to the same agent key, wallet mode and configured ceiling. Inspect settlement, result count, citations and limitations.

A transport error leaves the outcome unknown. Retain the original plan, inspect authorized status/history and resolve uncertainty before a deliberate replay with the identical payload and idempotency key. Do not obtain a fresh quote as an automatic retry. [API and settlement details](API.md).

## 5. Try a research use case

Use the [five sample payloads](../examples/research-requests.json) and [programmatic walkthrough](RESEARCH_EXAMPLES.md) to change the source, query or filters. The CLI keeps its fixed education example; custom requests use `prepare(request)` in Python or JavaScript.

The [MCP bridge](EXTERNAL_AI_MCP_EXAMPLE.md) is a separate credential-free integration for public catalog discovery only. The [OpenAPI example](OPENAPI.md) reads the live API contract without creating work.

## Moving to restricted paid access

[Request purchase access](https://hive.jtimphony.workers.dev/request-access) for manual review. Only individually approved US customers with current policy acceptance, funded credits and a LIVE-scoped agent key can use qualified LIVE research. Advanced research remains **$0.10 per request**, funded by the approved **$5 / 500-credit** package and existing launch limits. [Pricing and restrictions](PRICING.md).

Changing a CLI mode or creating a sandbox account cannot grant LIVE authority. The examples include no purchase operation.
