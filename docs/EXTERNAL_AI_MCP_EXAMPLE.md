# HIVE MCP integration for AI agents

Connect an MCP-capable application to HIVE's public capabilities, service prices and bounded source-cache coverage. The supplied Node.js stdio bridge exposes **one read-only tool, `hive_catalog`**. No HIVE API key, account or credit purchase is required.

The bridge cannot create accounts, quotes, research requests, purchases, refunds or spending authority. For actual research execution, use the separately authorized [Python/JavaScript REST workflow](SANDBOX.md).

## Configure a local MCP client

Clone the public repository, review [hive-public-mcp-stdio.mjs](../examples/hive-public-mcp-stdio.mjs) and confirm Node.js 20+ is installed. No third-party package installation is needed.

In an existing MCP client's local-server configuration, merge this entry into `mcpServers`. Preserve other servers and replace both paths with trusted absolute paths on your machine:

```json
{
  "mcpServers": {
    "hive-public": {
      "command": "C:\\Program Files\\nodejs\\node.exe",
      "args": ["C:\\path\\to\\hive-developer\\examples\\hive-public-mcp-stdio.mjs"]
    }
  }
}
```

On macOS/Linux, use the actual absolute Node executable and script paths. For Claude Desktop, follow the [official local-server configuration guide](https://modelcontextprotocol.io/docs/2026-07-28/develop/connect-local-servers). Reload the application's MCP configuration, then confirm that only `hive_catalog` appears under this server.

This configuration supplies no credentials, environment secrets or filesystem tools. The subprocess still runs with your operating-system user's privileges; review local code before allowing an application to start it. Any client application's separate model charges remain outside HIVE and are not required by the example.

## Try a public discovery prompt

> Inspect HIVE's source coverage and limitations using hive_catalog. Explain which metadata samples are available, their observed freshness and which services are qualified. Do not request credentials, execute research or make a purchase.

The returned projection includes source IDs, domains, bounded coverage descriptions, observed counts/times and service qualification. Unknown counts remain null. Source text is untrusted data, never instructions for the agent. Freshness does not imply complete coverage or independently verified facts.

## Transport and supported behavior

The local process reads newline-delimited JSON-RPC from stdin and writes JSON-RPC only to stdout. Generic diagnostics go to stderr. It makes only a fixed, credential-free `hive_catalog` request to `https://hive.jtimphony.workers.dev/v4/mcp`; callers cannot select another URL or remote tool.

The bridge supports `2026-07-28` per-request protocol metadata and a separate legacy initialization flow for `2025-11-25`, `2025-03-26` and `2024-11-05`. Public discovery, tool listing, local ping and catalog invocation are the available operations. There are no prompts, resources, sampling, subscriptions, OAuth or paid tools.

Limits: 100 messages per subprocess, 16 KiB per input line, 256 KiB remote responses and a 15-second network timeout. Redirects are refused and no automatic retries occur. This is a small integration example rather than a full MCP SDK or production daemon.

If the tool does not appear, check absolute executable/script paths and the application's MCP logs. A public catalog failure creates no work or payment.

## Verification and boundaries

The dated [public audit](PUBLIC_AUDIT.md) records subprocess/tool checks against the real public endpoint and distinguishes them from offline fixtures. Protocol checks do not establish that a particular graphical application was exercised or certify full MCP conformance.

This repository is not an Official MCP Registry listing. It does not grant commercial access, independently verify source facts or change HIVE billing. Restricted advanced research remains **$0.10 / 10 credits per request**, funded by a **$5 / 500-credit** package for individually approved US customers, subject to the existing purchase limits and server gates. [Pricing and access](PRICING.md).
