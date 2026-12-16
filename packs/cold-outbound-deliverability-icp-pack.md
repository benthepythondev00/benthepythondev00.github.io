# Check list quality before reviewing account fit

Audit suppression, address checks and target segment separately. A company can match the customer profile while the associated contact must stay excluded.

[Listingrail guide](https://listingrail.com/packs/cold-outbound-deliverability-icp-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## One of four fictional records reaches account review.

[Download the exercise CSV](https://listingrail.com/packs/cold-outbound-deliverability-icp-pack/worksheet.csv)

```csv
account,suppressed,address_checked,segment_match,expected_action
AC-01,1,1,1,Exclude
AC-02,0,0,1,Hold
AC-03,0,1,0,Outside segment
AC-04,0,1,1,Review
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(B2<>0,"Exclude",IF(C2<>1,"Hold",IF(D2=1,"Review","Outside segment")))`

Use 1 for yes and 0 for no on these complete rows. Check the suppression flag first. AC-01 remains excluded regardless of fit. AC-02 needs an address check. For a regression test, change AC-04 to suppressed and confirm that the review queue empties.

## What happens when two exports disagree?

Hold incomplete records and preserve any suppression until it is resolved against the source of record. Group by account only after reviewing contact-level exclusions. A segment match does not grant permission to contact anyone. This exercise sends nothing.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Cold Outbound Deliverability & ICP Ops Pack

Track counts by segment and capture date in the sample structure. Retain the suppression record in your own controlled system. The three-node outline does not validate addresses, measure inbox placement or send mail.

`cold-outbound-deliverability-icp-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 650 rows in `cold-outbound-deliverability-icp-pack_sample_650.csv`

```csv
id,entity_name,metric_value,currency,captured_at
cold-outbound-deliverability-icp-pack-0001,Revops Outbound Record 1,52.75,USD,2026-12-01T09:15:00Z
cold-outbound-deliverability-icp-pack-0002,Revops Outbound Record 2,56.50,USD,2026-12-01T09:30:00Z
cold-outbound-deliverability-icp-pack-0003,Revops Outbound Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Cold Outbound Deliverability & ICP Ops Pack on Gumroad for $99 USD one-time](https://benthepythondev.gumroad.com/l/pnyxfw?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
