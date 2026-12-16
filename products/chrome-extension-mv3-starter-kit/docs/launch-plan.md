# Launch week: Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit (Whop)

Date: 2026-12-16

## Day 1
- Publish the staged Whop listing (`products/chrome-extension-mv3-starter-kit/whop/listing.json`) via the verified Whop API key only after explicit publish approval, attaching `dist/chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip` and `listing/assets/{cover,preview-architecture}.png` from `chrome-extension-mv3-stripe-licensing-cw`.
- Verify the public Whop buyer URL returns HTTP 200 and displays Solo ($39) and Team ($119) plans; record the verified URL in `products/chrome-extension-mv3-starter-kit/whop/status.json`.

## Day 2-3
- Publish the existing MIT `oss-lite/` package (`mv3-stripe-license-lite@1.0.0`) to npmjs.com (free indexed developer registry) in a separate follow-up job, linking the docs page with `utm_source=npm`.
- Add GitHub topics (`chrome-extension`, `manifest-v3`, `stripe-webhooks`, `chrome-web-store-api-v2`) and tag `v1.0.0` on `benthepythondev00/mv3-stripe-license-lite` to improve GitHub Search discovery.

## Day 4-7
- Check Whop Discover indexing for the 5 target search terms in `docs/chrome-extension-mv3-starter-kit/listing-research.md` and record day-7 ranks.
- Review separate funnel counts in `status.json`: `referral` visits, `first_use` MIT sample downloads/installs, and `paid` Solo/Team orders.
- Prepare (do not auto-post) one draft technical changelog post for Ben to review for dev.to / GitHub Discussions covering the CWS API v2 permission-diff guard and direct Stripe webhook replay protection.

## Measure
- Verified public Whop buyer URL: 1 live URL returning HTTP 200 by Day 1
- Whop Discover search indexing: indexed for at least 3 of 5 target terms by Day 7
- Referral visits (`utm_source=whop_sample`): >= 10 by Day 7
- First use (MIT sample clones / npm installs): >= 5 by Day 7
- Paid conversions (Solo $39 or Team $119): >= 1 by Day 30 (kill/re-position review if 0 sales after 30 days with >= 100 referral views)
