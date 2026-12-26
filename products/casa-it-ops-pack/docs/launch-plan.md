# Launch week: Casa.it property price review for n8n (manual kit) (Whop)

Date: 2026-12-25

## Day 1
- Engine job: verify the live Whop product page `https://whop.com/content-rewards-45f2/casa-it-property-price-review-for-n8n-manual-kit/` returns HTTP 200, shows the $99 one-time plan and the real description, and its Downloads experience article exposes the 7,340-byte `casa-it-ops-pack.zip` attachment. Recorded via `cross_list.record_live_listing('prd_0847392bfb5c45e0', 'whop', url)` and `marketplace:public_proofs` on 2026-12-25.
- Engine job: check the checkout link `https://whop.com/checkout/plan_TR5xy5kqiZKEe` returns 200 and the product gallery shows the cover and workflow preview images.

## Day 2-3
- Engine: confirm the Whop product stays visible with the $99 plan and attachment after the first full day, and read Whop product views if the dashboard reports them.
- Draft for Ben (do not auto-post): one short n8n Community or Italy proptech reply introducing the Casa.it Ops Pack kit, with the live Whop URL. No fake reviews, no outbound spam, no off-platform checkout links inside the Whop listing.

## Day 4-7
- Engine: re-run the Whop catalog API searches for the six terms in `docs/listing-research.md` and append day-7 ranks under `## Rank after live`.
- Engine: review page views, downloads and orders. If no paid order by Day 7 with at least 50 views, prepare a headline or offer test draft for Ben; no price change without Ben's approval.

## Measure
- Live Whop product URL: HTTP 200 with a visible $99 one-time plan by Day 1
- Deliverable: 7,340-byte ZIP attachment readable by buyers from the Downloads experience by Day 1
- Whop search visibility: at least 2 of 6 tracked terms return the product in the first 100 results by Day 30 (currently not found)
- Paid conversions: first $99 one-time order by Day 30; review with 0 orders after 30 days and at least 100 views
