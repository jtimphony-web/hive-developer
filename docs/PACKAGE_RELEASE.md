# Python qualification and npm preparation

The candidate distribution name is `hive-research-api` and Python import is `hive_research_api`. Both PyPI JSON and npm registry lookups returned 404 on 2026-12-03 UTC. This establishes no existing public package at those lookups, not name reservation, ownership, permission to reuse another mark, or eligibility guaranteed by either registry.

## Python candidate

Version 0.1.0 uses a `src` layout, setuptools build backend, SPDX MIT metadata, bundled LICENSE/NOTICE, zero runtime dependencies and an explicit file boundary. Original client logic is maintained in `src/hive_research_api/client.py`; the former source-checkout command remains a small wrapper.

```sh
python -m venv .venv
# Activate the virtual environment for your operating system.
python -m pip install build twine
python -m build
python -m twine check dist/*
python -m pip install --no-deps ./dist/hive_research_api-0.1.0-py3-none-any.whl
python -m hive_research_api
```

The last command reads only public discovery. For programmatic integration:

```python
from hive_research_api import HiveResearchClient
print([s['id'] for s in HiveResearchClient().catalog()['source_coverage']])
```

Do not advertise a successful `pip install hive-research-api` from PyPI until an actual release and publisher identity are verified. Use the local wheel meanwhile. The package includes no account creation, terms acceptance, purchases, administrator operations or automatic research execution. Endpoint authority injection, redirects, oversized responses, inappropriate credentials and altered saved plans are rejected. Keep plans private; preserve idempotency after uncertainty. See [sandbox](SANDBOX.md), [API](API.md) and [pricing](PRICING.md).

Registry upload requires an authenticated authorized maintainer, account verification/2FA as required by PyPI, an available eligible name and reviewed artifacts. No upload token is bundled or created by this preparation. No automatic upload workflow is enabled. Review PyPI's [publishing guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/#uploading-the-distribution-archives) and [Trusted Publishers documentation](https://docs.pypi.org/trusted-publishers/) before selecting an upload method. Creating a new trusted publisher requires separate security-sensitive access review.

## npm candidate follows Python qualification

`package.json` packages only the existing dependency-free JavaScript client and public catalog-only MCP bridge, plus license/notices and npm's standard metadata files. No lifecycle install scripts or runtime dependencies are present. `private: true` deliberately blocks accidental registry publication during preparation. Removing that flag is a reviewed release action after authenticated maintainer/name/2FA eligibility is established.

```sh
npm pack --ignore-scripts
# From a separate empty test project:
npm install --ignore-scripts --no-audit --no-fund /absolute/path/to/hive-research-api-0.1.0.tgz
```

```javascript
import {createHiveResearchClient} from 'hive-research-api';
const catalog = await createHiveResearchClient().catalog();
console.log(catalog.source_coverage.map(source => source.id));
```

Node.js 20+ is required. Neither package grants HIVE commercial approval. Advanced research remains $0.10/10 credits; $5/500 credits; individually approved US customers, existing lifetime purchase caps and private pilot gates unchanged. Registry availability and package downloads do not establish users, customer demand or revenue.
