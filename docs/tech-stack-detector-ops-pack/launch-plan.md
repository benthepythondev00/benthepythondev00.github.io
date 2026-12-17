# Launch week: Tech Stack Detector Ops Pack (Web landing / web2app)

Date: 2026-12-17

## Day 1

- Engine job (this PR): merge and deploy the landing page at `https://benthepythondev00.github.io/tech-stack-detector-ops-pack/` with the 12-row sample CSV, `llms.txt` and a 1200x630 card. Verify HTTP 200, the $99 Gumroad CTA, GTM attribution and the README link.
- Engine: keep the Gumroad checkout link as the paid path with `utm_source=landing_page&utm_medium=web_landing&utm_campaign=tech-stack-detector-ops-pack`; record referral, first use and paid outcomes separately in `products/tech-stack-detector-ops-pack/web/status.json`.
- No ad spend: the product is $99 one time with no existing traffic, so paid clicks have no measured payback.

## Day 2-3

- Engine follow-up: add a standalone pack entry to the Listingrail `/packs/` owned-domain hub and Markdown twin once PR #196 (which owns `packs/*`, `scripts/build_packs_hub.py`, `scripts/pack_examples.py` and `tests/test_packs_hub.py`) merges. The hub page is the indexed discovery surface; the GitHub Pages landing is the referral and AI-crawler surface.
- Engine follow-up, separate job: stage a free n8n.io workflow library submission for the same credential-free change detector with no checkout link or promotion in the template (n8n Self-Serve Terms). Do not upload until a creator account and fresh n8n import run are available.

## Day 4-7

- Engine: check Gumroad sales and UTM visits for the landing-page campaign; do not edit or relabel the Gumroad listing in this job.
- Engine: verify Google Search Console and Bing indexing for the Listingrail pack page once it exists; check whether the landing URL is linked from the root README and its own `llms.txt`.
- No Apify listing edit: Apify Store Terms 2.2.4.2 forbid external checkout links or off-platform commercial promotions, so the pack must not be linked from the Apify actor README. The landing page may link the Apify actor and the free how-to guide.

## Measure

- Live landing page: HTTP 200 at the exact URL with the $99 checkout link by Day 1
- Referral visits: 5 or more Gumroad visits with `utm_campaign=tech-stack-detector-ops-pack` by Day 7
- First use: 5 or more downloads of the 12-row sample CSV or workflow imports by Day 7 (count separately; no analytics script added for sample downloads)
- Paid: 1 paid $99 order by Day 30; if 0 paid orders after 30 days with 100 or more referral visits, review the offer and price before more work
