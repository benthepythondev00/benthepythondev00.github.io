# Launch week: Tech Stack Detector Ops Pack (Gumroad) localization

Date: 2026-12-21

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_d1c4c23078ca493f`, `product_id=prd_d1c4c23078ca493f`, `url=https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/ntqopa`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $99 price, two-scan confirmation rule, 0.7 confidence floor and 600 synthetic rows.
- Engine job: check the live Gumroad listing still shows the V2 Domain Release facts and leave the English listing unchanged in this non-UI job.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the offline two-scan tech-stack verifier and linking the Gumroad listing, with no live-scan or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/tech-stack-detector-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: after the staged n8n template in `products/tech-stack-detector-ops-pack/n8n/status.json` is submitted and publicly approved, link the public n8n.io workflow page from the localization landing docs in a separate copy update.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $99 price fixed
