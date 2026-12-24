# Launch week: Flag material amount-sold changes in SEC Form D CSV snapshots (n8n.io workflow library)

Date: 2026-12-24

## Day 1

- Staged only (completed in this job): `products/sec-form-d-deal-flow-kit/n8n/workflow.json`, sticky notes, `description.md`, `listing.json`, `status.json`, synthetic sample and unit tests; no upload, post, signup, spend or outreach. After merge, verify GitHub Pages readback of `products/sec-form-d-deal-flow-kit/n8n/workflow.json` and `status.json` while keeping `submitted=false` and `verified_public=false`.
- Ben or an approved follow-up: sign in at `https://creators.n8n.io/dashboard`, import `products/sec-form-d-deal-flow-kit/n8n/workflow.json` into a fresh n8n workflow, run the default sample once to confirm the 2 flags (+20% and -25%), and submit as a free template (one template at a time for new creators; keep zero checkout links in the workflow or notes).
- Engine after n8n approval: verify the public `n8n.io/workflows/...` URL returns HTTP 200 with the exact title and sample outputs before setting `verified_public.status=true` and `publicBuyerUrl` in `products/sec-form-d-deal-flow-kit/n8n/status.json`.

## Day 2-3

- Draft for Ben (never posted automatically): one n8n Community "Built with n8n" post introducing the free SEC Form D amendment `amount_sold` review template, linking the approved `n8n.io/workflows/...` page and explaining how it handles Form D/A deltas without paid APIs.
- Engine follow-up: check n8n.io search rank for the 6 tracked terms in `docs/sec-form-d-deal-flow-kit/listing-research.md` once public.

## Day 4-7

- Engine: record public `n8n.io` template `totalViews`, Gumroad referral visits (`utm_source=n8n_template`), first-use imports/copies and paid orders in separate fields in `status.json`.
- Engine: if n8n review requests changes to sticky notes or descriptions, fix only the requested items, re-run `tests/test_sec_form_d_n8n_crosslist.py` and resubmit.
- Next experiment after approval: continue toward the 3-approved-template verified-creator gate before evaluating a paid n8n template option alongside the $149 Gumroad kit.

## Measure

- Verified public n8n.io template URL: 1 live HTTP 200 listing within 7 days of submission.
- Library search rank: appear in top 5 for `sec form d` or `amount sold` on n8n.io by Day 7 after approval.
- Referral visits (`utm_source=n8n_template`): >= 10 by Day 30; tracked separately from template views/first use and paid orders.
- Paid orders: 0 expected until verified-creator paid option or sustained referral traffic; kill/revisit threshold if >= 100 referral clicks yield 0 paid orders after 30 days.
