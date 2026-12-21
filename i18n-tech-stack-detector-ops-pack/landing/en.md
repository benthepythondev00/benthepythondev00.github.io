# Tech Stack Detector Ops Pack (n8n two-scan kit)

> Offline n8n kit that confirms new tech-stack dependencies only after two complete high-confidence scans and ignores failed scans. 600 synthetic rows, $99.

- **Meta title:** Tech Stack Detector Ops Pack | n8n two-scan kit | $99
- **Meta description:** Offline n8n kit that confirms new tech-stack dependencies only after two complete high-confidence scans and ignores failed scans. 600 synthetic rows, $99.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/fr.md) | [Português (BR)](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/ko.md)
- **Price:** $99 USD one-time
- **Product URL:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/en.txt

Offline n8n tech-stack change verifier for B2B SaaS ops teams. Confirms new dependencies only after two complete scans at 0.7 confidence or higher, ignores failed scans, and includes a 600-row synthetic CSV, two reference results, a Notion blueprint and an ROI calculator for $99 one-time.

No live web scanner, crawler, live feed, credentials or vendor integration is included. All domains and scan records are synthetic. Created with AI assistance.

## What the workflow confirms

The workflow reads one row per scan observation and ignores failed scans plus detections below 0.7 confidence. It treats the first complete scan per domain as the baseline, marks only dependencies that appear in two consecutive complete scans after baseline as confirmed_added, and leaves single-scan additions as unconfirmed_change.

The built-in example returns two verified results for example.test: Stripe as confirmed_added with confirming_scans 2 and Hotjar as unconfirmed_change with confirming_scans 1, while one failed scan is counted in failed_scans_ignored. The 600 synthetic rows repeat the pattern across the sample so you can test the rule before bringing your own export.

## What is in the V2 download

- Inactive 3-node n8n workflow (tech-stack-detector-ops-pack_workflow_v2.json) that runs without credentials
- 600 synthetic rows in tech-stack-detector-ops-pack_sample_600.csv with columns domain, technology, timestamp, confidence and scan_status
- Expected output (tech-stack-detector-ops-pack_expected_output.json) with 2 verified results: confirmed_added, unconfirmed_change and failed_scans_ignored 1
- Notion blueprint with Master Dashboard views Confirmed Additions, Unconfirmed Changes and Failed Scans
- ROI spreadsheet calculator with C6 = C2*C4/60 and C7 = C6*C3-C5
- Setup playbook and V2 archive; the original archive stays attached for reference

## Run the built-in sample

### Open the V2 ZIP first

Use the V2 workflow, sample, expected output and playbook. The original archive remains attached for reference only.

### Import the inactive workflow into n8n

Import tech-stack-detector-ops-pack_workflow_v2.json into your n8n workspace and keep it inactive.

### Run the sample without credentials

Run Sample domain tech scans and Confirm added dependencies across 2 scans. Compare the two results with tech-stack-detector-ops-pack_expected_output.json: Stripe confirmed_added and Hotjar unconfirmed_change, with 1 failed scan ignored.

### Connect your own export

Replace Sample domain tech scans with a CSV reader that emits one item per row with domain, technology, timestamp, confidence and scan_status. Use authorized synthetic or exported data and keep the 0.7 confidence floor.

## Built-in example output

The built-in sample for example.test contains baseline React on 17 December 2026, one failed scan on 18 December, then Stripe and Hotjar on 19 December and Stripe again on 20 December. Stripe appears in two consecutive complete scans after baseline, while Hotjar appears once.

| Domain | Technology | Complete scans after baseline | Output |
| --- | --- | --- | --- |
| example.test | Stripe | 2 consecutive (19 and 20 Dec) | confirmed_added, confirming_scans 2 |
| example.test | Hotjar | 1 (19 Dec) | unconfirmed_change, confirming_scans 1 |
| example.test | Failed scan (18 Dec) | Ignored | failed_scans_ignored 1 |

The expected output file contains both rows for example.test. Compare your run with tech-stack-detector-ops-pack_expected_output.json.

## Limits and scope

For your own data you connect a CSV reader mapped to domain, technology, timestamp, confidence and scan_status. No live web scanner, crawler, live feed, credentials or vendor integration is included. All domains and scan records are synthetic. Open the V2 ZIP first; the original archive remains attached for reference. The workflow ignores failed scans, detections below 0.7 confidence, and single-scan additions. Created with AI assistance and verified in code.

## AEO / Buyer FAQ

### What is included in the $99 Tech Stack Detector Ops Pack?

The V2 archive includes an inactive 3-node n8n workflow, a 600-row synthetic CSV with columns domain, technology, timestamp, confidence and scan_status, a 2-row expected output JSON, a Notion blueprint, an ROI calculator and a setup playbook. The original archive remains attached for reference.

### Does the pack scan websites or make HTTP or DNS requests?

No. It reviews CSV scan observations you supply and makes no HTTP or DNS requests. For live website detection, use a separate live detector or crawler and export the observations.

### How does the two-scan confirmation rule work?

Failed scans and detections below 0.7 confidence are ignored. The first complete scan per domain is the baseline. A dependency becomes confirmed_added only when it appears in two consecutive complete scans after baseline; single-scan additions stay unconfirmed_change.

### What columns does the CSV need, and what does the sample contain?

Each row needs domain, technology, timestamp, confidence and scan_status. The sample has 600 synthetic rows and all domains and scan records are synthetic. The built-in demo uses example.test with React, Stripe, Hotjar and one failed scan.

### What does the ROI calculator compute?

Cell C6 multiplies monthly records by minutes saved per record and divides by 60; C7 multiplies those hours by the hourly rate and subtracts monthly cost. With 600 records, one minute saved per record, $65 per hour and $50 monthly cost, it returns 10 hours and $600 net monthly savings.

### Is the 600-row CSV real company data, and is the original archive included?

No. All domains and scan records are synthetic. The V2 archive is the current version; the original archive remains attached for reference only and its workflow uses the older CSV metric-change logic.

## Get the kit

[Get the $99 Tech Stack Detector Ops Pack](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

- Search tags: tech stack, n8n workflow, change detection, csv dataset, two-scan check, tech stack audit, saas ops, n8n template, failed scan filter, synthetic data, ops pack, dependency check
- LLM reference: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/jsonld/en.json
