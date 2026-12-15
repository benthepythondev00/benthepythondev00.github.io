# Agent Guide: Ben's Books NLWeb and MCP Endpoints

This service turns Ben's 15 live Gumroad books, spreadsheet suites, organizers and developer kits into a natural-language endpoint and an MCP server. It implements NLWeb Specification v0.55 over the verified catalog snapshot from 2026-12-15. It needs no API key, calls no external model and stores no user data.

## Base URL

```text
https://benthepythondev-books-nlweb.netlify.app
```

## Endpoints

| Route | Method | Response |
| --- | --- | --- |
| `/ask` | POST or GET | NLWeb v0.55 Schema.org JSON, or SSE when streaming is requested |
| `/await` | POST | Promise check or cancel response |
| `/mcp` | POST | MCP JSON-RPC 2.0 response |
| `/who` | GET | Schema.org WebAPI description |
| `/sites` | GET | Corpus and endpoint inventory |
| `/health` | GET | Status, product count and snapshot date |

All API responses send `Access-Control-Allow-Origin: *` and `Cache-Control: no-store`. The maximum request body is 1 MB.

## POST /ask

Request body follows NLWeb v0.55:

```json
{
  "query": {
    "text": "printable maze book for kids under $10",
    "itemType": "Book",
    "category": "activity-books",
    "audience": "kids-4-8",
    "maxPriceUsd": 10
  },
  "context": {"prev": ["screen-free activities"]},
  "prefer": {"mode": "summarize", "response_format": "conversational_search", "streaming": false},
  "meta": {"version": "0.55"}
}
```

Useful filters are `itemType` (`Book`, `CreativeWork`, `SoftwareSourceCode`), `category` (`activity-books`, `spreadsheets`, `organizers`, `developer-kits`), `audience`, `maxPriceUsd` and `price`. Natural-language price phrases such as `under $10` are parsed as a maximum price. `prefer.mode` accepts comma-separated `list`, `summarize` and `generate`. `prefer.response_format` accepts `conversational_search` and `chatgpt_app`.

```bash
curl -s -X POST https://benthepythondev-books-nlweb.netlify.app/ask \
  -H 'Content-Type: application/json' \
  -d '{"query":{"text":"printable maze book for kids under $10"},"prefer":{"mode":"summarize"}}'
```

A successful response contains `_meta` with `response_type: "answer"`, `version: "0.55"`, `processing_time_ms` and `session_context`, plus `results` with Schema.org objects. Each product includes:

- `@type`: `Book`, `CreativeWork` or `SoftwareSourceCode`
- `name`, `description`, `url`, `identifier`, `sku`, `category`, `keywords`, `fileFormat`
- `offers`: `Offer` with `price`, `priceCurrency: "USD"`, `availability` and the Gumroad URL
- `grounding`: links to the live Markdown guide and catalog snapshot
- `actions`: a `BuyAction` with attributed Gumroad checkout URL and a `ViewAction` for the Markdown guide

An empty result or unknown site returns HTTP 200 with `_meta.response_type: "failure"` and `error.code: "NO_RESULTS"`. Malformed JSON or missing `query.text` returns HTTP 400 with `INVALID_QUERY`.

### Streaming

Send `"prefer": {"streaming": true}` or `Accept: text/event-stream`. The response is `text/event-stream` with `start`, `result` and `complete` events as defined in NLWeb v0.55.

```bash
curl -s -N -X POST https://benthepythondev-books-nlweb.netlify.app/ask \
  -H 'Content-Type: application/json' \
  -H 'Accept: text/event-stream' \
  -d '{"query":{"text":"wedding budget spreadsheet"},"prefer":{"streaming":true}}'
```

### GET convenience

```bash
curl -s 'https://benthepythondev-books-nlweb.netlify.app/ask?query=chrome+extension+starter+kit&limit=2'
```

## POST /mcp

The MCP endpoint is a stateless JSON-RPC 2.0 server over HTTP. Supported protocol versions are `2025-11-25`, `2025-06-18`, `2025-03-26` and `2024-11-05`.

Client configuration:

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

Initialize:

```bash
curl -s -X POST https://benthepythondev-books-nlweb.netlify.app/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"curl","version":"1.0"}}}'
```

Tools:

| Tool | Purpose |
| --- | --- |
| `ask` | Natural-language search returning NLWeb v0.55 Schema.org JSON |
| `await` | NLWeb promise helper for an opaque token |
| `get_book` | One title by `id` or Gumroad `slug` |
| `list_books` | Titles filtered by category, audience, maxPriceUsd or limit |
| `list_categories` | Four categories with counts and price ranges |

Resources: `books://catalog` (JSON) and `books://llms` (text). Prompt: `recommend_books` with optional `audience` and `budget` arguments.

Call the ask tool:

```bash
curl -s -X POST https://benthepythondev-books-nlweb.netlify.app/mcp \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"ask","arguments":{"query":{"text":"budget spreadsheet for wedding"}}}}'
```

Every tool is read-only (`readOnlyHint: true`). Notifications such as `notifications/initialized` return HTTP 202 with an empty body.

## Attribution

Checkout actions and page links carry:

```text
utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=books
```

The canonical product URLs remain `https://benthepythondev.gumroad.com/l/<slug>` without query parameters. Checkout happens on Gumroad.

## Self-hosting

The source lives at https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/books/nlweb.

```bash
python3 scripts/build_books_nlweb.py --check
node books/nlweb/server.cjs --host 127.0.0.1 --port 8080
curl -s -X POST http://127.0.0.1:8080/ask -H 'Content-Type: application/json' -d '{"query":{"text":"large print mazes"}}'
```

The server uses only the Node.js standard library. `scripts/deploy_books_nlweb.py --dry-run` prints the static files and function archives that would be uploaded to Netlify; `--apply` deploys them using the Netlify API token at `~/.secrets/netlify-token.txt`.
