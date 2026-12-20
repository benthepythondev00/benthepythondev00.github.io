# Listing research: Multi-Portal Rental Comps & Yield Kit (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/yphvuz ($99 one-time)
Localized drafts: `i18n-multi-portal-rental-comps-yield-kit/store-listings.json` and `i18n-multi-portal-rental-comps-yield-kit/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the returned results for any term (36 results were returned for the 84-result n8n real estate query, all other queries returned every result).

- rental comps: rank before: not found of 11
- rental comps spreadsheet: rank before: not found of 1
- rental yield: rank before: not found of 21
- rental property spreadsheet: rank before: not found of 35
- rental arbitrage: rank before: not found of 41
- n8n real estate: rank before: not found of 84

## Rivals

Opened live on 2026-12-20:

- [Rental Property Analyzer: Deal, BRRRR, Flip & Airbnb Calculator Spreadsheet (Excel + Google Sheets)](https://axrioproductivity.gumroad.com/l/ahzre): "Know in 5 minutes whether a rental is worth buying."; $19; 1 rating, 5.0 average; leads with 21 tabs, an A to F deal grade, cash flow, cap rate, DSCR, BRRRR, flip and Airbnb scenarios, and sales and rent comps.
- [RADAR Method Rental Arbitrage Deal Analyzer](https://bnbjustin.gumroad.com/l/mzdrlv): "Most rental arbitrage operators lose money on their first deal because they guessed."; $29; 0 ratings; leads with pasted Airbnb comps, low and high ranges, three scenarios and payback verdicts.
- [Real Estate Investor Deal Analyzer OS](https://notion4agencies.gumroad.com/l/ucgsxx): "Real Estate Investor Analyzer OS is a complete operating system designed for real estate investors."; $149; 0 ratings; leads with connected Notion databases for properties, acquisitions, financials, rent roll, expenses, comps and KPIs.
- [Short Term Rental Analyzer](https://cedarandvale.gumroad.com/l/ceqnq): "Evaluate Short-Term Rental Deals in Minutes."; $49; 0 ratings; leads with an Excel cash-flow and break-even nightly rate calculator with financing assumptions.
- [RentFlow: Notion Property Management OS for Landlords](https://tomasvysny.gumroad.com/l/rentflow): "The ultimate solution designed exclusively for landlords."; $15; 1 rating, 5.0 average; leads with a Notion landlord workspace for properties, tenants and payments, not a rent change review workflow.
- [Real Life Monopoly: AirBnB Course](https://reallifemonopoly.gumroad.com/l/buy): "This comprehensive course is designed to teach individuals how to start their own successful Airbnb business."; $199; 11 ratings, 5.0 average; leads with a course on Airbnb and rental arbitrage, not a comp review kit.

## Applied

- Title: localized product titles for the live $99 listing, e.g. German `Multi-Portal-Mietvergleich für n8n (manuelles Kit): 650 Beobachtungen & 10-%-Flags`, Spanish `Revisión de comparables de alquiler multi-portal para n8n (kit manual): 650 observaciones y alertas del 10 %`, French `Revue des comparables locatifs multi-portail pour n8n (kit manuel) : 650 observations et alertes à 10 %`, Brazilian Portuguese `Revisão de comparáveis de aluguel multiportal para n8n (kit manual): 650 observações e alertas de 10%`, Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n rent change review kit at 99 USD one-time, with 650 synthetic observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for median rent, 650 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Riverside two bedrooms 1 from 2,200 USD to 2,640 (+20%) to a flat reading and then 1,980 (-25%), deduplicate syndicated listings and hold bedrooms, area and lease length constant, four built-in observations without credentials, two flags compared with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, START-HERE ZIP first, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing now sells the manual n8n rent change review kit, while the existing English Listingrail guide at https://listingrail.com/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/ still says the Gumroad listing returns only the title and cites Yieldzo, 10xbnb and MonsterOne. The localized drafts follow the live Gumroad purchase facts and limits, link the free MIT starter CLI on GitHub separately, and add per-locale `utm_content` checkout links. The older English guide is not edited because this job is a non-UI worker and that file belongs to an earlier job.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_multi_portal_rental_comps_i18n.py` and `scripts/build_multi_portal_rental_comps_i18n.py --check`.

- Digital download through Gumroad: baseline (6 of 6 rivals); ours: yes, the live $99 listing returns HTTP 200.
- Spreadsheet or Notion template: baseline (4 of 6 rivals: ahzre, ceqnq, irwxo, ucgsxx); ours: yes in the paid pack as described on the live Gumroad listing (review worksheet for spreadsheets or Notion and time budget calculator); copy truth-checked by `tests/test_multi_portal_rental_comps_i18n.py`.
- Short-term rental or Airbnb deal analysis: baseline (4 of 6 rivals: ahzre, ceqnq, mzdrlv, azwso); ours: missing deliberately in the n8n workflow, the paid kit focuses on rent change review and rent-per-square-foot comps; the free MIT starter CLI adds simple short-term yield math from CSV rows.
- Importable n8n workflow JSON: differentiator (0 of 6 rivals mention n8n); ours: yes in the paid pack as described on the live Gumroad listing (inactive workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_multi_portal_rental_comps_i18n.py`.
- 10% rent change flags with two flags checked against an expected CSV and the Riverside example: differentiator (0 of 6 rivals mention a 10% threshold or expected CSV); ours: yes as described on the live Gumroad listing, truth-checked by `tests/test_multi_portal_rental_comps_i18n.py`.
- Syndicated listing dedupe and like-for-like unit holds (bedrooms, area, lease length): differentiator (0 of 6 rivals mention dedupe); ours: yes as described on the live Gumroad listing and implemented in the free MIT starter CLI at https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_multi_portal_rental_comps_i18n.py` and checked by `tests/test_multi_portal_rental_comps_i18n.py`.
- Free MIT starter CLI with a local JSON API: differentiator (0 of 6 Gumroad rivals ship one); ours: yes at https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit (public repo returns HTTP 200; its own tests live in open PR #232 and were not run in this branch).

## AI search (GEO/AEO)

- What is the Multi-portal rental comps review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $99 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow, 650 synthetic observations, expected CSV, review worksheet, time budget calculator, setup guide and START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Riverside two bedrooms 1 example 2,200 USD to 2,640 USD (+20%) to a flat reading and then 1,980 USD (-25%).
- Does the kit scrape rental portals or sync data?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV and map fields.
- Can I deduplicate listings from several portals?: answered by the landing copy and buyer FAQ: the kit deduplicates syndicated listings and holds bedrooms, area and lease length constant; the free starter CLI computes rent-per-square-foot ranges from the same rows.
- Is there a free version?: answered by the starter CLI section and buyer FAQ: the free MIT licensed rental_comps_ops.py CLI and local JSON API on GitHub need Python 3.9 or newer, no account and no API key.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
