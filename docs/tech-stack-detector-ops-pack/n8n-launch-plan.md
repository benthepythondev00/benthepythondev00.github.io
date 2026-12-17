# Launch week: Flag material tech-stack metric changes in CSV snapshots (n8n.io workflow library)

Date: 2026-12-17
Source product: Tech Stack Detector Ops Pack (`factory_bundles:tech-stack-detector-ops-pack`, $99 Gumroad)

## Day 1

- Staged only (done in this job): `products/tech-stack-detector-ops-pack/n8n/workflow.json` with sticky notes, sample and listing copy, exact-ZIP QA evidence and tests; no upload, post, signup, spend or outreach. After merge, verify the public package readback at `https://benthepythondev00.github.io/products/tech-stack-detector-ops-pack/n8n/workflow.json` and `status.json` return HTTP 200, with status still `staged=true`, `submitted=false`, `verified_public=false`, `publicBuyerUrl=null`.
- Ben or an approved follow-up: sign in or create the free creator account at `https://creators.n8n.io/dashboard`, import `workflow.json` into a fresh n8n workflow, run the default sample once and confirm the 3 flagged rows (+10%, -25.45% and +200%), then submit the JSON as a free template (new creators may submit one template at a time). Do not add a checkout link to the workflow or notes.
- Engine after approval: verify the public n8n.io workflow URL returns HTTP 200 and contains the title, the default sample outputs and no Gumroad link; only then set `verified_public.status` and `publicBuyerUrl` in `products/tech-stack-detector-ops-pack/n8n/status.json`.

## Day 2-3

- Draft for Ben (not posted automatically): one n8n Community "Built with n8n" post introducing the free tech-stack metric-change review template, linking the approved n8n.io workflow page and naming what it validates, its `technologyKeyword`/`changeFilter`/`maxAbsChangePercent`/`minMetricValue` filters and its limits.
- Engine follow-up: check n8n.io library search for the 6 tracked terms in `docs/tech-stack-detector-ops-pack/n8n-listing-research.md` once the template is public and record day-7 ranks.
- Do not submit the separately staged Relocate.me Jobs or Expired Domains templates in the same batch; new creators may submit one template at a time.

## Day 4-7

- Engine: read the public n8n.io page's views field and the Gumroad referral count for `utm_source=n8n_template` separately; keep referral, first use and paid in separate fields.
- Engine: if review feedback arrives, fix only the named notes/nodes, re-run the tests and resubmit; if review exceeds 7 days, email `creators@n8n.io` with the creator account email and template id (only approved creator status unlocks paid templates after 3 approvals).
- Next experiment after the first approved template: submit a second original workflow (for example the 600-row synthetic CSV schema check) toward the 3-approval verified-creator threshold; once verified, propose a paid n8n template option priced from the documented market median (~$20) or keep the free template as the lead path to the $99 Gumroad pack.

## Measure

- Verified public n8n.io workflow page: 1 live HTTP 200 URL within 7 days of submission (review is usually under a week).
- Library rank: at least 1 of 6 tracked terms returns the template in n8n.io search by Day 7 after approval.
- Referral visits (`utm_source=n8n_template`): >= 10 by Day 30; first use (template views/imports reported) recorded separately, not counted as paid.
- Paid: 0 expected until verified-creator paid listing exists; review economics before spending or changing price, and keep the kill rule (no paid sales 30 days after a paid listing with >=100 referral views -> revisit offer).
