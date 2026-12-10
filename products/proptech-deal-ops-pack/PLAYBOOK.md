# PropTech Rental Deal & Comps Ops Pack — Setup Playbook

A rental comps workflow for one analyst: 500 real apartment comps rows, an n8n workflow that keeps
them synced, a Notion dashboard for the pipeline, and a deal calculator that works out cap rate, loan
payment and cash flow from the same numbers.

Snapshot date: **2026-12-06**. Markets: Charlotte NC, Nashville TN, Orlando FL, Raleigh NC, Tampa FL.

## What is in the pack

| File | What it is |
| --- | --- |
| `proptech-deal-ops-pack_sample_500.csv` | 500 property-level comps rows, 100 per market, 52 ZIP codes, from the public Apartments.com snapshot below |
| `proptech-deal-ops-pack_workflow.json` | Importable n8n workflow: weekly download, CSV parse, append to a Google Sheet |
| `NOTION_TEMPLATE.md` | The two-database Notion dashboard, field by field, with its three views |
| `proptech-deal-ops-pack_calculator.csv` | Deal model with live formulas: comp time, NOI, cap rate, loan payment, cash flow, cash-on-cash, DSCR |
| `PLAYBOOK.md` | This file |

## The comps rows

| Column | Type | Meaning |
| --- | --- | --- |
| `metro` | text | Charlotte, NC; Nashville, TN; Orlando, FL; Raleigh, NC; Tampa, FL |
| `zip` | text | Five-digit ZIP of the property |
| `property_name` | text | The name the property advertises under |
| `beds` | number | 0 = studio, then 1 to 3 bedrooms |
| `sqft` | number | Published floor-plan or home size |
| `asking_rent` | number USD | Advertised monthly rent before the special |
| `concession_text` | text | The special as the listing words it, empty when none was found |
| `free_weeks` | number | Weeks free, converted from the listing's weeks or months |
| `net_effective_rent` | number USD | Asking rent with the special spread over a 12-month lease |
| `rent_per_sqft` | number USD | Asking rent divided by square feet |
| `monthly_concession_value_usd` | number USD | `asking_rent - net_effective_rent`; zero when the advertised rate already reflects the special |
| `snapshot_date` | date | 2026-12-06 |
| `concession_verified` | text | `yes` when a concrete special was read on the listing, `no` when none was found |
| `concession_type` | text | `free_time`, `dollar_off`, `waived_fees`, `look_and_lease`, `pct_off`, joined with `+` |
| `already_net` | text | `yes` when the advertised rate already reflects the special, so it is never discounted twice |
| `listing_id` | text | Apartments.com listing id, so a row can be traced back |
| `listing_url` | url | The public listing page the row was read from |

### Where it comes from and how it was sampled

The rows are the property-level data behind the public US rent-drop benchmark at
`https://benthepythondev00.github.io/rent-drops/`: publicly advertised asking rents and move-in
specials read from Apartments.com listing pages on 2026-12-06. They are advertised asking rents, not
signed lease transactions, not private rent-roll data.

Each market has about 245 complete rows after removing listings with no published square footage.
This pack takes every second or third row down the ZIP, then bedroom, then size order until it has
100 per market, so all 52 ZIP codes are represented and no property is picked because its rent looks
good. The complete set stays public on the rent-drop pages if you want more rows.

The net-effective method is the one published with the source data: asking rent times (1 - free
months / 12) for weeks or months free; asking rent minus the dollar-off amount divided by 12 for
dollar-off and look-and-lease; asking rent times (1 - percent x months / 12) for percent-off; waived
fees do not change rent. A special that says the advertised rate already reflects the concession is
never discounted twice.

A concession is the largest concrete value in the advertised special ("up to", "select units"), so
the net-effective figure is the maximum advertised saving, not a guaranteed one.

## Set up the workflow

1. Open n8n, choose **Workflows -> Import from file** and pick `proptech-deal-ops-pack_workflow.json`.
2. Open **Append to Comps sheet**, add your Google Sheets credential, replace `YOUR_SPREADSHEET_ID`
   with the id in your sheet URL, and keep a tab named `Comps` with the 17 headers above in row 1.
3. Open **Fetch rent comps**. The URL is one public snapshot file, so the first run needs no key or
   paid API. Open **Parse comps CSV** and change `MARKET` and the URL together when you sync another
   market.
4. Press **Execute workflow** once. The Code node parses the CSV, adds the market and the monthly
   concession value, and the Google Sheets node appends every row.
5. Turn the workflow on. It runs Mondays at 07:00.

The workflow starts inactive so a test run never writes to a sheet you have not connected.

## Set up the Notion dashboard

`NOTION_TEMPLATE.md` lists every database, property, option and view. Build the Comps database first,
then import this CSV into it (Notion: new page -> **Import -> CSV**, then change the imported text
properties to the types in the template), then build Deals and relate the two. The three views the
listing names are the comps table, the deal pipeline board and the price-drop alerts view.

## Use the calculator

1. In Google Sheets or Excel: **File -> Import -> Upload** `proptech-deal-ops-pack_calculator.csv`
   into a new sheet. Leave the import type on "detect automatically" so the `=` cells stay formulas.
2. Change only the rows marked `Inputs` in column C. Every row marked `Model` is a formula and
   recomputes.
3. Read the model rows: comp time value per month, net operating income, cap rate, loan payment,
   monthly cash flow, cash-on-cash return and debt service coverage.

With the shipped defaults (12 deals a month, 6 comps per deal, 9 minutes per comp, $65/hour, 70% of
the work automated) the comps workflow saves 7.56 hours a month, worth $491.40. The sample deal
($250,000 price, 25% down, 6.75% for 30 years, $2,100 rent, 5% vacancy, 35% operating expenses) comes
out at $1,260 monthly NOI, a 6.05% cap rate, a $1,216.12 monthly payment, $43.88 monthly cash flow and
a 1.04 debt service coverage ratio. Those numbers are worked out from the formulas in the file, so you
can check them line by line.

## Limits worth knowing

- Asking rents and advertised specials only. No signed leases, no utility or fee data, no property
  condition, no concessions that are not written on the listing.
- Five markets, one snapshot. Re-run the workflow or take a fresher sample before you rely on a rent.
- The model is a screening tool, not an appraisal or tax advice.
- Use the pack for your own deals and your clients' deals. Do not resell it or republish the rows as
  your own data product.

Questions or a row that looks wrong: `benthepythondev0@gmail.com`.
