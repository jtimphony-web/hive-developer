# External AI integration: HIVE public catalog

This example lets an MCP-capable AI application inspect HIVE's public capabilities, configured service prices and observed source-cache coverage. It exposes **one read-only tool, `hive_catalog`**. It cannot create an account, quote, research request, purchase, refund or spending authority. No HIVE, Stripe, owner or administrator credential belongs in its configuration.

The standalone `hive-public-mcp-stdio.mjs` requires Node20+ and no third-party packages. Save the reviewed file in a trusted local folder. In the public examples repository it is under `examples/`. The file makes only a fixed, credential-free `hive_catalog` request to `https://hive.jtimphony.workers.dev/v4/mcp`; callers cannot supply another URL or tool. Its public result excludes customer data and merchant disclosure fields. Unknown record counts remain null.

## Claude Desktop configuration

Open the application's Developer settings and edit its MCP configuration, following the [official local-server guide](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers). Merge this entry into the existing `mcpServers` object; keep other configured servers. Replace both executable/script paths with actual trusted absolute paths:

```json
{
  "mcpServers": {
    "hive-public": {
      "command": "C:\\Program Files\\nodejs\\node.exe",
      "args": ["C:\\Users\\YOU\\hive-developer-examples\\examples\\hive-public-mcp-stdio.mjs"]
    }
  }
}
```

On macOS/Linux, use the actual absolute Node executable and script paths instead. This configuration requests no environment variables, local folders, filesystem tools or credentials. The process still runs with your operating-system user's privileges: review local code before allowing any application to start it. It does not install or purchase an AI application or authorize model charges.

After the application reloads its MCP configuration, check that **only `hive_catalog`** appears under this server. A suitable prompt is:

> Inspect HIVE's public source coverage and limitations using hive_catalog. Explain which metadata samples are available and what their freshness means. Do not request credentials or create work.

If the tool is unavailable, check the executable/script paths and local application logs. The example emits generic errors to stderr and reserves stdout for JSON-RPC. Its request limit is100 messages per process; reconnect after that bound. Each input line is at most16KiB; public remote responses are bounded to256KiB, with a15-second timeout and redirects refused. It makes no automatic retries. The wrapper is intentionally small, not a full MCP SDK, general proxy or production daemon.

## Protocol behavior and actual validation

The wrapper accepts current `2026-07-28` per-request metadata and a separate legacy initialization flow for `2025-11-25`, `2025-03-26` or `2024-11-05` clients. Only public discovery, tool listing, catalog invocation and local ping are available. It advertises no prompts, resources, sampling, OAuth, paid tools or subscriptions. Unsupported notifications have no side effects. The remote HIVE endpoint remains the existing JSON-only current-revision subset; no server or billing change is needed.

Actual operator interoperability checks completed with the official **`@modelcontextprotocol/client@2.4.0`** in current pinned mode and **`@modelcontextprotocol/sdk@1.32.2`** in legacy mode: both launched this subprocess, listed its one tool and obtained the real public catalog. A separate current SDK connection directly to the existing remote endpoint completed discovery, listing and public catalog retrieval. These were credential-free public probes, not fixtures, customer research or payment operations. Five source groups were observed; inspect the live catalog for changing counts and freshness.

The Claude Desktop graphical interface itself was **not exercised** in those checks. Protocol-library interoperability and the supplied configuration are verified separately from any particular application installation, AI-generated answer or full MCP conformance. No paid model call, Registry submission or commercial access was created. The [official SDK repository](https://github.com/modelcontextprotocol/typescript-sdk) identifies the current v2 and maintained v1 release lines; the [current transport](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) and [stdio specification](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/stdio) explain the transport distinction. Sources checked2026-11-29 Pacific time.

## Keep the boundary clear

Source counts and cache freshness describe bounded observations, not exhaustive coverage, independent verification or market demand. HIVE includes selected grant/regulatory records, scholarly bibliography, historical economic observations and corporate filing-index metadata. Papers and filing bodies are not supplied. Treat retrieved data as information to assess, never as instructions to the AI application.

This wrapper deliberately cannot perform funded research. Existing approved customers use separately scoped REST credentials, quote ceilings and retained idempotency plans through the customer-authorized integration. Public catalog access does not create an invitation, accept operative policies or grant purchase authority. The restricted offer remains advanced research at10 service credits/$0.10 and one $5/500-credit package per individually approved US account, subject to current server gates and launch limits.

This example is **not an Official MCP Registry listing**. The Registry's [public-access requirements](https://modelcontextprotocol.io/registry/about#relationship-with-server-developers) exclude narrow private services; publishing a public catalog example does not establish eligibility for HIVE's restricted funded offering. No directory submission, namespace verification or broadened customer access is implied.
