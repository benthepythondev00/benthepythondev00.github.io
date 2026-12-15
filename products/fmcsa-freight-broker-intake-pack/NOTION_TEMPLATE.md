# FMCSA Freight Broker Intake & Carrier Ops Pack — Notion Workspace Blueprint

This blueprint sets up three linked Notion databases for carrier intake, vetting decisions and insurance follow-ups. Import the 600-row sample CSV into **Carrier Intake Pipeline** to test every view before connecting your live intake form or spreadsheet.

## Database 1: Carrier Intake Pipeline

| Property | Type | Notes / formula |
|---|---|---|
| Carrier Legal Name | Title | Legal name as shown on the FMCSA record |
| Intake ID | Text | Matches the CSV `intake_id` column |
| MC Number | Text | `MC-` prefix |
| DOT Number | Text | USDOT number |
| State | Select | Two-letter state code |
| Fleet Size | Number | Power units |
| Authority Status | Select | `ACTIVE`, `PENDING`, `REVOKED`, `INACTIVE` |
| Authority Granted Date | Date | Used by the authority-age formula |
| Insurance On File | Checkbox | Checked when a current certificate is on file |
| Insurance Limit USD | Number | Auto liability limit in dollars |
| Insurance Expiry | Date | Used by the expiry countdown formula |
| Commodity | Select | General Freight, Dry Van, Refrigerated, Flatbed, Tanker, Intermodal, LTL, Auto Hauling, Bulk |
| Intake Source | Select | Web Form, Email, Carrier Packet, Referral, Load Board |
| Last Verified | Date | Date the intake row was last checked |
| Vetting Decision | Select | `PASS`, `REVIEW`, `HOLD` |
| Risk Score | Number | 0-100 from the workflow rules |
| Hold Reason | Text | Semicolon-separated reasons from the workflow |
| Authority Age (days) | Formula | `dateBetween(now(), prop("Authority Granted Date"), "days")` |
| Days To Insurance Expiry | Formula | `dateBetween(prop("Insurance Expiry"), now(), "days")` |
| Next Review Date | Formula | `if(prop("Vetting Decision") = "PASS", dateAdd(prop("Last Verified"), 90, "days"), dateAdd(now(), 7, "days"))` |
| Underwriting Target Met | Formula | `if(prop("Insurance Limit USD") >= 1000000, "yes", "no")` |

### Saved views

1. **Needs Review** — filter `Vetting Decision is REVIEW`, sort `Risk Score` descending.
2. **Hold Queue** — filter `Vetting Decision is HOLD`, sort `Insurance Expiry` ascending.
3. **Insurance Expiring Soon** — filter `Days To Insurance Expiry is less than or equal to 30`, sort ascending.
4. **Active Passed Carriers** — filter `Vetting Decision is PASS` and `Authority Status is ACTIVE`, sort `Carrier Legal Name` A to Z.
5. **Intake Source Breakdown** — board grouped by `Intake Source`, showing count per source.
6. **High-Risk New Authorities** — filter `Authority Age (days) is less than 90` and `Risk Score is greater than or equal to 40`.

## Database 2: Vetting Log

| Property | Type | Notes |
|---|---|---|
| Vetting ID | Title | One row per workflow decision |
| Intake ID | Relation | Links to Carrier Intake Pipeline |
| Decision | Select | `PASS`, `REVIEW`, `HOLD` |
| Risk Score | Number | Copied from the workflow output |
| Reasons | Text | `hold_reason` output |
| Reviewed By | Person | Broker ops user who confirmed the decision |
| Reviewed At | Date | Timestamp of the manual check |
| Evidence Link | URL | FMCSA SAFER / QCMobile screenshot or lookup link |

Views: **Latest Decisions** (sort Reviewed At descending), **Holds Awaiting Call** (filter Decision is HOLD and Reviewed At is empty), **Audit Trail** (table sorted by Reviewed At).

## Database 3: Insurance & Authority Follow-Ups

| Property | Type | Notes |
|---|---|---|
| Follow-Up | Title | Short action, e.g. "Request updated COI" |
| Carrier | Relation | Links to Carrier Intake Pipeline |
| Due Date | Date | Follow-up deadline |
| Status | Select | `Open`, `Waiting`, `Done` |
| Channel | Select | Email, Phone, Carrier Portal |
| Notes | Text | Certificate limits, expiry date, contact name |

Views: **Open Follow-Ups** (filter Status is Open, sort Due Date ascending), **This Week** (filter Due Date is within this week), **Closed** (filter Status is Done).

## Setup steps

1. Create the three databases above, or import `fmcsa-freight-broker-intake-pack_sample_600.csv` as a new database and add the formula and relation properties.
2. Import the sample CSV into **Carrier Intake Pipeline** and confirm the select options match the column values.
3. Connect the n8n workflow's **Vetting Log** sheet to Notion later using a Notion API credential or an n8n Notion node if you want automatic sync; the workflow ships with Google Sheets targets so it runs without a Notion API key.
4. Keep **Reviewed By** and **Reviewed At** blank until a broker ops user confirms each PASS or HOLD decision manually.

## Important limit

Notion is the working queue, not the compliance system of record. Verify authority, insurance and safety data on the official FMCSA SAFER / QCMobile sources before booking a carrier, and keep your evidence links in **Vetting Log**. This blueprint is not legal advice.
