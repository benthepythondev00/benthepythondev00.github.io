# Legal Intake & Compliance Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the legal intake backlog review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/umnkgs ($129 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-legal-intake-compliance-ops-pack/landing/en.md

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

- `locales.json`: title, meta, hero, steps, example, limits, labels and buyer Q&A for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, HowTo, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.
- `scripts/build_legal_intake_i18n.py` regenerates every generated file; run `python3 scripts/build_legal_intake_i18n.py --check` to verify the committed copies.

## Product facts

- Manual n8n change review for legal intake backlog: 400 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Each observation row needs a stable id, a descriptive entity_name, a positive pending_reviews count, a consistent unit such as cases, and a captured_at timestamp with time zone. Use anonymous aggregate counts only, exclude client or patient identifiers, check staffing and queue age before reallocating reviews, and compare periods with similar intake volume. Intake team 1 example: 60 cases, 72 (+20%), flat at 72, then 54 (-25%).
- Delivered START-HERE ZIP: inactive n8n workflow (review_workflow.json), 400 synthetic observations (200 expected flags), expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide. The original archive stays in the download for reference and its workflow has empty settings.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own aggregate CSV export and map fields. Created with AI assistance.
- Price and checkout: $129 one-time at https://benthepythondev.gumroad.com/l/umnkgs.
- Free MIT starter CLI: intakeops.py, a Python 3.9+ standard library CLI and local read-only JSON API at https://github.com/benthepythondev00/oss-legal-intake-compliance-ops-pack.
