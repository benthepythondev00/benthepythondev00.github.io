# FMCSA Freight Broker Intake & Carrier Ops Pack — Setup Playbook

A one-time $99 operating kit for US freight brokers, freight forwarders and carrier onboarding teams. It turns raw carrier intake rows into a consistent PASS / REVIEW / HOLD queue using an importable n8n workflow, a 600-row synthetic sample CSV, a Notion blueprint, an ROI calculator and this guide.

## What is in the ZIP

- `fmcsa-freight-broker-intake-pack_workflow.json` — 7-node n8n workflow: daily schedule, editable vetting rules, Google Sheets intake read, scoring Code node, hold decision, and two Google Sheets append targets (Hold Queue and Vetting Log).
- `fmcsa-freight-broker-intake-pack_sample_600.csv` — 600 synthetic carrier intake rows across 17 columns (authority status, insurance limit and expiry, fleet size, commodity, intake source, risk score and decision).
- `NOTION_TEMPLATE.md` — three-database workspace blueprint with property types, saved views and formula text.
- `fmcsa-freight-broker-intake-pack_calculator.csv` — spreadsheet ROI model with live formulas for 600 monthly intakes.
- `PLAYBOOK.md` — this file.

## What the sample CSV is and is not

The 600 rows are generated synthetic sample data for schema and workflow testing. Every company name, MC number and DOT number is fictional. They are not real FMCSA carrier records and do not describe real carriers. Replace them with your own intake rows or lookup output before making onboarding decisions.

## Quickstart (about 15 minutes)

1. Unzip the pack into a folder you control.
2. Open `fmcsa-freight-broker-intake-pack_calculator.csv` in Excel, Google Sheets or LibreOffice. Replace the five Input values with your own volume, hourly rate and review minutes. The default 600 monthly intakes produce 100.00 hours saved per month, $3,200.00 monthly labor value, $3,700.00 monthly total value against a $500/month SaaS starting price, a 0.80-day payback on the $99 pack, and $44,301.00 first-year net value.
3. Create a Google Sheet with three tabs: `Carrier Intake`, `Hold Queue`, `Vetting Log`. Import the sample CSV into `Carrier Intake` so the header row matches the workflow's column names.
4. In n8n (cloud or self-hosted), choose **Workflows > Import from File** and pick `fmcsa-freight-broker-intake-pack_workflow.json`.
5. Connect your Google Sheets credential on the three Google Sheets nodes and replace `YOUR_SPREADSHEET_ID` with your sheet ID.
6. Open the **Vetting Rules** node and adjust the five thresholds to your brokerage's written policy: `as_of_date`, `min_insurance_limit_usd`, `target_insurance_limit_usd`, `max_new_authority_days`, `min_fleet_size`.
7. Click **Test workflow** once. Rows that fail a hard rule land in `Hold Queue`; all other scored rows land in `Vetting Log` with `vetting_decision`, `risk_score`, `authority_days` and `hold_reason` filled in.
8. Review every HOLD and REVIEW row manually against FMCSA SAFER / QCMobile, your insurance certificate requirements and your carrier packet before booking a load.

## How the scoring works

The Code node applies the same rules on every row:

- HOLD (hard rules): authority status is not ACTIVE, insurance is not on file, insurance expiry is before the as-of date, or the insurance limit is below $750,000.
- REVIEW (soft rules): insurance limit is below the $1,000,000 underwriting target, authority was granted fewer than 90 days ago, or fleet size is under 3 power units.
- PASS: no hard or soft rule fired.
- Risk score (0-100): +40 non-ACTIVE authority, +25 missing insurance, +30 expired insurance, +15 limit under $750k, +10 limit under $1M, +20 authority under 90 days, +10 fleet under 3. The score is clamped at 100.

These thresholds are defaults you can edit in one node. They are ordinary operating heuristics, not legal requirements. Your broker's written standards and insurance requirements control.

## Connecting live carrier lookup data

The workflow scores whatever rows are in your `Carrier Intake` tab. It does not include an FMCSA API key. To add live lookups, insert an HTTP Request node before **Score & Decide** that calls the FMCSA QCMobile API with your own webKey (or trigger one of our Apify FMCSA carrier census actors and map its fields into the CSV columns), then map:

- operating authority status to `authority_status`
- original authority grant date to `authority_granted_date`
- insurance on file / certificate data to `insurance_on_file`, `insurance_limit_usd` and `insurance_expiry`
- power units to `fleet_size`
- USDOT and MC numbers to `dot_number` and `mc_number`

## Column dictionary

| Column | Meaning |
|---|---|
| `intake_id` | Unique intake row ID (`CI-0001` style) |
| `carrier_legal_name` | Carrier legal name |
| `mc_number` | Motor carrier MC number |
| `dot_number` | USDOT number |
| `state` | Two-letter state code |
| `fleet_size` | Power units |
| `authority_status` | `ACTIVE`, `PENDING`, `REVOKED` or `INACTIVE` |
| `authority_granted_date` | Date authority was granted (YYYY-MM-DD) |
| `insurance_on_file` | `yes` or `no` |
| `insurance_limit_usd` | Auto liability limit in USD |
| `insurance_expiry` | Certificate expiry date (YYYY-MM-DD) |
| `commodity` | Primary commodity |
| `intake_source` | Web Form, Email, Carrier Packet, Referral or Load Board |
| `last_verified_at` | Date the intake data was last checked |
| `vetting_decision` | `PASS`, `REVIEW` or `HOLD` computed by the rules |
| `risk_score` | 0-100 computed by the rules |
| `hold_reason` | Semicolon-separated rule reasons |

## What this pack is not

- It is not a hosted SaaS portal, a live FMCSA database, or a carrier monitoring subscription. You supply the n8n instance, Google Sheet and any lookup API key you choose.
- It is not legal advice or a substitute for your broker's carrier-vetting policy. FMCSA data changes daily; verify authority, insurance and safety records at the official FMCSA SAFER / QCMobile sources before tendering a load.
- It does not fetch or store real carrier contact lists. The 600-row CSV is synthetic sample data.

## Price, guarantee, support and license

One-time purchase of $99 with instant ZIP download. Gumroad is the merchant of record and issues the VAT or sales-tax invoice at checkout.

60-day money-back guarantee: if the pack does not do what this page says, email benthepythondev0@gmail.com within 60 days of purchase with your Gumroad receipt and the full amount is refunded.

Support: benthepythondev0@gmail.com. License: one team, unlimited internal carriers; resale or redistribution of the files is not allowed.
