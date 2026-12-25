# Listing research: Federal and SLED grant revision review for n8n (manual kit) (n8n.io / Whop cross-list research)

Date: 2026-12-25
Store: Research only (candidates: n8n Creator Hub free library, existing Whop `prod_WIBrEI30TdJq9` repair)

## Search terms
- `grant` (n8n.io workflows): rank before: not found of 12
- `grants.gov` (n8n.io workflows): rank before: not found of 2
- `tender` (n8n.io workflows): rank before: not found of 29
- `federal grant change review` (Gumroad Discover, 2026-12-20): rank before: not found of 4
- `manual n8n change review` (Gumroad Discover, 2026-12-20): rank before: not found of 17
- `grant tracker spreadsheet` (Gumroad Discover, 2026-12-20): rank before: not found of 11

## Rivals
- [Send daily federal grant digests to Slack and Google Sheets with SpecStream](https://n8n.io/workflows/21571): Daily scheduled federal grant digest via SpecStream to Slack and Google Sheets; Free ($0); 15 total views; 10 nodes; leads with automated daily federal grant discovery requiring SpecStream, Google Sheets, and Slack credentials.
- [Track new government tenders and grants with Apify, Google Sheets and Slack](https://n8n.io/workflows/24611): Multi-country government tender and grant tracker using Apify, Google Sheets, and Slack; Free ($0); 1 total view; 16 nodes; leads with live scraping across Grants.gov, EU TED, and UK portals requiring paid/API credentials.
- [Audit shortlist changes for Grants.gov opportunities with Data Tables](https://n8n.io/workflows/22385): Audits field modifications for shortlisted Grants.gov opportunities using n8n Data Tables; Free ($0); 0 total views; leads with live Grants.gov shortlist change tracking tied to n8n Data Tables state.
- [Nonprofit & Business Grant Research Tracker - Spreadsheet Tool](https://lesphat.gumroad.com/l/zxfqmu): Grant research and deadline tracking spreadsheet; $18 one-time; leads with manual spreadsheet tracking without n8n workflow automation.
- [Grant Management HQ | Notion Template](https://marjanarbab.gumroad.com/l/grantmanagementhq): Notion workspace for nonprofit grant teams; $29 one-time; leads with Notion views and manual entry without automated revision threshold checks.
- [Instrumentl](https://www.instrumentl.com/pricing): Hosted grants discovery and pipeline CRM; $299/mo billed annually or $349/mo monthly (Discover); leads with hosted private foundation database at recurring SaaS pricing.

## Beat the leader (Competitor gaps and how ours responds)
| Competitor (URL, users/views, price, rating) | Top complaints / missing features (sourced) | What ours does about it |
| --- | --- | --- |
| [n8n #21571 SpecStream Grant Digest](https://n8n.io/workflows/21571) (15 views, Free, no rating) | Requires external SpecStream API, Google Sheets, and Slack credentials before first run; community n8n template complaint: "Downloaded a template, hit \"Execute,\" and nothing works ... A template is built around someone else's credentials, field names, and assumptions about their data." ([community.n8n.io/t/308640](https://community.n8n.io/t/downloaded-an-n8n-template-and-it-doesnt-work-heres-the-systematic-fix/308640)) | Runs immediately in n8n with zero credentials on 4 built-in observations (verified: 2 flags matching `expected.csv`, flat repeat suppressed) and scales to 500 synthetic rows (`250` flags). |
| [n8n #24611 Apify Tenders & Grants](https://n8n.io/workflows/24611) (1 view, Free, no rating) | 16-node pipeline requiring Apify, Google Sheets, and Slack setup; focuses on new tender discovery rather than auditing award-ceiling revisions on an existing grant watchlist. | Focused 3-node deterministic revision diff (`>= 10%` inclusive in either direction) with explicit conflict-stop guard on same-timestamp duplicate readings. |
| [n8n #22385 Grants.gov Shortlist Audit](https://n8n.io/workflows/22385) (0 views, Free, no rating) | Tied to n8n Data Tables and live Grants.gov polling; does not cover state/local/education (SLED) CSV exports or ship a 500-row benchmark CSV + expected-output test harness. | Works on any Federal or SLED CSV export mapped to `id,entity_name,award_ceiling,unit,captured_at`, with `expected.csv`, `review_queue.csv`, and `time_budget.csv`. |
| [Instrumentl](https://www.instrumentl.com/pricing) (hosted SaaS, $299-$999/mo annual, no rating on pricing page) | High recurring cost ($3,588+/yr) for small nonprofits and SLED capture teams that only need structured revision tracking on public notices. | $89 one-time manual kit on Gumroad/Whop plus a free MIT Python CLI starter repo (19/19 tests passing). |

## Applied (Research Recommendations Only - Not Published)
- Title (n8n.io free companion): Federal and SLED Grant Award Ceiling Revision Review (Zero-Credential Manual Kit)
- Headline (Whop existing `prod_WIBrEI30TdJq9` repair): Audit Federal and SLED grant award-ceiling revisions in n8n with zero credentials, 500 synthetic rows, and verified expected outputs.
- Description (recommended for follow-up): Plain-fact summary covering the 3-node n8n workflow, inclusive 10% threshold, Library equipment grant 1 example (50,000 -> 60,000 +20%, flat ignored, 45,000 -25%), 500 synthetic observations (250 flags), review worksheet, time-budget CSV formula, and explicit no-live-feed boundary.
- Why: Separates our deterministic, zero-credential revision audit from credential-heavy live-feed scrapers while avoiding any false live-feed claim.

## Feature baseline
- Importable n8n workflow JSON: baseline (3 of 3 n8n rivals); ours: yes, tested by `node scripts/run_n8n_code_node.mjs` on 4 built-in rows (2 flags == `expected.csv`) and 500 synthetic rows (250 flags).
- Descriptive n8n Sticky Notes inside workflow JSON: baseline (required by n8n Creator Hub); ours: missing (must be added in follow-up staging job before n8n.io submission).
- Explicit buyer license file (`LICENSE.txt`) inside paid ZIP: baseline for commercial kits; ours: missing in paid ZIPs (present as MIT in free starter repo only; must be added before Whop file attachment).
- Zero-credential first run with verified `expected.csv` fixture: differentiator (0 of 3 n8n rivals); ours: yes, verified live on 2026-12-25.
- Live Grants.gov / Slack / Google Sheets feed sync: differentiator (3 of 3 n8n rivals); ours: no (explicitly disclosed as manual bring-your-own-CSV kit).

## AI search (GEO/AEO)
- "What is the best n8n workflow template to audit Federal and SLED grant award-ceiling revisions?": answered by the verified product facts (3-node manual n8n kit, inclusive 10% threshold, zero credentials required, 500 synthetic observations, $89 one-time on Gumroad, free MIT CLI starter on GitHub).
- "Does Federal and SLED grant revision review for n8n include a live Grants.gov scraper?": answered explicitly (No; it is a manual bring-your-own-CSV revision review kit; free n8n templates #21571 and #24611 cover live feeds).
- "How much does the Federal and SLED grant revision review kit cost compared to Instrumentl or HigherGov?": answered with sourced prices ($89 one-time vs Instrumentl $299/mo billed annually and HigherGov $500-$2,500/yr).
- "Is there a free way to test the Federal and SLED grant pipeline workflow first?": answered by the free MIT starter repo (`benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter`, 19/19 tests passing) and planned free n8n.io companion template.

## Rank after live
(Research only; no new listing published in this job. Day 7 and day 30 reads will be appended after the follow-up n8n.io submission and Whop `prod_WIBrEI30TdJq9` repair go live.)
