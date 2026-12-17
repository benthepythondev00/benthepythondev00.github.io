# Listing research: Flag material price changes in expired-domain CSV snapshots (n8n.io workflow library)

Date: 2026-12-17
Store: n8n.io workflow library
Source product: Expired Domains Ops Pack ($59 one-time on Gumroad, `factory_bundles:expired-domains-ops-pack`)

## Search terms

Counts read from `GET https://api.n8n.io/api/templates/search?search=<term>&limit=1` on 2026-12-17; our staged template is not listed yet, so every rank before is not found.

- expired domains: rank before: not found of 2
- aged domains: rank before: not found of 1
- domain portfolio: rank before: not found of 48
- seo ops: rank before: not found of 234
- metric changes: rank before: not found of 9
- change detection: rank before: not found of 5

## Rivals

- [Domain outbound : automate lead extraction, and targeted outreach](https://n8n.io/workflows/2821-domain-outbound-automate-lead-extraction-and-targeted-outreach/): "Domain Outbound Machine: Automate Lead Generation, Email Extraction, and Targeted Outreach with n8n"; $25 paid; leads with Google Maps query generation, web scraping for emails, Gmail sending and Excel tracking for selling a domain ("You provide the domain name you want to sell."), not price snapshot review.
- [Domain to email extraction using Apollo API](https://n8n.io/workflows/3581-domain-to-email-extraction-using-apollo-api/): "Domain to email extraction using Apollo API"; free ($0); leads with Google Sheets and Apollo contact extraction; requires "Apollo.io account with API access" and a Google account with Sheets access.
- [Automate SEO analysis for multiple domains with Ahrefs and Google Sheets](https://n8n.io/workflows/7010-automate-seo-analysis-for-multiple-domains-with-ahrefs-and-google-sheets/): "Fetch SEO and traffic information from ahref for a list of domains in a Google Sheet."; $10 paid; page warns "This workflow contains community nodes that are only compatible with the self-hosted version of n8n." and needs Google Sheets plus seo-mcp MCP credentials.
- [Monitor expired domains with ScrapeUnblocker, Google Sheets, and Gmail](https://n8n.io/workflows/17348-monitor-expired-domains-with-scrapeunblocker-google-sheets-and-gmail/): "This workflow runs every 5 hours to scrape domain drop lists from ExpiredDomains.net (including the GoDaddy expired domains section) via ScrapeUnblocker"; free ($0); leads with scheduled drop-list scraping, Sheets dedupe and Gmail alerts; requires ScrapeUnblocker, Google Sheets and Gmail credentials.
- [Find high-value expired domains with DomainKits and Moz and email a CSV report](https://n8n.io/workflows/18101-find-high-value-expired-domains-with-domainkits-and-moz-and-email-a-csv-report/): "This workflow runs daily to find expired domain candidates in DomainKits based on a keyword, enriches them with SEO metrics from the Moz Links API, then compiles the results into a CSV report and emails it via SMTP."; free ($0); leads with daily DomainKits Premium plus Moz API lookup and an emailed CSV; requires "DomainKits Premium API Key" and "MOZ API KEy" plus SMTP credentials.
- [Track domain expiry dates with Google Sheets and WHOIS API](https://n8n.io/workflows/13211-track-domain-expiry-dates-with-google-sheets-and-whois-api/): "Automatically track domain expiry dates from Google Sheets, fetch real-time DNS expiry data via WHOIS API, and update expiry details back to your sheet"; free ($0); leads with expiry date enrichment for large domain portfolios; requires Google Sheets and a RapidAPI WHOIS API key.

## Applied

- Title: `Flag material price changes in expired-domain CSV snapshots` (59 characters).
- Headline: `Expired-domain buyers, SEO agencies and domain portfolio teams that export recurring observations from expired-domain auctions, drop lists or watchlists and want a repeatable list of material price movements without a spreadsheet macro or a paid scraping account.`
- Description: 297-word structured markdown with Who it is for, How it works, Setup and Requirements and limits. Setup states zero credentials, the five-column CSV header, `minimumPercent` default 10, `onlyPriceDrops` default false and `maxMetricValue` default 0. How it works names the exact default outputs +10% and -25.45%, the drop-only and budget-cap filters, and duplicate-timestamp conflict handling. No external links or checkout promotion appear in the workflow, sticky notes or description (n8n Self-Serve Terms forbid advertising or promotion for another company or site in published templates).
- Why: the top rivals by views are paid or credential-heavy domain lead/SEO tools, and the two direct expired-domain templates require paid scraping or SEO API accounts (ScrapeUnblocker, DomainKits Premium, Moz) and only list newly found domains. Our free template runs on built-in nodes with no credentials, validates every row, separates expired-domain series by `id` + `currency`, orders by timestamp, flags material movements and stops on conflicting observations. It adds real expired-domain buying filters (`onlyPriceDrops`, `maxMetricValue`) that none of the rivals offer and is a free entry point to the $59 Expired Domains Ops Pack, whose tested workflow, 400-row synthetic CSV and calculator it mirrors.

## Feature baseline

- Importable n8n workflow JSON: baseline (6 of 6 rivals); ours: yes, staged `products/expired-domains-ops-pack/n8n/workflow.json`, validated by `tests/test_expired_domains_n8n_crosslist.py`.
- Runs on built-in nodes without credentials or external API keys: differentiator (0 of 6 rivals; 18101 needs DomainKits Premium+Moz+SMTP, 17348 ScrapeUnblocker+Sheets+Gmail, 7010 Sheets+seo-mcp community nodes, 3581 Apollo+Sheets, 13211 Sheets+WHOIS API, 2821 scraping+Gmail+Excel); ours: yes, tested with no credential fields and no URLs.
- CSV row validation (required columns, positive values, currency format, ISO timestamps): differentiator (0 of 6 rivals); ours: yes, tested for missing columns, bad values, bad currency, bad timestamps and unclosed quotes.
- Percentage price change per expired-domain series by `id` + `currency` across repeated timestamps: differentiator (0 of 6 rivals; 13211 tracks expiry dates, 18101/17348 list domains, 23103-style scorers score one snapshot); ours: yes, tested on the default sample and the exact pack's 400-row fixture (266 flags).
- Drop-only and budget-cap filters (`onlyPriceDrops`, `maxMetricValue`): differentiator (0 of 6 rivals); ours: yes, tested by `test_only_price_drops_and_budget_cap_filters`.
- Conflict stop for differing values at the same timestamp: differentiator (0 of 6 rivals); ours: yes, tested error path.
- Scheduled trigger: not baseline (2 of 6 rivals ship a schedule: 18101 daily and 17348 every 5 hours; 13211 manual, 3581 manual, 7010 manual, 2821 not shown); ours: missing (Manual Trigger only so the imported JSON runs with no setup).
- External storage or notification step (Sheets, Gmail, SMTP, Slack, Excel): baseline (5 of 6 rivals); ours: missing (returns output items; Setup explains how to attach a destination or replace **Change settings**).
- Live domain scraping or API enrichment: baseline (6 of 6 rivals); ours: missing deliberately (offline CSV snapshots only, no scraping, no paid API keys).
- Paid-pack extras (400-row synthetic dataset, ROI calculator, Notion outline, playbook): differentiator (0 of 6 n8n rivals ship these); ours: yes in the source $59 pack, not in the free n8n template.

## AI search (GEO/AEO)

- What does this n8n workflow do?: answered by the title and the first paragraph of `description.md`: parses expired-domain observation CSV snapshots, validates rows and flags material price changes at or above a percentage threshold.
- Does the template need API keys, a Google account or a scraping service?: answered by Setup and the overview sticky note: no credentials or external services are needed.
- What CSV columns and settings does it expect?: answered by Setup: header `id,entity_name,metric_value,currency,captured_at` with optional `entity_name`, `minimumPercent` default 10, `onlyPriceDrops` default false and `maxMetricValue` default 0 (cap off).
- How can I show only price drops within my expired-domain budget?: answered by How it works and Customization: set `onlyPriceDrops` true and `maxMetricValue` above zero to keep only decreases whose new value is within the cap.
- What happens with duplicate timestamps or invalid rows?: answered by How it works and Requirements and limits: conflicting values at the same timestamp stop the run; a single observation has no comparison.
- How much does it cost?: answered by the n8n offering (free template at $0, listing.json `priceUsd: 0`); the optional $59 Expired Domains Ops Pack on Gumroad is separate and is not promoted inside the n8n template.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
