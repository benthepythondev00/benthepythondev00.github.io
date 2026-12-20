# Launch week: Local SEO search traffic review for n8n localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_c2db0d89fa264fee`, `product_id=prd_c2db0d89fa264fee`, `url=https://benthepythondev00.github.io/i18n-local-seo-aeo-agency-audit-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/pmtpup`.
- Engine job: sync the public MIT starter repo `https://github.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack` with the same localized docs, updated README, SKILL.md, llms.txt and context7 rules; verify its `python -m unittest discover -s tests -v` workflow passes.
- Engine job: verify the live landing page `https://benthepythondev00.github.io/local-seo-aeo-agency-audit-pack/`, its `llms.txt`, the public starter repo and the Postman workspace `https://www.postman.com/benthepythondev0/workspace/local-seo-aeo-agency-audit-pack/overview` return HTTP 200.

## Day 2-3
- Engine job: submit the Context7 library indexing step from the `needs_ben` card once the free Context7 API key is pasted, then check `https://context7.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack`.
- Engine job: check Skills.sh indexing for `https://www.skills.sh/benthepythondev00/oss-local-seo-aeo-agency-audit-pack`; the repo already ships `SKILL.md`.
- Staged for Ben or the engine browser lane: submit the public APIs.json manifest at `https://apis.io/add/` and the OpenAPI definition at `https://apis.guru/add-api/`. APIs.guru notes a local loopback API may fail its public-access rule; the submission copy is ready with `https://raw.githubusercontent.com/benthepythondev00/oss-local-seo-aeo-agency-audit-pack/main/openapi-3.1.json`, name `Local SEO & AEO Agency Audit API`, base URL `http://127.0.0.1:8765`, category SEO or Business.

## Day 4-7
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $69 price, 450 synthetic observations and 10% threshold wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged unless the stale 3-node English guide page is updated in a separate job.
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/local-seo-aeo-agency-audit-pack/listing-research.md` and append day-7 ranks.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual search-click change-review kit and the free MIT `local_audit.py` starter, linking the Gumroad listing and starter repo, with no live-data or savings claims.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Starter repo: public commit with CI green and `scripts/build_local_seo_i18n.py --check` passing by Day 1
- Directory listings: Context7 indexed or needs_ben answered by Day 3; APIs.guru and APIs.io forms submitted by Day 7
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $69 price fixed
