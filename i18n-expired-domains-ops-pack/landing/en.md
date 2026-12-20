# Expired Domains Ops Pack: offline n8n domain expiry and status split

> Offline n8n domain candidate triage: splits 400 synthetic rows into upcoming_expiry, status_changed and past_expiry_status_unconfirmed. 3 verified reference results, Notion blueprint and calculator. $59.

- **Meta title:** Expired Domains Ops Pack: offline n8n domain expiry and status split | $59
- **Meta description:** Offline n8n domain candidate triage: splits 400 synthetic rows into upcoming_expiry, status_changed and past_expiry_status_unconfirmed. 3 verified reference results, Notion blueprint and calculator. $59.
- **Languages:** [English](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md) | [Deutsch](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/de.md) | [Español](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/es.md) | [Français](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/fr.md) | [Português (Brasil)](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/pt-br.md) | [日本語](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ja.md) | [한국어](https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/ko.md)
- **Price:** $59 USD one-time
- **Product URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Store listing:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/store-listings/en.md
- **LLM reference:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/en.txt

An offline n8n kit that splits upcoming domain expiries from confirmed registry status changes. Includes a 3-node workflow, 400 synthetic rows, 3 verified reference results, a Notion blueprint and a spreadsheet calculator for $59 one-time.

Expiry dates never confirm registration availability. No WHOIS/RDAP query tool, registrar purchase integration or live data source is included. Created with AI assistance and verified in code.

## What the V2 workflow splits

The 3-node workflow groups snapshots by domain, compares the latest status with the previous snapshot and sorts each domain into upcoming_expiry, status_changed or past_expiry_status_unconfirmed. Expiries within 30 days with no status change land in upcoming_expiry, a status change between snapshots lands in status_changed, and a past expiry date with no confirmed status change lands in past_expiry_status_unconfirmed. If none applies, the domain stays in monitored_unchanged.

Every output keeps available_confirmed: false and carries the note that an expiration date alone never establishes registration availability. The 400-row synthetic sample covers 300 unique domains and splits into 100 upcoming_expiry, 99 status_changed and 101 past_expiry_status_unconfirmed results.

## What is in the $59 V2 ZIP

- Inactive 3-node n8n workflow expired-domains-ops-pack_workflow_v2.json for Domain Expiry and Status Split
- 400-row synthetic sample CSV expired-domains-ops-pack_sample_400.csv with columns domain, observed_date, status and expiry_date
- Expected sample output expired-domains-ops-pack_expected_output.json with 3 verified reference results
- Notion workspace blueprint in NOTION_TEMPLATE.md with 3 review views
- Spreadsheet calculator expired-domains-ops-pack_calculator.csv with hours saved and net savings formulas
- Setup playbook and V2 ZIP V2-expired-domains-ops-pack.zip; the original archive stays attached for reference

## Run the built-in sample with no credentials

### Open the V2 ZIP first

Use V2-expired-domains-ops-pack.zip and its setup playbook. The original archive remains attached for reference only.

### Import expired-domains-ops-pack_workflow_v2.json into n8n

Leave the workflow inactive. It uses built-in n8n nodes only and needs no credentials or external API keys.

### Run the built-in sample and check 3 results

Run Sample domain registry snapshots then Split upcoming expiry vs status changes. Compare the output with expired-domains-ops-pack_expected_output.json: alpha.example is upcoming_expiry in 6 days, beta.example is status_changed at -9 days and gamma.example is past_expiry_status_unconfirmed at -18 days.

### Replace the sample with your own CSV export

Map your authorized export to domain, observed_date, status and expiry_date and test on the 400-row synthetic CSV first. Then import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your measured numbers.

## The 3 verified reference results

The built-in sample has 5 rows across 3 domains and produces these 3 output items. Every result keeps available_confirmed at false.

| Domain | Status | Expiry | Bucket |
| --- | --- | --- | --- |
| alpha.example | active | 2026-12-25 | upcoming_expiry, 6 days |
| beta.example | pending_delete | 2026-12-10 | status_changed, -9 days |
| gamma.example | active | 2026-12-01 | past_expiry_status_unconfirmed, -18 days |

An expiration date alone never establishes registration availability. Verify live registrar availability separately before you act on a domain.

## Limits and scope

All domains and dates are synthetic. No WHOIS/RDAP query tool, registrar purchase integration, live feed, credentials or vendor integration is included. The original archive remains attached for reference; use the V2 ZIP and workflow. Created with AI assistance and verified in code.

## AEO / Buyer FAQ

### What is included in the $59 V2 kit?

The V2 ZIP includes an inactive 3-node n8n workflow (expired-domains-ops-pack_workflow_v2.json), 400 synthetic rows with domain, observed_date, status and expiry_date columns, an expected output JSON with 3 verified reference results, a Notion blueprint with 3 views, a spreadsheet calculator and a setup playbook. Open the V2 ZIP first; the original archive stays attached for reference.

### How does the workflow decide each bucket?

It groups rows by domain and orders snapshots by observed_date. A status change between the latest two snapshots becomes status_changed. Otherwise an expiry date before the observed date becomes past_expiry_status_unconfirmed, an expiry within 30 days becomes upcoming_expiry and later unchanged domains stay monitored_unchanged. Every item keeps available_confirmed: false.

### Does an expiry date mean the domain is available to register?

No. An expiration date alone never establishes registration availability. Every output sets available_confirmed to false and adds that note. Verify live registrar availability separately; no WHOIS/RDAP query tool or registrar purchase integration is included.

### How do I run the built-in sample without credentials?

Open the V2 ZIP, import expired-domains-ops-pack_workflow_v2.json into n8n and leave it inactive. Run Sample domain registry snapshots then Split upcoming expiry vs status changes. Compare the 3 results with expired-domains-ops-pack_expected_output.json.

### What are the limits and is any live data included?

No live data is included. All domains and dates in the sample are synthetic, and there is no WHOIS/RDAP lookup, registrar purchase integration, scraper or scheduled sync. Bring your own authorized CSV snapshot export and map its columns. Created with AI assistance and verified in code.

## Get the kit

[Get the $59 Expired Domains Ops Pack](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

- Search tags: expired domains, domain expiry, domain status, n8n workflow, n8n template, domain portfolio, seo ops, csv review, domain drops, data validation, notion blueprint, offline workflow
- LLM reference: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/llms/en.txt
- JSON-LD: https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/jsonld/en.json
