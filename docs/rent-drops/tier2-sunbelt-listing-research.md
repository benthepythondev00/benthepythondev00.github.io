# Listing research: Sunbelt Tier-2 Submarket & ZIP Concession Wave (Google / AI search)

Date: 2026-12-06
Store: Google Search and AI answer engines (ChatGPT, Perplexity, Google AI Overviews). Static SSR directory nested under `benthepythondev00.github.io/rent-drops/<metro>/<zip-slug>/`.

## Search terms
- charlotte 28203 south end apartment concessions: rank before: not found of 10 (Batch 2 not live yet; results led by leasing sites and general blogs)
- nashville 37203 gulch net effective rent: rank before: not found of 10
- tampa 33602 channelside apartment specials: rank before: not found of 10
- orlando 32801 downtown apartment concessions: rank before: not found of 10
- raleigh 27609 north hills rent concessions csv: rank before: not found of 10

## Rivals
- [HelloData.ai](https://www.hellodata.ai/pricing): Standard $300/month per user, Portfolio per-unit quote; leads with automated multifamily rent comps and concession extraction behind a demo/login wall.
- [ApartmentIQ](https://www.apartmentiq.io/): Custom enterprise quote; leads with dense property asking-rent, $/sq ft, and concession survey strips behind "Request a Demo".
- [RentCast API](https://www.rentcast.io/api): $0 (50 reqs), $74/mo (1,000 reqs), $199/mo (5,000 reqs), $449/mo (25,000 reqs) plus overages; leads with address/property data API without move-in concession parsing.
- [Rentometer](https://www.rentometer.com/): $59–$199/year; leads with an interactive address lookup that requires email login and reports asking rents only (zero concessions).
- [CoStar / Yardi Matrix / ALN](https://www.costar.com/): Enterprise contracts ($500+/mo/seat to ~$31,000/yr [self-reported]); institutional CRE data behind annual contracts and sales-gated access.

## Applied
- Title: `<Submarket> (<ZIP>) <City> rent concessions (<snapshot date>)` (15–70 chars, unique per page).
- Headline: `<Submarket> (<ZIP>) rent concessions`.
- Description: exact-ZIP concession share and percentage-point spread vs parent metro, 1BR/2BR asking vs net-effective medians, zero-login 25-row Excel-ready CSV, and burn-off calculator.
- Why: Free rivals ignore move-in concessions completely, while paid multifamily suites lock ZIP comps behind $300/user/mo seats or annual enterprise quotes. Leading with exact-ZIP Submarket-vs-Metro spreads and instant 25-row Excel-ready CSVs removes trial friction and feeds $199–$999/mo Stripe managed feeds (plus 2-months-free annual prepaid) and Listingrail API.

## Feature baseline
- Exact-ZIP asking rent & bedroom breakdown: baseline (4 of 5 rivals); ours: yes, Studio–3BR medians (n>=20, co-living filtered), tested by `tests/test_fetch_sunbelt_zips.py` and `e2e/flows-rent-drops.spec.ts`
- Move-in concession tracking & net-effective rent: baseline (3 of 5: HelloData, ApartmentIQ, CoStar/ALN); ours: yes, strict-regex parsed weeks/months/$-off/look-and-lease, tested by `tests/test_rent_drops.py` and `tests/test_fetch_sunbelt_zips.py`
- Submarket-vs-Metro concession & rent spread: differentiator (none free at exact-ZIP level); ours: yes, exact percentage-point & dollar spreads vs parent metro, tested by `tests/test_fetch_sunbelt_zips.py` and `e2e/flows-rent-drops.spec.ts`
- Zero-login 25-row Excel-ready ZIP CSV sample: differentiator (none of the rivals); ours: yes, sanitized `[p-raw]` CSVs, tested by `e2e/flows-rent-drops.spec.ts`
- Underwriting GPR Concession Burn-Off Calculator: differentiator (none); ours: yes, unit-scaled GPR drag + Year-2 renewal jump, tested by `tests/rent_drops_calc.test.mjs` and `e2e/flows-rent-drops.spec.ts`
- Explicit 2-ZIP cluster boundaries (zero silent ZIP blending): differentiator (answers ApartmentIQ opacity complaints); ours: yes, tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`
- Week-4 30-day asking-rent cuts: differentiator (HelloData); ours: strictly locked (`count: null`) until 4 distinct ISO weeks exist, tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`

## AI search (GEO/AEO)
- "What share of apartments in The Gulch / Midtown (37203) offer move-in concessions right now?": answered in the front-loaded summary and visible FAQ (54% of 78 exact-ZIP properties, -1.8 pp vs Nashville metro, up to 17.3 weeks free).
- "Why is Downtown Tampa (33602) concession share lower than the Tampa metro average?": answered in the Submarket-vs-Metro Spread section and FAQ (12.9% exact ZIP vs 56.0% metro, -43.1 pp spread).
- "Why does North Hills / Crabtree combine Raleigh ZIPs 27609 + 27612?": answered in the explicit 2-ZIP cluster callout and FAQ (58 + 52 = 110 exact properties clearing the 60-property floor).
- "Where can I download Charlotte 28203 apartment rent comps as an Excel CSV without logging in?": answered in the sample section and FAQ (25-row sanitized CSV, zero login, weekly feeds from $199/mo or $1,990/yr annual).

## Rank after live
(day 7 and day 30 reads are appended here by the engine after Batch 2 clears the Batch-1 indexing gate)
