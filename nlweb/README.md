# Factory Bundles NLWeb + Schema.org MCP API

A public, read-only catalog layer for the 13 live Factory Bundles B2B ops packs:

- `POST https://factory-bundles-nlweb.netlify.app/ask` implements the NLWeb v0.55 conversational search interface and returns typed Schema.org JSON.
- `POST https://factory-bundles-nlweb.netlify.app/mcp` is a Streamable HTTP JSON-RPC MCP server that returns Schema.org `ItemList` and `SoftwareApplication` records.

Both endpoints expose the same data that powers the [Listingrail packs hub](https://listingrail.com/packs/). Every result includes an attributed checkout link back to the live Gumroad product on `https://benthepythondev.gumroad.com/`.

## What is in this folder

| Path | Role |
|---|---|
| `functions/core.mjs` | Pure NLWeb and MCP logic: query parsing, ranking, schema builders, JSON-RPC dispatch |
| `functions/ask.mjs` | Netlify Functions v2 handler for `POST /ask` |
| `functions/mcp.mjs` | Netlify Functions v2 handler for `POST /mcp` |
| `functions/catalog.mjs` | Generated catalog module bundled into each function zip |
| `catalog.json` | Same catalog as static JSON for direct download |
| `site/` | Static landing page, `llms.txt`, `agents.md`, `robots.txt`, MCP server card, `_redirects` |
| `tests/core.test.mjs` | Node test suite for the NLWeb and MCP behavior |
| `../scripts/build_nlweb_endpoints.py` | Rebuilds the catalog and static artifacts from `scripts/build_packs_hub.py` |
| `../scripts/deploy_nlweb_netlify.py` | Validates, deploys to Netlify via the file-digest API, and verifies the live endpoints |

## Local setup and checks

Run the Python builder check, the Node suite, and the deploy dry run from the repository root:

```bash
python3 scripts/build_nlweb_endpoints.py
python3 scripts/build_nlweb_endpoints.py --check
node --test nlweb/tests/core.test.mjs
python3 scripts/deploy_nlweb_netlify.py --dry-run
```

## NLWeb examples

```bash
curl -s https://factory-bundles-nlweb.netlify.app/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":{"text":"freight broker carrier onboarding under $100"},"prefer":{"mode":"list, summarize"}}'
```

Supported `prefer` fields: `response_format` (`conversational_search` default, or `chatgpt_app`), `mode` (`list`, `summarize`), and `streaming` (`true` returns Server-Sent Events).

Query filters: `maxPrice`, `minPrice`, `category`, `team`, `limit`, and a generic `price` value. Text such as `under $100` is parsed into a price cap automatically.

## MCP setup

Claude Code:

```bash
claude mcp add --transport http factory-bundles https://factory-bundles-nlweb.netlify.app/mcp
```

Cursor or any `mcpServers` client:

```json
{
  "mcpServers": {
    "factory-bundles": {
      "url": "https://factory-bundles-nlweb.netlify.app/mcp"
    }
  }
}
```

Tools:

- `search_packs`: search by query, category, team, or USD budget, returns a Schema.org `ItemList`.
- `get_pack`: one pack by slug with offers, feature list, FAQPage, and sample schema details.
- `list_packs`: all 13 packs ordered by price.
- `recommend_pack`: up to three packs for a goal and budget, with matched terms.

## Deploy

The deploy script uses the existing Netlify token from `NETLIFY_AUTH_TOKEN` or `~/.secrets/netlify-token.txt` and never prints it. It creates or updates the `factory-bundles-nlweb` site with the file-digest API, uploads the zipped `ask` and `mcp` functions, waits for state `ready`, then verifies the live URLs, JSON responses, and attribution links.

```bash
python3 scripts/deploy_nlweb_netlify.py --apply
python3 scripts/deploy_nlweb_netlify.py --verify-only
```

Live verification requests carry `X-IE-Probe: 1`.

## Attribution and limits

- Checkout links use `utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=factory_bundles`.
- The endpoints are read-only and require no API key.
- Pack files are delivered by Gumroad after purchase. This API returns catalog metadata only.
- Prices, sample CSV row counts, ZIP sizes, and n8n node counts are generated from the verified pack definitions in `scripts/build_packs_hub.py` (verified 2026-12-15). Rebuild with `scripts/build_nlweb_endpoints.py` whenever pack data changes.
