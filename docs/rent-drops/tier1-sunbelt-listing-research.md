# Listing research: Sunbelt Tier-1 Submarket & ZIP Concession Wave (Google / AI search)

Date: 2026-12-23
Store: Google Search and AI answer engines (ChatGPT, Perplexity, Google AI Overviews). Static SSR directory nested under `benthepythondev00.github.io/rent-drops/<metro>/<zip-slug>/`.

## Search terms
- austin 78701 downtown apartment concessions: rank before: not found of 10 (Tier-1 pages not live yet; results led by leasing sites and local news)
- phoenix 85004 apartment move-in specials: rank before: not found of 10
- denver 80203 capitol hill net effective rent: rank before: not found of 10
- dallas 75287 rent concessions csv: rank before: not found of 10
- atlanta 30318 apartment specials by zip: rank before: not found of 10

## Rivals
- [HelloData.ai](https://www.hellodata.ai/pricing): Standard $300/month per user, Portfolio per-unit quote; leads with automated market surveys, unit-level rents and concessions behind a demo/login wall; page claims 38,000+ multifamily professionals.
- [ApartmentIQ](https://www.apartmentiq.io/): custom enterprise quote, "Request a Demo"; leads with daily data on 40M+ units, 1,500+ PMCs, market surveys and AI revenue management (no public price list).
- [RentCast API](https://www.rentcast.io/api): $0 (50 reqs/mo), $74/mo (1,000), $199/mo (5,000), $449/mo (25,000) plus overages; leads with 150M+ property records and zip-level market trends, without move-in concession parsing.
- [Rentometer](https://www.rentometer.com/): $59-$199/year; leads with an interactive address lookup requiring email login and asking rents only (zero concessions).

## Applied
- Title: `<Submarket> (<ZIP>) <City> rent concessions (<snapshot date>)` (15-70 chars, unique per page).
- Headline: `<Submarket> (<ZIP>) rent concessions`.
- Description: exact-ZIP concession share and percentage-point spread vs parent metro, 1BR/2BR asking vs net-effective medians, zero-login 25-row Excel-ready CSV, and burn-off calculator.
- Why: free rivals ignore move-in concessions, while paid multifamily suites lock ZIP comps behind $300/user/mo seats or annual enterprise quotes. Leading with exact-ZIP Submarket-vs-Metro spreads and instant 25-row Excel-ready CSVs removes trial friction and feeds weekly managed feeds and the Listingrail API.

## Feature baseline
- Exact-ZIP asking rent & bedroom breakdown: baseline (4 of 4 rivals); ours: yes, Studio-3BR medians (n>=20, co-living filtered), tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`
- Move-in concession tracking & net-effective rent: baseline (2 of 4: HelloData, ApartmentIQ; RentCast has no concession input); ours: yes, strict-regex parsed weeks/months/$-off/look-and-lease, tested by `tests/test_rent_drops.py` and `tests/test_fetch_sunbelt_zips.py`
- Submarket-vs-Metro concession & rent spread: differentiator (none free at exact-ZIP level); ours: yes, exact percentage-point & dollar spreads vs parent metro, tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`
- Zero-login 25-row Excel-ready ZIP CSV sample: differentiator (none of the rivals); ours: yes, sanitized `[p-raw]` CSVs, tested by `tests/test_fetch_sunbelt_zips.py`
- Underwriting GPR Concession Burn-Off Calculator: differentiator (none); ours: yes, unit-scaled GPR drag + Year-2 renewal jump, tested by `tests/rent_drops_calc.test.mjs` and `tests/test_build_rent_drops.py`
- Explicit 2-ZIP cluster boundaries (zero silent ZIP blending): differentiator; ours: yes, 10 Tier-1 clusters explicitly labeled with per-ZIP counts, tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`
- Week-4 30-day asking-rent cuts: differentiator (HelloData); ours: strictly locked (`count: null`) until 4 distinct ISO weeks exist, tested by `tests/test_fetch_sunbelt_zips.py` and `tests/test_rent_drops.py`

## AI search (GEO/AEO)
- "What share of apartments in Downtown/Midtown Phoenix (85003 + 85004) offer move-in concessions?": answered in the front-loaded summary and visible FAQ (93 exact-ZIP properties, 40.9% verified share, 10.0 median weeks free, -20.7 pp vs Phoenix metro).
- "What is the 1BR net-effective rent in Denver 80203 Capitol Hill?": answered in the bedroom table and FAQ ($1,722.50/mo asking, $1,475.67/mo net-effective, n=174 floor plans).
- "Why does Downtown/Midtown Phoenix combine ZIPs 85003 + 85004?": answered in the explicit 2-ZIP cluster callout and FAQ (35 + 58 exact properties clearing the 60-property floor).
- "Where can I download Austin 78701 apartment rent comps as an Excel CSV without logging in?": answered in the sample section and FAQ (25-row sanitized CSV, zero login; weekly feeds).

## Rank after live
(day 7 and day 30 reads are appended here by the engine after Tier-1 pages are built and indexed)
