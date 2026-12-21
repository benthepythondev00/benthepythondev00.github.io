# Launch week: PropTech Rental Deal & Comps Ops Pack (cross-list rollout)

Date: 2026-12-21

Research-only job: this plan sequences the approved follow-up jobs after the eligibility audit in `docs/proptech-deal-ops-pack/marketplace-eligibility.md`. No uploads, posts, signups, or spend occur in this job.

## Day 1
- **n8n.io Creator Hub (follow-up staging job):** Package a clean free companion template using core nodes (`scheduleTrigger` or `manualTrigger`, `code`, `googleSheets`) with a small synthetic comps fixture (no third-party scraped rows, no promotional links inside the workflow JSON) and required yellow overview sticky note (`### How it works`, `### Setup`), import-test in a fresh n8n instance, and submit as 1 free template via `https://creators.n8n.io/dashboard` (using the existing creator credential).
- **Whop Marketplace (follow-up packaging job):** Create one $79 one-time product under verified account `biz_9yjg9N1XyXntvc`, attach the canonical 32,457-byte ZIP (`products/proptech-deal-ops-pack/files/proptech-deal-ops-pack.zip`, NEVER the stale 6,625-byte cache ZIP) and `covers/proptech-deal-ops-pack.png`, state explicit single-buyer/client-deal license terms (no "lifetime access" or scraping claims, no external checkout links), publish, and verify HTTP 200 public product page and checkout.

## Day 2-3
- **Listingrail `/packs/` SSR buyer guide (after PR #196 merges):** Publish an indexed SSR guide at `https://listingrail.com/packs/proptech-deal-ops-pack/` with a worked net-effective rent example, calculator formula verification, snapshot limits, FAQ schema, and clean checkout link.
- **Draft community post (for Ben's approval only):** Prepare one concise "Built with n8n" draft showing the weekly rental-comps CSV-to-Google-Sheets sync and net-effective concession calculation (never auto-posted).

## Day 4-7
- **Verify public placements:** Confirm HTTP 200 on the Whop product page and monitor the n8n.io creator review queue (~7 days typical review time).
- **Etsy gate (only if Ben connects Etsy OAuth and approves $0.20 spend):** Review whether to ship a synthetic-sample variant for Etsy IP safety before staging an Etsy digital download listing.

## Measure
- **Whop live verification:** Public HTTP 200 product page and working $79 checkout by Day 2 after follow-up job ships.
- **n8n.io template approval:** 1 free companion template live on `n8n.io/workflows/*` (target: reviewed within 7 days of submission) and indexed for `rental comps` / `real estate` queries.
- **Referral & first-use tracking (separate from revenue):** Tag owned-guide referrals (`utm_source=n8n_template`, `utm_source=whop_listing`); record template views, guide visits, and paid orders separately at Day 7 and Day 30.
- **Paid conversion baseline:** Track first paid order ($79 one-time) across Gumroad + Whop; keep 60-day kill/re-scope criterion ($29 single-market pack test if 0 sales after 60 days live across indexed surfaces).
