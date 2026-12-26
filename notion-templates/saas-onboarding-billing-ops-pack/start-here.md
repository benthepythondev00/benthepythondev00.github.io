# SaaS Onboarding & Billing Review Board

> Free Notion workspace template for SaaS finance and RevOps teams. Companion to the SaaS onboarding and billing review for n8n (manual kit) on Gumroad ($89 one-time).

## What this template includes
- **Database 1: First-Invoices Change Review** seeded with 18 synthetic cohort observations across 5 series (5 baselines, 8 `material_change` flags: 4 increases and 4 decreases, plus 5 `within_threshold` rows).
- **Database 2: Onboarding Invoice Queue** seeded with 5 fictional multi-currency onboarding invoices (2 `Invoice Check`, 1 `Provisioning`, 2 `Reconciled`; open invoice checks separated as EUR 1,180 and USD 4,200).
- Five live Notion Formula 2.0 properties across both databases and setup steps for five operational views.
- One companion page, **Custom Agent - Billing Review Watch.md**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the four files from `saas-onboarding-billing-notion-template.zip`: `Start Here.md`, `Custom Agent - Billing Review Watch.md`, `First-Invoices Change Review.csv` and `Onboarding Invoice Queue.csv`.
2. Drag both imported databases into this standalone page so your workspace stays self-contained.
3. Confirm the property types listed in the two tables below. Both CSV files ship with pre-computed columns so your filtered views work immediately.
4. Convert the five computed columns into live Formula properties (`Change (%)`, `Review Status`, `Direction` on `First-Invoices Change Review`; `Review Amount`, `Queue Flag` on `Onboarding Invoice Queue`) and paste the expressions from the Formulas section below.
5. Add the five views from the Views table below, paying special attention to grouping **Open Invoice Checks by Currency** by `Currency` so EUR and USD are never summed together.
6. Optional: open `Custom Agent - Billing Review Watch.md` and paste the Instructions block into a Notion Custom Agent connected to this page and both databases.

## Formulas (Notion Formula 2.0)
Paste these expressions into live Notion Formula properties:

```
# Database 1: First-Invoices Change Review
Change (%) = if(!empty(prop("Previous Value")) and prop("Previous Value") > 0 and !empty(prop("Metric Value")) and prop("Metric Value") > 0, round(((prop("Metric Value") - prop("Previous Value")) / prop("Previous Value")) * 100, 2), "")
Review Status = if(empty(prop("Previous Value")), "baseline", if(prop("Previous Value") <= 0 or empty(prop("Metric Value")) or prop("Metric Value") <= 0 or empty(prop("Threshold (%)")) or prop("Threshold (%)") <= 0, "needs_data_check", if(abs(prop("Change (%)")) >= prop("Threshold (%)"), "material_change", "within_threshold")))
Direction = if(prop("Review Status") == "baseline", "baseline", if(prop("Review Status") == "needs_data_check", "invalid_input", if(prop("Change (%)") > 0, "increase", if(prop("Change (%)") < 0, "decrease", "flat"))))

# Database 2: Onboarding Invoice Queue
Review Amount = if(prop("Stage") == "Invoice Check", prop("Amount"), 0)
Queue Flag = if(prop("Stage") == "Invoice Check", "invoice_check", if(prop("Stage") == "Provisioning", "provisioning_open", "reconciled"))
```

## Views
| View | Database | Filter / Grouping | Sort | Purpose |
| --- | --- | --- | --- | --- |
| Material Changes (>=10%) | First-Invoices Change Review | Review Status is material_change | Captured At descending | Every consecutive move at or above the 10% threshold in either direction. |
| Drops to Inspect | First-Invoices Change Review | Review Status is material_change and Direction is decrease | Change (%) ascending | Largest drops in first invoices paid first, so payment retries are checked before changing onboarding. |
| All Cohort Readings | First-Invoices Change Review | Grouped by Series ID | Captured At ascending | Full chronological audit trail per cohort and unit, including baselines and flat readings. |
| Open Invoice Checks by Currency | Onboarding Invoice Queue | Stage is Invoice Check, grouped by Currency | Amount descending | Open invoice balances totaled per ISO currency (EUR 1,180 and USD 4,200 on the sample), never summed across currencies. |
| Provisioning Watch | Onboarding Invoice Queue | Stage is Provisioning | Amount descending | Accounts still provisioning (such as OB-1042, USD 2,850) kept visible without inflating the open invoice queue. |

## Properties: First-Invoices Change Review
| Property | Type | Notes |
| --- | --- | --- |
| Observation Key | Title | Series ID and UTC snapshot date, unique per observation. |
| Series ID | Text | Stable cohort or record key used to group consecutive readings. |
| Entity Name | Text | Human-readable cohort or account group label. |
| Unit | Select | invoices, USD, EUR or another 3-letter ISO currency code. |
| Captured At | Text | Timezone-aware ISO 8601 UTC timestamp (YYYY-MM-DDTHH:MM:SSZ). |
| Previous Value | Number | Prior reading in the same Series ID and Unit; blank for baseline rows. |
| Metric Value | Number | Current reading (> 0), such as first invoices paid or invoice total. |
| Threshold (%) | Number | Inclusive material-change cutoff in percent; defaults to 10. |
| Change (%) | Formula | if(!empty(prop("Previous Value")) and prop("Previous Value") > 0 and !empty(prop("Metric Value")) and prop("Metric Value") > 0, round(((prop("Metric Value") - prop("Previous Value")) / prop("Previous Value")) * 100, 2), "") |
| Review Status | Formula | if(empty(prop("Previous Value")), "baseline", if(prop("Previous Value") <= 0 or empty(prop("Metric Value")) or prop("Metric Value") <= 0 or empty(prop("Threshold (%)")) or prop("Threshold (%)") <= 0, "needs_data_check", if(abs(prop("Change (%)")) >= prop("Threshold (%)"), "material_change", "within_threshold"))) |
| Direction | Formula | if(prop("Review Status") == "baseline", "baseline", if(prop("Review Status") == "needs_data_check", "invalid_input", if(prop("Change (%)") > 0, "increase", if(prop("Change (%)") < 0, "decrease", "flat")))) |
| Triage State | Select | To review, Retry checked, Resolved. |
| Owner | Text | Person or team inspecting payment retries or onboarding changes. |
| Notes | Text | Cohort window, retry check result or evidence note. |

## Properties: Onboarding Invoice Queue
| Property | Type | Notes |
| --- | --- | --- |
| Invoice ID | Title | Unique onboarding invoice identifier (for example OB-1043). |
| Account | Text | Customer or account name. |
| Amount | Number | Positive invoice amount in the row currency. |
| Currency | Select | 3-letter ISO currency code (USD, EUR, GBP). Never mix across currencies. |
| Stage | Select | Invoice Check, Provisioning or Reconciled. |
| Expected Review | Number | Reference check column from the sample worksheet. |
| Review Amount | Formula | if(prop("Stage") == "Invoice Check", prop("Amount"), 0) |
| Queue Flag | Formula | if(prop("Stage") == "Invoice Check", "invoice_check", if(prop("Stage") == "Provisioning", "provisioning_open", "reconciled")) |
| Owner | Text | Billing or onboarding owner assigned to follow up. |
| Notes | Text | Payment retry status or reconciliation check note. |

## Built-in tested examples

### 1. First-invoices-paid change review (`self-serve-signups-1`, threshold 10% inclusive)
| Captured At | Previous | Metric Value | Change (%) | Review Status | Direction |
| --- | --- | --- | --- | --- | --- |
| 2026-12-01T09:00:00Z | - | 100 | - | baseline | baseline |
| 2026-12-02T09:00:00Z | 100 | 120 | 20 | material_change | increase |
| 2026-12-03T09:00:00Z | 120 | 120 | 0 | within_threshold | flat |
| 2026-12-04T09:00:00Z | 120 | 90 | -25 | material_change | decrease |

Notice the inclusive boundary on `partner-reseller-1`: moving from 50 to 55 invoices (+10%) flags as `material_change` because `abs(10) >= 10`.

### 2. Multi-currency onboarding invoice queue (`OB-1041` to `OB-1047`)
| Invoice ID | Account | Amount | Currency | Stage | Review Amount | Queue Flag |
| --- | --- | --- | --- | --- | --- | --- |
| OB-1041 | Northstar Cloud Analytics | 1490 | USD | Reconciled | 0 | reconciled |
| OB-1042 | Kestrel Logistics Software | 2850 | USD | Provisioning | 0 | provisioning_open |
| OB-1043 | Rheinwerk Data GmbH | 1180 | EUR | Invoice Check | 1180 | invoice_check |
| OB-1044 | Bramwell FinOps Ltd | 940 | GBP | Reconciled | 0 | reconciled |
| OB-1047 | Cinder Robotics Corp | 4200 | USD | Invoice Check | 4200 | invoice_check |

Open invoice checks total **EUR 1,180** and **USD 4,200** separately. `OB-1042` stays in `Provisioning` (`USD 2,850`) rather than inflating the open invoice queue.

## Use your own authorized export
- For change review, export consecutive readings with columns `id, entity_name, metric_value, unit, captured_at` (or `currency` as a 3-letter ISO code). Keep equal trial cohorts and the same payment window before comparing periods.
- For invoice reconciliation, keep one unique `Invoice ID` per row and always group open totals by 3-letter ISO currency code.
- Inspect payment retries and failed card attempts before modifying onboarding flows after a flagged decrease.

## Limits and disclosure
- All 18 change-review rows and 5 invoice rows are synthetic and fictional.
- No live billing feed, Stripe/Paddle connector, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- Notion Custom Agents and Notion AI features depend on your Notion plan and available AI credits.
- Designed with AI assistance and verified in code against `billingops.py`.

## Attribution and full pack
Need the 450-row synthetic observation CSV, the inactive 3-node n8n workflow with four built-in test rows, expected flags CSV, time-budget spreadsheet calculator and setup guide? View the $89 one-time companion kit: [SaaS onboarding and billing review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/iaftw)

Template version 1.0, checked 2026-12-24.
