# Route incomplete matter intake records

Give each fictional inquiry one next administrative step. Check for an existing record before asking a coordinator to repeat an intake request.

[Listingrail guide](https://listingrail.com/packs/legal-intake-compliance-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## Four submissions leave one handoff for staff review.

[Download the exercise CSV](https://listingrail.com/packs/legal-intake-compliance-ops-pack/worksheet.csv)

```csv
submission,matter_ref,duplicate,form_complete,owner_assigned,expected_queue
S01,M01,0,1,1,Review
S02,M01,1,1,0,Duplicate
S03,M02,0,0,1,Form
S04,M03,0,1,0,Assign
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(C2=1,"Duplicate",IF(D2=0,"Form",IF(E2=0,"Assign","Review")))`

Start with the duplicate flag, where 1 means a coordinator already matched the submission. S02 points to M01 and should stay out of the assignment queue. For S03 the missing form takes priority over the existing owner. Changing E5 to 1 moves S04 from Assign to Review.

## Should matching matter references trigger an automatic merge?

Keep both submissions until a reviewer confirms the match. A second form may contain a correction. Record the decision, reviewer and timestamp separately. This sheet only routes paperwork. It cannot perform a conflicts check or establish compliance.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Legal Intake & Compliance Ops Pack

Use submission ID as the unique key and retain the matter reference for grouping. Test with invented IDs only. The sample contains no case files, and the Notion outline needs your own review stages and access controls.

`legal-intake-compliance-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 400 rows in `legal-intake-compliance-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
legal-intake-compliance-ops-pack-0001,Legal Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
legal-intake-compliance-ops-pack-0002,Legal Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
legal-intake-compliance-ops-pack-0003,Legal Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Legal Intake & Compliance Ops Pack on Gumroad for $129 USD one-time](https://benthepythondev.gumroad.com/l/umnkgs?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
