# Turn a local search audit into a branch worklist

Start with a location match, then decide which profile needs attention. The starter scores local signals out of 60 and answer engine readiness out of 40.

[Listingrail guide](https://listingrail.com/packs/local-seo-aeo-agency-audit-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## LS-1004 has 19 flags. Start with the business profile.

[Download the exercise CSV](https://listingrail.com/packs/local-seo-aeo-agency-audit-pack/worksheet.csv)

```csv
audit_id,branch,total,expected_grade
LS-1001,Sample Dental Studio,100,A
LS-1005,Sample Law Office,100,A
LS-1011,Sample Landscaping,91,A
LS-1004,Sample Pet Grooming,0,F
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(C2>=90,"A",IF(C2>=75,"B",IF(C2>=60,"C",IF(C2>=40,"D","F"))))`

These four rows are an excerpt. Across all 12 fictional businesses the average is 67.0, including 41.7 local and 25.3 answer engine points. For Sample Pet Grooming, verify the correct branch and claim and complete its Google Business Profile. The starter awards 10 points for a managed profile. Change the total from 0 to 10 and the grade remains F.

## How do I keep two nearby branches separate?

Use the place ID from a permitted Maps export as the join key and cross-check address and phone. Two shops can share a name and a booking number. Hold mismatches for review before assigning a profile fix. A grade is a checklist result and cannot predict rankings or citations.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Local SEO & AEO Agency Audit Pack

For repeat audits, store an audit ID and observation date with the total. Keep the detailed checklist alongside it so changes in score can be traced to individual checks.

`local-seo-aeo-agency-audit-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 450 rows in `local-seo-aeo-agency-audit-pack_sample_450.csv`

```csv
id,entity_name,metric_value,currency,captured_at
local-seo-aeo-agency-audit-pack-0001,Agency Seo Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
local-seo-aeo-agency-audit-pack-0002,Agency Seo Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
local-seo-aeo-agency-audit-pack-0003,Agency Seo Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Local SEO & AEO Agency Audit Pack on Gumroad for $69 USD one-time](https://benthepythondev.gumroad.com/l/pmtpup?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Google Maps Ops Pack

For the Maps inventory, reconcile branch identities and duplicate locations first. Record the place ID and capture time before adding the audit score. The workflow supplies no Maps credentials or business directory.

`google-maps-ops-pack_workflow.json`

Follow the same n8n setup as Local SEO & AEO Agency Audit Pack above.

First three of 450 rows in `google-maps-ops-pack_sample_450.csv`

```csv
id,entity_name,metric_value,currency,captured_at
google-maps-ops-pack-0001,Agency Seo Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
google-maps-ops-pack-0002,Agency Seo Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
google-maps-ops-pack-0003,Agency Seo Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Google Maps Ops Pack on Gumroad for $79 USD one-time](https://benthepythondev.gumroad.com/l/boyksz?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
