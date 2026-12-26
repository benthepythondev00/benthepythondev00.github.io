# Notion Marketplace package: Competitor Price, Stock & MAP Violation Ops Pack

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `prd_6d57c0231ab049d3`, target asset `competitor-price-stock-map-violation-ops-pack`, live checkout https://benthepythondev.gumroad.com/l/kiqny).

## Why this package exists
The live $99 Gumroad listing already promises a "Notion Workspace Blueprint" with views named
MAP Violations Queue, Rival Stockout Openings and Compliant SKU Matrix, but the delivered
`NOTION_TEMPLATE.md` inside the 5,181-byte ZIP is a 246-byte, 6-line outline with view names only.
Before this job there was no importable database, no property or formula definitions, no sample
rows, no setup steps and no duplicable Notion page. This package replaces that gap with a
production-ready free Notion template kit and a public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property types, formulas, view definitions, the tested rule, limits and one clean attribution link.
- `template/Rival Price Watch.csv`: 24 synthetic sample rows (24 = first rows of the delivered 600-row synthetic sample: 12 map_violation, 6 rival_out_of_stock_opportunity, 6 compliant_in_stock across 4 fictional competitors).
- `template/Custom Agent - MAP Watch.md`: read-only Notion Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the three import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
https://benthepythondev00.github.io/notion-templates/competitor-price-stock-map-violation-ops-pack/
Files are published there on merge (GitHub Pages).

## Verified facts
- Live Gumroad listing read through the Gumroad API on 2026-12-24: Competitor Price, Stock & MAP Violation Ops Pack, $99 one-time, published, 0 sales, 0 ratings, one 5,181-byte ZIP (4012a3b39f55948dfd6f687444a430d58d7c39d4c105b283726e9e6ffc9c061b).
- Delivered workflow node `Detect MAP breaches & stockout openings` run offline with `scripts/run_n8n_code_node.mjs` on the built-in 3-row fixture matches `expected_output.json` (SKU-8841 gap -9.5 map_violation; SKU-8842 gap 0 rival_out_of_stock_opportunity; SKU-8843 gap 2 compliant_in_stock).
- The same node labels all 600 sample rows: 300 map_violation, 150 rival_out_of_stock_opportunity, 150 compliant_in_stock.
- The Notion formula mirror was checked against the workflow on the 24-row template sample and all 600 rows (see `tests/test_notion_map_violation_template.py`).

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `Competitor MAP Violation & Stockout Tracker`, import the three files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, and add the three views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout https://benthepythondev.gumroad.com/l/kiqny.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to https://benthepythondev.gumroad.com/l/kiqny ($99 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on 2026-12-24: original content, standalone page, clear instructions, no spam or advertisements, accurate description and screenshots, free listing allowed, third-party payment links supported. See `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $99).
