# Launch week: SaaS renewal cohort review for n8n (manual kit) (Cross-list rollout plan — research only)

Date: 2026-12-25

No packaging, upload, post, spend, signup, outreach, or permission change was performed in this research job. The rollout below sequences the approved follow-up jobs in priority order.

## Day 1
- Engine follow-up job 1 (n8n.io staging): stage a clean n8n.io companion workflow JSON in `products/saas-churn-renewal-ops-pack/n8n/` based on `START-HERE-saas-churn-renewal-ops-pack.zip` (`review_workflow.json`), adding the required yellow overview sticky note (`color: 7`, `### How it works` / `### Setup`) and zero promotional links, verified by Node tests and fresh n8n import test.
- Engine follow-up job 2 (Whop in-place enrichment): update existing live Whop listing `prod_lxNOvaZLkSXCZ` (`https://whop.com/content-rewards-45f2/saas-renewal-cohort-review-for-n8n-manual-kit/`) to replace its bare `"SaaS renewal cohort review for n8n (manual kit) (factory_bundles)"` stub copy with clear buyer-facing copy and confirm `START-HERE-saas-churn-renewal-ops-pack.zip` fulfillment (no duplicate listing).

## Day 2-3
- Engine follow-up job 3 (Listingrail `/packs/` deploy): once PR #196 merges, run `scripts/deploy_packs_to_listingrail.py --apply` so `https://listingrail.com/packs/best-saas-churn-renewal-ops-n8n-workflow-template/` returns HTTP 200 (currently 404) and register the guide in `scripts/build_packs_hub.py` `EXTRA_GUIDES`.
- Engine follow-up job 4 (Skills.sh registration): add `./oss-saas-churn-renewal-ops-pack` to `skills.sh.json` so the existing MIT `churnops` `SKILL.md` is discoverable in the Skills.sh directory ($0 cost).

## Day 4-7
- Ben manual step (only after Day 1 staging passes fresh n8n import test): submit the 1 free n8n.io template via `https://creators.n8n.io/dashboard` (1 template at a time for new creators; review ~1 week).
- Optional draft for Ben: prepare one factual "Built with n8n" community post draft summarizing the zero-credential cohort-seat change workflow (human review only; no automated posting).
- Keep Etsy ($0.20 spend + OAuth), Notion Marketplace (no live duplicable template), and Payhip ($50 sales gate) deferred until their concrete blockers clear.

## Measure
- n8n.io template approval status and public HTTP 200 URL: target approved within 7-10 days of submission (1 free template live).
- Whop `prod_lxNOvaZLkSXCZ` listing audit: target stub copy replaced, `START-HERE` ZIP verified, HTTP 200 confirmed.
- Listingrail `/packs/best-saas-churn-renewal-ops-n8n-workflow-template/`: target HTTP 200 live and listed in `/packs/sitemap-packs.xml`.
- Separate outcome counters (referral visits, template imports/uses, paid orders on Gumroad/Whop): baseline 0 across all three; review at Day 7 and Day 30.
