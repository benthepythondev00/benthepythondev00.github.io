# Tech Stack Detector Ops Pack: n8n two-scan confirmation, 600 synthetic rows & ROI calculator (en)

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** $99 USD one-time
- **Localized docs URL:** https://benthepythondev00.github.io/i18n-tech-stack-detector-ops-pack/landing/en.md
- **Meta title:** Tech Stack Detector Ops Pack | n8n two-scan kit | $99
- **Meta description:** Offline n8n kit that confirms new tech-stack dependencies only after two complete high-confidence scans and ignores failed scans. 600 synthetic rows, $99.

## Subtitle

Offline n8n kit that confirms new tech-stack dependencies only after two complete high-confidence scans and ignores failed scans. Includes 600 synthetic rows, a 3-node workflow, expected output, Notion outline and ROI calculator.

## Store listing description

Offline n8n tech-stack change verifier. Ignores failed scans and detections below 0.7 confidence, and marks a dependency confirmed_added only after two consecutive complete scans after baseline. Includes 600 synthetic rows, expected output, Notion blueprint and ROI calculator. Bring your own data.

### Included in the $99 download

- Inactive 3-node n8n workflow (tech-stack-detector-ops-pack_workflow_v2.json) that runs without credentials
- 600 synthetic rows in tech-stack-detector-ops-pack_sample_600.csv with columns domain, technology, timestamp, confidence and scan_status
- Expected output (tech-stack-detector-ops-pack_expected_output.json) with 2 verified results: confirmed_added, unconfirmed_change and failed_scans_ignored 1
- Notion blueprint with Master Dashboard views Confirmed Additions, Unconfirmed Changes and Failed Scans
- ROI spreadsheet calculator with C6 = C2*C4/60 and C7 = C6*C3-C5
- Setup playbook and V2 archive; the original archive stays attached for reference

### Limits and scope

For your own data you connect a CSV reader mapped to domain, technology, timestamp, confidence and scan_status. No live web scanner, crawler, live feed, credentials or vendor integration is included. All domains and scan records are synthetic. Open the V2 ZIP first; the original archive remains attached for reference. The workflow ignores failed scans, detections below 0.7 confidence, and single-scan additions. Created with AI assistance and verified in code.

## Get the kit

[Get the $99 Tech Stack Detector Ops Pack](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

## Search tags

tech stack, n8n workflow, change detection, csv dataset, two-scan check, tech stack audit, saas ops, n8n template, failed scan filter, synthetic data, ops pack, dependency check

## AEO / Buyer FAQ (en)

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
