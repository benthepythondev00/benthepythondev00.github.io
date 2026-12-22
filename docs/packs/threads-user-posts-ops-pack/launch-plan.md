# Launch week: Threads User Posts Ops Pack localization (Gumroad)

Date: 2026-12-21

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_c68a9547b9f44642`, `product_id=prd_c68a9547b9f44642`, `url=https://benthepythondev00.github.io/i18n-threads-user-posts-ops-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/fcdxen`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the 59 USD price, 400 synthetic rows across 299 posts and 22 handles, 2 verified reference results, `author_redacted: true` and V2 ZIP wording.
- Engine job: audit the live Gumroad listing against the same V2 facts and leave the English listing unchanged unless a separate listing-text job updates it. Do not reuse the retired price-change wording from the older archive.
- Draft for Ben (do not auto-post): one short n8n Community or Gumroad note introducing the V2 redacted Threads post change report kit, linking the Gumroad listing, with no live-data, posting or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/threads-user-posts-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: if the platform exposes localized store fields or a localized checkout surface for this listing, prepare a separate listing-text job; this PR stages localization drafts only.
- Engine job: on any follow-up UI handoff, add localized HTML routes only after the visual UI guard is lifted and competitor screenshots are reviewed.

## Measure
- Localized URLs live: all 33 committed localization files including README, hreflang map and sitemap return HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $59 price fixed
