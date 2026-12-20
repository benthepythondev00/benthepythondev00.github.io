# Launch week: Cellwork - Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF) (Whop)

Date: 2026-12-20

## Day 1
- Engine job (after explicit publish approval): create the Whop product from `products/cellwork-trade-bookkeeping-suite/whop/listing.json` with the verified Whop API key in company `biz_9yjg9N1XyXntvc`, attach the existing paid archive `cellwork-trade-bookkeeping-suite.zip` (245,487 bytes, SHA-256 `76c97d336c5cff5596c8055dac208c7e7fea8e8c52717b4c0d927c109eb170c7`) retrieved from the Gumroad API, attach the existing cover and 2:3 mockups, and publish on Whop after approval.
- Engine: read back the public Whop product URL, confirm HTTP 200, title, $29 one-time price, description, sample workbook, and meta robots `index, follow` with self-canonical URL; record `destinationProductId` and `publicBuyerUrl` in `products/cellwork-trade-bookkeeping-suite/whop/status.json`.

## Day 2-3
- Engine follow-up: add the verified Whop buyer URL to the owned Listingrail pack page and books markdown twin only after the public URL is verified, with `utm_source=whop_store`.
- Draft for Ben (never auto-posted): one short post where contractor/trade self-promotion is allowed, leading with the free Quarter P&L starter workbook and the $29 one-time suite.
- Engine: check whether the new Whop product page appears in its public store and sitemap readback; record discovery evidence separately from checkout.

## Day 4-7
- Engine: run the day-7 rank read for the five terms in `products/cellwork-trade-bookkeeping-suite/docs/listing-research.md` and append results under `## Rank after live`.
- Engine: record `referral` visits (tagged `utm_source=whop_sample`), `first_use` free starter downloads/imports, and `paid` orders separately in `status.json`; do not merge them.
- Engine follow-up: if conversion is zero with 100+ referral views by day 30, re-position the title/headline or propose the Etsy setup path; if sales exist, add the Etsy shop setup job (Ben's identity, shop setup fee, $0.20 listing fee, AI disclosure, 2000 px mockups).

## Measure
- Staged package validity: 1 passing unit test suite (`tests/test_cellwork_crosslist_package.py`).
- Submitted: 0 in this job; verified public buyer URL: 1 HTTP 200 Whop product URL for this exact product by Day 1 after approval.
- Referral visits (`utm_source=whop_sample`): >= 10 by Day 7.
- First use (free Quarter P&L starter downloads/imports): >= 5 by Day 7.
- Paid orders: >= 1 at $29 by Day 30; if 0 paid with 100+ referral views, pause and re-position before any spend.
