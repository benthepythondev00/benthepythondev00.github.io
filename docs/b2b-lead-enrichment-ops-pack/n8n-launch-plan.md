# Launch week: Review B2B account enrichment coverage changes in CSV snapshots (n8n.io)

Date: 2026-12-21

## Day 1
- Engine job: merge this PR so `products/b2b-lead-enrichment-ops-pack/n8n/` and `docs/b2b-lead-enrichment-ops-pack/` are committed and verified on `main`.
- Ben (one-time creator portal step, only after importing `workflow.json` into a fresh n8n instance and verifying the 3 sample flags): submit `products/b2b-lead-enrichment-ops-pack/n8n/workflow.json` and `description.md` as a free template at `https://creators.n8n.io/dashboard` (one template at a time; never batch with other staged packs).

## Day 2-3
- Engine job: once n8n approves the template, verify the public `https://n8n.io/workflows/<id>-.../` URL returns HTTP 200 and update `status.json` (`submitted: true`, `verified_public: true`, `publicBuyerUrl`).
- Draft for Ben (do not auto-post): one short post in `https://community.n8n.io/` (Built with n8n) sharing the credential-free CSV complete-account coverage review workflow, explaining the 10% threshold and timestamp-conflict guard, with no sales pitch or Gumroad link inside the template.

## Day 4-7
- Engine job: re-check all six tracked `api.n8n.io/api/templates/search` terms from `docs/b2b-lead-enrichment-ops-pack/n8n-listing-research.md` and record Day 7 ranks.
- Engine job: track template page views (`first_use` proxy), `utm_source=n8n_template` referrals from `sample/README.md`, and paid Gumroad orders separately.

## Measure
- Template approved and public HTTP 200 on `n8n.io/workflows/`: 1 verified public URL
- Search visibility: listed in top 10 for `b2b lead enrichment` and `account enrichment` by Day 7 after approval
- Outcomes tracked separately: `referral` (`utm_source=n8n_template`), `first_use` (n8n views/uses), and `paid` (Gumroad orders) logged without conflating free discovery with paid conversion
- Paid n8n upgrade gate: only consider adding a paid Creator portal listing after 3 approved free templates grant verified-creator status
