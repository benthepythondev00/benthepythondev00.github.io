# Compare rental concessions and advertised price cuts

A lower asking rent can still cost more over the lease. Compare the same unit and term across snapshots before labeling a listing as a price cut.

[Listingrail guide](https://listingrail.com/packs/zumper-rental-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## $1,725 asking rent becomes $1,625 per month.

[Download the exercise CSV](https://listingrail.com/packs/zumper-rental-ops-pack/worksheet.csv)

```csv
snapshot,previous_usd,asking_usd,credit_usd,months,sqft,expected_monthly_usd
Z-01,1725,1725,1200,12,820,1625
CL-01,1725,1650,0,12,820,1650
Z-02,1725,1725,1200,15,820,1645
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(E2>0,ROUND(C2-D2/E2,2),"check term")`

Z-01 spreads a $1,200 credit across 12 months. The advertised rent stays flat. CL-01 shows a $75 cut but costs $25 more per month than Z-01 after the credit. Extend the first lease to 15 months and the monthly credit falls to $80. Check the term before comparing offers.

## What if the same unit appears under two listing IDs?

Preserve the source IDs and observation dates. Match the address, unit number, floor area and availability date before combining records. A repost alone is weak evidence of a change. Keep unknown concessions blank until confirmed and compare mandatory fees separately.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Zumper Rental Ops Pack

For the Zumper worksheet, store asking rent as the raw observation. Keep lease length and total credit beside it so you can reproduce the effective figure without overwriting the asking price.

`zumper-rental-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 600 rows in `zumper-rental-ops-pack_sample_600.csv`

```csv
id,entity_name,metric_value,currency,captured_at
zumper-rental-ops-pack-0001,Proptech Real Estate Record 1,52.75,USD,2026-12-01T09:15:00Z
zumper-rental-ops-pack-0002,Proptech Real Estate Record 2,56.50,USD,2026-12-01T09:30:00Z
zumper-rental-ops-pack-0003,Proptech Real Estate Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Zumper Rental Ops Pack on Gumroad for $99 USD one-time](https://benthepythondev.gumroad.com/l/qulzg?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Craigslist Real Estate Ops Pack

For Craigslist snapshots, retain the post ID and a separate unit key. Review reposts before counting new inventory. You supply permitted exports for both sources.

`craigslist-real-estate-ops-pack_workflow.json`

Follow the same n8n setup as Zumper Rental Ops Pack above.

First three of 600 rows in `craigslist-real-estate-ops-pack_sample_600.csv`

```csv
id,entity_name,metric_value,currency,captured_at
craigslist-real-estate-ops-pack-0001,Proptech Real Estate Record 1,52.75,USD,2026-12-01T09:15:00Z
craigslist-real-estate-ops-pack-0002,Proptech Real Estate Record 2,56.50,USD,2026-12-01T09:30:00Z
craigslist-real-estate-ops-pack-0003,Proptech Real Estate Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Craigslist Real Estate Ops Pack on Gumroad for $99 USD one-time](https://benthepythondev.gumroad.com/l/vsdwj?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
