# Launch week: Google Maps Ops Pack localization

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/README.md`
  - `https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/landing/{de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/llms/{de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/oss/google-maps-ops-pack/i18n/store-listings/{de,es,fr,pt-BR,ja,ko}.md`
- Engine job: verify the live starter docs `https://benthepythondev00.github.io/oss/google-maps-ops-pack/README.md` answers HTTP 200 and shows the START-HERE pack contents truthfully.
- Engine job: verify the public Postman collection `https://www.postman.com/benthepythondev0/local-seo-aeo-agency-audit-pack/collection/e8194de6-cabc-4563-ba1c-b2c7c93a21d3` returns HTTP 200 and lists the Google Maps Ops Business Audit API.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `product_id=prd_ae5597c0c1924d96`.

## Day 2-3
- Engine job: submit the Context7 library indexing step from the `needs_ben` card once the free Context7 API key is pasted, then check `https://context7.com/benthepythondev00/google-maps-ops-pack-starter`, which uses the committed `context7.json`.
- Engine job: update the standalone public starter repo `benthepythondev00/google-maps-ops-pack-starter` with the same corrected docs, manifests, `i18n/` assets and tests, and confirm CI passes.
- Staged for Ben or the engine browser lane: submit the public APIs.json manifest at `https://apis.io/add/` and the OpenAPI definition at `https://apis.guru/add-api/`. The submission copy is ready with `https://raw.githubusercontent.com/benthepythondev00/google-maps-ops-pack-starter/main/openapi-3.1.json`, name `Google Maps Ops Business Audit API`, official owner source, and category Local SEO.

## Day 4-7
- Engine job: verify the shared starter docs, six localized LLM references and `i18n/README.md` still return HTTP 200, and record the day-7 Gumroad Discover rank for the six tracked terms in `docs/google-maps-ops-pack/listing-research.md`.
- Draft for Ben (do not auto-post): one short note for an n8n community or local SEO thread introducing the free MIT Google Maps business audit CLI and the localized docs in de, es, fr, pt-BR, ja and ko, linking the starter docs and Gumroad listing without claiming live data or ranking outcomes.

## Measure
- Localized URLs live: 27 generated i18n files plus `i18n/README.md` returning HTTP 200 by Day 1
- Starter docs: `README.md` HTTP 200 with START-HERE facts and no stale pack claims by Day 1
- Postman collection: public workspace collection HTTP 200 by Day 1
- Context7 indexing: indexed or needs_ben answered by Day 3; APIs.guru/APIs.io forms submitted by Day 7
- Discovery: at least 1 tracked term appears in Gumroad Discover results by Day 30; no paid spend in week 1
