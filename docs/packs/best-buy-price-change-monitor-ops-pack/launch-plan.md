# Launch week: Best Buy price export review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_704f978963204eb7`, `product_id=prd_704f978963204eb7`, `url=https://benthepythondev00.github.io/i18n-best-buy-price-change-monitor-ops-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/opwcmp`.
- Engine job: confirm the two listed checkout links (per-locale `utm_content`) return HTTP 200 and keep the $79 price.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $79 price, 500 synthetic observations, 10% threshold and Monitor SKU 42 1 example wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged unless the stale English guide page at https://listingrail.com/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/ is updated in a separate UI job.
- Engine job: re-check https://apify.com/benthepythondev/bestbuy-scraper and its public API facts (161 total users, 48 monthly active users, $0.0025 per result on 2026-12-20); do not edit the separate actor in this job.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual shelf-price export review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/best-buy-price-change-monitor-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: on any follow-up UI handoff, update the stale English Listingrail guide or add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.
- Engine job: review checkout referrals carrying `utm_source=i18n_listing` and `utm_content=<locale>`; keep the $79 price fixed.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $79 price fixed
