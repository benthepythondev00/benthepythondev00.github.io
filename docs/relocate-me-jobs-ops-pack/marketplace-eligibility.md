# Marketplace eligibility: Relocate.me Jobs Ops Pack (`factory_bundles:relocate-me-jobs-ops-pack`)

Date: 2026-12-16
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)

## Exact product audit (before any staging)

The exact source archive is `products/relocate-me-jobs-ops-pack/files/relocate-me-jobs-ops-pack.zip`
from `/opt/income-engine/data/factories/high_aov_bundle/relocate-me-jobs-ops-pack/files/`:

- Byte size: 6,709 bytes; SHA-256 `90fb6de1fcf4a56acd278e9a90186933e9465a2f6e00f61c5e73f1e31260f962`.
- Contents: `relocate-me-jobs-ops-pack_workflow.json` (2,728 bytes), `relocate-me-jobs-ops-pack_sample_500.csv`
  (49,770 bytes), `relocate-me-jobs-ops-pack_calculator.csv` (477 bytes), `NOTION_TEMPLATE.md` (156 bytes),
  `PLAYBOOK.md` (1,235 bytes).
- Synthetic fixture: the 500-row CSV has 167 distinct `id` values across 3 observations each (one series has
  2 observations) in USD. Running the exact ZIP workflow's **Flag material changes** Code node on all 500 rows
  through `scripts/run_n8n_code_node.mjs` returns 333 flags with `change_percent` values only `10` and `-25.45`;
  the built-in **Sample observations** node returns 3 rows and the chain returns +10% and -25.45%.
- Calculator: parsing the raw `csv.reader` 2D grid (A1..D7) confirms C6 is `=C2*C4/60` and C7 is
  `=C6*C3-C5`. Default inputs C2=500, C3=65, C4=0, C5=0 resolve to 0 hours and $0 net. The PLAYBOOK example
  C2=600, C3=65, C4=1, C5=50 resolves to 10 hours and $600 net, matching the playbook text.
- Notion file: 156 bytes and 5 lines naming only "Master Dashboard" and three views (Table, Pipeline, Alerts);
  no database properties, relations, filters, formulas or template link. Notion template gallery rejected.

## n8n.io official rules checked 2026-12-16

- Creator access: anyone can register a free creator account at `https://creators.n8n.io/dashboard`; new creators
  can submit one template at a time and wait for approval; after 3 approved templates the account becomes a
  verified creator, gets a badge, can submit batches of up to four and can offer paid templates. Review usually
  takes within a week (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`).
- Submission process: export the workflow as JSON, import it into a fresh workflow, follow the setup steps, remove
  secrets/private identifiers, add one yellow overview note (100–300 words with `### How it works`, `### Setup`
  and optional `### Customization`) in the top-left corner plus section notes for 4+ nodes, and submit the JSON
  at the Creator portal (`https://docs.n8n.io/contribute/create-templates`,
  `https://docs.n8n.io/contribute/create-templates/submission-guidelines`,
  `https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines`).
- Fees: listing on the Creator Hub is free and n8n publishes no commission or payout rate for templates. n8n
  takes no payment for you; the docs state "You're responsible for tracking payments, delivering the template
  after someone buys it, and keeping it accessible to the buyer. Failure to deliver a paid template may result
  in account suspension or a ban." Third-party sample on 2026-11-06: 657 of 5,775 templates sampled were paid,
  median $20, 58% linked Gumroad, but this is not an official price rule
  (`https://agenthustles.com/answers/sell-ai-automation-templates/`).
- Exclusivity: no exclusivity term was found in the public creator docs. The Self-Serve Terms say published
  workflow templates are publicly accessible and you retain rights while granting n8n a worldwide, royalty-free,
  non-exclusive, transferable, sublicensable right to use, modify and distribute Community Materials
  (`https://n8n.io/legal/self-serve-terms/`). The existing $79 Gumroad listing stays live in parallel.
- Prohibited content and promotion: published templates must not contain personal data, credentials or sensitive
  information, must not infringe IP/privacy/trademark rights, must not be deceptive, must not give the impression
  that services originate from someone else without authority, must not contain advertising or promotion for
  another company or site, and must not contain malicious code. Plagiarism can lead to an account ban
  (`https://n8n.io/legal/self-serve-terms/`,
  `https://docs.n8n.io/contribute/create-templates/submission-guidelines`).
- Originality and AI disclosure: AI-assisted workflows and instructions are welcome when reviewed and tested;
  unreviewed AI output, near-identical batches and copies are rejected. The listing records `aiAssisted: true`
  and every claim is tested; the workflow uses our own tested pack logic and synthetic sample data only.
- Duplicate limits: search the library before building and fill a gap or improve an existing approach. API search
  on 2026-12-16: `search=relocate` returned 3 unrelated workflows (bank CSV spending, employee offboarding),
  `search=Relocation.me` returned 0, `search=Relocation.me Jobs Ops Pack` matched generic staff-role
  workflows, and `search=job postings` returned 17 workflows but none doing repeated CSV metric snapshot
  variance. The closest direct neighbour is workflow 24937 (planned versus actual ledger variances), which uses
  form inputs, monthly splits and ZIP/CSV downloads instead of per-series timestamp deltas.
- Tested release: no live n8n instance is available on this box, so the staged workflow was validated
  structurally and its Code nodes were run under Node v22.23.4 through `scripts/run_n8n_code_node.mjs`; the
  JSON must be imported into a fresh n8n workflow and run once before Creator portal submission.

## Fit decision and staged lifecycle

- Fit: eligible as a free n8n.io template now. The exact ZIP has a working 3-node workflow and calculator; the
  staged template adds n8n's required sticky notes, a CSV input node and a configurable threshold while
  preserving the exact pack logic (verified parity on all 500 fixture rows). Paid n8n listing is not available
  yet because new creators must first have 3 approved templates.
- Rejected now: Notion template gallery (exact Notion file is a 5-line outline with no duplicable template);
  paid n8n listing now (verification gate); Apify/RapidAPI/MCPize/Chrome/Roblox (wrong asset type).
- Staged: true at `products/relocate-me-jobs-ops-pack/n8n/` (workflow.json, description.md, listing.json,
  status.json, sample/). Verified by `tests/test_relocate_me_n8n_crosslist.py`.
- Submitted: false. No upload, post, spend, signup, outreach or permission change was performed. No n8n creator
  credential or saved session exists in the engine credential registry or saved browser sessions; submission
  requires Ben's creator account at `https://creators.n8n.io/dashboard` and a fresh n8n import test.
- Verified public: false, `publicBuyerUrl: null`. Only a public HTTP 200 n8n.io workflow page for this exact
  template counts as live. The source Gumroad listing remains live at
  `https://benthepythondev.gumroad.com/l/pnjpnt` but is not the destination listing.

## Outcomes tracked separately

- Referral: 0 visits, tagged `utm_source=n8n_template` on the source-product link kept in `sample/README.md`
  (not inside the n8n template).
- First use: 0; defined as copies/imports of the free n8n template (n8n exposes no public clipboard count, so
  page views and creator-reported uses are recorded separately).
- Paid: 0 orders / $0 gross revenue; paid n8n checkouts are not possible until verified-creator status.

## Searchable marketplaces and free organic entry points for this buyer task

### Indexed discovery (searchable, crawlable pages)

- n8n.io/workflows free template via Creator Hub (`https://n8n.io/workflows/`, 14,336 workflows listed on
  2026-12-16): server-rendered pages, library search and categories; #1 cited source for n8n buying queries
  in engine memory. Status: staged workflow ready, not submitted (new creator submits one template at a time).
- Public GitHub source repo `benthepythondev00/benthepythondev00.github.io` carrying the free MIT starter at
  `oss/relocate-me-jobs-ops-pack/` and the public docs page
  `https://benthepythondev00.github.io/oss/relocate-me-jobs-ops-pack/` (existing, from PR #186). The README
  already links the $79 Gumroad pack with `utm_source=github_oss`.
- n8n Community forum "Built with n8n" post or relevant job-ops replies as drafts for Ben only (searchable
  forum, no automated posting).
- Owned Listingrail packs path in this repo (`packs/relocate-me-jobs-ops-pack/index.html`) is owned by other
  open jobs including PR #196 (do not edit here); `https://listingrail.com/packs/relocate-me-jobs-ops-pack/`
  returned HTTP 404 on 2026-12-16, so it is not counted as a live discovery surface.

### Checkout-only links (not discovery)

- Gumroad product page `https://benthepythondev.gumroad.com/l/pnjpnt` ($79 one-time): client-side React page,
  raw HTTP GET returns only a one-line title and site search shows 0 indexed Gumroad pages in engine memory;
  checkout destination, not an indexed discovery surface.
- Future n8n paid-template Buy button: indexed discovery stays on the n8n.io page; the purchase link is a
  checkout URL configured in the Creator portal only after verified-creator status, never in the workflow JSON.

## Beat the leader (top 3 n8n.io rivals by views, opened 2026-12-16)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Webpage change detection & alerts with Google Suite and hash tracking](https://n8n.io/workflows/3366-webpage-change-detection-and-alerts-with-google-suite-and-hash-tracking/) — 5,150 views, free | Requires "Google Sheets, Drive and Gmail for storing and notifying about changes."; hashes page HTML only, no numeric series or CSV validation. | Zero credentials or external accounts; validates CSV rows and compares numeric percentage changes per series. |
| [AI recruiting pipeline: Job to candidate shortlist with Apollo & Airtable](https://n8n.io/workflows/8292-ai-recruiting-pipeline-job-to-candidate-shortlist-with-apollo-and-airtable/) — 1,882 views, free | Requires "Airtable account + API access", Apollo, an LLM and LinkedIn enrichment; candidate sourcing, no recurring snapshot change review. | Built-in Manual Trigger, Edit Fields and Code nodes only; built for recurring metric review without API keys. |
| [Real-time extract of job, company, salary details via Bright Data MCP & OpenAI](https://n8n.io/workflows/4829-real-time-extract-of-job-company-salary-details-via-bright-data-mcp-and-openai/) — 935 views, free | Page warns "Community nodes can only be installed on self-hosted instances of n8n." and needs Bright Data MCP plus OpenAI; no local CSV validation. | Works on n8n Cloud or self-hosted with core nodes only; no community nodes, no scraping and no model keys. |

No install counts or per-template star ratings are published on n8n.io pages; the views above are the page's
own `views` field, and the JSON-LD aggregateRating is identical site-wide so it is not treated as a template rating.
