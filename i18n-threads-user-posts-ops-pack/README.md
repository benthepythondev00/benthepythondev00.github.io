# Threads User Posts Ops Pack localized assets

Localized metadata, landing copy, store listing drafts, LLM reference files and JSON-LD
for the offline n8n Threads post change report kit in de, es, fr, pt-BR, ja and ko.

- Live Gumroad listing: https://benthepythondev.gumroad.com/l/fcdxen ($59 one-time)
- English landing copy: https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/en.md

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
- `scripts/build_threads_user_posts_ops_i18n.py` regenerates every generated file; run `python3 scripts/build_threads_user_posts_ops_i18n.py --check` to verify the committed copies.

## Product facts

- Offline n8n Threads post change report (V2 Domain Release): flags new and edited posts between two dated snapshots, suppresses duplicate rows and removes author handles from every emitted item.
- V2 workflow threads-user-posts-ops-pack_workflow_v2.json: inactive 3-node workflow (Run example, Sample post snapshots, Diff posts, suppress duplicates & redact authors) with no credentials.
- Synthetic sample threads-user-posts-ops-pack_sample_400.csv: 400 rows across 299 posts and 22 handles on two snapshot dates (2026-12-18 and 2026-12-19) with columns post_id, author_handle, edit_timestamp, text_version and snapshot_date; 1 duplicate row is suppressed.
- Expected output threads-user-posts-ops-pack_expected_output.json: 2 verified reference results, POST-101 edited_post from v1 to v2 with duplicates_suppressed 1 and POST-102 new_post with previous_version null and duplicates_suppressed 0; every item keeps author_redacted true and omits author_handle. Across the full 400-row sample the workflow emits 299 items: 100 edited_post and 199 new_post events.
- Notion blueprint in NOTION_TEMPLATE.md (3 views: New Posts, Edited Posts, Duplicate Suppression), spreadsheet calculator threads-user-posts-ops-pack_calculator.csv with =C2*C4/60 and =C6*C3-C5, setup playbook and V2 ZIP V2-threads-user-posts-ops-pack.zip. Live Gumroad product JSON read 2026-12-21 reports 2 ZIP attachments totaling 11,248 bytes: V2 ZIP 5,195 bytes (SHA-256 783d6dd831b103500d7ce19eefc5cba45a134273690d978b08bc06deade9ecb0) and the original 6,053-byte archive (SHA-256 03af405dc4c77ef383e4da612a552e04288d0202ed4d1822150ab62bc209e3ac) retained for reference.
- Limits: all posts and handles are synthetic; no Threads API credentials, live scraping automation, live feed or vendor integration. Created with AI assistance and verified in code.
- Price and checkout: $59 one-time at https://benthepythondev.gumroad.com/l/fcdxen.
