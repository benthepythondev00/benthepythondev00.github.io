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
- Title: unchanged. "Cellwork — Complete Cellwork 3-Suite Collection (Excel + Google Sheets + PDF)" already names the category terms (spreadsheet, Excel, Google Sheets, PDF) and a rename is not part of this job.
- Headline: the first sentence stays the product definition (142 characters) because Gumroad copies it into the meta description. The price moved out of the first sentence into its own paragraph.
- Description: added the Good/Better/Best ladder in prose ($9.99 single suite, $19.99 collection, $49.00 Commercial License), the explicit 60-day money-back guarantee, and a sourced comparison (Vertex42 $9.95/$97 and $9.95/$39.95, Tiller $99/year, date-stamped). The single-suite listing now cross-sells the collection and the license, and its free-calculator link moved from https (dead) to http (answers 200).
- Why: the $79 collection had 0 sales and no competitor entry point above $9.95 for a single suite; Vertex42 proves the two-tier personal/commercial split at $9.95 and $39.95 to $97, and both Vertex42 pages plus Tiller use a 60-day guarantee. The copy claims no saving against three single-suite listings because only one of the three suites is listed alone.

## Feature baseline
- Excel (.xlsx) and Google Sheets files: baseline (3 of 4 rivals: Vertex42, Plenvo, Excel Simplified); ours: yes, tested by `test_bundle_text_passes_its_own_check` (requires "Microsoft Excel" and "Google Sheets" in the live description)
- Instant download after checkout: baseline (4 of 4); ours: yes (Gumroad delivers the ZIP; the description says "one ZIP file downloaded after checkout")
- One-time purchase, no subscription: baseline (3 of 4: Vertex42, Plenvo, Wedding Planner Spreadsheet; Tiller is a subscription); ours: yes, tested by the description check (requires "no subscription")
- Money-back guarantee: baseline (3 of 4: Vertex42 60-day, Plenvo 30-day, Tiller 60-day); ours: yes, tested by `test_guarantee_is_explicit`
- Commercial license sold as a tier: baseline (3 of 4: Vertex42 personal/professional, Vertex42 commercial use, Plenvo Finance Pro); ours: yes, tested by `test_cross_sells_the_collection_and_the_license` and the `VariantPlan` tests
- Printable PDF: differentiator (none of the 4 sells printable workbooks; Plenvo and Excel Simplified ship PDF guides only); ours: yes, 300 A4 pages in the bundle
- Second language (German): differentiator (no rival page shows a non-English edition); ours: yes, English and German in one ZIP
- Quick-start guide: not baseline (2 of 4: Plenvo, Excel Simplified); ours: missing (follow-up)
- Ratings shown on the listing: 2 of 4 (Excel Simplified 2 ratings, TEMPLATE22 9 ratings); ours: none yet (0 sales)

## AI search (GEO/AEO)
- What is the Cellwork 3-suite collection and what is in it? answered by the first two paragraphs: three spreadsheet suites, 37 tabs, 300 A4 PDF pages, Excel + Sheets + PDF.
- How much does the Cellwork collection cost? answered by the Pricing paragraph: $19.99 for the collection, $9.99 for the Debt Snowball suite alone, $49.00 for the Commercial License.
- Can a bookkeeper or wedding planner use Cellwork with clients? answered by the Pricing paragraph and the FAQ: the Commercial License covers unlimited client work.
- Is there a refund if it does not work? answered by the guarantee paragraph: 60 days, no questions asked.
- Does Cellwork work in Excel and Google Sheets, and in German? answered by the download paragraph: both formats, English and German.
- Is Cellwork a subscription? answered by the FAQ: one-time $19.99, no subscription.

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
