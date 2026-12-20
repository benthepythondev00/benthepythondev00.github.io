# Instagram Video Downloader Ops Pack: localization asset

Localized metadata, landing copy, store listing drafts and LLM references for the Instagram Video Downloader Ops Pack (manual n8n video insights review for Instagram video plays) in de, es, fr, pt-BR, ja and ko, with English source files.

- Live product and checkout ($59 one-time on Gumroad): https://benthepythondev.gumroad.com/l/hngpcu?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles
- Localization index: https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/README.md
- English landing copy: https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- Related live API (separate product): https://api.market/store/benthepythondev/instagram-video-downloader
- Related live Apify actor (separate product): https://apify.com/benthepythondev/instagram-video-downloader

## What the paid pack is

A manual n8n change-review kit for exported Instagram video-play counts, checked against the live Gumroad listing on 2026-12-20:

- Inactive 3-node n8n workflow (`review_workflow.json`) compares consecutive readings by ID and unit and flags changes of 10% or more in either direction.
- `observations.csv` has 400 synthetic rows with columns `id, entity_name, video_plays, unit, captured_at`.
- `expected.csv` lists two expected flags for the built-in sample: +20% and -25%.
- `review_queue.csv` is a triage worksheet for spreadsheets or Notion.
- `time_budget.csv` carries the formula `=B2*B3/60*B4-B5`; 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs return 250 USD.
- `START_HERE.md` is the setup guide. The original archive stays in the ZIP for reference and its workflow has empty settings.

Limits: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included. The kit reviews video-play counts and does not download Instagram videos or read private accounts. Independent kit, not affiliated with or endorsed by Instagram or Meta. Created with AI assistance.

## Setup instructions for buyers

1. Open the START-HERE ZIP first and read `START_HERE.md`.
2. Import `review_workflow.json` into n8n and run the inactive workflow manually. The four built-in observations run without credentials and produce two flags (+20% and -25%) that match `expected.csv`.
3. Replace `Sample observations` with a CSV reader over `observations.csv` to test all 400 synthetic observations. Expect 200 flags across 100 series with four readings each.
4. For your own exported Instagram video insights, map `id` (stable across revisions), `entity_name` (descriptive), `video_plays` (positive numeric), `unit` (consistent, `plays`) and `captured_at` (ISO timestamp with time zone). Compare equal time windows and separate promoted plays.
5. Triage `review_queue.csv` in spreadsheets or Notion and import `time_budget.csv` with formulas enabled. The workflow writes no spreadsheets.

## Verify the sample

```bash
python3 scripts/verify_sample.py
```

The script applies the documented 10% change-review rule to `examples/studio_reel_sample.csv`, compares the flags with `examples/expected_flags.csv` and resolves the raw-grid formula in `examples/time_budget_template.csv` (default net 0 USD; 120 reviews, 5 minutes saved, 30 USD per hour and 50 USD costs = 250 USD).

## Regenerate the localized files

```bash
python3 scripts/build_i18n_docs.py --check
python3 scripts/build_i18n_docs.py
python3 -m unittest discover -s tests
```

## Localized landing and store listing files

- English source: `i18n/landing/en.md`, `i18n/store-listings/en.md`, `i18n/llms/en.txt`
- Deutsch (de): `i18n/landing/de.md`, `i18n/store-listings/de.md`, `i18n/llms/de.txt`
- Español (es): `i18n/landing/es.md`, `i18n/store-listings/es.md`, `i18n/llms/es.txt`
- Français (fr): `i18n/landing/fr.md`, `i18n/store-listings/fr.md`, `i18n/llms/fr.txt`
- Português (BR) (pt-BR): `i18n/landing/pt-br.md`, `i18n/store-listings/pt-BR.md`, `i18n/llms/pt-br.txt`
- 日本語 (ja): `i18n/landing/ja.md`, `i18n/store-listings/ja.md`, `i18n/llms/ja.txt`
- 한국어 (ko): `i18n/landing/ko.md`, `i18n/store-listings/ko.md`, `i18n/llms/ko.txt`

## Files

- `i18n/locales.json`: landing copy and metadata strings for en plus de, es, fr, pt-BR, ja and ko.
- `i18n/store-listings.json`: localized product title, subtitle, meta title, meta description, summary, included items, limits, tags, CTA and buyer Q&A.
- `i18n/landing/<slug>.md`, `i18n/store-listings/<locale>.md`, `i18n/llms/<slug>.txt`: generated localized copy with per-locale `utm_content` checkout links.
- `i18n/jsonld/<slug>.json`: Schema.org graph (WebPage, SoftwareApplication, HowTo, FAQPage, BreadcrumbList).
- `i18n/hreflang.json`, `i18n/sitemap-hreflang.xml`: reciprocal alternates for en plus the six locales with x-default pointing at the English landing copy.
- `examples/`: public 4-row synthetic sample, expected flags and time-budget template.
- `scripts/`: deterministic i18n builder and sample verifier.
- `tests/test_i18n.py`: localization truth checks.
