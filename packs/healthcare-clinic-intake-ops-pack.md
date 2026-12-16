# Build a clinic intake paperwork queue

Use five administrative checks to find which documents need follow-up. Practice with fictional reference codes only. No patient information is needed.

[Listingrail guide](https://listingrail.com/packs/healthcare-clinic-intake-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## HC-1002 scores 75, with insurance still open.

[Download the exercise CSV](https://listingrail.com/packs/healthcare-clinic-intake-ops-pack/worksheet.csv)

```csv
intake,form,insurance,consent,referral,records,expected_score
HC-1001,1,1,1,1,1,100
HC-1002,1,0,1,1,1,75
HC-1003,1,1,0,1,1,80
HC-1012,0,0,0,0,0,0
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=30*B2+25*C2+20*D2+15*E2+10*F2`

Use 1 for a completed check and 0 for an open one. Insurance counts when marked verified or self-pay. In the December 15 worklist HC-1002 is due the next day. Assign the verification check before reviewing the missing consent on HC-1003, due December 19. Changing C3 to 1 should raise HC-1002 to 100.

## Does a complete checklist clear an appointment?

The starter only totals recorded paperwork. It cannot verify coverage, assess care or decide whether to see someone. Keep billing balances separate from the checklist. A zero score means every check still needs review, even if a reminder was sent.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Healthcare Clinic Patient Intake Ops Pack

Use a fictional intake ID for the sheet key and keep the five flags in your own test worksheet. The generic CSV has no patient fields or EHR connector. This exercise requires no live records, clinical notes or uploads.

`healthcare-clinic-intake-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 400 rows in `healthcare-clinic-intake-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
healthcare-clinic-intake-ops-pack-0001,Healthcare Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
healthcare-clinic-intake-ops-pack-0002,Healthcare Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
healthcare-clinic-intake-ops-pack-0003,Healthcare Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Healthcare Clinic Patient Intake Ops Pack on Gumroad for $119 USD one-time](https://benthepythondev.gumroad.com/l/tmwpgw?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
