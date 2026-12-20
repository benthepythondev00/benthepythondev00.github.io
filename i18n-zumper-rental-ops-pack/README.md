# Zumper Rental Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the Zumper rent revision review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/qulzg ($99 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/en.md
- Free MIT starter CLI: https://github.com/benthepythondev00/zumper-rental-ops-pack-starter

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

- `locales.json`: title, meta, hero, steps, example, limits, CTA and footer for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA, labels and buyer Q&A.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, HowTo, FAQPage, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.
- `scripts/build_zumper_rental_ops_i18n.py` regenerates every generated file; run `python3 scripts/build_zumper_rental_ops_i18n.py --check` to verify the committed copies.

## Product facts

- Live Gumroad facts checked on 2026-12-20: title "Zumper rent revision review for n8n (manual kit)", $99 one-time (price_cents 9900, USD), ZIP attachments count 2 total 14,097 bytes, 0 ratings.
- Manual n8n change review for monthly rent: 600 synthetic observations (300 flags across the full file), four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Harbor studio 1 example: 1,800 USD, 2,160 (+20%), flat, then 1,620 (-25%).
- Delivered START-HERE ZIP: review_workflow.json, observations.csv (600 rows), expected.csv, review_queue.csv, time_budget.csv and START_HERE.md. The original archive remains for reference and its workflow has empty settings.
- Time budget: 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs give 250 USD net via the =B2*B3/60*B4-B5 formula.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields.
- Price and checkout: $99 one-time at https://benthepythondev.gumroad.com/l/qulzg.
