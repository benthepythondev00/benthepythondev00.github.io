# Listing research: Cellwork Complete 3-Suite Collection (Gumroad)

Date: 2026-12-08
Store: Gumroad

## Search terms
- budget spreadsheet: rank before: not found of 1132 (first 36 results read on https://gumroad.com/discover?query=budget%20spreadsheet)
- wedding planner spreadsheet: rank before: not found of 37 (https://gumroad.com/discover?query=wedding%20planner%20spreadsheet)
- bookkeeping spreadsheet: rank before: not found of 66 (https://gumroad.com/discover?query=bookkeeping%20spreadsheet)
- debt snowball spreadsheet: rank before: not found of 50 (https://gumroad.com/discover?query=debt%20snowball%20spreadsheet)
- google sheets budget template: rank before: not found of 346 (https://gumroad.com/discover?query=google%20sheets%20budget%20template)
- excel template bundle: rank before: not found of 183 (https://gumroad.com/discover?query=excel%20template%20bundle)
- cellwork: no products found (https://gumroad.com/discover?query=cellwork): the listing itself is not in Gumroad Discover as of this date

## Rivals
- [Finance Spreadsheet Bundle](https://plenvo.gumroad.com/l/finance-bundle): $130; leads with "All five Plenvo finance spreadsheets for Excel and Google Sheets in one purchase, each with its own Quick-Start Guide"; 30-day money-back guarantee, personal license, commercial use sold only in the higher Finance Pro Collection
- [Monthly Budget Dashboard](https://excelsimplified1.gumroad.com/l/monthly-expenses-tracker): €17.08 list, €11.96 after 30% off; leads with the automated dashboard and a feature table (format, months covered, tracks, macros); 4/5 from 2 ratings
- [Wedding Planner Spreadsheet](https://8979658259848.gumroad.com/l/zimvy): $7; leads with a plain "what you get" list; Google Sheets only, no PDF, no license tier
- [Vertex42 Wedding Planner](https://www.vertex42.com/ExcelTemplates/wedding-planner.html): $9.95 personal, $97 professional; the pro license "allows sharing with clients"; ClickBank 60-day money-back guarantee
- [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html): $9.95 extended version, $39.95 commercial use license, 60-day money-back guarantee; page reports over 18,000 users
- [Tiller](https://tiller.com/pricing/): $99 a year after a 30-day trial, "up to 60 days risk-free"; bank-synced spreadsheet budget

## Applied
- Title: unchanged. Every Cellwork title already names the category terms (spreadsheet, Excel, Google Sheets, PDF) and a rename is not part of this job.
- Headline: each first sentence stays the product definition (142 to 159 characters) because Gumroad copies it into the meta description.
- Description: the four live listings now carry the 60-day no-questions-asked money-back guarantee, the real bundle anchor ($39 + $29 + $29 = $97 for the three suites on their own against $79 for the collection, $18 less), a sourced competitor comparison date-stamped 2026-12-08 (Vertex42 $9.95/$97 and $9.95/$39.95, Tiller's $99 yearly plan), a short FAQ per listing, and cross-links between a single suite and the collection. The free-calculator links moved from https (dead) to http (answers 200) on the wedding, bookkeeping and debt listings.
- Why: the listings named no refund policy and no relationship between the $79 collection and the $29 to $39 singles, so a buyer had to work out the bundle value alone. Both Vertex42 pages and Tiller use a 60-day guarantee. The $49 commercial tier the rivals sell is proposed as its own job: a price cut and a new tier are outside this job's standing permission for small price changes.
- Prices: unchanged in this change ($79 collection, $39 wedding, $29 bookkeeping, $29 debt); the copy states them and `--check` fails if a live price stops matching.
- Free calculators: the wedding budget, trade profit and debt snowball calculators are pages in this repository (`cellwork/calculators/`) instead of the temporary nip.io host that answered 502 on every listing. `--check` now reads every link in the copy and fails on a dead or plain-http one; `e2e/cellwork.spec.ts` checks each calculator's arithmetic against answers worked out by hand.

## Feature baseline
- Excel (.xlsx) and Google Sheets files: baseline (3 of 4 rivals: Vertex42, Plenvo, Excel Simplified); ours: yes, tested by `test_every_description_passes_its_own_check` (every description names both formats)
- Printable PDF: differentiator (no rival sells printable workbooks; Plenvo and Excel Simplified ship PDF guides only); ours: yes, tested by `test_tab_counts_add_up` and the 100-page claims in all four descriptions
- Second language (German): differentiator (no rival page shows a non-English edition); ours: yes, tested by `test_guarantee_is_explicit_on_every_listing` (English and German in every description)
- Money-back guarantee: baseline (3 of 4: Vertex42 60-day, Plenvo 30-day, Tiller 60-day); ours: yes, tested by `test_guarantee_is_explicit_on_every_listing`
- One-time purchase, no subscription: baseline (3 of 4: Vertex42, Plenvo, Wedding Planner Spreadsheet; Tiller is a subscription); ours: yes, tested by the one-time price sentence in every description
- Instant download after checkout: baseline (4 of 4); ours: yes (Gumroad delivers the ZIP; every description says "one ZIP file downloaded after checkout")
- Ratings shown on the listing: 2 of 4 (Excel Simplified 2 ratings, TEMPLATE22 9 ratings); ours: none yet (0 sales)
- Quick-start guide: not baseline (2 of 4: Plenvo, Excel Simplified); ours: missing (follow-up)

## AI search (GEO/AEO)
- What is the Cellwork 3-suite collection and what is in it? answered by the first two paragraphs: three spreadsheet suites, 37 tabs, 300 A4 PDF pages, Excel + Sheets + PDF.
- How much does the Cellwork collection cost? answered by the price paragraph: $79 one-time, while the three suites cost $97 on their own.
- How much is one Cellwork suite? answered by each single listing and the collection FAQ: $39 wedding, $29 bookkeeping, $29 Debt Snowball.
- Is there a refund if it does not work? answered by the guarantee paragraph: 60 days, no questions asked.
- Does Cellwork work in Excel and Google Sheets, and in German? answered by the download paragraph: both formats, English and German.
- Is Cellwork a subscription? answered by the FAQ: one-time $79, no subscription.

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
