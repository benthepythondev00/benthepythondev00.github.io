# Expired Domains Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the offline n8n domain candidate triage kit in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/yvjml ($59 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md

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
- `scripts/build_expired_domains_ops_i18n.py` regenerates every generated file; run `python3 scripts/build_expired_domains_ops_i18n.py --check` to verify the committed copies.

## Product facts

- Offline n8n domain candidate triage (V2 Domain Release): splits upcoming expirations from confirmed registry status changes without equating expiry dates to registration availability.
- V2 workflow expired-domains-ops-pack_workflow_v2.json: inactive 3-node workflow (Run example, Sample domain registry snapshots, Split upcoming expiry vs status changes) with UPCOMING_DAYS 30 and no credentials.
- Synthetic sample expired-domains-ops-pack_sample_400.csv: 400 rows across 300 unique domains (100 with two dated snapshots, 200 with one) with columns domain, observed_date, status, expiry_date; the workflow yields 100 upcoming_expiry, 99 status_changed and 101 past_expiry_status_unconfirmed domains.
- Expected output expired-domains-ops-pack_expected_output.json: 3 verified reference results, alpha.example upcoming_expiry at 6 days, beta.example status_changed at -9 days and gamma.example past_expiry_status_unconfirmed at -18 days; every item keeps available_confirmed false.
- Notion blueprint in NOTION_TEMPLATE.md (3 views), spreadsheet calculator expired-domains-ops-pack_calculator.csv with =C2*C4/60 and =C6*C3-C5, setup playbook and V2 ZIP V2-expired-domains-ops-pack.zip. Live Gumroad product JSON read 2026-12-20 reports 2 ZIP attachments totaling 11,143 bytes: V2 ZIP 5,142 bytes (SHA-256 eede5c135fb8920b218645293a33962b9053c7ad034ef43e5485388d4b88ef24) and the original 6,001-byte archive retained for reference.
- Limits: all domains and dates are synthetic; no WHOIS/RDAP query tool, registrar purchase integration, live feed, credentials or vendor integration. Created with AI assistance and verified in code.
- Price and checkout: $59 one-time at https://benthepythondev.gumroad.com/l/yvjml.
