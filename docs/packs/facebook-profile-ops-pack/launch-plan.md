# Launch week: Facebook profile export review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_f381e601e8284edb`, `product_id=prd_f381e601e8284edb`, `url=https://benthepythondev00.github.io/i18n-facebook-profile-ops-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/kltowm`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $59 price, 400 synthetic observations and START-HERE wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, files) and leave the English listing unchanged unless a separate listing-text job updates it.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual Facebook profile-visit change review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/facebook-profile-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $59 price fixed
