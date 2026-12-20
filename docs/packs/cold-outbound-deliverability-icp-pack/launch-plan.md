# Launch week: Outbound delivery review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_f9fcb6c8461b4cc1`, `product_id=prd_f9fcb6c8461b4cc1`, `url=https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/pnyxfw`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $99 price and 650 synthetic observations wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged unless the stale 3-node English guide page is updated in a separate job.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual hard-bounce change-review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/cold-outbound-deliverability-icp-pack/listing-research.md` and append day-7 ranks.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $99 price fixed
