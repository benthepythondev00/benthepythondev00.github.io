# Marketplace eligibility: Expired Domains Ops Pack (`factory_bundles:expired-domains-ops-pack`)

Date: 2026-12-17
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)

## Exact product audit (before any staging)

The exact source archive is `products/expired-domains-ops-pack/files/expired-domains-ops-pack.zip`
from `/opt/income-engine/data/factories/high_aov_bundle/expired-domains-ops-pack/files/`:

- Byte size: 6,001 bytes; SHA-256 `d1a773dbc8575c775f0911778c8b72f57afd9e2f403dd8cdb10cbfe61fc47fbb`.
- Contents: `expired-domains-ops-pack_workflow.json` (2,726 bytes), `expired-domains-ops-pack_sample_400.csv`
  (39,361 bytes), `expired-domains-ops-pack_calculator.csv` (477 bytes), `NOTION_TEMPLATE.md` (154 bytes),
  `PLAYBOOK.md` (1,231 bytes).
- Synthetic fixture: the 400-row CSV has 134 distinct `id` values (133 series of 3 observations and 1 single
  observation) in USD. Running the exact ZIP workflow's **Flag material changes** Code node on all 400 rows
  through `scripts/run_n8n_code_node.mjs` returns 266 flags (133 rises at +10% and 133 drops at -25.45%);
  the built-in **Sample observations** node returns 3 rows (100, 110, 82) and the chain returns +10% and -25.45%.
  Conflicting values at the same timestamp and non-positive metric values stop the run with explicit errors.
- Calculator: parsing the raw `csv.reader` 2D grid (A1..D7) confirms C6 is `=C2*C4/60` and C7 is
  `=C6*C3-C5`. Default inputs C2=400, C3=65.00, C4=0, C5=0 resolve to 0 hours and $0 net. The PLAYBOOK example
  C2=600, C3=65, C4=1, C5=50 resolves to 10 hours and $600 net, matching the playbook text.
- Notion file: 154 bytes and 6 lines naming only "Expired Domains Ops Pack — Master Dashboard" and three views
  (Table, Pipeline, Alerts); no database properties, relations, filters, formulas or template link. Notion
  template gallery rejected.

## n8n.io official rules checked 2026-12-17

- Creator access: anyone can register a free creator account at `https://creators.n8n.io/dashboard`; new creators
  can submit one template at a time and wait for approval; after 3 approved templates the account becomes a
  verified creator, gets a badge, can submit batches of up to four and can offer paid templates. Review usually
  takes within a week, often sooner (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`,
  updated 6 Oct 2026).
- Submission process: export the workflow as JSON, remove secrets, personal data and references to your accounts
  or resources, import that JSON into a fresh workflow, follow your own setup instructions, check the output and
  submit the JSON at the Creator portal (`https://docs.n8n.io/contribute/create-templates`,
  `https://docs.n8n.io/contribute/create-templates/submission-guidelines`).
- Sticky notes: one yellow overview note in the top-left corner with 100–300 words using `### How it works`,
  `### Setup` and optional `### Customization`; workflows with four or more nodes also need white section notes,
  each under 50 words, grouping related nodes (`https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines`).
- Fees: listing on the Creator Hub is free and n8n publishes no commission or payout rate for templates. n8n takes
  no payment for you; creators track payments, deliver the template after purchase and keep it accessible; failure
  to deliver a paid template may result in account suspension or a ban. Third-party sample on 2026-11-06: 657 of
  5,775 templates sampled were paid, median $20, 58% linked Gumroad, but this is not an official price rule
  (`https://agenthustles.com/answers/sell-ai-automation-templates/`).
- Exclusivity: no exclusivity term was found in the public creator docs. The Self-Serve Terms (last updated
  26 October 2026) say published workflow templates are publicly accessible and users retain IP rights in their
  Community Materials while granting n8n a worldwide, royalty-free, non-exclusive, transferable and sublicensable
  right to use, modify and distribute them, and other users a non-exclusive licence to use and adapt them
  (`https://n8n.io/legal/self-serve-terms/`). The existing $59 Gumroad listing stays live in parallel.
- Prohibited content and promotion: published templates must not contain personal data, confidential information,
  credentials or sensitive information, must not infringe IP/privacy/trademark rights, must be yours to publish,
  must not be deceptive, must not give the impression that services originate from someone else without authority,
  must not contain advertising or promotion for another company or site, and must not contain malicious code; n8n
  may remove any workflow at its discretion (`https://n8n.io/legal/self-serve-terms/`).
- Originality and AI disclosure: AI-assisted workflows and instructions are welcome when reviewed and tested;
  unreviewed AI output, near-identical batches, and copied or resubmitted workflows are rejected, and plagiarism
  can lead to an account ban. The listing records `aiAssisted: true` and every claim is tested; the workflow uses
  our own pack logic and synthetic sample data only (`https://docs.n8n.io/contribute/create-templates/submission-guidelines`).
- Duplicate limits: no numeric duplicate cap is published; the guidelines require searching the library first and
  filling a gap or making a meaningful improvement, and reject near-identical batches. The repository also holds
  a separately staged, unsubmitted Relocate.me template with the same CSV metric-change core; this expired-domain
  variant adds expired-domain framing plus `onlyPriceDrops` and `maxMetricValue` budget filters. Do not submit both
  as a batch; submit one template at a time. API search on 2026-12-17: `search=expired domains` returned 2 workflows
  (18101, 0 views; 17348, 8 views — both paid-API scrapers, neither a CSV price-change reviewer);
  `search=expired-domains-ops-pack` returned 0; `search=benthepythondev` returned 0; `search=aged domains` returned
  1 unrelated scoring workflow (23103, 0 views).
- Tested release: no live n8n instance is available on this box, so the staged workflow was validated structurally
  and its Code nodes were run under Node v22.23.4 through `scripts/run_n8n_code_node.mjs`; the JSON must be imported
  into a fresh n8n workflow and run once before Creator portal submission.

## Fit decision and staged lifecycle

- Fit: eligible as a free n8n.io template now. The exact ZIP has a working 3-node workflow and calculator; the
  staged template adds n8n's required sticky notes, a CSV input node, a configurable threshold, an optional
  drop-only filter and an optional budget cap while preserving parity with the exact pack logic on all 400 fixture
  rows (266 flags). Paid n8n listing is not available yet because new creators must first have 3 approved templates.
- Rejected now: Notion template gallery (exact Notion file is a 154-byte 6-line outline with no duplicable template);
  paid n8n listing now (verification gate); Apify/RapidAPI/MCPize/Chrome/Roblox (wrong asset type).
- Staged: true at `products/expired-domains-ops-pack/n8n/` (workflow.json, description.md, listing.json,
  status.json, sample/). Verified by `tests/test_expired_domains_n8n_crosslist.py`.
- Submitted: false. No upload, post, spend, signup, outreach or permission change was performed. No n8n creator
  credential is listed in the engine credential registry; a saved browser profile `web_n8n_io` exists under
  `~/.secrets/browser-profiles` for public n8n.io pages, but no creator login was used. Submission requires Ben's
  creator account at `https://creators.n8n.io/dashboard` and a fresh n8n import test.
- Verified public: false, `publicBuyerUrl: null`. Only a public HTTP 200 n8n.io workflow page for this exact
  template counts as live. The source Gumroad listing remains live at
  `https://benthepythondev.gumroad.com/l/yvjml` ($59) but is not the destination listing.

## Outcomes tracked separately

- Referral: 0 visits, tagged `utm_source=n8n_template` on the source-product link kept in `sample/README.md`
  (not inside the n8n template JSON, sticky notes or description).
- First use: 0; defined as copies/imports of the free n8n template (n8n exposes no public clipboard count, so
  page views and creator-reported uses are recorded separately).
- Paid: 0 orders / $0 gross revenue; paid n8n checkouts are not possible until verified-creator status.

## Searchable marketplaces and free organic entry points for this buyer task

### Indexed discovery (searchable, crawlable pages)

- n8n.io/workflows free template via Creator Hub (`https://n8n.io/workflows/`, HTTP 200 on 2026-12-17): server-rendered
  pages, library search and categories; #1 cited source for n8n buying queries in engine memory. Status: staged
  workflow ready, not submitted (new creator submits one template at a time).
- Public GitHub repository `benthepythondev00/benthepythondev00.github.io` (public, searchable on GitHub): carries
  the exact pack copy, the staged n8n package under `products/expired-domains-ops-pack/`, tests and docs.
- Existing GitHub Pages buyer guide `https://benthepythondev00.github.io/how-to-get-expired-domain-data.html`
  (HTTP 200 on 2026-12-17): server-rendered tutorial for the Expired Domains Scraper actor; neutral domain-task
  page that can be referenced, not edited in this job.
- GitHub Pages public package readback URLs after merge
  (`https://benthepythondev00.github.io/products/expired-domains-ops-pack/n8n/workflow.json`, `.../status.json`):
  direct/referral surface; the GitHub Pages host is noindex per engine memory, so this is not counted as an indexed
  search surface.
- n8n Community forum "Built with n8n" post or relevant expired-domain/SEO ops replies as drafts for Ben only
  (searchable forum, no automated posting).
- Owned `packs/domain-and-site-inventory/index.html` mentions Expired Domains Ops Pack but is owned by PR #196
  (do not edit here); no external Listingrail pack URL was verified live, so it is not counted.

### Checkout-only links (not discovery)

- Gumroad product page `https://benthepythondev.gumroad.com/l/yvjml` ($59 one-time): raw HTTP GET returned a
  client-side React shell (27,898 bytes) containing the product name and $59; site search shows 0 indexed Gumroad
  pages in engine memory. It is the checkout destination, not an indexed discovery surface.
- Future n8n paid-template Buy button: indexed discovery stays on the n8n.io page; the purchase link is configured
  in the Creator portal only after verified-creator status, never in the workflow JSON.
- Apify `expired-domains-scraper` actor listing: Apify Store Terms 2.2.4.2 forbid external checkout links or
  off-platform commercial promotions, so the Gumroad pack must not be linked from the actor README or metadata;
  the neutral how-to guide stays separate.

## Beat the leader (top 3 n8n.io rivals by views, opened 2026-12-17)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Domain outbound : automate lead extraction, and targeted outreach](https://n8n.io/workflows/2821-domain-outbound-automate-lead-extraction-and-targeted-outreach/) — 3,181 views, $25 (Buy for $25) | "You provide the domain name you want to sell." The page describes Google Maps query generation, web scraping for emails, Gmail sending and Excel tracking, not price-change review; requires scraping/Gmail/Excel and is paid. | Zero credentials or external accounts; built-in nodes validate CSV rows and compare an expired-domain price series over time with percentage threshold, drop-only filter and budget cap. |
| [Domain to email extraction using Apollo API](https://n8n.io/workflows/3581-domain-to-email-extraction-using-apollo-api/) — 1,647 views, free | Requires "Apollo.io account with API access" and a "Google account with access to Google Sheets"; extracts contacts only and has no CSV validation or price movement review. | Runs offline on built-in Manual Trigger, Edit Fields and Code nodes only; flags +10% and -25.45% in the default synthetic sample and stops on conflicting duplicate timestamps. |
| [Automate SEO analysis for multiple domains with Ahrefs and Google Sheets](https://n8n.io/workflows/7010-automate-seo-analysis-for-multiple-domains-with-ahrefs-and-google-sheets/) — 656 views, $10 (Buy for $10) | Page warns "This workflow contains community nodes that are only compatible with the self-hosted version of n8n." and requires Google Sheets plus MCP credentials for seo-mcp; no local CSV validation or recurring change calculations. | Works on n8n Cloud or self-hosted with core nodes only; no community nodes, no scraping and no model keys; returns per-series percentage movement with previous/current values. |

Direct expired-domain neighbours (lower views, opened 2026-12-17):
[Monitor expired domains with ScrapeUnblocker, Google Sheets, and Gmail](https://n8n.io/workflows/17348-monitor-expired-domains-with-scrapeunblocker-google-sheets-and-gmail/)
(8 views, free; requires ScrapeUnblocker, Google Sheets and Gmail and only records newly scraped domains),
[Find high-value expired domains with DomainKits and Moz and email a CSV report](https://n8n.io/workflows/18101-find-high-value-expired-domains-with-domainkits-and-moz-and-email-a-csv-report/)
(0 views, free; requires "DomainKits Premium API Key" and "MOZ API KEy" plus SMTP and is a daily finder, not a
change reviewer), and
[Track domain expiry dates with Google Sheets and WHOIS API](https://n8n.io/workflows/13211-track-domain-expiry-dates-with-google-sheets-and-whois-api/)
(14 views, free; requires Google Sheets and RapidAPI WHOIS API and tracks expiry dates, not price movement).

No install counts or per-template star ratings are published on n8n.io pages; the views above are the API's
`totalViews` field read on 2026-12-17, and the JSON-LD aggregateRating is identical site-wide so it is not treated
as a template rating.
