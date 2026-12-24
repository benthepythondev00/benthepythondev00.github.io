# Launch week: Diff Threads post CSV snapshots with author redaction (n8n.io workflow library)

Date: 2026-12-24
Source product: Threads User Posts Ops Pack (`factory_bundles:threads-user-posts-ops-pack`, $59 Gumroad)

## Day 1

- Staged only (done in this job): `products/threads-user-posts-ops-pack/n8n/workflow.json` with sticky notes, sample and listing copy, exact-ZIP QA evidence and tests; no upload, post, signup, spend or outreach. After merge, verify `https://benthepythondev00.github.io/products/threads-user-posts-ops-pack/n8n/workflow.json` and `status.json` return HTTP 200, with status still `staged=true`, `submitted=false`, `verified_public=false`, `publicBuyerUrl=null`.
- Ben or an approved follow-up: sign in or create the free creator account at `https://creators.n8n.io/dashboard`, import `workflow.json` into a fresh n8n workflow, run the default 8-row sample once and confirm the 3 redacted change items (`POST-101` edited with 1 duplicate suppressed, `POST-102` new, `POST-104` edited), then submit the JSON as a free template (new creators submit one template at a time). Do not add a checkout link to the workflow or notes.
- Engine after approval: verify the public `n8n.io/workflows/...` URL returns HTTP 200 and contains the title, the default sample behavior and no Gumroad link; only then set `verified_public.status=true` and `publicBuyerUrl` in `products/threads-user-posts-ops-pack/n8n/status.json`.

## Day 2-3

- Draft for Ben (not posted automatically): one n8n Community "Built with n8n" post introducing the free offline Threads post CSV diff and author-redaction template, linking the approved `n8n.io/workflows/...` page and explaining how it avoids Meta Threads API OAuth/500-error friction when teams already have exported CSV snapshots.
- Engine follow-up: check n8n.io library search for the 6 tracked terms in `docs/threads-user-posts-ops-pack/n8n-listing-research.md` once the template is public and record Day 7 ranks.
- Do not submit multiple staged n8n templates in the same batch; new creators submit one template at a time until 3 templates are approved.

## Day 4-7

- Engine: read the public n8n.io page's `totalViews` field and the Gumroad referral count for `utm_source=n8n_template` separately; keep referral, first use and paid in separate fields.
- Engine: if review feedback arrives, fix only the named notes/nodes, re-run `tests/test_threads_user_posts_n8n_crosslist.py` and resubmit; if review exceeds 7 days, contact `creators@n8n.io` with the creator account email and template id.
- Next experiment after the first approved template: submit a second distinct workflow toward the 3-approval verified-creator threshold; once verified, evaluate a paid n8n template tier or keep the free template as the discovery funnel for the $59 Gumroad pack.

## Measure

- Verified public n8n.io workflow page: 1 live HTTP 200 URL within 7 days of submission.
- Library rank: at least 1 of 6 tracked terms (`meta threads`, `threads posts`, `threads notion`, `threads apify`, `threads user posts`, `threads csv`) returns the template in n8n.io search by Day 7 after approval.
- Referral visits (`utm_source=n8n_template`): >= 10 by Day 30; first use (template views/imports reported) recorded separately, never conflated with paid.
- Paid: 0 expected until verified-creator paid listing or Gumroad referral conversion occurs; revisit offer if >=100 referral views produce 0 paid conversions after 30 days.
