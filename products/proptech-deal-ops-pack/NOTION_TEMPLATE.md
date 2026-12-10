# Notion dashboard blueprint — PropTech Rental Deal & Comps Ops Pack

Two databases and three views, built in about 15 minutes. Field names match the CSV exactly so the
import lands in the right columns.

## 1. Comps database

Create a database called **Comps** and use the CSV import (new page -> Import -> CSV ->
`proptech-deal-ops-pack_sample_500.csv`). Notion imports every column as text, so change the types
after the import:

| Property | Type | Settings |
| --- | --- | --- |
| Property | Title | the `property_name` column |
| Market | Select | Charlotte, NC; Nashville, TN; Orlando, FL; Raleigh, NC; Tampa, FL |
| ZIP | Text | keep the leading zero |
| Beds | Number | 0 = studio |
| Sqft | Number | |
| Asking rent | Number | USD, show as currency |
| Concession | Text | the advertised special, empty when none was found |
| Free weeks | Number | |
| Net effective rent | Number | USD, show as currency |
| Rent per sqft | Number | two decimals |
| Concession value | Number | USD, `asking_rent - net_effective_rent` |
| Verified | Checkbox | checked when `concession_verified` is `yes` |
| Concession kind | Multi-select | free_time, dollar_off, waived_fees, look_and_lease, pct_off |
| Already net | Checkbox | checked when `already_net` is `yes`, so the rate is never discounted twice |
| Listing | URL | `listing_url` |
| Snapshot | Date | 2026-12-06 |
| Deal | Relation | to the Deals database |

If you would rather type a row from the listing instead of importing, these are the formulas for the
two calculated properties:

- Rent per sqft: `round(prop("Asking rent") / prop("Sqft"), 2)`
- Concession value: `max(0, prop("Asking rent") - prop("Net effective rent"))`

## 2. Deals database

Create a database called **Deals** and add a **Deal** relation property in Comps that points at it.

| Property | Type | Settings |
| --- | --- | --- |
| Address | Title | |
| Market | Select | the five markets above |
| Status | Select | Screening, Comps done, Offer, Under contract, Passed |
| Comps | Relation | to Comps, show on Deals |
| Offer price | Number | USD |
| Down payment % | Number | 0.25 = 25% |
| Rate | Number | 0.0675 = 6.75% |
| Term | Number | years, 30 |
| Rent used | Number | monthly market rent from the comp set |
| Vacancy % | Number | 0.05 = 5% |
| Opex % | Number | share of gross rent, 0.35 = 35% |
| Median comp rent | Rollup | Comps -> Net effective rent -> Median |
| Net effective rent | Number | what you underwrite |
| NOI per month | Formula | `round(prop("Rent used") * (1 - prop("Vacancy %")) - prop("Rent used") * prop("Opex %"), 2)` |
| Cap rate | Formula | `round((prop("Rent used") * (1 - prop("Vacancy %")) - prop("Rent used") * prop("Opex %")) * 12 / prop("Offer price") * 100, 2)` |
| Monthly payment | Formula | `round(prop("Offer price") * (1 - prop("Down payment %")) * (prop("Rate") / 12) / (1 - pow(1 + prop("Rate") / 12, -prop("Term") * 12)), 2)` |
| Cash flow per month | Formula | `round(prop("NOI per month") - prop("Monthly payment"), 2)` |
| DSCR | Formula | `round(prop("NOI per month") / prop("Monthly payment"), 2)` |

The same numbers are in the calculator CSV, which is the easier place to change the inputs. Use the
Notion formulas when you want the deal page to update itself as you paste a rent and a price.

## 3. The three views

**Active Comps Table** (on Comps). Table layout. Columns in this order: Property, Market, Beds, Sqft,
Asking rent, Net effective rent, Rent per sqft, Verified, Listing. Group by Market, sort by Rent per
sqft descending. Filter: Verified is checked.

**Deal Underwriting** (on Deals). Board layout, grouped by Status in the order Screening, Comps done,
Offer, Under contract, Passed. Card properties: Offer price, Cap rate, Cash flow per month, DSCR,
Median comp rent. This is the deal pipeline for the weekly review.

**Price-Drop Alerts** (on Comps). Table layout, sorted by Concession value descending. Filter:
Verified is checked AND Concession value is greater than 0. This shows every property whose advertised
special is live right now, which is the list to call before it expires.

## 4. Working with it in a week

1. Run the n8n workflow, or import a newer sample file.
2. Check Price-Drop Alerts first: the biggest concessions are the properties with room to negotiate.
3. Open a Deal, relate the comps you used, and let the rollup give you the median net-effective rent.
4. Fill Rent used, Down payment %, Rate and Term. Cap rate, payment, cash flow and DSCR update.
5. Move the deal's Status. The board is the weekly pipeline review.
