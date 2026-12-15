# Printable Books & Digital Suites: WebMCP and Markdown Agent Assets

Live catalog & interactive tool page: **https://benthepythondev00.github.io/books/**  
Official Gumroad storefront: **https://benthepythondev.gumroad.com/**

## What This Asset Provides

This directory ships a production-ready **WebMCP** (W3C Web Machine Learning Community Group Draft, checked 2026-12-15) and machine-readable discovery rollout for all **15 live products** in Ben's books, printables, spreadsheet suites, organizers, and developer kit catalog:

1. **Interactive Web Page (`index.html`)**: Searchable 15-title catalog, a free deterministic 1-page printable 8.5x11 SVG maze generator with verified BFS answer key, and a live WebMCP Tool Inspector.
2. **Client-Side Tool Registration (`webmcp.js`)**: Registers 5 structured JSON-Schema tools via `document.modelContext.registerTool` (with `navigator.modelContext` legacy fallback) plus declarative `<form toolname="...">` progressive enhancement.
3. **Machine-Readable Discovery**: `catalog.json`, `webmcp-manifest.json`, `llms.txt`, `index.md`, and one Markdown twin per product (the six maze volumes share a series twin).
4. **NLWeb and MCP Endpoints**: `books/nlweb/` ships a dependency-free Node.js NLWeb v0.55 `POST /ask` and Schema.org MCP `POST /mcp` server over the same 15 products, live at https://benthepythondev-books-nlweb.netlify.app/.

## Markdown Twins

- `books/index.md` mirrors the catalog page with all 15 products, prices, formats, buying steps, and links to every twin.
- Product twins live at `books/<id>.md` and cover what is inside, who it is for, setup steps, FAQ, and a Gumroad checkout link with `utm_source=llms_txt` attribution.
- The Big Mazes volumes 2 to 7 share `books/big-mazes-kids-4-8.md`, which lists all six volume checkout links and avoids six near-identical pages.
- `books/catalog.json` gives every product a `markdownUrl` field pointing at its twin.
- `books/llms.txt` indexes every twin and every live product.

## Registered WebMCP Tools

| Tool | Annotations | Purpose |
| --- | --- | --- |
| `search_books_catalog` | `readOnlyHint: true` | Filter all 15 titles by keyword, category, audience, or `maxPriceUsd` |
| `get_book_details` | `readOnlyHint: true` | Return full structured metadata for a title by `id` or Gumroad `slug` |
| `recommend_book_bundle` | `readOnlyHint: true` | Match audience, goal, and budget with bundle savings math |
| `generate_sample_maze` | `readOnlyHint: true` | Deterministically generate a solvable printable SVG maze + BFS solution length |
| `prepare_gumroad_checkout_link` | `readOnlyHint: true` | Build a verified `https://benthepythondev.gumroad.com/l/...` URL for human-confirmed checkout |

## How Browser AI Agents Use It

- **ChatGPT desktop built-in browser**: Automatically discovers imperative tools registered on `document.modelContext` when visiting `https://benthepythondev00.github.io/books/`.
- **Chrome / Edge WebMCP origin trial or `chrome://flags/#enable-webmcp-testing`**: Exposes the 5 tools in DevTools / Model Context Tool Inspector.
- **CLI verification (Vercel `agent-browser`)**:
  ```bash
  agent-browser open https://benthepythondev00.github.io/books/
  agent-browser webmcp list
  agent-browser webmcp invoke search_books_catalog '{"category":"activity-books","maxPriceUsd":10}'
  ```

## Safety & Standards Note

- WebMCP is currently a **W3C WebML Community Group Draft** (not yet a W3C Recommendation). All page features work natively for humans and standard accessibility-tree agents without requiring WebMCP.
- Every tool is strictly `readOnlyHint: true` and bound to the same client-side logic as the visible UI. Checkout links always hand off to `https://benthepythondev.gumroad.com/` for explicit human confirmation.

## Local Verification

```bash
python3 scripts/build_books_webmcp.py --check
python3 scripts/build_books_webmcp.py --dry-run
python3 -m unittest tests/test_books_webmcp.py
npx playwright test e2e/books-webmcp.spec.ts --workers=1
```
