# Instagram Video Downloader Ops Pack localized assets

Localized metadata, landing copy, store listing drafts and LLM reference files for the
Instagram Video Downloader Ops Pack in de, es, fr, pt-BR, ja and ko, with English source files.

| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |
| --- | --- | --- | --- | --- | --- |
| English (`en`) | `en` | [landing/en.md](landing/en.md) | [store-listings/en.md](store-listings/en.md) | [llms/en.txt](llms/en.txt) | [jsonld/en.json](jsonld/en.json) |
| Deutsch (`de`) | `de` | [landing/de.md](landing/de.md) | [store-listings/de.md](store-listings/de.md) | [llms/de.txt](llms/de.txt) | [jsonld/de.json](jsonld/de.json) |
| Español (`es`) | `es` | [landing/es.md](landing/es.md) | [store-listings/es.md](store-listings/es.md) | [llms/es.txt](llms/es.txt) | [jsonld/es.json](jsonld/es.json) |
| Français (`fr`) | `fr` | [landing/fr.md](landing/fr.md) | [store-listings/fr.md](store-listings/fr.md) | [llms/fr.txt](llms/fr.txt) | [jsonld/fr.json](jsonld/fr.json) |
| Português (BR) (`pt-BR`) | `pt-BR` | [landing/pt-br.md](landing/pt-br.md) | [store-listings/pt-BR.md](store-listings/pt-BR.md) | [llms/pt-br.txt](llms/pt-br.txt) | [jsonld/pt-br.json](jsonld/pt-br.json) |
| 日本語 (`ja`) | `ja` | [landing/ja.md](landing/ja.md) | [store-listings/ja.md](store-listings/ja.md) | [llms/ja.txt](llms/ja.txt) | [jsonld/ja.json](jsonld/ja.json) |
| 한국어 (`ko`) | `ko` | [landing/ko.md](landing/ko.md) | [store-listings/ko.md](store-listings/ko.md) | [llms/ko.txt](llms/ko.txt) | [jsonld/ko.json](jsonld/ko.json) |

## Files

- `locales.json`: metadata and landing copy strings for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description,
  summary, included items, limits, tags, CTA labels and buyer questions and answers.
- `store-listings/<locale>.md`: generated store listing drafts with the checkout link
  carrying `utm_source=i18n_listing`, `utm_medium=localized_store`,
  `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<slug>.md` and `llms/<slug>.txt`: generated localized landing copy and
  LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<slug>.json`: localized Schema.org JSON-LD graph (WebPage,
  SoftwareApplication, HowTo, FAQPage, BreadcrumbList) for the landing copy.
- `hreflang.json` and `sitemap-hreflang.xml`: full reciprocal alternate set for en plus
  the six localized landing pages, with x-default pointing at the English landing copy.
- `scripts/build_i18n_docs.py` in the parent folder regenerates every generated file;
  run `python3 scripts/build_i18n_docs.py --check` to verify the committed copies.

## Source product

- English landing copy: https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/en.md
- Paid Instagram Video Downloader Ops Pack ($59 one-time): https://benthepythondev.gumroad.com/l/hngpcu
- Related live API (separate product): https://api.market/store/benthepythondev/instagram-video-downloader
- Related live Apify actor (separate product): https://apify.com/benthepythondev/instagram-video-downloader
- Live English buyer guide (GitHub Pages, noindex): https://benthepythondev00.github.io/packs/short-video-rights-and-archive-checks/
- Sample verification: `python3 scripts/verify_sample.py`
