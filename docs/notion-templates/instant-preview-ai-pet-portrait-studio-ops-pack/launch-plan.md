# Launch week: Free Notion Pet Portrait Print-Readiness Template (Notion Marketplace)

Date: 2026-12-24

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify the public preview page returns HTTP 200 with indexable HTML, self-canonical, visible exact checkout link and a working print-readiness checker:
  - `https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/`
  - `https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/pet-portrait-print-readiness-notion-template.zip`
  - `https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/print-order-triage-sample.csv`
- Ben (needs_ben card, one secret step): log in to Notion once in the engine live browser, cookies session `web_notion_com`, at `https://www.notion.com/login`.
- Engine after Ben's login: create the standalone Notion page `Pet Portrait Print-Readiness Triage Board` from the committed kit, add the three views from `Start Here.md`, publish as a Notion Site with Duplicate as template on, create or refresh the creator profile at `https://app.notion.com/profile`, then use `https://app.notion.com/profile/templates` -> **Start a New Template** with the fields in `products/instant-preview-ai-pet-portrait-studio-ops-pack/notion/listing.json` (free, English, Work / Operations, tags, descriptions, screenshots captured from the published page). Upload screenshots at 1920x1200 desktop and 1125x2436 mobile.
- Engine job after the listing is approved and the public Notion URL exists: verify the `https://www.notion.com/templates/<slug>` page returns HTTP 200, shows the attribution link to `https://benthepythondev.gumroad.com/l/lnempj`, and passes quality checks. Then call the job-scoped `/record_route` callback with that public Notion URL and checkout `https://benthepythondev.gumroad.com/l/lnempj` and record the asset with `status='live'` only after that external live URL verification; while staged keep `status='staged'`.

## Day 2-3
- Engine job: verify the direct kit downloads (zip, CSV, Start Here Markdown, Custom Agent Markdown, llms.txt, og.png) still return HTTP 200 and match SHA-256 of the committed files.
- Engine job: check the Notion Marketplace listing status at `https://app.notion.com/profile/templates`; if Notion sends review notes, fix the committed template or listing fields and resubmit.
- Draft for Ben (no auto-post): one short note in the Notion community or an existing account introducing the free print-readiness tracker template, with no invented sales or rating claims.

## Day 4-7
- Engine job: read the public Notion template page and record first-use count from `marketplaceListing.installation_count` (not available before publication); record direct kit downloads separately if server logs expose them.
- Engine job: read Gumroad product JSON and sales counts for `lnempj` to track paid conversions from the $79 pack; compare referral params on order or visit data if available.
- Engine job: append day-7 rank reads for Notion internal search terms (`pet portrait`, `print order tracker`, `print resolution`, `Notion template`) and update this plan if Notion indexing lags.

## Measure
- Live preview URL: committed preview and download files return HTTP 200 by Day 1.
- Notion Marketplace listing: Ben's Notion login completed, template published as a Notion Site and listing submitted by Day 2; public `https://www.notion.com/templates/<slug>` returns HTTP 200 after review.
- First use: at least 1 template duplication or direct kit download by Day 14 (separate counters, no traffic prerequisite).
- Paid conversion: first $79 Gumroad order attributed or manually confirmed by Day 30; price stays $79 one-time, no spend.
