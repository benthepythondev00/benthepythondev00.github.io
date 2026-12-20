# Best Buy price export review for n8n (manual kit) localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the Best Buy price export review for n8n (manual kit), live product slug best-buy-price-change-monitor-ops-pack, in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/opwcmp ($79 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/landing/en.md
- Companion data source: https://apify.com/benthepythondev/bestbuy-scraper

| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |
| --- | --- | --- | --- | --- | --- |
| Deutsch (`de`) | `de` | [landing/de.md](landing/de.md) | [store-listings/de.md](store-listings/de.md) | [llms/de.txt](llms/de.txt) | [jsonld/de.json](jsonld/de.json) |
| Español (`es`) | `es` | [landing/es.md](landing/es.md) | [store-listings/es.md](store-listings/es.md) | [llms/es.txt](llms/es.txt) | [jsonld/es.json](jsonld/es.json) |
| Français (`fr`) | `fr` | [landing/fr.md](landing/fr.md) | [store-listings/fr.md](store-listings/fr.md) | [llms/fr.txt](llms/fr.txt) | [jsonld/fr.json](jsonld/fr.json) |
| Português (BR) (`pt-BR`) | `pt-BR` | [landing/pt-br.md](landing/pt-br.md) | [store-listings/pt-BR.md](store-listings/pt-BR.md) | [llms/pt-br.txt](llms/pt-br.txt) | [jsonld/pt-br.json](jsonld/pt-br.json) |
| 日本語 (`ja`) | `ja` | [landing/ja.md](landing/ja.md) | [store-listings/ja.md](store-listings/ja.md) | [llms/ja.txt](llms/ja.txt) | [jsonld/ja.json](jsonld/ja.json) |
| 한국어 (`ko`) | `ko` | [landing/ko.md](landing/ko.md) | [store-listings/ko.md](store-listings/ko.md) | [llms/ko.txt](llms/ko.txt) | [jsonld/ko.json](jsonld/ko.json) |

English source copy: [landing/en.md](landing/en.md), [store-listings/en.md](store-listings/en.md), [llms/en.txt](llms/en.txt), [jsonld/en.json](jsonld/en.json).

## Files

- `locales.json`: title, meta, hero, steps, example, companion source, limits, labels and buyer Q&A for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.
- `scripts/build_best_buy_price_change_i18n.py` regenerates every generated file; run `python3 scripts/build_best_buy_price_change_i18n.py --check` to verify the committed copies.

## Product facts

- Manual n8n change review for shelf price: 500 synthetic observations, four built-in observations that run without credentials, two flags checked against the expected CSV, inclusive 10% or more change threshold in either direction.
- Example series Monitor SKU 42 1: 300 USD, 360 USD (+20%), flat at 360 USD, then 270 USD (-25%). The flat reading produces no alert. Rows need a non-empty id, a unit, a positive numeric shelf_price and an ISO captured_at with time zone. A single observation has no comparison, and conflicting readings at one time stop the run.
- Match model, condition and seller, and record membership prices as a separate series. The threshold can be changed in minimumPercent.
- Delivered START-HERE ZIP read on 2026-12-20: START_HERE.md, inactive review_workflow.json with three connected nodes (manual trigger Run example, Code node Sample observations, Code node Flag material changes), observations.csv with 500 synthetic rows and 250 expected flags, expected.csv with two flags, review_queue.csv worksheet for spreadsheets or Notion, and time_budget.csv with net_usd =B2*B3/60*B4-B5 (120 reviews, 5 minutes saved each, $30 per hour and $50 in costs gives $250 in B6).
- The original archive stays in the download for reference: best-buy-price-change-monitor-ops-pack_workflow.json with three empty-parameter nodes, best-buy-price-change-monitor-ops-pack_sample_500.csv, NOTION_TEMPLATE.md, best-buy-price-change-monitor-ops-pack_calculator.csv and PLAYBOOK.md. Use the new guide and workflow instead.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own authorized CSV export and map fields. Not affiliated with Best Buy. Created with AI assistance.
- Optional separate companion source: benthepythondev/bestbuy-scraper on Apify exports Best Buy product prices by keyword, category or product URL and supports monitor mode for price changes; live actor facts on 2026-12-20 were 161 total users, 48 monthly active users and $0.0025 per result. It is not part of the $79 kit.
- Price and checkout: $79 one-time at https://benthepythondev.gumroad.com/l/opwcmp.
