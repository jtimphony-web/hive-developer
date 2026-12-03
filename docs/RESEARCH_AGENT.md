# Reproduce the external research agent

This Python example runs outside HIVE and reuses the qualified client. It discovers services, selects a structured research task, obtains a quote, waits for explicit authorization, executes in the nonmonetary sandbox, verifies request status and produces source-linked Watch observations. It requires no model, hosted agent platform or third-party runtime dependency. An optional LangChain adapter is provided.

Clone the [public repository](https://github.com/jtimphony-web/hive-developer), use Python 3.8+ and start without a credential:

```sh
python examples/hive_research_agent.py discover
```

The output contains source coverage, source rights, freshness, the advanced service, sandbox allowance and task choices. It omits merchant/account/customer details. Select `academic`, `economic`, `corporate`, `grants`, `regulatory` or `science-watch`; these map to reviewed structured requests, not arbitrary URLs or agent-generated code.

## Quote, authorize and verify

Follow the [sandbox guide](SANDBOX.md) and privately supply your own sandbox-scoped agent key as `HIVE_API_KEY`. A 10-unit request ceiling is required by this demonstration. The key and wallet have separate daily/total limits; the wallet defaults to 50 units/day, even though its initial balance is 100 units. Do not bypass a limit with automatic retries or registrations.

```sh
python examples/hive_research_agent.py quote academic private-first-plan.json
# Review the saved request, exact quote, expiry and maximum.
python examples/hive_research_agent.py execute private-first-plan.json --authorize-units 10 --history-output private-watch-1.json
```

The second command is a separate authorization of exactly 10 **nonmonetary sandbox units**. The SDK binds the saved plan to the fixed HIVE origin, mode, scoped key fingerprint, price and stable idempotency payload. The agent verifies the quoted task and rejects altered scope. It checks the resulting request through the same scoped credential. No account creation, purchase, refund, commercial approval or paid monitor is included.

For a known request ID:

```sh
python examples/hive_research_agent.py status RETURNED_REQUEST_ID
```

An uncertain result preserves the saved plan and request ID when known. No retry or replacement quote occurs automatically. Inspect status before deciding to replay; an intentional replay retains the same quote/body/idempotency key. A new quote is a new request and may consume another 10 units. An unavailable cache or failed request is not evidence that a research topic has no results.

## HIVE Watch: an education-publication citation watch

The [Watch guide](HIVE_WATCH.md) uses the same API and a bounded local snapshot, rather than a new platform. First check whether the source observation advanced without executing research:

```sh
python examples/hive_research_agent.py check academic private-watch-1.json
```

An unchanged observation returns `should_quote: false`. An unknown/stale cache is not treated as fresh. A new observation only suggests that evaluation may be useful; it does not prove changed facts or authorize spending.

For a separately approved subsequent observation:

```sh
python examples/hive_research_agent.py quote academic private-second-plan.json
python examples/hive_research_agent.py execute private-second-plan.json --authorize-units 10 --previous private-watch-1.json --history-output private-watch-2.json
```

To exercise HIVE's existing source change operation, use a date that fits your investigation:

```sh
python examples/hive_research_agent.py quote science-watch private-changes-plan.json --since 2026-12-01
python examples/hive_research_agent.py execute private-changes-plan.json --authorize-units 10 --history-output private-changes.json
```

Change requests use fingerprints/`changed_at`, not merely refreshed observation timestamps. Dates and scope are part of the watch identity; changed filters require a new baseline. Source records first discovered by HIVE need not be newly published works. Legacy grants/regulatory caches do not expose a comparable record-change timestamp in this operation.

## Optional LangChain compatibility

The dependency-free route above is sufficient. In a separate virtual environment, optionally install `langchain-core`; the adapter was exercised with version **1.8.5**, without a model or paid provider:

```python
import os
from examples.hive_research_agent import ResearchAgent, langchain_tools

tools = langchain_tools(ResearchAgent(os.environ.get("HIVE_API_KEY", "")),
                        "private-langchain-plan.json")
print([tool.name for tool in tools])
print(tools[0].invoke({}))
# tools[1].invoke({"task": "academic"}) prepares/saves one quote only.
```

Only `hive_discover` and `hive_prepare_quote` are exposed to the model. A model cannot grant execution authority, overwrite an existing quote, purchase credits or select an arbitrary endpoint. Execution remains the separate owner-approved CLI action. Source text is untrusted data, never tool instructions. LangChain/model providers may impose their own costs; no model subscription or inference is needed for this demonstration. [Official LangChain tool documentation](https://docs.langchain.com/oss/python/langchain/tools).

## Commercial boundary

The demonstration is sandbox-only. Separately authorized customer applications may use the underlying SDK's explicit LIVE mode after individual US approval, current policy acceptance and funding. **$0.10/10 credits per advanced request; $5/500 credits; one lifetime package/account; five total orders/$25 maximum**, with no replenishment. The example neither grants approval nor changes these gates. [Request purchase access](https://hive.jtimphony.workers.dev/request-access).

See the [Postman walkthrough source](../postman/README.md), [public workspace](https://www.postman.com/jtimphony-3198597/hive-research-api/overview), [MCP bridge](EXTERNAL_AI_MCP_EXAMPLE.md) and [OpenAPI guide](OPENAPI.md). Registry publication and Postman upload status are reported separately from local artifact qualification.
