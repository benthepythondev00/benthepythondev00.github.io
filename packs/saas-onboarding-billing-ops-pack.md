# Reconcile onboarding invoices before renewal review

A provisioned account can still have an open invoice. Separate the billing queue by currency, then check upcoming renewals against a different list.

[Listingrail guide](https://listingrail.com/packs/saas-onboarding-billing-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## USD 4,200 and EUR 1,180 need invoice checks.

[Download the exercise CSV](https://listingrail.com/packs/saas-onboarding-billing-ops-pack/worksheet.csv)

```csv
id,account,amount,currency,stage,expected_review
OB-1041,Northstar Cloud Analytics,1490,USD,Reconciled,0
OB-1042,Kestrel Logistics Software,2850,USD,Provisioning,0
OB-1043,Rheinwerk Data GmbH,1180,EUR,Invoice Check,1180
OB-1044,Bramwell FinOps Ltd,940,GBP,Reconciled,0
OB-1047,Cinder Robotics Corp,4200,USD,Invoice Check,4200
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(E2="Invoice Check",C2,0)`

Filter the calculated amounts above zero. OB-1042 stays with provisioning even though it has a dollar amount. Group the two open invoices by currency. Change OB-1047 to Reconciled and the USD queue should clear while the EUR item stays open.

## How much recurring revenue is up for review?

In the separate churnops example dated December 15, seven accounts renew within 30 days for $6,600 in monthly recurring revenue. Filter the high-risk rows first. Lumen Grid ($1,500) and Cobalt Health ($900) account for $2,400. Review these accounts before recording any loss. Keep the renewal date and risk score outside the invoice total.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### SaaS Onboarding & Billing Ops Pack

For onboarding, map the invoice ID to id and the invoice amount to metric_value. Keep stage in a separate column and use the original billing timestamp on retries.

`saas-onboarding-billing-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 450 rows in `saas-onboarding-billing-ops-pack_sample_450.csv`

```csv
id,entity_name,metric_value,currency,captured_at
saas-onboarding-billing-ops-pack-0001,B2B Saas Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
saas-onboarding-billing-ops-pack-0002,B2B Saas Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
saas-onboarding-billing-ops-pack-0003,B2B Saas Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy SaaS Onboarding & Billing Ops Pack on Gumroad for $89 USD one-time](https://benthepythondev.gumroad.com/l/iaftw?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### SaaS Churn & Renewal Ops Pack

For renewal reviews, take a monthly revenue snapshot per account. Join the contract end date and payment history from your own records before ranking accounts. The free churnops scores above require those extra fields.

`saas-churn-renewal-ops-pack_workflow.json`

Follow the same n8n setup as SaaS Onboarding & Billing Ops Pack above.

First three of 500 rows in `saas-churn-renewal-ops-pack_sample_500.csv`

```csv
id,entity_name,metric_value,currency,captured_at
saas-churn-renewal-ops-pack-0001,B2B Saas Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
saas-churn-renewal-ops-pack-0002,B2B Saas Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
saas-churn-renewal-ops-pack-0003,B2B Saas Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy SaaS Churn & Renewal Ops Pack on Gumroad for $119 USD one-time](https://benthepythondev.gumroad.com/l/pclgsc?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
