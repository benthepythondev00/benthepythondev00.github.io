# Check domain changes against a site inventory

Review an owned domain register alongside dated site inventories. Separate a renewal deadline from a change in the tools recorded on a site.

[Listingrail guide](https://listingrail.com/packs/domain-and-site-inventory/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## One domain needs a renewal check. Another has an inventory change.

[Download the exercise CSV](https://listingrail.com/packs/domain-and-site-inventory/worksheet.csv)

```csv
domain,days_remaining,previous_tools,current_tools,expected_review
catalog.example,7,5,5,Renewal
studio.example,90,8,6,Inventory
journal.example,40,4,4,Compare names
shop.example,0,3,2,Renewal
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(B2<=14,"Renewal",IF(C2<>D2,"Inventory","Compare names"))`

Use 14 days as a worksheet reminder. Check the registrar record for catalog.example first. The count on studio.example fell from eight tools to six, a 25% decline. Compare versioned exports before attributing that difference to a removal. On shop.example handle the deadline first and retain the inventory change for follow-up.

## Can an unchanged count hide a migration?

Yes. Replace one analytics package with another and the count stays four. Compare the sets of names and versions on journal.example. Keep the source and observation date so an incomplete export can be distinguished from a confirmed change.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Expired Domains Ops Pack

For the domain register, keep expiration dates and renewal status in the source sheet. Zero days remaining requires a date check outside the positive-value detector. The example cannot establish registration availability.

`expired-domains-ops-pack_workflow.json`

Run example → Sample observations → Flag material changes. Run the manual example first. The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. For your own series, replace the sample node and keep one stable ID and currency per series. The comparison requires positive values and distinct timestamps.

First three of 400 rows in `expired-domains-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,100.00,USD,2026-12-01T09:15:00Z
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,110.00,USD,2026-12-01T09:30:00Z
expired-domains-ops-pack-0001,Synthetic Agency Seo Ops Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Expired Domains Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/yvjml?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Tech Stack Detector Ops Pack

For technology inventory, feed the detector positive counts from your own software register. Keep the list of components for the name-by-name check. No live site scan is included.

`tech-stack-detector-ops-pack_workflow.json`

Follow the same n8n setup as Expired Domains Ops Pack above.

First three of 600 rows in `tech-stack-detector-ops-pack_sample_600.csv`

```csv
id,entity_name,metric_value,currency,captured_at
tech-stack-detector-ops-pack-0001,Synthetic B2B Saas Ops Record 1,100.00,USD,2026-12-01T09:15:00Z
tech-stack-detector-ops-pack-0001,Synthetic B2B Saas Ops Record 1,110.00,USD,2026-12-01T09:30:00Z
tech-stack-detector-ops-pack-0001,Synthetic B2B Saas Ops Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Tech Stack Detector Ops Pack on Gumroad for $99 USD one-time](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
