# Factory Bundles Agent Quickstart

> Read-only NLWeb and Schema.org MCP catalog for 13 one-time B2B ops packs.

- Base URL: https://factory-bundles-nlweb.netlify.app
- NLWeb endpoint: `POST https://factory-bundles-nlweb.netlify.app/ask` (NLWeb v0.55)
- MCP endpoint: `POST https://factory-bundles-nlweb.netlify.app/mcp` (Streamable HTTP JSON-RPC)
- Auth: none (read-only)
- Storefront: https://benthepythondev.gumroad.com/
- Buyer guides: https://listingrail.com/packs/
- Catalog JSON: https://factory-bundles-nlweb.netlify.app/catalog.json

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

## Tools

| Tool | Arguments | Returns |
|---|---|---|
| `search_packs` | `query`, `category`, `team`, `max_price_usd`, `min_price_usd`, `limit` | Schema.org ItemList of matching SoftwareApplication items |
| `get_pack` | `slug` | Full Schema.org SoftwareApplication with offers, featureList, FAQPage, additionalProperty |
| `list_packs` | none | Schema.org ItemList of all 13 packs ordered by price |
| `recommend_pack` | `goal`, `budget_usd`, `team` | Schema.org ItemList of up to 3 recommended packs |

## NLWeb request

```bash
curl -s https://factory-bundles-nlweb.netlify.app/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":{"text":"freight broker carrier onboarding under $100"}}'
```

The response has `_meta.response_type` equal to `answer`, `elicitation`, or `failure`, and a `results` array with a `SearchSummary` item plus Schema.org `SoftwareApplication` items. Each item includes `offers.price`, `offers.url` (attributed Gumroad checkout), `grounding.source` (buyer guide), and `actions`.

## Notes

- Checkout links carry `utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=factory_bundles`.
- The catalog contains only live products and verified prices from 2026-12-15.
- Pack files are delivered by Gumroad after checkout; this API returns metadata only.
