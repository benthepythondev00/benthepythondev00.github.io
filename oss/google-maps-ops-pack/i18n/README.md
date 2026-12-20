# Google Maps Ops Pack localized assets

Localized metadata, landing copy, store listing drafts and LLM reference files for the
Google Maps Ops Pack in de, es, fr, pt-BR, ja and ko.

| Locale | hreflang | Landing copy | Store listing | LLM reference | JSON-LD |
| --- | --- | --- | --- | --- | --- |
| Deutsch (`de`) | `de` | [landing/de.md](landing/de.md) | [store-listings/de.md](store-listings/de.md) | [llms/de.txt](llms/de.txt) | [jsonld/de.json](jsonld/de.json) |
| Español (`es`) | `es` | [landing/es.md](landing/es.md) | [store-listings/es.md](store-listings/es.md) | [llms/es.txt](llms/es.txt) | [jsonld/es.json](jsonld/es.json) |
| Français (`fr`) | `fr` | [landing/fr.md](landing/fr.md) | [store-listings/fr.md](store-listings/fr.md) | [llms/fr.txt](llms/fr.txt) | [jsonld/fr.json](jsonld/fr.json) |
| Português (BR) (`pt-BR`) | `pt-BR` | [landing/pt-br.md](landing/pt-br.md) | [store-listings/pt-BR.md](store-listings/pt-BR.md) | [llms/pt-br.txt](llms/pt-br.txt) | [jsonld/pt-br.json](jsonld/pt-br.json) |
| 日本語 (`ja`) | `ja` | [landing/ja.md](landing/ja.md) | [store-listings/ja.md](store-listings/ja.md) | [llms/ja.txt](llms/ja.txt) | [jsonld/ja.json](jsonld/ja.json) |
| 한국어 (`ko`) | `ko` | [landing/ko.md](landing/ko.md) | [store-listings/ko.md](store-listings/ko.md) | [llms/ko.txt](llms/ko.txt) | [jsonld/ko.json](jsonld/ko.json) |

## Files

- `locales.json`: metadata, landing copy strings and schema facts for en plus the six localized locales.
- `store-listings.json`: localized product title, subtitle, meta title, meta description,
  summary, included items, limits, tags, CTA and buyer Q&A.
- `store-listings/<locale>.md`: generated store listing drafts with the checkout link
  carrying `utm_source=i18n_listing`, `utm_medium=localized_store`,
  `utm_campaign=factory_bundles` and `utm_content=<locale>`.
- `landing/<locale>.md` and `llms/<locale>.txt`: generated localized landing copy and
  LLM reference documents built from `locales.json` and `store-listings.json`.
- `jsonld/<locale>.json`: localized Schema.org JSON-LD graph (WebPage,
  SoftwareApplication, FAQPage, BreadcrumbList) for the landing copy.
- `hreflang.json` and `sitemap-hreflang.xml`: full reciprocal alternate set for en plus
  the six localized landing pages, with x-default pointing at the English docs page.
- `scripts/build_i18n_docs.py` in the parent folder regenerates every generated file;
  run `python3 scripts/build_i18n_docs.py --check` to verify the committed copies.

Localization output is markdown, text, JSON and XML only. No HTML, CSS or font files are added.

## Source product

- English starter docs: https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md
- Public MIT starter repo: https://github.com/benthepythondev00/google-maps-ops-pack-starter
- Paid Google Maps Ops Pack ($79 one-time): https://benthepythondev.gumroad.com/l/boyksz
