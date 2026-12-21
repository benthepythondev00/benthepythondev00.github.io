# Listing research: Cellwork Debt Snowball & Annual Family Finance Suite (books / Gumroad live, Whop and Etsy cross-list candidates)

Date: 2026-12-21
Store: books (Gumroad live; cross-list research)

Canonical Gumroad record: `docs/cellwork-debt-snowball/marketplace-eligibility.md`. No public listing text was changed in this research-only job.

## Search terms
- debt snowball spreadsheet: rank before: not found of 53 (Gumroad Discover on 2026-12-21)
- debt payoff spreadsheet: rank before: not found of 78 (Gumroad Discover on 2026-12-21)
- debt snowball: rank before: not found of 162 (Gumroad Discover on 2026-12-21)
- family budget spreadsheet: rank before: not found of 59 (Gumroad Discover on 2026-12-21)
- excel budget spreadsheet: rank before: not found of 721 (Gumroad Discover on 2026-12-21)
- budget spreadsheet: rank before: not found of 1156 (Gumroad Discover on 2026-12-21)
- cellwork: no products found (Gumroad Discover on 2026-12-21)
- Whop catalog: not listed yet; public queries "debt snowball", "debt payoff spreadsheet", "family budget spreadsheet" and "budget spreadsheet" each returned 20 results with a next page on 2026-12-21, and "cellwork" returned 0

## Rivals
- [Plenvo Finance Spreadsheet Bundle](https://plenvo.gumroad.com/l/finance-bundle): $130; leads with five finance spreadsheets for Excel and Google Sheets, each with a Quick-Start Guide and a 30-day refund policy; debt tracker covers up to 10 debts over 360 months.
- [Pawfect Plan Debt Payoff Tracker](https://pawfectplan.gumroad.com/l/PurpleDebtSnowball): $8; leads with a gamified Google Sheets debt snowball tracker for up to 35 debts, 5.0 from 8 ratings, 335 sales.
- [Living Richly on a Budget Debt Snowball Calculator](https://livingrichly.gumroad.com/l/debt-snowball-calculator): $17; leads with a Google Sheets debt snowball calculator and walkthrough video; all sales final, no refunds; 45 sales, 1 rating at 5.0.
- [Sheets and Notions Debt Free Date Calculator](https://sheetsandnotions.gumroad.com/l/privatedebtfree): $27; leads with a debt-free date calculator for up to 10 debts, snowball vs avalanche comparison, payday breakdown and a printable 100-Box Debt Payoff Tracker; no bank login, one-time purchase.
- [Excel Simplified Monthly Budget Dashboard](https://excelsimplified1.gumroad.com/l/monthly-expenses-tracker): $13.99; leads with an automated Excel and Google Sheets monthly budget dashboard, 3.7 from 3 ratings.
- [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html): $9.95 Extended and $39.95 commercial; leads with a free 10-creditor calculator with over 1.4 million downloads and over 18,000 paid users, 60-day guarantee.
- [Tiller](https://tiller.com/pricing/): $99/year after a 30-day trial; leads with bank-synced Excel and Google Sheets budgets, 4.8 across 131,000+ installations, up to 60 days risk-free.
- [Undebt.it](https://undebt.it/pricing-features-reviews.php): Free $0; Undebt.it+ $10/year; leads with a web-based debt payoff planner and manual entry with no direct bank connection.

## Applied
- Title: unchanged on Gumroad; live title is "Cellwork - Debt Snowball & Annual Family Finance Suite (Excel + Google Sheets + PDF)" (live page uses a dash character). A planned Whop title should stay factual and carry no external checkout link.
- Headline: unchanged; live first sentence is "The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget planning spreadsheet for Microsoft Excel, Google Sheets and printable PDF."
- Description: unchanged; live copy names 12 linked tabs, up to 25 debts with automatic rollover, avalanche comparison, 12-month cash flow, sinking funds, net worth, emergency fund, 100-page A4 PDF, English and German, $29 one-time, the $79 three-suite collection ($18 less than $97 separately), the 60-day guarantee and the free browser calculator link.
- Why: this job is research only. The live Gumroad copy already names the formats, tabs, price, guarantee and free calculator, and the Listingrail SSR page and books markdown twin answer buyer and AI-search questions. Any new Whop or Etsy copy needs its own listing research and approval before publishing; Whop has no duplicate Cellwork listing, while Etsy is blocked on shop OAuth, the $0.20 listing fee and the one-time shop set-up fee.

## Feature baseline
- One-time purchase, no subscription: baseline (5 of 5 Gumroad rivals: Plenvo, Pawfect Plan, Living Richly, Sheets and Notions, Excel Simplified); ours: yes, tested by `tests/test_cellwork_debt_snowball_research.py::test_identity_price_and_bundle_math`.
- Instant digital download and automatic payoff calculation: baseline (5 of 5 Gumroad rivals); ours: yes, tested by `tests/test_cellwork_debt_snowball_research.py::test_live_file_audit_and_tabs` (12 tabs, 406 formula tags per workbook, 36-entry ZIP) and existing `tests/test_cellwork_debt_snowball_page.py`.
- Google Sheets support: baseline (4 of 5 Gumroad rivals: Plenvo, Pawfect Plan, Living Richly, Excel Simplified); ours: yes, tested by `test_live_file_audit_and_tabs` (Google Sheets workbook byte-identical to Excel plus 12 CSV tab files per language and an import guide).
- Quick-start or setup guide: baseline (5 of 5 Gumroad rivals: Plenvo Quick-Start Guides, Pawfect Plan READ ME, Living Richly walkthrough video, Sheets and Notions START_HERE guide, Excel Simplified Quick-Start Guide); ours: yes, tested by `test_live_file_audit_and_tabs` (Import Guide tab, `GOOGLE_SHEETS_IMPORT_GUIDE.md` and PDF quick-start pages).
- No bank login required, manual entry: baseline (5 of 5; Sheets and Notions states no bank login or Plaid, Living Richly says local Google Sheets, others are downloadable local files); ours: yes, tested by the workbook audit (no external links or external workbook parts).
- Excel .xlsx support: present on 2 of 5 Gumroad rivals (Plenvo, Excel Simplified); ours: yes, tested by `test_live_file_audit_and_tabs` (2 unique Excel workbooks, EN and DE).
- Printable PDF workbook: differentiator (no rival sells a 100-page printable A4 workbook; Plenvo, Sheets and Notions and Excel Simplified ship guides or a 100-box tracker only); ours: yes, tested by `test_live_file_audit_and_tabs` (2 PDFs, 100 pages each, A4).
- Money-back guarantee: differentiator (only Plenvo offers 30-day; Living Richly says no refunds; others show none); ours: yes, 60-day guarantee, tested by `test_identity_price_and_bundle_math` and existing `tests/test_update_gumroad_listing.py`.
- English and German editions: differentiator (no rival page shows a German edition); ours: yes, tested by `test_live_file_audit_and_tabs`.
- Free 5-creditor starter sheet and browser calculator: differentiator (no rival offers a free downloadable starter); ours: yes, tested by `test_repo_starter_matches_live_sha_and_listing` and existing `tests/test_cellwork_debt_snowball_page.py`.

## AI search (GEO/AEO)
- What is the Cellwork Debt Snowball & Annual Family Finance Suite and what is in it?: answered by the books markdown twin and Listingrail page: 12 linked tabs covering debt inventory, snowball schedule, avalanche comparison, 12-month cash flow, sinking funds, net worth and emergency fund.
- How much does the Cellwork Debt Snowball suite cost?: answered by the live price paragraph: $29 one-time; the three-suite collection is $79 and the three suites cost $97 separately.
- How many debts can the spreadsheet model?: answered by the debt inventory tab and listing copy: up to 25 debts with automatic monthly roll-over and interest saved.
- Does it work in Excel, Google Sheets and German?: answered by the download paragraph and file audit: Excel .xlsx, Google Sheets import files and 100-page A4 PDF in English and German in one ZIP.
- Is there a free version to try first?: answered by the Listingrail starter link and browser calculator: a free 5-creditor starter .xlsx and an interactive debt snowball calculator.
- Is it a subscription and what if it does not work?: answered by the price and guarantee paragraphs: one-time $29 purchase, 60-day money-back guarantee, no subscription.

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
