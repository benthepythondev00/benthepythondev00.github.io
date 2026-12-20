# Launch week: TikTok Profile Ops Pack localization (Gumroad)

Date: 2026-12-20

## Day 1

- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
  - `https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/{hreflang.json,sitemap-hreflang.xml}`
- Engine job: verify the live checkout `https://benthepythondev.gumroad.com/l/zookrm` returns HTTP 200 and still shows 59 USD, "TikTok profile insights review for n8n (manual kit)", "400 synthetic observations" and the START-HERE instructions before recording the route.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_2677ef037a42481b`, `product_id=prd_2677ef037a42481b`, `url=https://benthepythondev00.github.io/i18n-tiktok-profile-ops-pack/README.md`, `checkout_url=https://benthepythondev.gumroad.com/l/zookrm`.

## Day 2-3

- Engine follow-up: after PR #196 merges, publish a dedicated indexed Listingrail `/packs/tiktok-profile-ops-pack/` buyer guide with the same English facts and link the six localized landing copies, since GitHub Pages has low search visibility. Do not edit PR #196 owned `packs/` files from this branch.
- Engine follow-up: after PR #230 merges, link the repo mirror `oss-tiktok-profile-ops-pack/` from the English buyer guide while keeping the public MIT repo `https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack` as the attribution target.
- Engine job: verify the free MIT starter repo `https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack` still returns HTTP 200 and remains MIT licensed so the README and LLM references stay valid.
- Staged for Ben or the engine browser lane: none required for this build. Localized store listing drafts stay in the repo; changing the live Gumroad listing text or creating per-language Gumroad products is a separate listing decision and was not done here.
- Draft for Ben (do not auto-post): one short note for an n8n or social analytics community introducing the manual TikTok profile view change-review kit, linking the English landing copy and the product page without claiming live data, video downloads or follower growth.

## Day 4-7

- Engine job: re-check that all 31 generated i18n files plus the README and product facts fixture still return HTTP 200 and that `python3 scripts/build_tiktok_profile_ops_i18n.py --check` and `python3 -m unittest tests.test_tiktok_profile_ops_i18n -v` pass at the merged commit.
- Engine job: record the day-7 Gumroad Discover rank for the six tracked terms in `docs/packs/tiktok-profile-ops-pack/listing-research.md` (read the public Discover page; no paid spend).

## Measure

- Localized URLs live: 31 generated i18n files plus README returning HTTP 200 by Day 1.
- Live checkout: Gumroad product page returns HTTP 200 and still shows 59 USD, 400 synthetic observations and START-HERE instructions by Day 1.
- Route recorded: `record_route` returns `ok: true` and `recorded: true` by Day 1.
- Discovery: at least 1 of the six tracked terms appears in Gumroad Discover results for the listing by Day 30; no paid spend in week 1.
- Localized search surface: Listingrail `/packs/` hub lists the pack guide and localized copies by Day 30 after PR #196 merges.
