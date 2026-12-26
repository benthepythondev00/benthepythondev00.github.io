# Vintage Audio Flip Ledger & Parts-Bin Cost Sheet

> Free Notion workspace template for vintage audio flips. Companion to the $9 Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on Gumroad (https://benthepythondev.gumroad.com/l/hhxapg).

## What this template includes
- **Flip Ledger** database with 25 synthetic sample rows: 6 BUY, 6 NEGOTIATE, 9 WALK AWAY and 4 DEAL-BREAKER. 6 rows are marked sold so you can see Net profit and Effective $/hr work.
- **Parts-Bin Cost** database with 9 dated parts presets and a Stock value formula. Sample stock value total: $394.98.
- **Inspection Log** database with 12 checks (5 structural deal-breakers, 6 cautions, 1 info).
- **Hidden-Fault Reserves** database with 5 editable planning reserves. Default applied total: $640.00.
- **Channel Fees** database with Reverb, eBay, eBay Guitars & Basses and Local cash notes verified 2026-12-23.
- **USPS 2026 Retail Rates** database with 70 weight rows each for Priority Mail and Ground Advantage (Zones 1-9, effective 2026-09-14).
- **Fee Shipping Reference** page with fee notes, nonstandard fee lines, lookup examples and source links.
- **Custom Agent - Bench Watch** page with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import `notion-template.zip`. Notion creates pages from the Markdown files and a database from each CSV.
2. Open **Start Here** and drag the six databases into this page in this order: Flip Ledger, Parts-Bin Cost, Inspection Log, Hidden-Fault Reserves, Channel Fees, USPS 2026 Retail Rates.
3. Set the property types from the tables below. The imported CSV files already contain computed values for the formula columns so the views work immediately.
4. Replace each computed column with a live Formula property and paste the exact expressions from the Formulas section. Do the same for `Applied reserve $` in Hidden-Fault Reserves.
5. Add the five Flip Ledger views from the Views table. Add one Parts-Bin view: filter `Qty on hand` is less than or equal to 1, sort `Qty on hand` ascending.
6. Optional: open **Custom Agent - Bench Watch** and paste its instructions into a Notion Custom Agent connected to this page and the Flip Ledger database.

## Flip Ledger properties
| Property | Type | Notes |
| --- | --- | --- |
| Date | Date | Purchase or inspection date. |
| Unit / model | Title | Short unit description, for example 'Stereo receiver, 55 wpc, walnut case'. |
| Serial | Text | Serial or inventory tag. Leave blank until you inspect the unit. |
| Source | Select | Local listing, estate sale, auction lot, marketplace listing or trade-in. |
| Condition | Text | Observed condition before you pay. |
| Asking price | Number | Seller's asking price in USD. |
| Resale target | Number | Expected resale price before shipping and fees. |
| Shipping collected | Number | Shipping charged to the buyer. |
| Channel | Select | Reverb, eBay, eBay Guitars & Basses or Local cash. |
| Marketplace fees | Number | Selling and processing fees from Channel Fees. |
| Shipping + packing | Number | Postage, box, padding and insurance at your cost. |
| Parts cost | Number | Parts used or budgeted for this unit. |
| Bench hours | Number | Estimated or actual hours on the bench. |
| Bench rate | Number | Dollar value per bench hour used in max-buy math. |
| Hidden-fault reserve | Number | Extra planning reserve for faults found after purchase. |
| Target profit | Number | Minimum cash profit you want after fees, shipping and parts. |
| Expected max buy | Formula | Ceiling using expected parts and bench time. |
| Worst-case max buy | Formula | Expected max buy minus hidden-fault reserve. |
| Actual paid | Number | What you actually paid, once bought. |
| Actual sale price | Number | Item sale price once sold. Leave blank while unsold. |
| Net profit | Formula | Sale price plus shipping collected minus paid, fees, shipping and parts. |
| Effective $/hr | Formula | Net profit divided by bench hours once sold. |
| Verdict | Formula | BUY, NEGOTIATE, WALK AWAY or DEAL-BREAKER. |
| Deal-breaker? | Checkbox | Checked when any structural inspection deal-breaker is present. |
| Notes | Text | Test notes, offer ceiling or follow-up action. |

## Formulas
Paste these expressions into Notion Formula properties. Property names must match exactly, including spaces, punctuation and the hyphen in `Hidden-fault reserve` and `Worst-case max buy`.

```
Expected max buy = round(prop("Resale target") + prop("Shipping collected") - prop("Marketplace fees") - prop("Shipping + packing") - prop("Parts cost") - prop("Bench hours") * prop("Bench rate") - prop("Target profit"), 2)
Worst-case max buy = round(prop("Expected max buy") - prop("Hidden-fault reserve"), 2)
Net profit = if(empty(prop("Actual sale price")), 0, round(prop("Actual sale price") + prop("Shipping collected") - prop("Actual paid") - prop("Marketplace fees") - prop("Shipping + packing") - prop("Parts cost"), 2))
Effective $/hr = if(and(!empty(prop("Actual sale price")), prop("Bench hours") > 0), round(prop("Net profit") / prop("Bench hours"), 2), 0)
Verdict = if(prop("Deal-breaker?"), "DEAL-BREAKER", if(prop("Asking price") <= prop("Worst-case max buy"), "BUY", if(prop("Asking price") <= prop("Expected max buy"), "NEGOTIATE", "WALK AWAY")))
```

Other formula properties:

```
Stock value (Parts-Bin Cost) = round(prop("Parts-bin $") * prop("Qty on hand"), 2)
Applied reserve $ (Hidden-Fault Reserves) = if(prop("Use?"), prop("Your reserve $"), 0)
```

## How the rule works
1. `Marketplace fees` is filled from the Channel Fees table or computed in the companion spreadsheet. The worked example uses the Reverb rule: 5% selling fee on the total including shipping plus 3.19% + $0.49 processing.
2. `Expected max buy = Resale target + Shipping collected - Marketplace fees - Shipping + packing - Parts cost - (Bench hours * Bench rate) - Target profit`.
3. `Worst-case max buy = Expected max buy - Hidden-fault reserve`. A negative ceiling means the unit only makes sense at parts value or free.
4. `Net profit = Actual sale price + Shipping collected - Actual paid - Marketplace fees - Shipping + packing - Parts cost` once a sale price is entered.
5. `Effective $/hr = Net profit / Bench hours` once sold and hours are greater than zero.
6. `Verdict`: if `Deal-breaker?` is checked, `DEAL-BREAKER`. Otherwise `BUY` when `Asking price` is less than or equal to `Worst-case max buy`, `NEGOTIATE` when it is less than or equal to `Expected max buy`, and `WALK AWAY` above that. Any structural inspection deal-breaker overrides every price ceiling to zero.

## Worked example (row 1 in the sample)
Resale target $550.00 + shipping collected $95.00 - fees $53.32 - shipping and packing $148.30 - parts $162.95 - bench 7 h at $75.00/h - target profit $150.00 = expected max buy -$394.57.
Worst-case max buy = -$394.57 - hidden-fault reserve $640.00 = -$1034.57.
Asking price $250.00 is above the expected ceiling, so the verdict is WALK AWAY.

## Views
| View | Filter | Sort | Purpose |
| --- | --- | --- | --- |
| Buy and Negotiate Queue | Verdict is BUY or NEGOTIATE | Expected max buy descending | Live calls and offers worth inspecting first. |
| Walk Aways | Verdict is WALK AWAY | Asking price descending | Asks above your expected ceiling; revisit only if the price drops. |
| Deal-Breakers | Deal-breaker? is checked | Date descending | Structural problems that override every price ceiling to zero. |
| Sold Flips | Actual sale price is not empty | Net profit descending | Realized profit and effective hourly return per flip. |
| Unsold Bench | Actual sale price is empty | Date descending | Units still on the bench or listed for sale. |

## Parts-Bin Cost properties
| Property | Type | Notes |
| --- | --- | --- |
| Parts preset | Title | Preset name, editable. |
| Retail $ | Number | Retail price per item or kit. |
| Parts-bin $ | Number | Your cost per item or kit. |
| Qty on hand | Number | Current stock count. |
| Stock value | Formula | Parts-bin $ multiplied by Qty on hand. |
| Note | Text | Dated source note for the retail example. |

## Inspection Log properties
| Property | Type | Notes |
| --- | --- | --- |
| 60-second check | Title | Checklist item. |
| Severity | Select | DEAL-BREAKER, caution or info. |
| Pass / OK | Checkbox | Check when the unit passes this check. |
| Found problem | Checkbox | Check when you find the problem. |
| Notes / hint | Text | What to do or price. |

## Hidden-Fault Reserves properties
| Property | Type | Notes |
| --- | --- | --- |
| Reserve item | Title | Hidden-fault planning item. |
| Default $ | Number | Default planning reserve. |
| Use? | Checkbox | Uncheck to exclude from your applied reserve. |
| Your reserve $ | Number | Editable reserve for your bench. |
| Applied reserve $ | Formula | Your reserve $ when Use? is checked, otherwise 0. |
| Note | Text | Planning note, not a shop quote. |

## Channel Fees properties
Use Title = Channel, Text = Fee rule, Date = Verified, URL = Source. Replace fee notes when your marketplace or account terms change.

## USPS 2026 Retail Rates properties
Use Select = Service (Priority Mail or Ground Advantage), Number = Weight lb and Number = Zone 1 through Zone 9. Rates are dated presets effective 2026-09-14 from the USPS 2026 retail rate files; confirm current USPS prices before you buy or list.

## Use your own numbers
Copy row 1 or any sample row, replace the inputs with your own observations, and clear `Actual paid`, `Actual sale price`, `Net profit` and `Effective $/hr` until you buy or sell. The sample rows are synthetic and fictional. Marketplace fees and USPS rates change; edit the Channel Fees and USPS 2026 Retail Rates databases when they do.

## Limits and disclosure
- Estimating aid only. Not an appraisal, valuation, safety certification, or a guarantee of sale price or profit. Repair figures are editable planning reserves, not shop quotes.
- No live scraping, marketplace API, repricer, account connection or automated listing is included. Prices and fees stay in your local Notion workspace.
- No affiliation with or endorsement by Notion, Reverb, eBay, USPS, Hayseed Hamfest, Mojotone, StereoWorth, CPSC or any price guide.
- The sample row set and formulas were verified in code on 2026-12-24. Notion Marketplace listing details live in `listing.json` and `status.json`.

## Attribution and full spreadsheet
The companion $9 one-time spreadsheet includes the workbook version with 5 sheets: Start Here, Flip Ledger (25 rows), Parts-Bin Cost, Inspection Log and Fee & Shipping Ref: [Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on Gumroad](https://benthepythondev.gumroad.com/l/hhxapg)

Template version 1.0, checked 2026-12-24.
