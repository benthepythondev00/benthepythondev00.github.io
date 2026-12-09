# Listing research: Cellwork Debt Snowball, ClearLedger 2027 and three $0+ starters (Gumroad)

Date: 2026-12-08
Store: benthepythondev.gumroad.com

## Search terms

Measured on Gumroad's own marketplace search (`https://gumroad.com/discover?query=<term>`), reading the
`search_results.products` payload. "Rank" counts the first page of 36 store cards; our own listings did not
appear on it for any term.

- debt snowball: rank before: not found of 158
- budget spreadsheet: rank before: not found of 1,132
- estate planning checklist: rank before: not found of 62
- mandala coloring pages: rank before: not found of 229

Gumroad Discover ranks on sales and ratings, and this store had zero sales on 2026-12-08, so the free
listings are the first real chance at a rating. The new titles and tags are built around these four terms.

## Rivals

Opened on the store itself (Playwright, description read from the live page):

- [The Debt Efficiency Workbook](https://gumroad.com/l/tdexhd) (Debt Efficiency Method): "$0+", 37-page
  fillable PDF, 20 debts, 26 payday logs, "My debt tools have been downloaded over 4,800 times", 1 rating
  (5 stars). Leads with a pay-it-forward story and a 15-minute start.
- [Monthly Budget Dashboard](https://gumroad.com/l/ukcnzc) (Excel Simplified): $12.99 (shown as EUR 11.96 at
  30% off in my region), Excel + Google Sheets files, sample file, quick-start PDF, 8 KPI cards, 2 ratings.
  Leads with "See your whole month at a glance".
- [Mandalendar 2026](https://gumroad.com/l/gonzyo) (Hattifant): $5+ pay-what-you-want, 4 PDF files, 12 A4
  plus 12 US Letter pages, "4.9 from 7,131 verified reviews across 247 products". Leads with the freebie
  newsletter hook.

Opened off the store, for the comparison lines the copy now carries:

- [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html):
  free, 1.4 million downloads, 10 creditors; Extended version $9.95 for 20 or 40 creditors, over 18,000 users.
- [Tiller](https://www.tillerhq.com/pricing/): $99/year after a 30-day trial, automatic bank feeds.
- [The Nokbox](https://thenokbox.com/): physical estate-planning kits, 500,000+ families, 15,000+ reviews,
  $69 to $104 per kit (the price range the store's own competitor notes recorded).

## Planned listing updates (applied post-merge)

The copy below is committed here and written to the live listings by `python3 scripts/apply_gumroad_funnel.py --execute`
after this merges, because Gumroad fetches each listing cover from the GitHub Pages URL the merge publishes. Every
line states what the listing will say, not what it said when this was written.

- Title (ClearLedger): "ClearLedger 2027 — Automated Monthly Cashflow & Net Worth Tracker (Excel + Google
  Sheets)", was "ClearLedger 2027 — Automated Personal Finance & Debt Freedom Spreadsheet". The old title sold
  the debt engine, which is the Cellwork product's job.
- Title (Cellwork): "Cellwork — Debt Snowball & Family Budget Suite for Couples (Excel + Google Sheets + PDF)",
  was "Cellwork — Debt Snowball & Annual Family Finance Suite". The audience is now in the title.
- Headline (first sentence of each description): ClearLedger opens on "a personal finance spreadsheet for one
  person"; Cellwork opens on "the household version of a payoff spreadsheet". Gumroad copies the first sentence
  into the meta description, so this is the line Google and the AI crawlers read.
- Description: each listing now states formats, what is inside, who it is for, one named comparison with a real
  number, and a six-question FAQ. Each cross-links the other build so a buyer lands on the right one, and the
  Cellwork listing links the free starter sheet.
- Tags: "debt snowball" moved off ClearLedger (now "cash flow tracker", "tiller alternative") and stays on
  Cellwork with "couples budget" and "sinking funds" added. Both keep "personal finance" and "google sheets".
- Why: the two listings sold the same 25-debt engine to the same "personal finance" buyer at $39 and $29, with
  no line telling a buyer which one to open. Net worth and monthly cash flow belong to one person; sinking
  funds and a 12-month family budget belong to a household. The split follows what each file actually contains.

## Feature baseline

Read on the rivals' own store pages above. Baseline = all or most of them have it.

- Pay-what-you-want entry price: baseline (2 of 3 rivals, $0+ and $5+); ours: planned: all three starters are created at $0 with pay-what-you-want open, and `--verify` fails until Gumroad reports the toggle on.
"ours:" describes the committed artifact and what the post-merge `--execute` run writes; nothing in this section
is live on the store yet.

- Pay-what-you-want entry price: baseline (2 of 3 rivals, $0+ and $5+); ours: the three starters are created at $0 with pay-what-you-want open, and `--verify` fails until Gumroad reports the toggle on.
- Instant digital delivery with the file attached to the listing: baseline (3 of 3); ours: the `.xlsx` and two PDFs are committed in `lead-magnets/`; `--execute` uploads them and `--verify` fails until the file name comes back on the product.
- Excel and Google Sheets versions in one purchase: baseline (2 of 3); ours: the debt sheet is `.xlsx` plus a Google Sheets import, checked in `tests/test_build_lead_magnets.py`.
- Sample or demo data inside the file: baseline (1 of 3, the budget dashboard ships blank + sample); ours: the free sheet ships blank rows on purpose (the cover shows a filled example and says so); the paid suites ship a pre-filled demo.
- Printable A4 PDF: baseline (2 of 3); ours: the checklist and the sampler are A4 PDFs with the page box and stroke weights asserted in tests.
- Both A4 and US Letter page sizes: baseline (1 of 3, Mandalendar); ours: A4 only; the sampler listing says to pick Fit to page on US Letter paper.
- Store rating shown on the listing: baseline (2 of 3); ours: none; the account had zero ratings on 2026-12-08 and the free tier is the first path to one.
- Newsletter/update subscribe hook: baseline (2 of 3); ours: Gumroad subscribes every buyer by default, and each receipt carries the day-0 note.
- Differentiator (all rivals): none of them ships a live spreadsheet formula set (NPER amortisation, RANK
  payoff order, negative-amortisation flag) as a free file. Ours: the workbook carries those formulas and the cover prints the NPER column they produce.
- Differentiator (debt rivals): Vertex42's free sheet stops at 10 creditors and its paid version is a payoff
  schedule alone. Ours: the free sheet stops at 10 to match that limit, and the $29 suite runs 25 debts plus sinking funds and a printable workbook.

## AI search (GEO/AEO)

- What is a debt snowball spreadsheet? answered by the Cellwork description line "one 12-month plan for every debt in the house" and the free sheet's "RANK puts the smallest balance first".
- Free debt snowball spreadsheet with more than 10 creditors? answered by "$29 ... up to 25 debts" on both the Cellwork listing and the free sheet's upgrade line.
- Budget spreadsheet for couples? answered by the Cellwork title "for Couples" and "two people running one household".
- ClearLedger vs Tiller? answered by the named comparison with the $99/year price and the no-bank-login line.
- Free estate planning checklist printable? answered by the checklist listing's "six documents, twelve calls, eight-row table, A4 PDF".
- Free large print mandala coloring pages? answered by the sampler listing's "2.6 to 3.4 pt line weight, A4".

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
