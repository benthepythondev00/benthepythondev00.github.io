# TikTok Profile Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the TikTok profile insights review for n8n (manual kit) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/zookrm ($59 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/landing/en.md
- Free MIT starter CLI: https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack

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
- `scripts/build_tiktok_profile_ops_i18n.py` regenerates every generated file; run `python3 scripts/build_tiktok_profile_ops_i18n.py --check` to verify the committed copies.

## Product facts

- Live Gumroad facts checked on 2026-12-20: title "TikTok profile insights review for n8n (manual kit)", $59 one-time (price_cents 5900, USD), ZIP attachments count 2 total 11,156 bytes, 0 ratings.
- Manual n8n change review for profile views: 400 synthetic observations, four built-in observations run without credentials, two flags checked against the expected CSV, 10% or more change threshold in either direction.
- Maker profile 1 example: 4,500 views, 5,400 (+20%), flat, then 4,050 (-25%).
- Delivered ZIP: inactive n8n workflow, 400-row synthetic CSV, expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive. The original archive remains for reference and its workflow has empty settings.
- Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration. Bring your own CSV export and map fields.
- Price and checkout: $59 one-time at https://benthepythondev.gumroad.com/l/zookrm.
