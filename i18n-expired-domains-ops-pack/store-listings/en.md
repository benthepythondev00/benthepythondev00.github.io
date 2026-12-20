# Expired Domains Ops Pack: offline n8n domain expiry and status split (en)

- **Locale:** `en` (English)
- **Product URL:** https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en
- **Price:** $59 USD one-time
- **Localized docs URL:** https://benthepythondev00.github.io/i18n-expired-domains-ops-pack/landing/en.md
- **Meta title:** Expired Domains Ops Pack: offline n8n domain expiry and status split | $59
- **Meta description:** Offline n8n domain candidate triage: splits 400 synthetic rows into upcoming_expiry, status_changed and past_expiry_status_unconfirmed. 3 verified reference results, Notion blueprint and calculator. $59.

## Subtitle

Offline n8n domain candidate triage with a 3-node workflow, 400 synthetic rows, 3 verified reference results, a Notion blueprint and a spreadsheet calculator.

## Store listing description

Offline n8n domain candidate triage kit. Includes a 3-node workflow, 400 synthetic rows with domain, observed_date, status and expiry_date, 3 verified reference results, a Notion blueprint and a calculator. Bring your own authorized snapshot export.

### Included in the $59 download

- Inactive 3-node n8n workflow expired-domains-ops-pack_workflow_v2.json for Domain Expiry and Status Split
- 400-row synthetic sample CSV expired-domains-ops-pack_sample_400.csv with columns domain, observed_date, status and expiry_date
- Expected sample output expired-domains-ops-pack_expected_output.json with 3 verified reference results
- Notion workspace blueprint in NOTION_TEMPLATE.md with 3 review views
- Spreadsheet calculator expired-domains-ops-pack_calculator.csv with hours saved and net savings formulas
- Setup playbook and V2 ZIP V2-expired-domains-ops-pack.zip; the original archive stays attached for reference

### Limits and scope

All domains and dates are synthetic. No WHOIS/RDAP query tool, registrar purchase integration, live feed, credentials or vendor integration is included. The original archive remains attached for reference; use the V2 ZIP and workflow. Created with AI assistance and verified in code.

## Get the kit

[Get the $59 Expired Domains Ops Pack](https://benthepythondev.gumroad.com/l/yvjml?utm_source=i18n_listing&utm_medium=localized_store&utm_campaign=factory_bundles&utm_content=en)

## Search tags

expired domains, domain expiry, domain status, n8n workflow, n8n template, domain portfolio, seo ops, csv review, domain drops, data validation, notion blueprint, offline workflow

## AEO / Buyer FAQ (en)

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
