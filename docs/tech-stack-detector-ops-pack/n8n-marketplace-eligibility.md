# Marketplace eligibility: Tech Stack Detector Ops Pack (`factory_bundles:tech-stack-detector-ops-pack`)

Date: 2026-12-17
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)

## Exact product audit (before any staging)

The exact source archive is `products/tech-stack-detector-ops-pack/files/tech-stack-detector-ops-pack.zip`
from `/opt/income-engine/data/factories/high_aov_bundle/tech-stack-detector-ops-pack/files/`:

- Byte size: 7,538 bytes; SHA-256 `ab071cb3bcc0db1d0f711dfb2ae35f1bb4932500949ee76421076c514829111d`.
- Contents: `tech-stack-detector-ops-pack_workflow.json` (2,734 bytes), `tech-stack-detector-ops-pack_sample_600.csv`
  (60,379 bytes), `NOTION_TEMPLATE.md` (162 bytes), `tech-stack-detector-ops-pack_calculator.csv` (477 bytes),
  `PLAYBOOK.md` (1,245 bytes).
- Synthetic fixture: the 600-row CSV has 200 distinct `id` values of 3 observations each (all in USD) following
  the 100, 110, 82 pattern. Running the exact ZIP workflow's **Flag material changes** Code node on all 600 rows
  through `scripts/run_n8n_code_node.mjs` returns 400 flags (200 rises at +10% and 200 drops at -25.45%); the
  built-in **Sample observations** node returns 3 rows (100, 110, 82) and the chain returns +10% and -25.45%.
  Conflicting values at the same timestamp and non-positive metric values stop the run with explicit errors.
- Calculator: parsing the raw `csv.reader` 2D grid (A1..D7) confirms C6 is `=C2*C4/60` and C7 is
  `=C6*C3-C5`. Default inputs C2=600, C3=65.00, C4=0, C5=0 resolve to 0 hours and $0 net. The PLAYBOOK example
  C2=600, C3=65, C4=1, C5=50 resolves to 10 hours and $600 net, matching the playbook text.
- Notion file: 162 bytes and 6 lines naming only "Tech Stack Detector Ops Pack — Master Dashboard" and three
  views (Table, Pipeline, Alerts); no database properties, relations, filters, formulas or template link. Notion
  template gallery rejected.

## n8n.io official rules checked 2026-12-17

- Creator access: anyone can register a free creator account at `https://creators.n8n.io/dashboard`; new creators
  can submit one template at a time and wait for approval; after 3 approved templates the account becomes a
  verified creator, gets a badge, can submit batches of up to four and can offer paid templates. Review usually
  takes within a week, often sooner (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`,
  updated 6 Oct 2026; `https://docs.n8n.io/contribute/create-templates`).
- Submission process: export the workflow as JSON, remove secrets, personal data and references to your accounts
  or resources, import that JSON into a fresh workflow, follow your own setup instructions, check the output and
  submit the JSON at the Creator portal (`https://docs.n8n.io/contribute/create-templates`,
  `https://docs.n8n.io/contribute/create-templates/submission-guidelines`).
- Sticky notes: one yellow overview note in the top-left corner with 100–300 words using `### How it works`,
  `### Setup` and optional `### Customization`; workflows with four or more nodes also need white section notes,
  each under 50 words, grouping related nodes (`https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines`).
- Fees: listing on the Creator Hub is free and n8n publishes no commission or payout rate for templates. n8n takes
  no payment for you; creators track payments, deliver the template after purchase and keep it accessible; failure
  to deliver a paid template may result in account suspension or a ban
  (`https://docs.n8n.io/contribute/create-templates`). Third-party sample on 2026-11-06: 657 of 5,775 templates
  sampled were paid, median $20, 58% linked Gumroad, but this is not an official price rule
  (`https://agenthustles.com/answers/sell-ai-automation-templates/`).
- Exclusivity: no exclusivity term was found in the public creator docs. The Self-Serve Terms (last updated
  26 October 2026) say published workflow templates are publicly accessible and users retain IP rights in their
  Community Materials while granting n8n a worldwide, royalty-free, non-exclusive, transferable and sublicensable
  right to use, modify and distribute them, and other users a non-exclusive licence to use and adapt them
  (`https://n8n.io/legal/self-serve-terms/`). The existing $99 Gumroad listing stays live in parallel.
- Prohibited content and promotion: published templates must not contain personal data, confidential information,
  credentials or sensitive information, must not infringe IP/privacy/trademark rights, must be yours to publish,
  must not be deceptive, must not give the impression that services originate from someone else without authority,
  must not contain advertising or promotion for another company and/or site, and must not contain malicious code;
  n8n may remove any workflow at its discretion (`https://n8n.io/legal/self-serve-terms/`).
- Originality and AI disclosure: AI-assisted workflows and instructions are welcome when reviewed and tested;
  unreviewed AI output, near-identical batches, and copied or resubmitted workflows are rejected, and plagiarism
  can lead to an account ban. The listing records `aiAssisted: true` and every claim is tested; the workflow uses
  our own pack logic and synthetic sample data only
  (`https://docs.n8n.io/contribute/create-templates/submission-guidelines`).
- Duplicate limits: no numeric duplicate cap is published; the guidelines require searching the library first and
  filling a gap or making a meaningful improvement, and reject near-identical batches. The repository also holds
  separately staged, unsubmitted Relocate.me Jobs and Expired Domains n8n packages with the same CSV metric-change
  core; this tech-stack variant adds `technologyKeyword`, `changeFilter`, `maxAbsChangePercent` and `minMetricValue`
  filters and tech-stack observation framing. Do not submit them as a batch; submit one template at a time. API
  search on 2026-12-17: `search=tech stack` returned 7 workflows (top by views: 7991 605 views, 4784 392 views,
  4788 361 views; direct 23357 0 views, 20909 0 views, 24947 0 views, 22650 0 views); `search=technology stack`
  returned 3; `search=tech stack change` returned 1 (23357); `search=tech stack detector` returned 5;
  `search=tech stack monitor` returned 1 (23357); `search=website tech stack` returned 2;
  `search=tech stack detector ops pack` returned 2 unrelated token matches (20909, 14882);
  `search=benthepythondev` returned 0; `search=csv change detection` returned 1 unrelated (20935).
- Tested release: no live n8n instance is available on this box, so the staged workflow was validated structurally
  and its Code nodes were run under Node v22.23.4 through `scripts/run_n8n_code_node.mjs`; the JSON must be imported
  into a fresh n8n workflow and run once before Creator portal submission.

## Fit decision and staged lifecycle

- Fit: eligible as a free n8n.io template now. The exact ZIP has a working 3-node workflow and calculator; the
  staged template adds n8n's required sticky notes, a CSV input node, a configurable threshold, a technology
  keyword filter, a direction filter, an outlier cap and a value floor while preserving parity with the exact pack
  logic on all 600 fixture rows (400 flags). Paid n8n listing is not available yet because new creators must first
  have 3 approved templates; Notion template gallery is rejected because the exact Notion file is a 162-byte 6-line
  outline with no duplicable template; Apify/RapidAPI/MCPize/Chrome/Roblox are the wrong asset type.
- Staged: true at `products/tech-stack-detector-ops-pack/n8n/` (workflow.json, description.md, listing.json,
  status.json, sample/). Verified by `tests/test_tech_stack_detector_n8n_crosslist.py`.
- Submitted: false. No upload, post, spend, signup, outreach or permission change was performed. No n8n creator
  credential is listed in the engine credential registry; a saved browser profile `web_n8n_io` exists under
  `~/.secrets/browser-profiles` for public n8n.io pages, but no creator login was used. Submission requires Ben's
  creator account at `https://creators.n8n.io/dashboard` and a fresh n8n import test.
- Verified public: false, `publicBuyerUrl: null`. Only a public HTTP 200 n8n.io workflow page for this exact
  template counts as live. The source Gumroad listing remains live at
  `https://benthepythondev.gumroad.com/l/ntqopa` ($99) but is not the destination listing.

## Outcomes tracked separately

- Referral: 0 visits, tagged `utm_source=n8n_template` on the source-product link kept in `sample/README.md`
  (not inside the n8n template JSON, sticky notes or description).
- First use: 0; defined as copies/imports of the free n8n template (n8n exposes no public clipboard count, so
  page views and creator-reported uses are recorded separately).
- Paid: 0 orders / $0 gross revenue; paid n8n checkouts are not possible until verified-creator status.

## Searchable marketplaces and free organic entry points for this buyer task

### Indexed discovery (searchable, crawlable pages)

- n8n.io/workflows free template via Creator Hub (`https://n8n.io/workflows/`, HTTP 200 on 2026-12-17):
  server-rendered pages, library search and categories; #1 cited source for n8n buying queries in engine memory.
  Status: staged workflow ready, not submitted (new creator submits one template at a time).
- Public GitHub repository `benthepythondev00/benthepythondev00.github.io` (public, searchable on GitHub):
  carries the exact pack copy, the staged n8n package under `products/tech-stack-detector-ops-pack/`, tests and docs.
- Existing GitHub Pages buyer pages `https://benthepythondev00.github.io/tech-stack-detector-ops-pack/` (added by
  #199) and `https://benthepythondev00.github.io/how-to-get-website-tech-stack-data.html` (tutorial for the live
  Apify Tech Stack Detector actor): server-rendered, not edited in this job; the GitHub Pages host is noindex per
  engine memory, so these are referral/AI-crawler surfaces, not indexed search surfaces.
- GitHub Pages public package readback URLs after merge
  (`https://benthepythondev00.github.io/products/tech-stack-detector-ops-pack/n8n/workflow.json`, `.../status.json`):
  direct/referral surface only (noindex host).
- n8n Community forum "Built with n8n" post or relevant tech-stack CSV ops replies as drafts for Ben only
  (searchable forum, no automated posting).
- Owned `packs/` hub entry (PR #196 owns `packs/*`): not edited here; the 12-row public sample on the landing
  page is the neutral demo (no live scan).

### Checkout-only links (not discovery)

- Gumroad product page `https://benthepythondev.gumroad.com/l/ntqopa` ($99 one-time): raw HTTP GET renders a
  client-side React shell; site search shows 0 indexed Gumroad pages in engine memory. It is the checkout
  destination, not an indexed discovery surface.
- Future n8n paid-template Buy button: indexed discovery stays on the n8n.io page; the purchase link is configured
  in the Creator portal only after verified-creator status, never in the workflow JSON.
- Apify `tech-stack-detector` actor listing: Apify Store Terms 2.2.4.2 forbid external checkout links or
  off-platform commercial promotions, so the Gumroad pack must not be linked from the actor README or metadata;
  the neutral how-to guide stays separate.

## Beat the leader (top 3 n8n.io rivals by views, opened 2026-12-17)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Detect e-commerce platforms & technology stacks with Google Sheets](https://n8n.io/workflows/7991-detect-e-commerce-platforms-and-technology-stacks-with-google-sheets/) — 605 views, free | "A production-ready n8n workflow that automatically analyzes websites to detect e-commerce platforms, frameworks, payment gateways, and technology stacks." It fetches live sites with HTTP Request nodes ("Rate Limiting: Respectful 2-second delays between requests") and updates Google Sheets ("Updates Google Sheets with structured results"), so it needs Google Sheets and network runs and has no offline CSV validation or recurring numeric change review. | Zero credentials or external accounts; built-in nodes validate CSV rows and compare a tech-stack observation series over time with percentage threshold, keyword filter, direction filter, outlier cap and value floor. |
| [Track technology stacks & find decision makers with BuiltWith to Google Sheets](https://n8n.io/workflows/4784-track-technology-stacks-and-find-decision-makers-with-builtwith-to-google-sheets/) — 392 views, free | "🔧 What You Need BuiltWith API key n8n instance CRM integration (optional) Email/Slack for alerts" — requires a paid BuiltWith API key and Google Sheets, and tracks live vendor data rather than validating exported CSV snapshots. | Runs offline on built-in Manual Trigger, Edit Fields and Code nodes only; flags +10%, -25.45% and +200% in the default synthetic sample and stops on conflicting duplicate timestamps. |
| [Automated weekly tech stack reports with BuiltWith, GPT-4o & Gmail](https://n8n.io/workflows/4788-automated-weekly-tech-stack-reports-with-builtwith-gpt-4o-and-gmail/) — 361 views, free | "🔧 What You Need BuiltWith API access n8n instance Email service (for delivery) Google Sheets (for data storage)" plus GPT-4o/OpenAI model nodes; no row-level validation, threshold controls or reproducible test fixture. | Works on n8n Cloud or self-hosted with core nodes only; no external API, no LLM, no scraping; returns per-series percentage movement with previous/current values and deterministic filters. |

More tech-stack neighbours (opened 2026-12-17):
[Export & organize technology stack data from BuiltWith to Google Sheets](https://n8n.io/workflows/4785-export-and-organize-technology-stack-data-from-builtwith-to-google-sheets/)
(229 views, free; requires "BuiltWith API access" and Google Sheets),
[Monitor weekly website tech stack changes with Apify and data tables](https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/)
(0 views, free; direct change monitor but requires the Apify community node `@apify/n8n-nodes-apify`, an Apify
API token, n8n data tables and optional Slack/SMTP credentials; "not tested on n8n Cloud" and it scans websites),
[Detect website tech stacks with Apify and qualify sales prospects using OpenAI](https://n8n.io/workflows/20909-detect-website-tech-stacks-with-apify-and-qualify-sales-prospects-using-openai/)
(0 views, free; requires Apify, OpenAI, Google Sheets and Slack),
[Score hiring and tech stack signals with Apify, OpenAI, Sheets and Slack](https://n8n.io/workflows/24947-score-hiring-and-tech-stack-signals-with-apify-openai-sheets-and-slack/)
(0 views, free; requires the Apify community node, OpenAI, Sheets and Slack), and
[Generate Shopify churn leads with Apify reviews and tech stack enrichment](https://n8n.io/workflows/22650-generate-shopify-churn-leads-with-apify-reviews-and-tech-stack-enrichment/)
(0 views, free; requires an Apify token and three HTTP Request steps).

No install counts or per-template star ratings are published on n8n.io pages; the views above are the API's
`totalViews` field read on 2026-12-17, and the JSON-LD aggregateRating is identical site-wide so it is not treated
as a template rating.
