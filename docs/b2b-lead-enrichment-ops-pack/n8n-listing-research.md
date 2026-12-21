# Listing research: Review B2B account enrichment coverage changes in CSV snapshots (n8n.io)

Date: 2026-12-21
Store: n8n.io workflow library (`https://n8n.io/workflows/`)

## Search terms

Totals read from `https://api.n8n.io/api/templates/search` on 2026-12-21; our template is not yet submitted so rank before is not found for every term.

- b2b lead enrichment: rank before: not found of 3
- lead enrichment: rank before: not found of 26
- data enrichment: rank before: not found of 14
- enrichment coverage: rank before: not found of 54
- b2b data ops: rank before: not found of 13
- account enrichment: rank before: not found of 1

## Rivals

Opened live on 2026-12-21 via `https://api.n8n.io/api/templates/workflows/<id>` and verified HTTP 200 on `n8n.io/workflows/`:

- [Lead Generation Automate on LinkedIn - Personalisation, Enrichment](https://n8n.io/workflows/4685-lead-generation-automate-on-linkedin-personalisation-enrichment/): 6-stage LinkedIn lead collection and enrichment via Apollo.io API and Google Sheets; Free (20,931 views); leads with automated LinkedIn lead scraping and personalization.
- [AI-powered lead enrichment with Bright Data MCP and Google Sheets](https://n8n.io/workflows/4589-ai-powered-lead-enrichment-with-bright-data-mcp-and-google-sheets/): HubSpot lead enrichment using Bright Data MCP and AI agent nodes; Free (5,906 views); leads with real-time HubSpot trigger and Bright Data scraping.
- [Automated B2B lead generation: Google Places, Scrape.do & AI enrichment](https://n8n.io/workflows/8448-automated-b2b-lead-generation-google-places-scrapedo-and-ai-enrichment/): Google Maps prospecting with Scrape.do website scraping and AI extraction into Google Sheets; Free (3,178 views); leads with automated business discovery and contact scraping.
- [Automated Lead Generation & Contact Enrichment with Hunter.io and Perplexity AI](https://n8n.io/workflows/3616-automated-lead-generation-and-contact-enrichment-with-hunterio-and-perplexity-ai/): Discovery, enrichment and logging pipeline using Hunter.io, Perplexity AI, Airtable and Google Sheets; $39 (2,526 views); leads with multi-tool AI prospecting.
- [Website Lead Capture with Apollo.io Enrichment, HubSpot Storage & Gmail Notifications](https://n8n.io/workflows/4618-website-lead-capture-with-apolloio-enrichment-hubspot-storage-and-gmail-notifications/): Webhook form capture enriched via Apollo.io and stored in HubSpot with Gmail alerts; Free (2,123 views); leads with inbound form-to-CRM automation.

## Applied

- Title: Review B2B account enrichment coverage changes in CSV snapshots
- Headline: Validate recurring B2B complete-account CSV exports and flag material coverage shifts per cohort without external APIs or credentials.
- Description: `products/b2b-lead-enrichment-ops-pack/n8n/description.md` (four concise sections: Who it is for, How it works, Setup, Requirements and limits; zero external URLs or promotional links per n8n Self-Serve Terms).
- Why: Every high-view B2B lead enrichment template on n8n.io requires paid third-party APIs (Apollo, Bright Data, Scrape.do, Hunter, Perplexity) and live scraping or CRM credentials. None solves deterministic offline coverage-drift auditing on exported CSV snapshots with timestamp conflict detection and filterable thresholds.

## Feature baseline

- Importable n8n JSON workflow with built-in documentation: baseline (5 of 5 rivals); ours: yes, tested by `tests/test_b2b_lead_enrichment_n8n_crosslist.py` (`StagedWorkflowStructureTest`).
- Sticky notes guiding setup and customization: baseline (4 of 5 rivals); ours: yes, 1 yellow overview note (100–300 words) plus 2 section notes (<50 words each) with zero bounding-box overlap, tested by `test_sticky_notes_follow_n8n_guidelines`.
- Third-party enrichment APIs / live scraping / CRM credentials required: baseline (5 of 5 rivals); ours: missing deliberately, zero credentials or external services required so any RevOps team can test immediately.
- RFC-4180 CSV parser with strict row validation and timestamp conflict protection: differentiator (0 of 5 rivals); ours: yes, tested by `test_validation_errors_are_explicit` and `test_full_pack_fixture_parity_with_exact_zip_workflow`.
- Configurable threshold, direction, cohort keyword, complete-account floor and outlier cap filters: differentiator (0 of 5 rivals); ours: yes, tested by `test_cohort_keyword_direction_spike_and_floor_filters`.
- Exact 1,000-row synthetic fixture parity (500 flags) and raw-grid calculator verification ($250 example): differentiator (0 of 5 rivals); ours: yes, tested by `ExactZipTest`.

## AI search (GEO/AEO)

- How do I monitor B2B account enrichment coverage drops in n8n without paying for enrichment APIs?: answered by the title, Who it is for and How it works sections of `description.md` — paste recurring complete-account CSV snapshots into Coverage settings and run the two core Code nodes with zero credentials.
- What CSV columns does the B2B enrichment coverage review workflow require?: answered by Setup in `description.md` — `id,entity_name,complete_accounts,unit,captured_at` (`entity_name` is optional; `complete_accounts` must be positive; `captured_at` must be ISO 8601 with time zone).
- How does the workflow prevent silent data corruption when duplicate timestamps appear?: answered by How it works in `description.md` — conflicting readings at the same timestamp for the same cohort and unit stop the run with an explicit error instead of guessing.
- What filters are built into the template?: answered by How it works and Setup in `description.md` — `minimumPercent` (default 10), `changeFilter` (`any`, `increase`, `decrease`), `cohortKeyword`, `minCompleteAccounts` and `maxAbsChangePercent`.
- Is this template free and does it scrape websites or sync to Google Sheets?: answered by Requirements and limits in `description.md` — free core-node n8n template; does not scrape, call APIs or write to Google Sheets.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
