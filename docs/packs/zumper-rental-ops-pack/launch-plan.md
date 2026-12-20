# Launch week: Zumper Rental Ops Pack localization (Gumroad)

Date: 2026-12-20

## Day 1

- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
  - `https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/{hreflang.json,sitemap-hreflang.xml}`
- Engine job: verify the live checkout `https://benthepythondev.gumroad.com/l/qulzg` returns HTTP 200 and still shows 99 USD, "Zumper rent revision review for n8n (manual kit)", 600 synthetic observations, the Harbor studio 1 example and START-HERE instructions before recording the route.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_24b5a1768196468b`, `product_id=prd_24b5a1768196468b`, `url=https://benthepythondev00.github.io/i18n-zumper-rental-ops-pack/README.md`, `checkout_url=https://benthepythondev.gumroad.com/l/qulzg`.

## Day 2-3

- Engine follow-up: after PR #196 merges, publish a dedicated indexed Listingrail `/packs/zumper-rental-ops-pack/` buyer guide with the same live manual-kit facts and link the six localized landing copies, since GitHub Pages has low search visibility. Do not edit PR #196 owned `packs/` files from this branch.
- Engine follow-up: route the advisory mobile visual defect on the existing English landing page `https://benthepythondev00.github.io/zumper-rental-ops-pack/` (the 390px preview omitted the rival and own-price columns) through the visual UI lane, because this non-UI worker cannot edit HTML or CSS files.
- Engine job: verify the free MIT starter repo `https://github.com/benthepythondev00/zumper-rental-ops-pack-starter` still returns HTTP 200 and remains MIT licensed so the README and LLM references stay valid.
- Staged for Ben or the engine browser lane: none required for this build. Localized store listing drafts stay in the repo; changing the live Gumroad listing text or creating per-language Gumroad products is a separate listing decision and was not done here.
- Draft for Ben (do not auto-post): one short note for a property management or n8n community introducing the manual monthly rent change-review kit, linking the English landing copy and the product page without claiming live data, Zumper scraping or Google Sheets writes.

## Day 4-7

- Engine job: re-check that all generated i18n files plus the README and product facts fixture still return HTTP 200 and that `python3 scripts/build_zumper_rental_ops_i18n.py --check` and `python3 -m unittest tests.test_zumper_rental_ops_i18n -v` pass at the merged commit.
- Engine job: record the day-7 Gumroad Discover rank for the six tracked terms in `docs/packs/zumper-rental-ops-pack/listing-research.md` (read the public Discover page; no paid spend).

## Measure

- Localized URLs live: 30 generated i18n files plus the README returning HTTP 200 by Day 1.
- Live checkout: Gumroad product page returns HTTP 200 and still shows 99 USD, 600 synthetic observations, the Harbor studio 1 example and START-HERE instructions by Day 1.
- Route recorded: `record_route` returns `ok: true` and `recorded: true` by Day 1.
- Discovery: at least 1 of the six tracked terms appears in Gumroad Discover results for the listing by Day 30; no paid spend in week 1.
- Localized search surface: Listingrail `/packs/` hub lists the pack guide and localized copies by Day 30 after PR #196 merges.
