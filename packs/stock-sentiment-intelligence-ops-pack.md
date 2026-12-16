# Separate mention spikes from sentiment changes

Compare two seven-day windows ending December 16. A growing conversation can move in either direction. Keep mention counts separate from the signed sentiment index.

[Listingrail guide](https://listingrail.com/packs/stock-sentiment-intelligence-ops-pack/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## BRVQ gained 200% in mentions while its index fell 200 points.

[Download the exercise CSV](https://listingrail.com/packs/stock-sentiment-intelligence-ops-pack/worksheet.csv)

```csv
ticker,prior_mentions,latest_mentions,prior_index,current_index,expected_delta
BRVQ,80,240,100,-100,-200
AURG,120,180,100,100,0
CDRA,50,90,0,50,50
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=E2-D2`

Compute the index difference in points. Then divide the latest mention count by the previous count and subtract one. BRVQ tripled from 80 to 240. AURG rose from 120 to 180 with no shift in its score. The full six-ticker starter report moved from +40.45 to +41.64, which hides the individual reversal.

## Can the same alert handle a token discussion feed?

Use an asset identifier and a fixed time window. For example, 40 mentions rising to 46 is a 15% increase. Flag it for source review, then check that the token symbol was not reused. A missing prior window has no growth rate. These exercises describe discussion activity only.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Stock Sentiment Intelligence Ops Pack

Use positive mention counts for the change detector. Keep the signed index in a separate column because the n8n example rejects zero and negative inputs. The sentimentops report uses richer observations than the five-field CSV.

`stock-sentiment-intelligence-ops-pack_workflow.json`

Run example → Sample observations → Flag material changes. Run the manual example first. The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. For your own series, replace the sample node and keep one stable ID and currency per series. The comparison requires positive values and distinct timestamps.

First three of 400 rows in `stock-sentiment-intelligence-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
stock-sentiment-intelligence-ops-pack-0001,Synthetic Dev Data Record 1,100.00,USD,2026-12-01T09:15:00Z
stock-sentiment-intelligence-ops-pack-0001,Synthetic Dev Data Record 1,110.00,USD,2026-12-01T09:30:00Z
stock-sentiment-intelligence-ops-pack-0001,Synthetic Dev Data Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Stock Sentiment Intelligence Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/wacqv?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Crypto Intelligence Ops Pack

For a separate crypto watchlist, use a network and asset ID as the key. Keep counts apart from price data and label the unit explicitly in your sheet. This template needs a user-supplied source.

`crypto-intelligence-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 400 rows in `crypto-intelligence-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
crypto-intelligence-ops-pack-0001,Dev Data Record 1,52.75,USD,2026-12-01T09:15:00Z
crypto-intelligence-ops-pack-0002,Dev Data Record 2,56.50,USD,2026-12-01T09:30:00Z
crypto-intelligence-ops-pack-0003,Dev Data Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Crypto Intelligence Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/gkjhpr?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
