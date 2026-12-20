# Construction Takeoff & Bid Tracking Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the live Construction bid revision review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/noheb ($139 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-construction-takeoff-bid-ops-pack/landing/en.md
- Free MIT starter CLI: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack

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

- `locales.json`: title, meta, hero, steps, example, limits, starter CLI, labels and buyer Q&A for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.
- `scripts/build_construction_takeoff_i18n.py` regenerates every generated file; run `python3 scripts/build_construction_takeoff_i18n.py --check` to verify the committed copies.

## Product facts

- Manual n8n change review for construction bid amount: 550 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Level 2 framing 1: 15,000 USD, 18,000 USD (+20%), flat at 18,000 USD, then 13,500 USD (-25%). Match trade, bid package and scope and check the revised takeoff quantity and unit rate against the addendum.
- Delivered ZIP: inactive n8n workflow, 550 synthetic observations, expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive. The original archive remains for reference and its workflow has empty settings. Live product page read 2026-12-20 reports 2 ZIP files totaling 13,653 bytes.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields. Created with AI assistance.
- Free MIT starter CLI (Python 3.9+, standard library only): https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-construction-takeoff-bid-ops-pack
- Starter sample result on 20 fictional bids (2026-12-15): $7,957,500.00 active bid value, $2,316,025.00 weighted pipeline, 50.00% win rate, $1,047,890.00 (12.96%) takeoff margin, one negative-margin bid (BID-417).
- Price and checkout: $139 one-time at https://benthepythondev.gumroad.com/l/noheb.
