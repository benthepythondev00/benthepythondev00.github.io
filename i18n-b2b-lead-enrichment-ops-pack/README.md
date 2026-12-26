# B2B Lead Enrichment Ops Pack localized assets

Localized HTML buyer pages, landing copy, store listing drafts, LLM reference files and JSON-LD
for the B2B enrichment coverage review for n8n (manual kit) in en, de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/rdpjif ($129 one-time)

| Locale | HTML buyer page | Landing copy | Store listing | LLM reference | JSON-LD |
| --- | --- | --- | --- | --- | --- |
| English | [en](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/) | [landing/en.md](landing/en.md) | [store-listings/en.md](store-listings/en.md) | [llms/en.txt](llms/en.txt) | [jsonld/en.json](jsonld/en.json) |
| Deutsch | [de](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/de/) | [landing/de.md](landing/de.md) | [store-listings/de.md](store-listings/de.md) | [llms/de.txt](llms/de.txt) | [jsonld/de.json](jsonld/de.json) |
| Español | [es](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/es/) | [landing/es.md](landing/es.md) | [store-listings/es.md](store-listings/es.md) | [llms/es.txt](llms/es.txt) | [jsonld/es.json](jsonld/es.json) |
| Français | [fr](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/fr/) | [landing/fr.md](landing/fr.md) | [store-listings/fr.md](store-listings/fr.md) | [llms/fr.txt](llms/fr.txt) | [jsonld/fr.json](jsonld/fr.json) |
| Português (BR) | [pt-BR](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/pt-br/) | [landing/pt-br.md](landing/pt-br.md) | [store-listings/pt-BR.md](store-listings/pt-BR.md) | [llms/pt-br.txt](llms/pt-br.txt) | [jsonld/pt-br.json](jsonld/pt-br.json) |
| 日本語 | [ja](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/ja/) | [landing/ja.md](landing/ja.md) | [store-listings/ja.md](store-listings/ja.md) | [llms/ja.txt](llms/ja.txt) | [jsonld/ja.json](jsonld/ja.json) |
| 한국어 | [ko](https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/ko/) | [landing/ko.md](landing/ko.md) | [store-listings/ko.md](store-listings/ko.md) | [llms/ko.txt](llms/ko.txt) | [jsonld/ko.json](jsonld/ko.json) |

## Files

- `locales.json`: title, meta, hero, steps, example, limits, labels and buyer Q&A for en plus the six localized locales.
- `index.html` and `<dir>/index.html` share `buyer.css`, `attrib.js` and the local fonts in `../oss/arbeitsagentur-jobs-ops-pack/fonts/`.
- `store-listings.json`: generated localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English HTML page.
- `scripts/build_b2b_lead_enrichment_i18n.py` regenerates all outputs. Run `python3 scripts/build_b2b_lead_enrichment_i18n.py --check` to verify the committed copies.

## Product facts

- Manual n8n change review for complete accounts: 1000 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Complete account rows need both a domain and an industry; readings use the same account cohort. Partner list 1 example: 400 accounts, 480 (+20%), flat at 480, then 360 (-25%).
- Delivered START-HERE ZIP: inactive n8n workflow (review_workflow.json), 1000 synthetic observations (500 expected flags), expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide. The original archive stays in the download for reference and its workflow has empty settings.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own authorized CSV export and map fields. Created with AI assistance.
- Price and checkout: $129 one-time at https://benthepythondev.gumroad.com/l/rdpjif.
