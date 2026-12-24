# Pet Portrait Print-Readiness Triage Board

> Free Notion workspace template for pet portrait studios. Companion to the Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad ($79 one-time).

## What this template includes
- One database, **Print Order Triage**, seeded with 24 synthetic sample rows (13 `print_ready`, 8 `insufficient_resolution`, 3 `manual_review`).
- Three formula properties for Effective PPI, Print Status and Reason.
- Three views to add: **Print-Ready Queue**, **Undersized Orders** and **Manual Review**.
- One companion page, **Custom Agent - Print Triage Watch**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the files from the template zip: `Start Here.md`, `Custom Agent - Print Triage Watch.md` and `Print Order Triage.csv`. Notion creates this page, the agent page and a database page from the CSV.
2. Drag the **Print Order Triage** database into this page.
3. Set the property types from the table below. The imported CSV already contains computed values so the queues work immediately.
4. Replace the three computed columns with live formulas: change **Effective PPI**, **Print Status** and **Reason** to Formula properties and paste the expressions from the Formulas section. Notion then calculates new rows automatically.
5. Add the three views with the filters and sorts in the Views section.
6. Optional: open **Custom Agent - Print Triage Watch** and paste its instructions into a Notion Custom Agent connected to this page and the Print Order Triage database.

## Properties
| Property | Type | Notes |
| --- | --- | --- |
| Order ID | Title | Stable order key; trimmed and required. |
| Image Present | Checkbox | Checked when the source image exists in the export. |
| Image Width (px) | Number | Pixel width of the delivered image; blank when absent. |
| Image Height (px) | Number | Pixel height of the delivered image; blank when absent. |
| Print Width (in) | Number | Ordered print width in inches; must be greater than 0. |
| Print Height (in) | Number | Ordered print height in inches; must be greater than 0. |
| Min PPI | Number | Minimum pixels per inch for the print product; must be greater than 0. |
| Effective PPI | Formula | if(prop("Image Present") and !empty(prop("Image Width (px)")) and !empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and prop("Print Height (in)") > 0 and prop("Min PPI") > 0, round(max(min(prop("Image Width (px)") / prop("Print Width (in)"), prop("Image Height (px)") / prop("Print Height (in)")), min(prop("Image Width (px)") / prop("Print Height (in)"), prop("Image Height (px)") / prop("Print Width (in)"))), 2), "") |
| Print Status | Formula | if(prop("Image Present") and !empty(prop("Image Width (px)")) and !empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and prop("Print Height (in)") > 0 and prop("Min PPI") > 0, if(prop("Effective PPI") >= prop("Min PPI"), "print_ready", "insufficient_resolution"), "manual_review") |
| Reason | Formula | if(prop("Print Status") == "print_ready", "meets_dimension_threshold", if(prop("Print Status") == "insufficient_resolution", "below_minimum_ppi", "absent_image")) |
| Quality Note | Text | Fixed note: Pixel dimensions only; no visual or print quality inferred. |
| Review Status | Select | To review, In progress, Resolved. |
| Owner | Text | Person or team responsible for the follow-up. |
| Notes | Text | Short evidence note or next action. |

## Formulas
Paste these expressions into Notion Formula properties:

```
Effective PPI = if(prop("Image Present") and !empty(prop("Image Width (px)")) and !empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and prop("Print Height (in)") > 0 and prop("Min PPI") > 0, round(max(min(prop("Image Width (px)") / prop("Print Width (in)"), prop("Image Height (px)") / prop("Print Height (in)")), min(prop("Image Width (px)") / prop("Print Height (in)"), prop("Image Height (px)") / prop("Print Width (in)"))), 2), "")
Print Status = if(prop("Image Present") and !empty(prop("Image Width (px)")) and !empty(prop("Image Height (px)")) and prop("Print Width (in)") > 0 and prop("Print Height (in)") > 0 and prop("Min PPI") > 0, if(prop("Effective PPI") >= prop("Min PPI"), "print_ready", "insufficient_resolution"), "manual_review")
Reason = if(prop("Print Status") == "print_ready", "meets_dimension_threshold", if(prop("Print Status") == "insufficient_resolution", "below_minimum_ppi", "absent_image"))
```

The rule in prose: `effective_ppi = round(max(min(width / print_width, height / print_height), min(width / print_height, height / print_width)), 2)`. The direct and rotated orientation matches are both checked, and the larger effective PPI wins.

## Views
| View | Filter | Sort | Purpose |
| --- | --- | --- | --- |
| Print-Ready Queue | Print Status is print_ready | Order ID ascending | Orders whose explicit pixel dimensions meet the minimum PPI for the ordered print size. |
| Undersized Orders | Print Status is insufficient_resolution | Effective PPI ascending | Present images below the minimum PPI, lowest effective PPI first. |
| Manual Review | Print Status is manual_review | Order ID ascending | Orders with an absent image or missing pixel dimensions, never marked print-ready. |

## How the rule works
1. Validate the row: require `order_id` and positive `print_width_in`, `print_height_in` and `min_ppi`. The companion n8n workflow stops on bad print dimensions with: `Require order_id and positive print_width_in, print_height_in, min_ppi`.
2. If the image is absent, or the pixel width or height is missing or not positive, the row becomes `manual_review` with reason `absent_image` and a blank Effective PPI.
3. Otherwise compute effective PPI from the width and height against the ordered print size in inches, testing both direct and rotated orientation.
4. If effective PPI is greater than or equal to Min PPI, the row becomes `print_ready` with reason `meets_dimension_threshold`.
5. If effective PPI is below Min PPI, the row becomes `insufficient_resolution` with reason `below_minimum_ppi`.

## Built-in test rows
| Order ID | Image Present | Image (px) | Print (in) | Min PPI | Effective PPI | Print Status | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ORD-1001 | true | 2400 x 3000 | 8 x 10 | 300 | 300 | print_ready | meets_dimension_threshold |
| ORD-1002 | true | 800 x 1000 | 8 x 10 | 300 | 100 | insufficient_resolution | below_minimum_ppi |
| ORD-1003 | false | - x - | 8 x 10 | 300 | - | manual_review | absent_image |

These three rows match `expected_output.json` in the $79 pack: ORD-1001 is 300 PPI and print_ready, ORD-1002 is 100 PPI and insufficient_resolution, and ORD-1003 has no image and is manual_review with reason absent_image.

## Use your own authorized export
Map your CSV export to these columns: `order_id, image_present, image_width_px, image_height_px, print_width_in, print_height_in, min_ppi`. Keep one row per order. Use an authorized export or your own production records; do not pull images from sites that forbid it. `print_width_in`, `print_height_in` and `min_ppi` must be greater than 0. Blank dimensions are allowed only when `image_present` is false. A row with an order ID and invalid print dimensions should be fixed before import because the companion n8n workflow stops with `Require order_id and positive print_width_in, print_height_in, min_ppi`.

## Quality Note
Every output row carries the fixed note: `Pixel dimensions only; no visual or print quality inferred.`. The template checks pixel dimensions against print size only. It does not open image files and does not measure sharpness, lighting, color profile or aesthetic quality.

## Limits and disclosure
- The 24 sample rows are synthetic and fictional. The $79 pack ships the full 450-row synthetic sample (269 print_ready, 135 insufficient_resolution, 46 manual_review).
- No AI image generator, print-fulfillment API, visual quality inspection model, live data feed, credentials or vendor integration is included.
- Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.
- Print specifications and minimum PPI requirements vary by print vendor and product. Confirm them before routing orders.
- Designed with the help of AI tools and verified in code.

## Attribution and full pack
The companion $79 one-time pack includes the offline 3-node n8n workflow, the 450-row synthetic CSV, 3 expected output items, the Notion blueprint, the ROI calculator CSV and `PLAYBOOK.md`: [Instant-Preview AI Pet Portrait Studio Ops Pack on Gumroad](https://benthepythondev.gumroad.com/l/lnempj)

Template version 1.0, checked 2026-12-24.
