# Tech Stack Detector Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the Tech Stack Detector Ops Pack (V2 domain release) in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/ntqopa ($99 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md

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
- `scripts/build_tech_stack_detector_i18n.py` regenerates every generated file; run `python3 scripts/build_tech_stack_detector_i18n.py --check` to verify the committed copies.

## Product facts

- Offline n8n tech-stack change verifier for the V2 domain release: 3-node workflow, 600 synthetic rows, 2 verified reference results, Notion blueprint and ROI calculator.
- Rule: ignores failed scans (`scan_status != complete`) and detections below 0.7 confidence; marks a dependency `confirmed_added` only after two consecutive complete scans after baseline; single-scan additions stay `unconfirmed_change`.
- V2 archive files: `tech-stack-detector-ops-pack_workflow_v2.json`, `tech-stack-detector-ops-pack_sample_600.csv`, `tech-stack-detector-ops-pack_expected_output.json`, `NOTION_TEMPLATE.md`, `tech-stack-detector-ops-pack_calculator.csv`, `PLAYBOOK.md`. The original archive remains attached for reference.
- Demo expected output: Stripe `confirmed_added` (confirming_scans 2) and Hotjar `unconfirmed_change` (confirming_scans 1) for example.test, with `failed_scans_ignored` 1.
- ROI calculator: C6 = C2*C4/60 and C7 = C6*C3-C5; 600 records, $65 per hour, 1 minute saved per record and $50 monthly cost return 10 hours and $600 net monthly savings.
- Limits: no live web scanner, crawler, live feed, credentials or vendor integration. All domains and scan records are synthetic. Created with AI assistance and verified in code.
- Price and checkout: $99 one-time at https://benthepythondev.gumroad.com/l/ntqopa.
