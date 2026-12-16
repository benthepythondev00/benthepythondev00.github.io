# Separate relocation support from remote eligibility

Build a shortlist from job descriptions you have permission to use. Track relocation, sponsorship and remote work as independent statements with a source date.

[Listingrail guide](https://listingrail.com/packs/relocate-me-jobs-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## Only J-14 explicitly mentions both forms of support.

[Download the exercise CSV](https://listingrail.com/packs/relocate-me-jobs-ops-pack/worksheet.csv)

```csv
job,relocation,sponsorship,remote,expected_review
J-14,yes,yes,no,Shortlist
J-15,yes,unknown,yes,Verify
J-16,no,yes,yes,Outside scope
J-17,unknown,unknown,no,Verify
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(OR(B2="no",C2="no"),"Outside scope",IF(AND(B2="yes",C2="yes"),"Shortlist","Verify"))`

This search requires both relocation help and sponsorship. J-15 is remote but leaves sponsorship unanswered. Mark it Verify. J-16 lists sponsorship and explicitly excludes relocation. Changing the remote flag alone should never alter either result.

## How do I handle a repost with different wording?

Keep the posting ID and a dated excerpt for each version. If a new description drops a promise, change that field to unknown and request a manual check. Store country restrictions separately. The shortlist records wording only and cannot establish anyone’s eligibility.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Relocate.me Jobs Ops Pack

Use the pack to rehearse monitoring a positive count such as open roles per employer. Keep the text checks in your own worksheet. The numeric example cannot read vacancy descriptions or supply a live job feed.

`relocate-me-jobs-ops-pack_workflow.json`

Run example → Sample observations → Flag material changes. Run the manual example first. The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. For your own series, replace the sample node and keep one stable ID and currency per series. The comparison requires positive values and distinct timestamps.

First three of 500 rows in `relocate-me-jobs-ops-pack_sample_500.csv`

```csv
id,entity_name,metric_value,currency,captured_at
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,100.00,USD,2026-12-01T09:15:00Z
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,110.00,USD,2026-12-01T09:30:00Z
relocate-me-jobs-ops-pack-0001,Synthetic Recruiting Ops Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Relocate.me Jobs Ops Pack on Gumroad for $79 USD one-time](https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
