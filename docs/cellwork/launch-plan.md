# Launch week: Cellwork Complete 3-Suite Collection (Gumroad)

Date: 2026-12-08

## Day 1
- The listing goes live with the new ladder: bundle $19.99 (Personal Use default), Commercial License $49.00 variant, single Debt Snowball suite $9.99, 60-day guarantee in both descriptions (engine job, this one).
- The two free calculators keep answering on http (wedding-budget and debt-snowball) and are linked from the descriptions; verify both return 200 after the write.
- Engine: read the live pages back (prices, License menu, guarantee) and run `python3 scripts/update_gumroad_listing.py --check`.

## Day 2-3
- Engine: re-read Gumroad Discover for "debt snowball spreadsheet" and "excel template bundle"; if the listing appears after the price change, record its rank in `docs/cellwork/listing-research.md`.
- Draft for Ben: one short post for a bookkeeping or wedding-planning community where self-promotion is allowed, using the $9.99 single suite as the entry point (draft only, never posted by the engine).
- Engine follow-up: a server-rendered comparison page on benthepythondev00.github.io (the Gumroad page is client-rendered for non-JS AI crawlers), with Product and FAQPage schema, linking to the Gumroad checkout.

## Day 4-7
- Engine: read day-7 sales from the Gumroad sales API and split them by product and by License variant (Personal Use vs Commercial License).
- Engine follow-up: cross-list the three suites on Etsy and Whop (new listing decisions, separate job).
- Engine follow-up: build the two missing single-suite listings (Wedding, Bookkeeping) at $9.99 so the ladder's Good rung exists for every suite; this also makes the "three suites separately" comparison real.

## Measure
- AOV (all Cellwork sales): target $24.00 by day 30 (between the $19.99 personal bundle and the $29.66 mix when one in three buyers takes the $49 license)
- Share of Commercial License purchases: target 10% of Cellwork orders by day 30
- Bundle vs single share: target at least 2 of 3 orders on the collection
- Day-7 read: at least 1 paid Cellwork order at the new prices; if 0, check listing views before touching the price again
- Kill rule: day 30 with fewer than 2 paid Cellwork orders at the new prices means the price was not the blocker; revert the bundle to $79 and keep the $49 Commercial License, then put the next session into distribution (AEO page, Etsy/Whop cross-list)
