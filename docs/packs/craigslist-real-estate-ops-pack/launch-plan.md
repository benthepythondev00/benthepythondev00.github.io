# Launch week: Craigslist Real Estate Ops Pack localization (Gumroad)

Date: 2026-12-20

## Day 1

- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
  - `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/{hreflang.json,sitemap-hreflang.xml}`
- Engine job: verify the live checkout `https://benthepythondev.gumroad.com/l/vsdwj` returns HTTP 200 and still shows 99 USD, "Craigslist rental listing review for n8n (manual kit)", "600 synthetic observations" and the START-HERE instructions before recording the route.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_81866f28a7e54e87`, `product_id=prd_81866f28a7e54e87`, `url=https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/README.md`, `checkout_url=https://benthepythondev.gumroad.com/l/vsdwj`.

## Day 2-3

- Engine follow-up: after PR #196 merges, publish a dedicated indexed Listingrail `/packs/craigslist-real-estate-ops-pack/` buyer guide with the same English facts and link the six localized landing copies, since GitHub Pages has low search visibility. Do not edit PR #196 owned `packs/` files from this branch.
- Engine job: keep the older root tutorial `https://benthepythondev00.github.io/how-to-get-craigslist-real-estate-listings-data.html` unchanged by this non-UI worker. Any visual update belongs in a separate UI lane that reads the live manual-kit facts first.
- Staged for Ben or the engine browser lane: none required for this build. Localized store listing drafts stay in the repo; changing the live Gumroad listing text or creating per-language Gumroad products is a separate listing decision and was not done here.
- Draft for Ben (do not auto-post): one short note for an n8n, property-management or real-estate investor community introducing the manual Craigslist rental listing rent change-review kit, linking the English landing copy and the product page without claiming live scraping, listing fetches, contact with landlords or tenants, or automatic deal valuation.
- Note for follow-up: the free Craigslist real-estate starter CLI repo `https://github.com/benthepythondev00/oss-craigslist-real-estate-ops-pack` returned HTTP 404 on 2026-12-20 and PR #165 is still open, so no starter link is published in this bundle. Add it only after that repo exists and returns HTTP 200.

## Day 4-7

- Engine job: re-check that all 31 generated i18n files plus the README and product facts fixture still return HTTP 200 and that `python3 scripts/build_craigslist_real_estate_ops_i18n.py --check` and `python3 -m unittest tests.test_craigslist_real_estate_ops_i18n -v` pass at the merged commit.
- Engine job: record the day-7 Gumroad Discover rank for the six tracked terms in `docs/packs/craigslist-real-estate-ops-pack/listing-research.md` (read the public Discover page; no paid spend).

## Measure

- Localized URLs live: 31 generated i18n files plus README returning HTTP 200 by Day 1.
- Live checkout: Gumroad product page returns HTTP 200 and still shows 99 USD, 600 synthetic observations and START-HERE instructions by Day 1.
- Route recorded: `record_route` returns `ok: true` and `recorded: true` by Day 1.
- Discovery: at least 1 of the six tracked terms appears in Gumroad Discover results for the listing by Day 30; no paid spend in week 1.
- Localized search surface: Listingrail `/packs/` hub lists the pack guide and localized copies by Day 30 after PR #196 merges.
