# Local SEO & AEO Agency Audit Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the Local SEO search traffic review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/pmtpup ($69 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/landing/en.md
- English starter page: https://benthepythondev00.github.io/local-seo-aeo-agency-audit-pack/
- Free MIT starter repo: https://github.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack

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

- `locales.json`: title, meta, hero, steps, example, free starter section, limits labels and buyer Q&A for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and price for the six localized locales.
- `store-listings/<locale>.md`: generated store listing drafts with checkout links carrying `utm_source=i18n_listing`, `utm_medium=localized_store`, `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<dir>.md` and `llms/<dir>.txt`: generated localized landing copy and LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<dir>.json`: localized Schema.org JSON-LD graph (WebPage, SoftwareApplication, FAQPage, BreadcrumbList).
- `hreflang.json` and `sitemap-hreflang.xml`: reciprocal alternate set for en plus the six localized landing pages, with x-default pointing at the English landing doc.
- `scripts/build_local_seo_i18n.py` regenerates every generated file; run `python3 scripts/build_local_seo_i18n.py --check` to verify the committed copies.

## Product facts

- Manual n8n change review for search clicks: 450 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Location landing page 1: 900 clicks, 1,080 (+20%), flat at 1,080, then 810 (-25%). Keep query group, country and device fixed and check impressions before attributing a change to ranking.
- Delivered download: two ZIP files totaling 12,144 bytes as read from the live Gumroad product page on 2026-12-20, with an inactive n8n workflow, 450 synthetic observations, expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive. The original archive remains for reference and its workflow has empty settings.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields. Created with AI assistance.
- Free MIT starter CLI: local_audit.py scores a local business snapshot CSV for Local SEO (60 points) and AEO readiness (40 points) with Python 3.9+ and the standard library, plus a local read-only JSON API. The 12 fictional sample businesses average 67.0 / 100 (Local SEO 41.7 / 60, AEO 25.3 / 40).
- Price and checkout: $69 one-time at https://benthepythondev.gumroad.com/l/pmtpup.
