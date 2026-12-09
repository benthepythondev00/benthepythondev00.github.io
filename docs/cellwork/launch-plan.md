# Launch week: Cellwork Complete 3-Suite Collection (Gumroad)

Date: 2026-12-08

## Day 1
- The four listing descriptions go live with the 60-day guarantee, the real $97 vs $79 bundle anchor, the sourced competitor comparison and working http calculator links (engine job, this one). No price moves in this change.
- Engine: read all four pages back with `python3 scripts/update_gumroad_listing.py --check` and open each listing to confirm the rendered copy and the price Gumroad shows.
- The three free calculators are pages in this repo now (https://benthepythondev00.github.io/cellwork/calculators/wedding-budget/, /trade-profit/, /debt-snowball/), linked from all four listings. The previous http://cellwork.45-81-7-108.nip.io links answered 502 for every visitor from 2026-12-09, so they were replaced; verify each page returns 200 after deploy.

## Day 2-3
- Engine: re-read Gumroad Discover for "debt snowball spreadsheet" and "excel template bundle"; if a listing appears after the copy change, record its rank in `docs/cellwork/listing-research.md`.
- Draft for Ben: one short post for a bookkeeping or wedding-planning community where self-promotion is allowed, leading with the free calculator and the single suite (draft only, never posted by the engine).
- Engine follow-up: a server-rendered comparison page on benthepythondev00.github.io (Gumroad pages are client-rendered for non-JS AI crawlers), with Product and FAQPage schema, linking to the four Gumroad checkouts.

## Day 4-7
- Engine: read day-7 sales from the Gumroad sales API, split by listing (collection, wedding, bookkeeping, debt).
- Engine follow-up: the Good/Better/Best ladder job (single suites $9.99, collection $19.99, $49 Commercial License). It moves prices more than the 15% the standing permission allows and adds a tier, so it needs its own approved job; the frame and evidence from this job carry over.
- Engine follow-up: cross-list the four listings on Etsy and Whop (new listing decisions, separate job).

## Measure
- Baseline now: 0 paid Cellwork orders at $79 / $39 / $29 / $29.
- Day 7: listing views per product from Gumroad analytics, plus any paid order. If 0 views, the problem is distribution, not copy.
- Day 30: at least 1 paid Cellwork order across the four listings before any further copy or price work; if 0 with 50+ views, the ladder job is the next step, not another copy edit.
- After the ladder job ships: AOV target $24 (between the $19.99 personal collection and the $29.66 mix when one in three buyers takes the $49 license), commercial share target 10% of Cellwork orders.
