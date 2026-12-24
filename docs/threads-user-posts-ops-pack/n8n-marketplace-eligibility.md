# Marketplace eligibility: Threads User Posts Ops Pack (`factory_bundles:threads-user-posts-ops-pack`)

Date: 2026-12-24
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)

## Exact product audit (before any staging)

The exact committed source archives in `products/threads-user-posts-ops-pack/files/` are:

- Primary V2 refresh archive: `products/threads-user-posts-ops-pack/files/V2-threads-user-posts-ops-pack.zip`
  - Byte size: 5,195 bytes; SHA-256 `783d6dd831b103500d7ce19eefc5cba45a134273690d978b08bc06deade9ecb0`.
  - Contents: `PLAYBOOK.md` (1,877 bytes), `threads-user-posts-ops-pack_workflow_v2.json` (4,211 bytes), `threads-user-posts-ops-pack_sample_400.csv` (26,231 bytes), `threads-user-posts-ops-pack_expected_output.json` (467 bytes), `NOTION_TEMPLATE.md` (183 bytes), `threads-user-posts-ops-pack_calculator.csv` (477 bytes).
- Original reference archive: `products/threads-user-posts-ops-pack/files/threads-user-posts-ops-pack.zip`
  - Byte size: 6,053 bytes; SHA-256 `03af405dc4c77ef383e4da612a552e04288d0202ed4d1822150ab62bc209e3ac`.
- Synthetic fixture: `threads-user-posts-ops-pack_sample_400.csv` has 400 rows across 299 unique `post_id` values and two snapshot dates (`2026-12-18`, `2026-12-19`) with columns `post_id, author_handle, edit_timestamp, text_version, snapshot_date`. Running the exact V2 ZIP workflow's **Sample post snapshots** -> **Diff posts, suppress duplicates & redact authors** chain via `scripts/run_n8n_code_node.mjs` turns 4 built-in rows into 2 items (`POST-101` `edited_post` `v1`->`v2` `duplicates_suppressed: 1` `author_redacted: true`, and `POST-102` `new_post` `v1` `duplicates_suppressed: 0` `author_redacted: true`), matching `threads-user-posts-ops-pack_expected_output.json` exactly. Running on all 400 CSV rows returns 299 items (199 `new_post`, 100 `edited_post`, 1 duplicate suppressed, 0 leaked `author_handle` fields). Conflicting same-day versions and missing/invalid timestamps stop the run with explicit errors.
- Calculator: parsing the raw `csv.reader` 2D grid (A1..D7) confirms `C2=400`, `C3=65.00`, `C4=0`, `C5=0`, `C6==C2*C4/60`, and `C7==C6*C3-C5`. Default inputs resolve to 0 hours and $0.00 net; a realistic example (`C4=1` min/record, `C5=50` USD/mo) resolves to 6.67 hours/mo and $383.33/mo net.
- Notion file: `NOTION_TEMPLATE.md` is 183 bytes and 6 lines naming only "Threads User Posts Ops Pack — Master Dashboard" and three views (`New Posts`, `Edited Posts`, `Duplicate Suppression`); no database properties, relations, filters, formulas or duplicable template link. Notion template gallery is rejected.

## n8n.io official rules checked 2026-12-24

- Creator access: anyone can register a free creator account at `https://creators.n8n.io/dashboard`; new creators submit one template at a time and wait for review; after 3 approved templates the account becomes a verified creator, gets a badge, can submit batches of up to four and can offer paid templates (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`, HTTP 200 on 2026-12-24; `https://docs.n8n.io/contribute/create-templates/`).
- Submission process: export the workflow as JSON, strip all credentials, personal data and private resource IDs, import that JSON into a fresh n8n workflow, run it end-to-end against your setup instructions and submit via the Creator portal (`https://docs.n8n.io/contribute/create-templates/submission-guidelines/`).
- Sticky notes: one yellow overview sticky note (`color: 7`) in the top-left corner with 100–300 words containing `### How it works`, `### Setup` and optional `### Customization`; workflows with four or more nodes also include white section notes under 50 words each (`https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines/`).
- Fees: listing on the Creator Hub is free with no n8n commission. For paid templates (only after verified-creator status), creators collect payment, deliver the template and handle support directly.
- Exclusivity: no exclusivity requirement in the public creator docs. The Self-Serve Terms (`https://n8n.io/legal/self-serve-terms/`, HTTP 200 on 2026-12-24) state creators retain IP rights in Community Materials while granting n8n a worldwide, royalty-free, non-exclusive licence to distribute them. The existing $59 Gumroad listing stays live in parallel.
- Prohibited content and promotion: published templates must not contain personal data, credentials, deceptive claims or advertising/promotion for another company or site (`https://n8n.io/legal/self-serve-terms/`). Therefore no Gumroad URL or upsell appears in `workflow.json`, sticky notes or `description.md`; the tracked `utm_source=n8n_template` source link lives only in `sample/README.md`.
- Originality and AI disclosure: AI-assisted workflows are allowed when reviewed and tested; unreviewed AI output, copied workflows and near-identical batches are rejected. `listing.json` records `aiAssisted: true` and `reviewedAndTested: true`.
- Duplicate check (live API `https://api.n8n.io/api/templates/search` on 2026-12-24): `search=meta threads` returned 1 workflow (`2802` at 2,970 views); `search=threads posts` returned 15 (`2802`, `14961`, `9004`, `17057`, etc.); `search=threads csv` returned 41 generic matches (none diffing Threads CSV snapshots or redacting authors); `search=benthepythondev` returned 0. Unlike the repository's separately staged metric-change templates (`tech-stack-detector-ops-pack`, `relocate-me-jobs-ops-pack`, `expired-domains-ops-pack`), this template implements a distinct dated-snapshot post diff, duplicate-suppression and author-redaction workflow. Submit one template at a time, never as a batch.
- Tested release: no live n8n instance is available on this box, so the staged workflow was validated structurally and both Code nodes were executed via `scripts/run_n8n_code_node.mjs` under Node. Import the JSON into a fresh n8n workflow and run it once before Creator portal submission.

## Fit decision and staged lifecycle

- Fit: eligible as a free n8n.io template now. The exact V2 ZIP has a working domain workflow and calculator; the staged template adds n8n's required sticky notes, a CSV input and settings node, and four review filters (`eventFilter`, `minDuplicatesSuppressed`, `postIdPrefix`, `includeUnchanged`) while maintaining exact 299-item parity with the V2 ZIP workflow on the 400-row fixture. Paid n8n listing is rejected for immediate action until verified-creator status (3 approved templates); Notion template gallery is rejected because `NOTION_TEMPLATE.md` is a 183-byte 6-line outline without a duplicable template.
- Staged: `true` at `products/threads-user-posts-ops-pack/n8n/`. Verified by `tests/test_threads_user_posts_n8n_crosslist.py`.
- Submitted: `false`. No upload, post, spend, signup, outreach or permission change was performed. No n8n creator credential exists in the engine registry or `~/.secrets`.
- Verified public: `false`, `publicBuyerUrl: null`. Only a public HTTP 200 `n8n.io/workflows/...` page for this exact template counts as live.

## Outcomes tracked separately

- Referral: 0 visits, tagged `utm_source=n8n_template` on the source-product link in `sample/README.md` (kept out of `workflow.json` and `description.md`).
- First use: 0; defined as copies/imports of the free n8n template (recorded separately from page views and paid orders).
- Paid: 0 orders / $0 gross revenue; paid n8n checkouts are not possible until verified-creator status.

## Searchable marketplaces and free organic entry points for this buyer task

### Indexed discovery (searchable, crawlable pages)

- n8n.io/workflows free template via Creator Hub (`https://n8n.io/workflows/`, HTTP 200 on 2026-12-24): server-rendered pages, native library search and categories; top-cited surface for n8n template queries. Status: staged, `submitted=false`.
- Public GitHub repository `benthepythondev00/benthepythondev00.github.io`: public, searchable on GitHub; holds the V2 pack, staged n8n package, OSS starter (`oss-threads-user-posts-ops-pack/`) and tests.
- Existing GitHub Pages tutorial `https://benthepythondev00.github.io/how-to-get-threads-user-posts-data.html` and MCP FAQ `https://benthepythondev00.github.io/threads-mcp.html`: neutral documentation surfaces (noindex host per engine memory; not edited in this job).
- n8n Community forum (`https://community.n8n.io/`): searchable forum with active Threads API setup questions (`t/threads-api-integration/61150`, `t/need-help-for-integrate-to-meta-graph-api-for-threads-automation/305112`); draft post for Ben only in `docs/threads-user-posts-ops-pack/n8n-launch-plan.md`, no automated posting.

### Checkout-only links (not discovery)

- Gumroad product page `https://benthepythondev.gumroad.com/l/fcdxen` ($59 one-time): checkout destination only, not an indexed discovery surface.
- Future n8n paid-template Buy button: configured in the Creator portal only after verified-creator status (3 approved templates), never inside `workflow.json` or sticky notes.

## Beat the leader (top 3 n8n.io rivals by views, opened 2026-12-24)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Automatically import your Meta Threads posts into Notion](https://n8n.io/workflows/2802-automatically-import-your-meta-threads-posts-into-notion/) — 2,970 views, free | "This workflow uses the Meta Threads API to automatically retrieve your posts and import them into a Notion database." Requires obtaining a long-lived Meta Threads Developer access token + Threads ID and connecting a Notion workspace, and stores post author usernames rather than redacting them or diffing edits across snapshots. | Zero credentials or Meta Developer app setup; runs offline on built-in n8n nodes, diffs two dated CSV snapshots into `new_post`/`edited_post` events, suppresses same-day duplicates and strips `author_handle` from every item. |
| [Generate trending X, Facebook, and Threads posts with Apify, Gemini, and Buffer](https://n8n.io/workflows/14961-generate-trending-x-facebook-and-threads-posts-with-apify-gemini-and-buffer/) — 281 views, free | "This workflow automatically discovers trending topics, generates engaging social media content using AI, and publishes posts to X (Twitter) and Facebook via Buffer." Requires three paid/external credentials (Google Gemini API key, Apify API key, Buffer API access token) and does not validate or diff exported post snapshots. | Core n8n nodes only (Manual Trigger, Edit Fields, Code) with no LLM, no scraping and no external API keys; deterministic CSV parsing, conflict detection and review filters. |
| [Find hiring posts on Threads with Apify, AI filtering, and Telegram alerts](https://n8n.io/workflows/9004-find-hiring-posts-on-threads-with-apify-ai-filtering-and-telegram-alerts/) — 245 views, free | "Automatically scrape Meta Threads for posts hiring specific roles (e.g. automation engineers, video editors, graphic designers), filter true hiring intent, deduplicate, and send alerts." Requires live Threads scraping via Apify, AI filtering, Google Sheets and Telegram bot credentials; no offline CSV version diffing or author redaction. | Works on n8n Cloud or self-hosted without scraping or external accounts; flags `new_post` and `edited_post` changes across dated CSV snapshots with `author_redacted: true` and configurable `eventFilter`, `minDuplicatesSuppressed`, `postIdPrefix` and `includeUnchanged` settings. |

Additional neighbour opened 2026-12-24: [Publish AI social posts from Telegram to LinkedIn, Instagram, Facebook and Threads with OpenAI and Blotato](https://n8n.io/workflows/17057-publish-ai-social-posts-from-telegram-to-linkedin-instagram-facebook-and-threads-with-openai-and-blotato/) (204 views, free; requires Telegram bot token, OpenAI API key and the Blotato community node + API credential).

Voice of the customer (live `community.n8n.io` threads verified HTTP 200 on 2026-12-24):
- `https://community.n8n.io/t/threads-api-integration/61150`: "I'm wondering if anyone in the community has managed to succesfully integrate with the Meta Threads API? I'd love to do so but I'm getting lost in the Meta docs."
- `https://community.n8n.io/t/need-help-for-integrate-to-meta-graph-api-for-threads-automation/305112`: "Following the tutorial setup on YouTube gives a 500 error."
