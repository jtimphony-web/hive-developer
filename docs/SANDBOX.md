# Discover, quote, then explicitly execute

Requirements: Node.js 20+ or Python 3.8+. Both REST clients use only their runtime's standard APIs. Importing a client performs no network request.

Start without credentials:

```sh
node examples/hive-client.mjs
python examples/hive_client.py
```

These actions read only the public catalog. They do not register an account, obtain a quote, run research or buy credits. Use the customer interface separately if you need an account; sandbox registration does not grant private-pilot or LIVE access.

For a protected example, have the customer owner issue a sandbox-scoped agent key with explicit per-request, daily and total spending limits. Supply it privately as `HIVE_API_KEY` through your environment or credential manager. Never paste it into command arguments, source, a URL, logs or an AI prompt. These examples refuse owner/recovery keys.

Choose either implementation and save a quote to a new private file:

```sh
node examples/hive-client.mjs --quote sandbox private-node-plan.json 10
python examples/hive_client.py --quote sandbox private-python-plan.json 10
```

Each command prepares a fixed advanced metadata search without executing it. Inspect the returned quote, expiry, actual price, mode and available balance. File creation is exclusive; existing plans are not silently overwritten. Protect plan files with appropriate access permissions, including Windows ACLs where applicable.

The following separate command deliberately authorizes the saved quote's exact nonmonetary charge:

```sh
node examples/hive-client.mjs --execute sandbox private-node-plan.json 10
```

Alternatively, execute the Python plan with the Python client and the same mode/file/ceiling. A plan is bound to the same agent key and mode. After an uncertain result, keep that plan and inspect authorized status/history; do not create a new quote or idempotency key as an automatic retry.

Programmatic JavaScript:

```javascript
import {createHiveResearchClient} from './examples/hive-client.mjs';

const client = createHiveResearchClient({
  key: process.env.HIVE_API_KEY,
  mode: 'sandbox',
  maxUnits: 10
});
const plan = await client.prepare();
// Save and review this exact plan privately before the next operation.
const result = await client.execute(plan, {
  authorizeUnits: plan.execution.max_units
});
```

For an existing individually approved, consenting and funded LIVE customer, the REST clients accept `live` consistently in both commands with a LIVE-scoped agent key. The server and client must both report current commercial approval and a qualified price. This is not permission to create a payment, simulate a customer, share an account or delegate unlimited spending. The examples have no purchase operation.
