# Check short video inventory before reuse

Reconcile a creator-owned media library against a publishing log. Keep the platform post ID, original file reference and permission record together.

[Listingrail guide](https://listingrail.com/packs/short-video-rights-and-archive-checks/) · [All worksheets](https://listingrail.com/packs/#worksheets)

## Two posts share one master file. One still needs review.

[Download the exercise CSV](https://listingrail.com/packs/short-video-rights-and-archive-checks/worksheet.csv)

```csv
post,master,permission_recorded,file_present,expected_queue
IG-01,M-17,1,1,Check scope
DY-02,M-17,0,1,Hold
SC-03,M-24,1,0,Locate original
IG-04,M-29,0,0,Hold
```

Open the free CSV in a spreadsheet. In the first empty column, enter this formula on row 2 and fill down. Compare your results with the last column of the download.

`=IF(C2<>1,"Hold",IF(D2<>1,"Locate original","Check scope"))`

IG-01 and DY-02 refer to the same footage. The second post lacks its own permission record, so it remains on hold. SC-03 has documentation but no archived original. Once the creator supplies the file, D4 becomes 1 and the row moves to a scope check.

## Is one copy enough for two platforms?

Use one master reference for matching footage but retain separate versions for edits, captions and licensed audio. Review the intended channel, usage period and documented scope for each post. An available file alone does not clear reuse.

## Pack contents

The free worksheet uses fictional data and its own columns. Each paid ZIP includes a separate five-column test dataset, a three-node n8n workflow, a Notion outline, a calculator CSV and a setup playbook. The worksheet formulas and source data are separate from the workflow.

### Instagram Video Downloader Ops Pack

For Instagram, match each Reel to a creator-provided original and keep the edit ID with the post. The workflow outline does not download media.

`instagram-video-downloader-ops-pack_workflow.json`

Schedule Trigger → Fetch Data → Upsert Sheet. The workflow ships inactive with empty node settings. Supply the schedule, an authorized HTTP source, sheet credentials, destination and matching key. Test a repeat import in a scratch sheet before enabling the schedule.

First three of 400 rows in `instagram-video-downloader-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
instagram-video-downloader-ops-pack-0001,Agency Seo Ops Record 1,52.75,USD,2026-12-01T09:15:00Z
instagram-video-downloader-ops-pack-0002,Agency Seo Ops Record 2,56.50,USD,2026-12-01T09:30:00Z
instagram-video-downloader-ops-pack-0003,Agency Seo Ops Record 3,60.25,USD,2026-12-01T09:45:00Z
```

[Buy Instagram Video Downloader Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/hngpcu?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Douyin Video & Downloader Ops Pack

For Douyin, use a separate platform key even when the master matches another upload. The manual detector compares positive archive counts. Obtain clips and verify permissions separately.

`douyin-video-downloader-ops-pack_workflow.json`

Run example → Sample observations → Flag material changes. Run the manual example first. The values 100, 110 and 82 trigger +10% and −25.45% at the 10% threshold. For your own series, replace the sample node and keep one stable ID and currency per series. The comparison requires positive values and distinct timestamps.

First three of 400 rows in `douyin-video-downloader-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
douyin-video-downloader-ops-pack-0001,Synthetic Dev Data Record 1,100.00,USD,2026-12-01T09:15:00Z
douyin-video-downloader-ops-pack-0001,Synthetic Dev Data Record 1,110.00,USD,2026-12-01T09:30:00Z
douyin-video-downloader-ops-pack-0001,Synthetic Dev Data Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Douyin Video & Downloader Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/uandnc?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

### Snapchat Stories Ops Pack

For Snapchat, keep the story ID and capture time for each authorized export. A missing snapshot requires review. It does not establish that the creator removed a story.

`snapchat-stories-ops-pack_workflow.json`

Follow the same n8n setup as Douyin Video & Downloader Ops Pack above.

First three of 400 rows in `snapchat-stories-ops-pack_sample_400.csv`

```csv
id,entity_name,metric_value,currency,captured_at
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,100.00,USD,2026-12-01T09:15:00Z
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,110.00,USD,2026-12-01T09:30:00Z
snapchat-stories-ops-pack-0001,Synthetic Dev Data Record 1,82.00,USD,2026-12-01T09:45:00Z
```

[Buy Snapchat Stories Ops Pack on Gumroad for $59 USD one-time](https://benthepythondev.gumroad.com/l/plwkgl?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=factory_bundles)

Listing prices checked 2026-12-16.
