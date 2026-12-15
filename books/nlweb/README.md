# Books NLWeb API

A dependency-free Node.js implementation of [NLWeb Specification v0.55](https://raw.githubusercontent.com/nlweb-ai/website/main/NLWEBSPEC.md) and a Schema.org [Model Context Protocol](https://modelcontextprotocol.io/) endpoint for Ben's 15 live books, spreadsheet suites, organizers and developer kits.

- Live endpoint: **https://benthepythondev-books-nlweb.netlify.app/**
- Checkout and attribution target: **https://benthepythondev.gumroad.com/**
- Source: **https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/books/nlweb**

The index is a deterministic snapshot of `books/catalog.json` plus the 10 product Markdown guides. No API key, external model or network call is required at request time. Prices and links were verified against the live Gumroad listings on 2026-12-15.

## Files

| File | Role |
| --- | --- |
| `core.cjs` | NLWeb `/ask`, `/await`, `/who`, `/sites`, `/health` and MCP JSON-RPC handling; shared by the server and Netlify functions |
| `server.cjs` | Zero-dependency local HTTP server (`node:http`) |
| `data.json` | Generated snapshot of 15 products and 10 Markdown guides; rebuilt by `scripts/build_books_nlweb.py` |
| `index.html` | Public documentation page with live query demo, Schema.org JSON-LD, GTM and UTM checkout links |
| `llms.txt`, `agents.md`, `openapi.json` | Agent and developer discovery documents |
| `robots.txt`, `sitemap.xml`, `.well-known/nlweb.json` | Crawler and endpoint discovery |
| `tests/test_books_nlweb.py` | Offline unit and HTTP tests |

## Endpoints

| Route | Method | Purpose |
| --- | --- | --- |
| `/ask` | POST, GET | NLWeb v0.55 natural-language query. JSON or SSE. Supports `itemType`, `category`, `audience`, `maxPriceUsd`, `price`, `mode` (`list`, `summarize`, `generate`) and `response_format` (`conversational_search`, `chatgpt_app`). |
| `/mcp` | POST | Stateless MCP JSON-RPC 2.0 server. Tools: `ask`, `await`, `get_book`, `list_books`, `list_categories`. Resources: `books://catalog`, `books://llms`. Prompt: `recommend_books`. |
| `/await` | POST | NLWeb promise check or cancel. All books queries resolve immediately. |
| `/who` | GET | Schema.org WebAPI description. |
| `/sites` | GET | Corpus inventory with `/ask` and `/mcp` URLs. |
| `/health` | GET | Status, product count and snapshot date. |

CORS is open (`Access-Control-Allow-Origin: *`). API responses use `Cache-Control: no-store`. Request bodies are capped at 1 MB. Every result links to the live Markdown guide and includes a `BuyAction` with `utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=books` attribution.

## Run locally

Requirements: Node.js 18 or newer and Python 3.9 or newer for the build and tests.

```bash
python3 scripts/build_books_nlweb.py --check
node books/nlweb/server.cjs --host 127.0.0.1 --port 8080
```

Ask a question:

```bash
curl -s -X POST http://127.0.0.1:8080/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":{"text":"printable maze book for kids under $10"},"prefer":{"mode":"summarize"}}'
```

Stream with SSE:

```bash
curl -s -N -X POST http://127.0.0.1:8080/ask \
  -H 'Content-Type: application/json' \
  -H 'Accept: text/event-stream' \
  -d '{"query":{"text":"wedding budget spreadsheet"},"prefer":{"streaming":true}}'
```

Call MCP:

```bash
curl -s -X POST http://127.0.0.1:8080/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}'
```

MCP client configuration:

```json
{
  "mcpServers": {
    "books-nlweb": {
      "type": "http",
      "url": "https://benthepythondev-books-nlweb.netlify.app/mcp"
    }
  }
}
```

## Build and test

```bash
python3 scripts/build_books_nlweb.py --dry-run
python3 scripts/build_books_nlweb.py
python3 scripts/build_books_nlweb.py --check
python3 -m unittest tests/test_books_nlweb.py -v
```

## Deploy

`scripts/deploy_books_nlweb.py` packages the static site and six Netlify functions (`ask`, `await`, `mcp`, `who`, `sites`, `health`) and deploys them with the Netlify API. It reads the token from `~/.secrets/netlify-token.txt` and never logs it.

```bash
python3 scripts/deploy_books_nlweb.py --dry-run
python3 scripts/deploy_books_nlweb.py --apply
```

Dry run builds the archives and prints SHA-256 digests, file counts and the target site without changing any remote state. The live site name is `benthepythondev-books-nlweb` (production URL `https://benthepythondev-books-nlweb.netlify.app/`).

## Update the catalog

1. Update `books/catalog.json` and the Markdown guides in `books/`.
2. Run `python3 scripts/build_books_nlweb.py` to regenerate `books/nlweb/data.json`.
3. Update the row values in `books/nlweb/index.html` if titles or prices changed.
4. Run the tests and redeploy with `scripts/deploy_books_nlweb.py --apply`.

## Attribution and rights

All product names, prices and checkout URLs belong to Ben's Gumroad storefront. Every outbound checkout link carries `utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=books`. The server only returns data present in the local snapshot and does not scrape or call third-party services at request time.
