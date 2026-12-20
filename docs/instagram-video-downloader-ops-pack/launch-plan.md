# Launch week: Instagram Video Downloader Ops Pack localization (Gumroad)

Date: 2026-12-20

## Day 1

- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/README.md`
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/i18n/{hreflang.json,sitemap-hreflang.xml}`
  - `https://benthepythondev00.github.io/products/instagram-video-downloader-ops-pack/{README.md,llms.txt}`
- Engine job: verify the live checkout `https://benthepythondev.gumroad.com/l/hngpcu` returns HTTP 200 and still shows 59 USD, "Instagram video insights review for n8n (manual kit)", "400 synthetic observations" and the START-HERE instructions before recording the route.
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `product_id=prd_b533c89272824a15`, `url` set to the verified `i18n/README.md` URL and `checkout_url=https://benthepythondev.gumroad.com/l/hngpcu`.

## Day 2-3

- Engine follow-up: after PR #196 merges, publish a dedicated indexed Listingrail `/packs/instagram-video-downloader-ops-pack/` buyer guide with the same English facts and link the six localized landing copies, since GitHub Pages has low search visibility. Do not edit PR #196 owned `packs/` files from this branch.
- Engine job: verify the related live API listing `https://api.market/store/benthepythondev/instagram-video-downloader` and Apify actor `https://apify.com/benthepythondev/instagram-video-downloader` remain HTTP 200 so the README and llms attribution links stay valid.
- Staged for Ben or the engine browser lane: none required for this build. Localized store listing drafts stay in the repo; changing the live Gumroad listing text or creating per-language Gumroad products is a separate listing decision and was not done here.

## Day 4-7

- Engine job: re-check that all 31 generated i18n files plus the product README and llms.txt still return HTTP 200 and that `python3 scripts/build_i18n_docs.py --check` and `python3 scripts/verify_sample.py` pass at the merged commit.
- Engine job: record the day-7 Gumroad Discover rank for the six tracked terms in `docs/instagram-video-downloader-ops-pack/listing-research.md` (read the public Discover page; no paid spend).
- Draft for Ben (do not auto-post): one short note for an n8n or social analytics community introducing the manual Instagram video-play change-review kit, linking the English landing copy and the product page without claiming live data, downloads or unverified savings.

## Measure

- Localized URLs live: 31 generated i18n files plus product README.md and llms.txt returning HTTP 200 by Day 1.
- Live checkout: Gumroad product page returns HTTP 200 and still shows 59 USD, 400 synthetic observations and START-HERE instructions by Day 1.
- Route recorded: `record_route` returns `ok: true` and `recorded: true` by Day 1.
- Discovery: at least 1 of the six tracked terms appears in Gumroad Discover results for the listing by Day 30; no paid spend in week 1.
- Localized search surface: Listingrail `/packs/` hub lists the pack guide and localized copies by Day 30 after PR #196 merges.
