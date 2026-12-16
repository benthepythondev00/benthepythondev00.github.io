# Reconcile seller fees after a return

Trace one order through settlement, refund and fee credit. Work at the order-line level so a returned item cannot erase the proceeds from a second item.

[Listingrail guide](https://listingrail.com/packs/seller-fees-and-return-costs/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## A full refund still leaves $7 in costs on line A.

[Download the exercise CSV](https://listingrail.com/packs/seller-fees-and-return-costs/worksheet.csv)

```csv
line,sale,fee,refund,fee_credit,return_label,expected_net
A,80,12,80,10,5,-7
B,40,6,0,0,0,34
C,60,9,20,3,0,34
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=B2-C2-D2+E2-F2`

All amounts are illustrative USD. The original $12 fee on line A falls to $2 after the $10 credit. Add the $5 label to get a $7 loss on the settlement. Line C is a partial refund. The three net amounts sum to $61. Remove the credit on A and the total falls to $51.

## What if the fee credit arrives next month?

Keep the original payout date. Add a separate dated credit with the same order-line key and match it when it posts. A pending credit stays outside the settled total. Deduct inventory cost and other expenses separately if you need profit.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Marketplace Seller Fee & Margin Audit Pack

Use the seller fee sheet to compare expected fees against posted debits. On line B the illustrative fee is $6 on $40. Preserve the marketplace transaction reference when investigating differences.

`marketplace-seller-fee-audit-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 800 rows in `marketplace-seller-fee-audit-pack_sample_800.csv`

```csv
id,entity_name,metric_value,currency,captured_at
marketplace-seller-fee-audit-pack-0001,Ecom Merchants Record 1,52.75,USD,2026-12-01T09:15:00Z
marketplace-seller-fee-audit-pack-0002,Ecom Merchants Record 2,56.50,USD,2026-12-01T09:30:00Z
marketplace-seller-fee-audit-pack-0003,Ecom Merchants Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Marketplace Seller Fee & Margin Audit Pack on Gumroad for $79 USD one-time](https://benthepythondev.gumroad.com/l/zsrqge?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### E-Commerce Returns & Margin Recovery Pack

Use the returns sheet to pair refund references with credits and label costs. Track the physical return separately from the payout adjustment to avoid counting the same credit twice.

`ecom-returns-margin-recovery-pack_workflow.json`

Follow the same n8n setup as Marketplace Seller Fee & Margin Audit Pack above.

First three of 600 rows in `ecom-returns-margin-recovery-pack_sample_600.csv`

```csv
id,entity_name,metric_value,currency,captured_at
ecom-returns-margin-recovery-pack-0001,Ecom Merchants Record 1,52.75,USD,2026-12-01T09:15:00Z
ecom-returns-margin-recovery-pack-0002,Ecom Merchants Record 2,56.50,USD,2026-12-01T09:30:00Z
ecom-returns-margin-recovery-pack-0003,Ecom Merchants Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy E-Commerce Returns & Margin Recovery Pack on Gumroad for $69 USD one-time](https://benthepythondev.gumroad.com/l/cphqkz?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
