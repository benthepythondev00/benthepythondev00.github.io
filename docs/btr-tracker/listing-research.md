# Listing research: US Build-to-Rent (BTR) Community Concession & Lease-Up Tracker (Google / AI search)

Date: 2026-12-17
Store: Owned web (benthepythondev00.github.io/btr-tracker/ + Stripe Managed Feeds / Listingrail API)

## Search terms
- phoenix build to rent concessions 2026: rank before: not found of 20
- dallas btr community lease up specials: rank before: not found of 20
- atlanta build to rent asking rent csv: rank before: not found of 20
- charlotte build to rent weeks free: rank before: not found of 20
- tampa btr market tracker: rank before: not found of 20
- yardi matrix btr alternative: rank before: not found of 20

## Rivals
- [Yardi Matrix](https://www.yardimatrix.com/): Institutional SFR/BTR database covering 461,661 SFR units across 3,063 BTR communities; sales-gated ("Get in touch" / "Buy now", no transparent public BTR tier sheet); monthly cadence lags weekly lease-up concession swings.
- [Zonda](https://zondahome.com/): Zonda Enterprise Build-to-Rent platform for homebuilders, developers, and banks; fully demo-gated ("Book a Demo" / "Contact Sales") with no self-serve pricing or public CSV preview.
- [HelloData](https://www.hellodata.ai/pricing): Automated multifamily and BTR rent comps; $300/month per user Standard plan (capped at 5 saved market surveys per user; email scheduling, market analytics, financial analysis, query builder, and rent-roll parser sold as add-ons) and custom per-unit Portfolio plans.
- [ApartmentIQ](https://www.apartmentiq.io/): Daily multifamily market data across 40M units; fully demo-gated ("Request a Demo") with no public pricing and conventional-multifamily focus.
- [RentCast](https://www.rentcast.io/api): Transparent self-serve property & rent AVM API ($0 Developer 50 calls, $74/mo Foundation 1,000 calls, $199/mo Growth 5,000 calls, $449/mo Scale 25,000 calls; app $12/mo billed annually); covers scattered single-family homes and ZIP averages with zero move-in concession parsing or institutional BTR community tagging.

## Applied
- Title: US Build-to-Rent (BTR) Community Concession & Lease-Up Tracker (5 Sunbelt Metros)
- Headline: Weekly institutional Build-to-Rent move-in concessions, 2BR-4BR asking vs. net-effective rents, and lease-up burn rates across Phoenix, Dallas, Atlanta, Charlotte, and Tampa.
- Description: Static SSR weekly benchmark built from a verified institutional BTR Community Registry (150-250 communities across Phoenix, Dallas, Atlanta, Charlotte, and Tampa), zero-login 25-row Excel-ready CSV samples per metro, interactive Lease-Up Concession & DSCR Impact Calculator, honest comparison vs. Yardi Matrix SFR/BTR, Zonda BTR, HelloData, and RentCast, and flat team-wide weekly Managed Feed plans ($199/$499/$999/mo, 2 months free annual prepaid).
- Why: BTR developers, acquisitions desks, and CRE construction lenders face 6-12 weeks free lease-up pressure across Sunbelt BTR corridors, yet direct BTR databases (Yardi Matrix, Zonda) hide pricing behind enterprise demos and lag monthly, while multifamily tools (HelloData) tax $300/user/mo and SFR APIs (RentCast) omit concession parsing completely.

## Feature baseline
- Institutional BTR community-level asking rent & floor-plan tracking (2BR-4BR): baseline (4 of 5 rivals); ours: yes, tested by `tests/test_btr_tracker.py` and `e2e/flows-btr-tracker.spec.ts`
- Move-in concession & net-effective rent calculation: baseline (3 of 5 rivals); ours: yes, tested by `tests/test_btr_tracker.py`, `tests/btr_dscr_calc.test.mjs`, and `e2e/flows-btr-tracker.spec.ts`
- Operator/Brand & Property Format (Detached Cottage / Single-Family / Townhome) segmentation: baseline (3 of 5 rivals); ours: yes, tested by `tests/test_btr_tracker.py` and `e2e/flows-btr-tracker.spec.ts`
- Excel-ready CSV export per metro: baseline (3 of 5 rivals); ours: yes, zero-login 25-row CSVs tested by `tests/test_btr_tracker.py` and `e2e/flows-btr-tracker.spec.ts`
- Verified institutional BTR Community Registry (never blind outer-ring suburban ZIP queries): differentiator (vs scattered SFR APIs); ours: yes, tested by `tests/test_btr_tracker.py`
- Consecutive weeks-in-concession tracking + Week-2+ diffs (`increased_special`, `dropped_special`, `new_lease_up`): differentiator (vs monthly Yardi/ALN lag); ours: yes, tested by `tests/test_btr_tracker.py`
- Interactive Lease-Up Concession & DSCR Impact Calculator (models NOI drag, stabilized vs. Year-1 DSCR, and debt-sizing breach threshold): differentiator (none of the 5 rivals offer a zero-login lender DSCR stress tool); ours: yes, tested by `tests/btr_dscr_calc.test.mjs` and `e2e/flows-btr-tracker.spec.ts`
- Zero-login 25-row CSV sample + flat transparent Stripe pricing ($199/$499/$999/mo, 2 months free annual, zero seat fees): differentiator (vs Yardi/Zonda demo walls & HelloData $300/user/mo); ours: yes, tested by `e2e/flows-btr-tracker.spec.ts`

## AI search (GEO/AEO)
- Which US Build-to-Rent metros have the heaviest move-in concessions right now?: answered by the 130-170 word front-loaded hub GEO summary and sortable 5-metro comparison table.
- How do move-in concessions affect Build-to-Rent net-effective rent and lender DSCR during lease-up?: answered by the interactive Lease-Up Concession & DSCR Impact Calculator, method section, and visible FAQ on every page.
- What is the difference between BTR Tracker, Yardi Matrix SFR/BTR, Zonda BTR, HelloData, and RentCast?: answered by the honest 5-way comparison table (pricing, cadence, BTR tagging, concession parsing, CSV sample access) on the hub and metro pages.
- Where can I download a free Build-to-Rent rent and concession CSV for Phoenix, Dallas, Atlanta, Charlotte, or Tampa?: answered by the zero-login 25-row CSV links in each metro summary, sample table, and FAQ.
- Are BTR Tracker concession figures pooled from private landlord rent rolls?: answered explicitly in the method statement and FAQ (publicly advertised asking rents and move-in specials only; zero private rent-roll pooling and zero algorithmic rent-setting advice).

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
