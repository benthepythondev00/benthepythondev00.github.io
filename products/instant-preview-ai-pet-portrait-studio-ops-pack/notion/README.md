# Notion Marketplace package: Instant-Preview AI Pet Portrait Studio Ops Pack

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `prd_c1e85d2447db4d21`, target asset `instant-preview-ai-pet-portrait-studio-ops-pack`, live checkout https://benthepythondev.gumroad.com/l/lnempj).

## Why this package exists
The live $79 Gumroad listing already promises a "Notion Blueprint & ROI Calculator" with
structured review views, and the delivered V2 `NOTION_TEMPLATE.md` is a 228-byte,
6-line outline naming Print-Ready Queue, Undersized Orders and Manual Review
with no database properties, formulas, sample rows, setup steps or duplicable Notion page. This
package replaces that gap with a production-ready free Notion template kit and a public
preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property types, formulas, view definitions, the tested rule, limits and one clean attribution link.
- `template/Print Order Triage.csv`: 24 synthetic sample rows (first 24 rows of the delivered 450-row synthetic sample: 13 print_ready, 8 insufficient_resolution, 3 manual_review).
- `template/Custom Agent - Print Triage Watch.md`: read-only Notion Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the three import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/
Files are published there on merge (GitHub Pages).

## Verified facts
- Live Gumroad listing read through the Gumroad API on 2026-12-24: Instant-Preview AI Pet Portrait Studio Ops Pack, $79 one-time, published true, 0 sales, original ZIP 6602 bytes (a50e7bf509621a829a1001c10e340ada9dfef0f94432884014a22bb01806c41a) and V2 ZIP 5255 bytes (51964923b4ae11b9290839de4628a3211db3c67ed8b966633f40b5f9e03a304c).
- Delivered V2 `NOTION_TEMPLATE.md` hash: d4abee919e85d2f4bc30e24b963d5810c841c8138ce479b1eea480b087fbfd1c (228 bytes, 6 lines).
- Delivered workflow node `Check pixel dimensions & print PPI` run offline with `scripts/run_n8n_code_node.mjs` on the built-in 3-row fixture matches `expected_output.json` (ORD-1001 print_ready 300; ORD-1002 insufficient_resolution 100; ORD-1003 manual_review absent_image).
- The same node labels all 450 sample rows: 269 print_ready, 135 insufficient_resolution, 46 manual_review.
- The Notion formula mirror was checked against the workflow on the 24-row template sample and all 450 rows (see `tests/test_notion_pet_portrait_template.py`).

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `Pet Portrait Print-Readiness Triage Board`, import the three files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, and add the three views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout https://benthepythondev.gumroad.com/l/lnempj.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to https://benthepythondev.gumroad.com/l/lnempj ($79 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on 2026-12-24: original content, standalone page, clear instructions, no spam or advertisements, accurate description and screenshots, free listing allowed, third-party payment links supported. See `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $79).
