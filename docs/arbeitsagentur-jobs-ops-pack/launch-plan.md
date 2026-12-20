# Launch week: Arbeitsagentur Jobs Ops Pack localization + OSS funnel

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/README.md`
  - `https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/landing/{de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/llms/{de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/{de,es,fr,pt-BR,ja,ko}.md`
- Engine job: update the standalone public starter repo `benthepythondev00/oss-arbeitsagentur-jobs-ops-pack` with the same corrected i18n assets, manifests and tests; confirm its CI passes.
- Engine job: verify the public Postman collection `https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/23f656c3-0a67-4c5e-bcc8-12861c54b7b4` returns HTTP 200 and lists the Arbeitsagentur Jobs Ops Local API.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `product_id=prd_be993202adbf4b37`.

## Day 2-3
- Engine job: submit the Context7 library indexing step from the `needs_ben` card once the free Context7 API key is pasted, then check `https://context7.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack`.
- Engine job: check Skills.sh indexing for `https://www.skills.sh/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack`; the repo already ships `SKILL.md` and `skills/arbeitsagentur-jobs-ops-pack/SKILL.md`.
- Staged for Ben or the engine browser lane: submit the public APIs.json manifest at `https://apis.io/add/` and the OpenAPI definition at `https://apis.guru/add-api/`. APIs.guru notes a local loopback API may fail its public-access rule; the submission copy is ready with `https://raw.githubusercontent.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack/main/openapi-3.1.json`, name `Arbeitsagentur Jobs Ops Local API`, official owner source, and category Jobs.

## Day 4-7
- Engine job: verify the Public Postman collection, GitHub starter repo files and six localized LLM references still return HTTP 200, and record the day-7 Gumroad Discover rank for the six tracked terms in `docs/arbeitsagentur-jobs-ops-pack/listing-research.md`.
- Draft for Ben (do not auto-post): one short note for the n8n community or a GitHub Discussion introducing the free MIT job-ops CLI and the localized docs in de, es, fr, pt-BR, ja and ko, linking the starter repo and buyer page without claiming live data or unverified savings.

## Measure
- Localized URLs live: 27 generated i18n files plus `i18n/README.md` returning HTTP 200 by Day 1
- Starter repo: public commit with CI green and `scripts/build_i18n_docs.py --check` passing by Day 1
- Postman collection: public workspace collection HTTP 200 by Day 1
- Directory listings: Context7 indexed or needs_ben answered by Day 3; APIs.guru/APIs.io forms submitted by Day 7
- Discovery: at least 1 tracked term appears in Gumroad Discover results by Day 30; no paid spend in week 1
