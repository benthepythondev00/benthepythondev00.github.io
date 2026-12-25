# Listing research: Cellwork Wedding Budget & Planning Suite (books / Gumroad live, Whop cross-list candidate)

Date: 2026-12-21
Store: books (Gumroad live; Whop cross-list candidate)

Canonical live record: https://benthepythondev.gumroad.com/l/cellwork-wedding-suite . Cross-list eligibility audit: `docs/cellwork-wedding/marketplace-eligibility.md` . No public listing text was changed in this research-only job.

## Search terms
- wedding budget spreadsheet: rank before: not found of 37 (Gumroad Discover on 2026-12-21; 36 of 37 products returned)
- wedding planner spreadsheet: rank before: not found of 39
- wedding budget template: rank before: not found of 144
- wedding guest list spreadsheet: rank before: not found of 27
- wedding seating chart template: rank before: not found of 25
- wedding planner excel: rank before: not found of 42
- exact name "cellwork wedding suite": not found of 0 (Gumroad Discover returned 0 products)

The live listing carries 7 tags: google sheets, excel template, wedding planner, wedding budget, seating chart, bridal checklist, guest list tracker. The listing is published with 0 sales on 2026-12-21; no rank is claimed for an account with no Discover placement.

## Rivals
- [Wedding Budget Planner](https://axrioproductivity.gumroad.com/l/yzlvir): 14-tab Excel and Google Sheets budget spreadsheet for $7 one-time, 5.0/5 from 1 rating; leads with budget vs actual for 21 categories, deposit and due date schedule, who is paying, cost per guest at 6 counts and vendor quote comparison; 9 cover images.
- [Wedding Planner Spreadsheet](https://axrioproductivity.gumroad.com/l/agqppf): 24-tab Excel and Google Sheets wedding planner for $9 one-time, 5.0/5 from 1 rating; leads with budget, guest list and RSVPs for 5 events, automatic seating chart, vendor payments and 60 dated tasks; blank and example copies; 10 cover images.
- [Wedding Planner Template](https://dropthesheet.gumroad.com/l/rkhgc): Airtable wedding planner for $14 one-time, 5.0/5 from 2 ratings; leads with guest ranking, vendor shortlists, budget modeling and payment tracking; requires a free Airtable account; 1 cover image.
- [All-In-One Wedding Planner](https://basanileide.gumroad.com/l/allinoneweddingplanner): Canva and Notion wedding planner for $39.99 one-time, 5.0/5 from 5 ratings; leads with aesthetic Canva styling templates, day-of schedule, photo shot list and a Notion budget dashboard; 3 cover images.
- [Notion Wedding Planner Template](https://nicksnotion.gumroad.com/l/notion-wedding-planner): free Notion template, 5,622 sales and 5.0/5 from 69 ratings; leads with task list, budget and expense tracker, vendor list, guest list and RSVP, seating plan, day schedule and honeymoon planner; description says the images show the premium template; 4 cover images.
- [VOW: The Wedding Daybook](https://cero.gumroad.com/l/vow-wedding-daybook): $24 one-time, 5.0/5 from 7 ratings; leads with a reusable Excel workbook, a filled example workbook and a 4-page PDF handoff guide for guest list, meals, seating and vendor handoffs; 3 cover images.

## Applied
- Title: unchanged; live title is "Cellwork - Wedding Budget & Planning Suite (Excel + Google Sheets + PDF)" (live page uses the dash character between Cellwork and Wedding).
- Headline: unchanged; the live first sentence names a wedding budget and planning spreadsheet in Microsoft Excel, Google Sheets and printable PDF, then lists 14 linked tabs covering guest list and RSVPs, seating chart, vendor bids, payment schedule and 12-month timeline, plus per-guest cost breakdown, contingency reserve, payment due calendar and a 100-page printable planning binder PDF.
- Description: updated in `scripts/update_gumroad_listing.py`, `books/cellwork-wedding-suite.md`, and `products/cellwork-wedding-suite/cross-list-copy.md` to add explicit buyer license terms (personal and single-business use, no resale or redistribution, standalone `LICENSE` file in the ZIP) while keeping the $39 one-time purchase wording, $79 vs $97 ($18 saving) bundle math, 60-day money-back guarantee, and free browser calculator link.
- Why: the 2026-12-21 research audit found that only PDF page 1 carried a license line. Adding a standalone `wedding-suite/LICENSE` file inside `cellwork-wedding-suite.zip` and explicit buyer license copy on Gumroad and cross-list copy closes the rights gap before new marketplace submissions.

## Feature baseline
- Excel (.xlsx) file included: baseline (5 of 7 rivals: AxrioConnect x2, CERO VOW, Vertex42 and Tiller; Airtable, Notion and Canva rivals use other platforms); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- Google Sheets import file in the same purchase: baseline (3 of 7 rivals: AxrioConnect x2 and Vertex42); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- Budget and vendor payment tracking: baseline (6 of 7 rivals: AxrioConnect x2, Airtable, All-In-One, Notion and Vertex42; CERO VOW covers payments and vendor handoffs); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- Guest list and RSVP planning: baseline (6 of 7 rivals: AxrioConnect 24-tab, Airtable, All-In-One, Notion, CERO VOW and Vertex42; AxrioConnect 14-tab budget planner says it has no guest list or seating chart); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- Seating chart: baseline (6 of 7 rivals: AxrioConnect 24-tab, Airtable, All-In-One, Notion, CERO VOW and Vertex42; AxrioConnect 14-tab budget planner says it has no guest list or seating chart); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs (tab 04_Seating_Chart)
- One-time purchase, no subscription: baseline (all paid Gumroad spreadsheet rivals and Vertex42 sell one-time; Tiller is the subscription adjacent tool); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_identity_price_and_bundle_math
- 100-page printable A4 PDF workbooks: differentiator (no rival sells a 100-page printable workbook; Vertex42 offers a free PDF and CERO includes a 4-page PDF handoff guide); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- English and German editions in one ZIP: differentiator (0 of 7 rivals show a German edition); ours: yes, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- 60-day money-back guarantee: present on 1 of 7 rivals (Vertex42 60-day; the 6 Gumroad rivals do not state a guarantee on their pages); ours: yes, 60-day stated on the live listing, tested by tests/test_cellwork_wedding_research.py::test_live_listing_and_docs
- Buyer license terms visible before purchase: present on 1 of 7 rivals (Vertex42 states personal use only and not for distribution or resale); ours: yes, explicit personal and single-business use (no resale or redistribution) added to Gumroad copy, cross-list copy, and standalone `wedding-suite/LICENSE` in the ZIP, tested by tests/test_cellwork_wedding_license.py and tests/test_update_gumroad_listing.py
- Quick-start and Google Sheets import guide: present on 2 of 7 rivals (Vertex42 page and CERO field guide); ours: yes, GOOGLE_SHEETS_IMPORT_GUIDE.md plus PDF quick-start pages, tested by tests/test_cellwork_wedding_research.py::test_live_file_audit_and_tabs
- Free interactive browser calculator: differentiator (0 of 7 rivals link a browser calculator); ours: yes, https://benthepythondev00.github.io/cellwork/calculators/wedding-budget/ , tested by tests/test_cellwork_wedding_research.py::test_rights_and_existing_placements

## AI search (GEO/AEO)
- What is in the Cellwork Wedding Budget & Planning Suite?: answered by the live Gumroad description and `books/cellwork-wedding-suite.md`: 14 linked tabs, guest list and RSVPs, seating chart, vendor bids, payment schedule, 12-month timeline, automatic per-guest cost breakdown, contingency reserve, payment due calendar and a 100-page A4 printable binder PDF in English and German.
- How much does the Cellwork Wedding Budget & Planning Suite cost?: answered by the price paragraph: $39 one-time; the complete three-suite collection is $79 while the three suites separately cost $97, saving $18.
- Does it work in Excel and Google Sheets?: answered by the download paragraph and import guide: Excel `.xlsx` workbook and a Google Sheets import file with the same tabs and 225 formulas, zero macros, universal functions only, English and German.
- Does it split cost per guest and track vendor payment due dates?: answered by the live description and the master budget and payment schedule tabs: automatic per-guest cost breakdown, vendor bids, payment schedule and payment due calendar with contingency reserve.
- Is there a refund if it does not work?: answered by the guarantee paragraph: 60-day money-back guarantee, ask for a refund within 60 days and get the money back with no questions asked.
- Is there a German edition?: answered by the download paragraph: English and German editions are both in the single ZIP file.

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
