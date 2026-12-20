# Launch week: Clinic intake volume review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_44fc21a4038e444b`, `product_id=prd_44fc21a4038e444b`, `url=https://benthepythondev00.github.io/i18n-healthcare-clinic-intake-ops-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/tmwpgw`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $119 price, 400 synthetic observations, 200 expected flags and 10% threshold wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged until the engine publishes localized drafts; do not edit the older noindex landing page at https://benthepythondev00.github.io/healthcare-clinic-intake-ops-pack/ or the packs guide in this non-UI job.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual clinic intake volume change review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/healthcare-clinic-intake-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: verify the starter link https://github.com/benthepythondev00/healthcare-clinic-intake-ops-pack-starter still returns HTTP 200 and keeps its free MIT intake readiness CLI scope separate from the paid manual volume review kit.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $119 price fixed
