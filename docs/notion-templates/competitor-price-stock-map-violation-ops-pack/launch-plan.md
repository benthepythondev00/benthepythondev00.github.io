# Launch week: Free Notion MAP Violation & Stockout Tracker template (Notion Marketplace)

Date: 2026-12-24

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify the public preview page returns HTTP 200 with indexable HTML, self-canonical, visible exact checkout link and working row classifier:
  - `https://benthepythondev00.github.io/notion-templates/competitor-price-stock-map-violation-ops-pack/`
  - `https://benthepythondev00.github.io/notion-templates/competitor-price-stock-map-violation-ops-pack/competitor-map-violation-notion-template.zip`
  - `https://benthepythondev00.github.io/notion-templates/competitor-price-stock-map-violation-ops-pack/rival-price-watch-sample.csv`
- Ben (needs_ben card, one secret step): log in to Notion once in the engine live browser, cookies session `web_notion_com`, at `https://www.notion.com/login`.
- Engine after Ben's login: create the standalone Notion page from the committed kit, add the three views from `Start Here.md`, publish as a Notion Site with Duplicate as template on, create/refresh the creator profile at `https://app.notion.com/profile`, then use `https://app.notion.com/profile/templates` -> **Start a New Template** with the fields in `products/competitor-price-stock-map-violation-ops-pack/notion/listing.json` (free, English, Work / Operations, tags, descriptions, screenshots captured from the published page). Upload screenshots at 1920x1200 desktop and 1125x2436 mobile.
- Engine job after the listing is approved and the public Notion URL exists: verify the `https://www.notion.com/templates/<slug>` page returns HTTP 200, shows the attribution link to `https://benthepythondev.gumroad.com/l/kiqny`, and passes quality checks. Then call `organic.record_route('notion_marketplace_templates', 'factory_bundles', 'competitor-price-stock-map-violation-ops-pack', product_id='prd_6d57c0231ab049d3', url='<public Notion URL>', checkout_url='https://benthepythondev.gumroad.com/l/kiqny', example_verified=True)` through the job-scoped `/record_route` callback and record the asset with `ecosystem_dist.record_asset(..., status='live', url=<public Notion URL>)`.

## Day 2-3
- Engine job: verify the direct kit downloads (zip, CSV, Start Here Markdown, Custom Agent Markdown, llms.txt, og.png) still return HTTP 200 and match SHA-256 of the committed files.
- Engine job: check the Notion Marketplace listing status at `https://app.notion.com/profile/templates`; if Notion sends review notes, fix the committed template/listing fields and resubmit.
- Draft for Ben (no auto-post): one short note in the Notion community or an existing social account introducing the free MAP tracker template, with no invented sales or rating claims.

## Day 4-7
- Engine job: read the public Notion template page and record first-use count from `marketplaceListing.installation_count` (not available before publication); record direct download counts separately if server logs expose them.
- Engine job: read Gumroad product JSON and sales counts for `kiqny` to track paid conversions from the $99 pack; compare referral params on order/visit data if available.
- Engine job: append day-7 rank reads for Notion internal search terms (`map violation`, `competitor price tracker`, `stockout tracker`, `price monitoring`) and update this plan if Notion indexing lags.

## Measure
- Live preview URL: 6 committed preview and download files return HTTP 200 by Day 1.
- Notion Marketplace listing: Ben's Notion login completed, template published as a Notion Site and listing submitted by Day 2; public `https://www.notion.com/templates/<slug>` returns HTTP 200 after review.
- First use: at least 1 template duplication or direct kit download by Day 14 (separate counters, no traffic prerequisite).
- Paid conversion: first $99 Gumroad order attributed or manually confirmed by Day 30; price stays $99 one-time, no spend.
