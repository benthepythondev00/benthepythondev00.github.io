# Listing research: Cellwork Complete 3-Suite Collection (books / Gumroad live, Whop cross-list candidate)

Date: 2026-12-20
Store: books (Gumroad live; Whop cross-list candidate)

Canonical Gumroad record: `docs/cellwork/listing-research.md`. Cross-list eligibility audit: `docs/cellwork/marketplace-eligibility.md`. No public listing text was changed in this research-only job.

## Search terms
- budget spreadsheet: rank before: not found of 1132 (Gumroad Discover on 2026-12-08)
- wedding planner spreadsheet: rank before: not found of 37 (Gumroad Discover on 2026-12-08)
- bookkeeping spreadsheet: rank before: not found of 66 (Gumroad Discover on 2026-12-08)
- debt snowball spreadsheet: rank before: not found of 50 (Gumroad Discover on 2026-12-08)
- excel template bundle: rank before: not found of 183 (Gumroad Discover on 2026-12-08)
- budget spreadsheet: rank before: not found of 20 returned Whop catalog results (Whop API query on 2026-12-20; total not published)

## Rivals
- [Finance Spreadsheet Bundle](https://plenvo.gumroad.com/l/finance-bundle): $130; leads with five finance spreadsheets for Excel and Google Sheets, each with a PDF Quick-Start Guide, 30-day refund policy and a separate commercial license tier.
- [Monthly Budget Dashboard](https://excelsimplified1.gumroad.com/l/monthly-expenses-tracker): $13.99; leads with an automated monthly budget dashboard for Excel and Google Sheets, 3.7/5 from 3 ratings, personal use.
- [Wedding Planner Spreadsheet](https://8979658259848.gumroad.com/l/zimvy): $7; leads with a simple Google Sheets wedding planner for RSVPs, seating charts and vendor lists, instant download.
- [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html): $9.95 Extended and $39.95 commercial; leads with a free version over 1.4 million downloads, over 18,000 paid users, 60-day money-back guarantee and Excel/Google Sheets support.
- [Tiller](https://tiller.com/pricing/): $99/year after 30-day trial; leads with automatic bank feeds into Google Sheets and Excel, 4.8 across 131,000+ Google Workspace Marketplace installations and up to 60 days risk-free.
- [Budget Spreadsheet Pack](https://whop.com/spreadstack/budget-spreadsheet-pack/): $17 one-time on Whop; leads with monthly budget, bill schedule, savings goals and debt payoff planner spreadsheets.

## Applied
- Title: unchanged on Gumroad; live title is "Cellwork - Complete Cellwork 3-Suite Collection (Excel + Google Sheets + PDF)" (live page uses a dash character). Planned Whop follow-up title uses the same factual name without a Gumroad checkout link.
- Headline: unchanged; live first sentence names three spreadsheet suites in Microsoft Excel, Google Sheets and printable PDF.
- Description: unchanged; live copy carries the $97 vs $79 bundle anchor, 37 tabs, 300 A4 PDF pages, English and German, 60-day guarantee, competitor citations and a free calculator link.
- Why: this job is research only. The live Gumroad copy already answers the buyer questions and has an SSR Listingrail page with Product, Offer, FAQPage and BreadcrumbList JSON-LD. Any new Whop or Etsy copy needs its own listing research and approval before publishing, and Etsy is blocked on shop OAuth plus the $0.20 listing fee.

## Feature baseline
- Excel (.xlsx) and Google Sheets files: baseline (3 of 4 rivals); ours: yes, tested by `tests/test_cellwork_all_three_suite_stats.py` (config audit) and `tests/test_update_gumroad_listing.py::test_every_description_passes_its_own_check`
- Printable 100-page PDF workbooks: differentiator (no rival sells printable 100-page workbooks); ours: yes, tested by `tests/test_cellwork_all_three_suite_stats.py` (6 PDFs, 100 A4 pages each) and existing guide tests
- Money-back guarantee: baseline (3 of 4 rivals: Vertex42 60-day, Plenvo 30-day, Tiller up to 60 days); ours: yes, tested by `tests/test_update_gumroad_listing.py::test_guarantee_is_explicit_on_every_listing`
- One-time purchase, no subscription: baseline (3 of 4 rivals); ours: yes, tested by `tests/test_cellwork_all_three_suite_stats.py` and `tests/test_update_gumroad_listing.py::test_whole_dollar_prices_match_gumroad_labels`
- English and German editions: differentiator (no rival page shows a German edition); ours: yes, tested by `tests/test_cellwork_all_three_suite_stats.py` (audit requires both locales and 6 PDFs)
- Quick-start guide: present on 2 of 4 rivals; ours: missing (follow-up)

## AI search (GEO/AEO)
- What is the Cellwork 3-suite collection and what is in it?: answered by the live description and Listingrail page: three spreadsheet suites, 37 tabs, 300 A4 PDF pages, Excel + Google Sheets + PDF.
- How much does the Cellwork collection cost?: answered by the price paragraph: $79 one-time, while the three suites cost $97 separately.
- Is Cellwork a subscription?: answered by the FAQ: no, one-time $79 purchase.
- Does Cellwork work in Excel, Google Sheets and German?: answered by the download paragraph: both formats, English and German in one ZIP.
- Is there a refund if Cellwork does not work?: answered by the guarantee paragraph: 60-day money-back guarantee.
- Where can I buy Cellwork on another storefront?: answered by the Whop follow-up plan once published; Etsy and Payhip are blocked pending account setup.

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
