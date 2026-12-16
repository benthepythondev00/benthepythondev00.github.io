# Compare engagement without mixing denominators

Use an authorized account export to compare two posts on the same channel. Keep follower counts, reach, views and impressions in separate columns.

[Listingrail guide](https://listingrail.com/packs/social-profile-and-post-metrics/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## Two posts with 60 interactions can have rates of 3% and 6%.

[Download the exercise CSV](https://listingrail.com/packs/social-profile-and-post-metrics/worksheet.csv)

```csv
post,interactions,exposures,basis,expected_percent
FB-1,60,2000,reach,3
FB-2,60,1000,reach,6
TT-1,80,4000,views,2
TH-1,25,500,impressions,5
TH-2,8,0,impressions,Check
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(C2>0,ROUND(100*B2/C2,2),"Check")`

The first two Facebook posts share the same reach definition. The second reached half as many people with equal interactions. Keep the TikTok view rate and Threads impression rate in separate groups. A zero denominator on TH-2 should trigger a check even though the export contains eight interactions.

## How do I combine posts into a channel summary?

Sum interactions and exposures within the same basis and time window before dividing. For FB-1 and FB-2, 120 divided by 3,000 gives 4%. Averaging 3% and 6% would give 4.5% and overstate the smaller post’s weight. Overlapping reach can count the same person twice.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Facebook Profile Ops Pack

Use the Facebook profile ID and capture date to group posts. Preserve reach separately from the page follower count when reviewing a change.

`facebook-profile-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 400 rows in `facebook-profile-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
facebook-profile-ops-pack-0001,Dev Data Record 1,52.75,USD,2026-12-01T09:15:00Z
facebook-profile-ops-pack-0002,Dev Data Record 2,56.50,USD,2026-12-01T09:30:00Z
facebook-profile-ops-pack-0003,Dev Data Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Facebook Profile Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/kltowm?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### TikTok Profile Ops Pack

For TikTok, attach the profile ID to each video export. Compare views after the same number of hours and keep repeat views distinct from unique viewers.

`tiktok-profile-ops-pack_workflow.json`

Follow the same n8n setup as Facebook Profile Ops Pack above.

First three of 400 rows in `tiktok-profile-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
tiktok-profile-ops-pack-0001,Agency Seo Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
tiktok-profile-ops-pack-0002,Agency Seo Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
tiktok-profile-ops-pack-0003,Agency Seo Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy TikTok Profile Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/zookrm?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Threads User Posts Ops Pack

For Threads, follow one post ID over time. Apply the numeric detector to positive impression counts only and review missing observations before calculating a rate.

`threads-user-posts-ops-pack_workflow.json`

Run example → Sample observations → Flag material changes. Run the manual example first. The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. For your own series, replace the sample node and keep one stable ID and currency per series. The comparison requires positive values and distinct timestamps.

First three of 400 rows in `threads-user-posts-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
threads-user-posts-ops-pack-0001,Synthetic Dev Data Record 1,100.00,USD,2026-12-01T09:15:00Z
threads-user-posts-ops-pack-0001,Synthetic Dev Data Record 1,110.00,USD,2026-12-01T09:30:00Z
threads-user-posts-ops-pack-0001,Synthetic Dev Data Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Threads User Posts Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/fcdxen?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
