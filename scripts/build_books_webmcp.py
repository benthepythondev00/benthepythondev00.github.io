#!/usr/bin/env python3
"""Build deterministic WebMCP and machine-readable discovery assets for Ben's books catalog.

Generates:
  - books/catalog.json          (15 live Gumroad books, suites, and starter kits)
  - books/webmcp-manifest.json  (W3C WebML CG Draft w3c-webmcp/1.0 tool manifest)
  - books/llms.txt              (agent discovery index for the books catalog)
  - books/index.md              (Markdown twin of the /books/ catalog page)
  - books/<product>.md          (product Markdown twins, one series page for the six maze volumes)
  - books/README.md             (Setup, usage, and attribution documentation)

Supports --dry-run (prints plan without writing) and --check (verifies files are up to date).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from books_markdown import TWIN_BY_ID, render_twin_outputs

ROOT = Path(__file__).resolve().parents[1]
BOOKS_DIR = ROOT / "books"
SITE_ORIGIN = "https://benthepythondev00.github.io"
STORE_ORIGIN = "https://benthepythondev.gumroad.com"
NLWEB_ORIGIN = "https://benthepythondev-books-nlweb.netlify.app"
LAST_VERIFIED = "2026-12-15"

CATALOG: list[dict] = [
    {
        "id": "big-mazes-kids-4-8-vol-2",
        "slug": "xkmqfz",
        "title": "Big Mazes for Kids Ages 4-8, Volume 2",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Large-format, single-sided printable maze workbook for ages 4 to 8 with progressive path difficulty and full answer keys.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/xkmqfz",
        "tags": ["maze activity book", "ages 4-8", "pencil control", "printable pdf"],
    },
    {
        "id": "big-mazes-kids-4-8-vol-3",
        "slug": "dbjgjx",
        "title": "Big Mazes for Kids Ages 4-8, Volume 3",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Volume 3 of the screen-free kids maze series with wide paths, clean black-and-white vector lines, and complete solution pages.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/dbjgjx",
        "tags": ["maze activity book", "ages 4-8", "screen-free", "printable pdf"],
    },
    {
        "id": "big-mazes-kids-4-8-vol-4",
        "slug": "ennebv",
        "title": "Big Mazes for Kids Ages 4-8, Volume 4",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Volume 4 printable maze collection designed for early readers and young problem solvers, ready for US Letter home printing.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/ennebv",
        "tags": ["maze activity book", "ages 4-8", "early learning", "printable pdf"],
    },
    {
        "id": "big-mazes-kids-4-8-vol-5",
        "slug": "ynzqi",
        "title": "Big Mazes for Kids Ages 4-8, Volume 5",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Volume 5 of the Big Mazes series with fresh deterministic puzzle layouts, verified single-solution paths, and answer keys.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/ynzqi",
        "tags": ["maze activity book", "ages 4-8", "quiet time", "printable pdf"],
    },
    {
        "id": "big-mazes-kids-4-8-vol-6",
        "slug": "hchyp",
        "title": "Big Mazes for Kids Ages 4-8, Volume 6",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Volume 6 kids maze workbook built for travel, classrooms, and rainy days with crisp high-contrast print lines.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/hchyp",
        "tags": ["maze activity book", "ages 4-8", "classroom", "printable pdf"],
    },
    {
        "id": "big-mazes-kids-4-8-vol-7",
        "slug": "mjssav",
        "title": "Big Mazes for Kids Ages 4-8, Volume 7",
        "category": "activity-books",
        "audience": ["kids-4-8", "parents", "teachers"],
        "priceUsd": 9.99,
        "formats": ["PDF (8.5x11 print-at-home)"],
        "summary": "Volume 7 printable maze book for ages 4 to 8 featuring clean single-sided pages and a complete answer section.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/mjssav",
        "tags": ["maze activity book", "ages 4-8", "pencil control", "printable pdf"],
    },
    {
        "id": "large-print-mazes-seniors-book-1",
        "slug": "jtjdk",
        "title": "Large Print Mazes for Adults and Seniors, Book 1, Easy",
        "category": "activity-books",
        "audience": ["adults-seniors"],
        "priceUsd": 4.99,
        "formats": ["PDF (8.5x11 large print)"],
        "summary": "Relaxing, high-contrast large-print mazes with wide corridors and bold walls built for comfortable eye tracking and easy printing.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/jtjdk",
        "tags": ["large print", "seniors", "easy mazes", "printable pdf"],
    },
    {
        "id": "bold-easy-large-print-mandalas",
        "slug": "dkonga",
        "title": "Bold & Easy Large Print Mandalas Coloring Book",
        "category": "activity-books",
        "audience": ["adults-seniors", "kids-4-8"],
        "priceUsd": 5.99,
        "formats": ["PDF (8.5x11 vector print)"],
        "summary": "Thick-line geometric mandala coloring pages on 8.5x11 single-sided sheets for stress-free coloring with markers or colored pencils.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/dkonga",
        "tags": ["coloring book", "mandalas", "large print", "bold lines"],
    },
    {
        "id": "cellwork-complete-3-suite",
        "slug": "cellwork-all-three-suite",
        "title": "Cellwork — Complete Cellwork 3-Suite Collection (Excel + Google Sheets + PDF)",
        "category": "spreadsheets",
        "audience": ["families", "small-business"],
        "priceUsd": 79.00,
        "compareAtUsd": 97.00,
        "formats": ["Excel (.xlsx)", "Google Sheets", "Printable PDF"],
        "summary": "All three Cellwork workbook suites in one bundle (Debt Snowball, Wedding Budget, and Trade Bookkeeping), saving $18 vs buying separately, with a 60-day guarantee.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/cellwork-all-three-suite",
        "tags": ["bundle", "excel", "google sheets", "finance", "bookkeeping", "wedding"],
    },
    {
        "id": "cellwork-debt-snowball-suite",
        "slug": "cellwork-debt-snowball-suite",
        "title": "Cellwork — Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF)",
        "category": "spreadsheets",
        "audience": ["families"],
        "priceUsd": 29.00,
        "formats": ["Excel (.xlsx)", "Google Sheets", "Printable PDF"],
        "summary": "Zero-subscription family budget and debt payoff planner with snowball vs avalanche comparison, annual cash-flow tabs, and printable summary sheets.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/cellwork-debt-snowball-suite",
        "tags": ["debt snowball", "family budget", "excel", "google sheets"],
    },
    {
        "id": "cellwork-trade-bookkeeping-suite",
        "slug": "cellwork-trade-bookkeeping-suite",
        "title": "Cellwork — Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF)",
        "category": "spreadsheets",
        "audience": ["small-business"],
        "priceUsd": 29.00,
        "formats": ["Excel (.xlsx)", "Google Sheets", "Printable PDF"],
        "summary": "Job-level profit tracker, material/labor ledger, and quarterly tax-ready summaries built for contractors, trades, and solo shops.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/cellwork-trade-bookkeeping-suite",
        "tags": ["bookkeeping", "contractors", "trades", "excel", "google sheets"],
    },
    {
        "id": "cellwork-wedding-suite",
        "slug": "cellwork-wedding-suite",
        "title": "Cellwork — Wedding Budget & Planning Suite (Excel + Google Sheets + PDF)",
        "category": "spreadsheets",
        "audience": ["families"],
        "priceUsd": 39.00,
        "formats": ["Excel (.xlsx)", "Google Sheets", "Printable PDF"],
        "summary": "Complete wedding budget calculator, vendor payment schedule, guest/RSVP matrix, and printable day-of timeline workbook.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/cellwork-wedding-suite",
        "tags": ["wedding budget", "planning", "excel", "google sheets"],
    },
    {
        "id": "clearledger-2027",
        "slug": "fumlx",
        "title": "ClearLedger 2027 — Automated Personal Finance & Debt Freedom Spreadsheet",
        "category": "spreadsheets",
        "audience": ["families"],
        "priceUsd": 39.00,
        "formats": ["Excel (.xlsx)", "Google Sheets"],
        "summary": "Formula-driven personal finance workbook for tracking income, recurring expenses, savings targets, and debt payoff dates without monthly fees.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/fumlx",
        "tags": ["personal finance", "debt freedom", "spreadsheet", "2027"],
    },
    {
        "id": "legacyvault-2027",
        "slug": "azdvsl",
        "title": "LegacyVault 2027 — Fillable \"In Case I Die\" Emergency & Estate Organizer Kit",
        "category": "organizers",
        "audience": ["families", "adults-seniors"],
        "priceUsd": 27.00,
        "formats": ["Fillable PDF", "Printable Binder Pages"],
        "summary": "Structured emergency binder and estate checklist covering accounts, insurance policies, legal contacts, digital access notes, and family instructions.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/azdvsl",
        "tags": ["estate organizer", "emergency binder", "fillable pdf", "family"],
    },
    {
        "id": "chrome-extension-mv3-starter-kit",
        "slug": "hwrbbv",
        "title": "Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit",
        "category": "developer-kits",
        "audience": ["developers"],
        "priceUsd": 39.00,
        "formats": ["Source Code (.zip)", "Markdown Docs"],
        "summary": "Production Manifest V3 Chrome extension template with direct Stripe license verification and Chrome Web Store API v2 publishing scripts.",
        "gumroadUrl": f"{STORE_ORIGIN}/l/hwrbbv",
        "tags": ["chrome extension", "mv3", "stripe", "developer starter kit"],
    },
]


def build_catalog_payload() -> dict:
    products = []
    for item in CATALOG:
        row = dict(item)
        row["markdownUrl"] = f"{SITE_ORIGIN}/books/{TWIN_BY_ID[item['id']]}"
        products.append(row)
    return {
        "schemaVersion": "1.0",
        "updatedAt": LAST_VERIFIED,
        "storeUrl": f"{STORE_ORIGIN}/",
        "pageUrl": f"{SITE_ORIGIN}/books/",
        "count": len(CATALOG),
        "categories": [
            {"id": "activity-books", "label": "Printable Activity & Puzzle Books"},
            {"id": "spreadsheets", "label": "Excel & Google Sheets Suites"},
            {"id": "organizers", "label": "Emergency & Estate Organizers"},
            {"id": "developer-kits", "label": "Developer Starter Kits"},
        ],
        "products": products,
    }


def build_webmcp_manifest() -> dict:
    return {
        "spec": "w3c-webmcp/1.0",
        "status": "W3C WebML CG Draft (checked 2026-12-11)",
        "entryPoint": "document.modelContext ?? navigator.modelContext",
        "pageUrl": f"{SITE_ORIGIN}/books/",
        "storeUrl": f"{STORE_ORIGIN}/",
        "catalogUrl": f"{SITE_ORIGIN}/books/catalog.json",
        "generatedAt": LAST_VERIFIED,
        "tools": [
            {
                "name": "search_books_catalog",
                "title": "Search Printable Books & Digital Suites Catalog",
                "description": (
                    "Filter all 15 live printable activity books, spreadsheet suites, organizers, and developer kits "
                    "by keyword, category, audience, or maximum USD price. Returns verified titles, prices, formats, "
                    "and direct Gumroad checkout URLs."
                ),
                "annotations": {
                    "readOnlyHint": True,
                    "consequentialHint": False,
                    "untrustedContentHint": False,
                },
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Free-text search across title, summary, formats, and tags.",
                        },
                        "category": {
                            "type": "string",
                            "enum": ["all", "activity-books", "spreadsheets", "organizers", "developer-kits"],
                            "description": "Optional category filter.",
                        },
                        "audience": {
                            "type": "string",
                            "enum": ["all", "kids-4-8", "adults-seniors", "families", "small-business", "parents", "teachers", "developers"],
                            "description": "Optional audience filter.",
                        },
                        "maxPriceUsd": {
                            "type": "number",
                            "minimum": 0,
                            "description": "Optional maximum price in USD.",
                        },
                    },
                },
            },
            {
                "name": "get_book_details",
                "title": "Get Book or Suite Details",
                "description": (
                    "Return complete verified metadata for a single book, workbook, or digital suite by id or Gumroad slug."
                ),
                "annotations": {
                    "readOnlyHint": True,
                    "consequentialHint": False,
                    "untrustedContentHint": False,
                },
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "idOrSlug": {
                            "type": "string",
                            "description": "Product id (e.g. 'large-print-mazes-seniors-book-1') or Gumroad slug (e.g. 'jtjdk').",
                        }
                    },
                    "required": ["idOrSlug"],
                },
            },
            {
                "name": "recommend_book_bundle",
                "title": "Recommend Book or Suite Bundle",
                "description": (
                    "Recommend the best-fit book(s) or bundle for a user's audience, goal, and optional USD budget, "
                    "including bundle savings math when applicable."
                ),
                "annotations": {
                    "readOnlyHint": True,
                    "consequentialHint": False,
                    "untrustedContentHint": False,
                },
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "audience": {
                            "type": "string",
                            "enum": ["kids-4-8", "adults-seniors", "families", "small-business", "developers"],
                            "description": "Primary recipient or buyer.",
                        },
                        "goal": {
                            "type": "string",
                            "description": "What the buyer wants to accomplish (e.g. 'screen-free travel puzzles', 'debt payoff', 'wedding budget', 'estate binder').",
                        },
                        "budgetUsd": {
                            "type": "number",
                            "minimum": 1,
                            "description": "Optional maximum total budget in USD.",
                        },
                    },
                    "required": ["audience"],
                },
            },
            {
                "name": "generate_sample_maze",
                "title": "Generate Verified Solvable Sample Maze",
                "description": (
                    "Deterministically generate a solvable 1-page printable SVG maze with an optional answer key, "
                    "render it into the page preview, and return grid dimensions, shortest solution path length, "
                    "and attribution to the full Gumroad maze books."
                ),
                "annotations": {
                    "readOnlyHint": True,
                    "consequentialHint": False,
                    "untrustedContentHint": False,
                },
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "difficulty": {
                            "type": "string",
                            "enum": ["easy", "medium", "senior-large-print"],
                            "description": "Preset grid size and corridor width.",
                        },
                        "seed": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 999999,
                            "description": "Deterministic integer seed for reproducible mazes.",
                        },
                        "includeSolution": {
                            "type": "boolean",
                            "description": "Whether to overlay the verified shortest-path solution.",
                        },
                    },
                },
            },
            {
                "name": "prepare_gumroad_checkout_link",
                "title": "Prepare Verified Gumroad Checkout Link",
                "description": (
                    "Build a verified https://benthepythondev.gumroad.com/l/... checkout URL for a chosen product "
                    "with optional attribution parameters. Read-only URL builder: never submits payment automatically; "
                    "the human user opens and confirms checkout on Gumroad."
                ),
                "annotations": {
                    "readOnlyHint": True,
                    "consequentialHint": False,
                    "untrustedContentHint": False,
                },
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "idOrSlug": {
                            "type": "string",
                            "description": "Product id or Gumroad slug from search_books_catalog.",
                        },
                        "utmSource": {
                            "type": "string",
                            "description": "Optional attribution source tag (default: 'webmcp').",
                        },
                    },
                    "required": ["idOrSlug"],
                },
            },
        ],
    }


def build_llms_txt() -> str:
    lines = [
        "# Ben's Printable Books, Workbooks & Digital Suites (Agent Discovery)",
        "",
        f"> Machine-readable discovery index and WebMCP (W3C WebML CG Draft) tool workbench for 15 live printable books, spreadsheet suites, organizers, and developer kits sold at {STORE_ORIGIN}/. Prices and availability verified {LAST_VERIFIED} against the live Gumroad listings.",
        "",
        "## Primary Links",
        f"- [Interactive Catalog & Free Printable Maze Generator]({SITE_ORIGIN}/books/): Search all 15 titles, print a free solvable 8.5x11 sample maze, and inspect or invoke the 5 registered WebMCP tools.",
        f"- [Markdown Catalog Twin]({SITE_ORIGIN}/books/index.md): Plain-text catalog of all 15 products with prices, formats, setup steps, and direct checkout links.",
        f"- [Official Gumroad Storefront]({STORE_ORIGIN}/): Direct instant-download checkout for every PDF workbook, Excel/Google Sheets suite, and organizer kit.",
        f"- [Structured Catalog JSON]({SITE_ORIGIN}/books/catalog.json): Machine-readable inventory of all 15 live titles with verified USD prices, Gumroad URLs, and Markdown twin URLs.",
        f"- [WebMCP Tool Manifest]({SITE_ORIGIN}/books/webmcp-manifest.json): W3C WebML CG Draft (w3c-webmcp/1.0) schemas for all 5 client-side tools.",
        f"- [Books NLWeb and MCP Endpoints]({NLWEB_ORIGIN}/): NLWeb v0.55 POST /ask and Schema.org MCP POST /mcp over the same 15 products. Keyless, deterministic, with Schema.org offers and attributed Gumroad actions.",
        "",
        "## NLWeb and MCP Endpoints",
        f"- [Ask endpoint]({NLWEB_ORIGIN}/ask): POST natural-language queries and receive Schema.org Book, CreativeWork and SoftwareSourceCode JSON, or SSE with `prefer.streaming: true`.",
        f"- [MCP endpoint]({NLWEB_ORIGIN}/mcp): Stateless MCP JSON-RPC 2.0 server with tools `ask`, `await`, `get_book`, `list_books` and `list_categories`.",
        f"- [Agent guide]({NLWEB_ORIGIN}/agents.md), [OpenAPI]({NLWEB_ORIGIN}/openapi.json), [llms.txt]({NLWEB_ORIGIN}/llms.txt): Setup, schemas and curl examples.",
        "",
        "## Markdown Twins",
        "Each product has a Markdown twin with what is inside, who it is for, setup steps, FAQ, and direct checkout link. The six maze volumes share one series twin so the same contents are not repeated six times.",
        f"- [Catalog index]({SITE_ORIGIN}/books/index.md): Full 15-product catalog, free tools, and buying steps.",
        f"- [Big Mazes for Kids Ages 4-8, Volumes 2 to 7]({SITE_ORIGIN}/books/big-mazes-kids-4-8.md): Series page listing all six volume checkout links.",
        f"- [Large Print Mazes for Adults and Seniors, Book 1 Easy]({SITE_ORIGIN}/books/large-print-mazes-seniors-book-1.md): 45 large-print mazes, printing sizes, answer key.",
        f"- [Bold & Easy Large-Print Vector Mandalas]({SITE_ORIGIN}/books/bold-easy-large-print-mandalas.md): 50 vector mandala pages, paper and license details.",
        f"- [Cellwork Complete 3-Suite Collection]({SITE_ORIGIN}/books/cellwork-complete-3-suite.md): Bundle of three spreadsheet suites, 37 tabs, $18 saving.",
        f"- [Cellwork Debt Snowball & Annual Family Finance Suite]({SITE_ORIGIN}/books/cellwork-debt-snowball-suite.md): 12 linked tabs for debt payoff and annual budget.",
        f"- [Cellwork Small Business & Trade Bookkeeping Suite]({SITE_ORIGIN}/books/cellwork-trade-bookkeeping-suite.md): 11 linked tabs for job costing and bookkeeping.",
        "- [Free wedding budget spreadsheet](https://listingrail.com/spreadsheets/wedding-budget-spreadsheet/): Excel starter, Google Sheets instructions, guest-count example and Vertex42 comparison.",
        f"- [Cellwork Wedding Budget & Planning Suite]({SITE_ORIGIN}/books/cellwork-wedding-suite.md): 14 linked tabs for wedding budget and vendor payments.",
        f"- [ClearLedger 2027]({SITE_ORIGIN}/books/clearledger-2027.md): 8-tab personal finance and 25-debt payoff spreadsheet.",
        f"- [LegacyVault 2027]({SITE_ORIGIN}/books/legacyvault-2027.md): Fillable emergency and estate organizer kit.",
        f"- [Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit]({SITE_ORIGIN}/books/chrome-extension-mv3-starter-kit.md): TypeScript MV3 starter with Stripe licensing and CWS API v2 publishing.",
        "",
        "## Registered WebMCP Client-Side Tools (`document.modelContext.registerTool`)",
        "- `search_books_catalog`: Filter by keyword, category (`activity-books`, `spreadsheets`, `organizers`, `developer-kits`), audience, or `maxPriceUsd`.",
        "- `get_book_details`: Fetch full structured metadata for any product by `id` or Gumroad `slug`.",
        "- `recommend_book_bundle`: Recommend matching books or bundles by audience, goal, and budget with bundle savings math.",
        "- `generate_sample_maze`: Deterministically generate and verify a solvable 1-page printable SVG maze (`easy`, `medium`, `senior-large-print`) with optional answer key.",
        "- `prepare_gumroad_checkout_link`: Return a verified `https://benthepythondev.gumroad.com/l/...` URL for human-confirmed checkout.",
        "",
        "## Buying and Setup",
        "- Every product is a one-time digital download from Gumroad, with no subscription.",
        "- Checkout links in the Markdown twins carry `utm_source=llms_txt` attribution. Canonical product URLs are the same Gumroad URLs without query parameters.",
        "- Printable books use US Letter (8.5 x 11 in) paper at 100% scale unless the product twin says otherwise.",
        "- Spreadsheet suites include Excel (.xlsx), a Google Sheets import file, and a printable PDF in English and German.",
        "",
        "## Live Products",
    ]
    for item in CATALOG:
        twin = TWIN_BY_ID[item["id"]]
        lines.append(
            f"- [{item['title']}]({item['gumroadUrl']}) (${item['priceUsd']:.2f}): {item['summary']} "
            f"[Details]({SITE_ORIGIN}/books/{twin})"
        )
    lines.append("")
    return "\n".join(lines)


def build_readme_md() -> str:
    return f"""# Printable Books & Digital Suites: WebMCP and Markdown Agent Assets

Live catalog & interactive tool page: **{SITE_ORIGIN}/books/**  
Official Gumroad storefront: **{STORE_ORIGIN}/**

## What This Asset Provides

This directory ships a production-ready **WebMCP** (W3C Web Machine Learning Community Group Draft, checked {LAST_VERIFIED}) and machine-readable discovery rollout for all **15 live products** in Ben's books, printables, spreadsheet suites, organizers, and developer kit catalog:

1. **Interactive Web Page (`index.html`)**: Searchable 15-title catalog, a free deterministic 1-page printable 8.5x11 SVG maze generator with verified BFS answer key, and a live WebMCP Tool Inspector.
2. **Client-Side Tool Registration (`webmcp.js`)**: Registers 5 structured JSON-Schema tools via `document.modelContext.registerTool` (with `navigator.modelContext` legacy fallback) plus declarative `<form toolname="...">` progressive enhancement.
3. **Machine-Readable Discovery**: `catalog.json`, `webmcp-manifest.json`, `llms.txt`, `index.md`, and one Markdown twin per product (the six maze volumes share a series twin).
4. **NLWeb and MCP Endpoints**: `books/nlweb/` ships a dependency-free Node.js NLWeb v0.55 `POST /ask` and Schema.org MCP `POST /mcp` server over the same 15 products, live at {NLWEB_ORIGIN}/.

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
| `prepare_gumroad_checkout_link` | `readOnlyHint: true` | Build a verified `{STORE_ORIGIN}/l/...` URL for human-confirmed checkout |

## How Browser AI Agents Use It

- **ChatGPT desktop built-in browser**: Automatically discovers imperative tools registered on `document.modelContext` when visiting `{SITE_ORIGIN}/books/`.
- **Chrome / Edge WebMCP origin trial or `chrome://flags/#enable-webmcp-testing`**: Exposes the 5 tools in DevTools / Model Context Tool Inspector.
- **CLI verification (Vercel `agent-browser`)**:
  ```bash
  agent-browser open {SITE_ORIGIN}/books/
  agent-browser webmcp list
  agent-browser webmcp invoke search_books_catalog '{{"category":"activity-books","maxPriceUsd":10}}'
  ```

## Safety & Standards Note

- WebMCP is currently a **W3C WebML Community Group Draft** (not yet a W3C Recommendation). All page features work natively for humans and standard accessibility-tree agents without requiring WebMCP.
- Every tool is strictly `readOnlyHint: true` and bound to the same client-side logic as the visible UI. Checkout links always hand off to `{STORE_ORIGIN}/` for explicit human confirmation.

## Local Verification

```bash
python3 scripts/build_books_webmcp.py --check
python3 scripts/build_books_webmcp.py --dry-run
python3 -m unittest tests/test_books_webmcp.py
npx playwright test e2e/books-webmcp.spec.ts --workers=1
```
"""


def build_sitemap_xml() -> str:
    urls = [
        f"{SITE_ORIGIN}/books/",
        f"{SITE_ORIGIN}/books/catalog.json",
        f"{SITE_ORIGIN}/books/webmcp-manifest.json",
        f"{SITE_ORIGIN}/books/llms.txt",
    ]
    rows = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <lastmod>{LAST_VERIFIED}</lastmod>\n  </url>"
        for u in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{rows}\n"
        "</urlset>\n"
    )


def render_outputs() -> dict[Path, str]:
    outputs = {
        BOOKS_DIR / "catalog.json": json.dumps(build_catalog_payload(), indent=2, ensure_ascii=False) + "\n",
        BOOKS_DIR / "webmcp-manifest.json": json.dumps(build_webmcp_manifest(), indent=2, ensure_ascii=False) + "\n",
        BOOKS_DIR / "llms.txt": build_llms_txt(),
        BOOKS_DIR / "README.md": build_readme_md(),
    }
    for filename, content in render_twin_outputs(CATALOG, SITE_ORIGIN, LAST_VERIFIED).items():
        outputs[BOOKS_DIR / filename] = content
    return outputs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Print planned outputs without writing files.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero if generated files differ from disk.")
    args = parser.parse_args(argv)

    outputs = render_outputs()

    if args.dry_run:
        print(f"[dry-run] books catalog count: {len(CATALOG)} live products ({STORE_ORIGIN}/)")
        print(f"[dry-run] webmcp tools: {len(build_webmcp_manifest()['tools'])}")
        print(f"[dry-run] markdown twins: {sum(1 for p in outputs if p.suffix == '.md')}")
        for path, content in outputs.items():
            rel = path.relative_to(ROOT)
            status = "update" if path.exists() else "create"
            print(f"  {status:6s} {rel} ({len(content.encode('utf-8'))} bytes)")
        return 0

    if args.check:
        mismatches: list[str] = []
        for path, expected in outputs.items():
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                mismatches.append(str(path.relative_to(ROOT)))
        if mismatches:
            print("Out-of-date generated files:", ", ".join(mismatches), file=sys.stderr)
            return 1
        print(f"OK: {len(outputs)} generated books WebMCP files match disk.")
        return 0

    for path, content in outputs.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(content.encode('utf-8'))} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
