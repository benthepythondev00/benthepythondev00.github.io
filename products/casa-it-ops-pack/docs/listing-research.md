# Listing research: Casa.it property price review for n8n (manual kit) (Whop)

Date: 2026-12-25
Store: Whop
Live listing: https://whop.com/content-rewards-45f2/casa-it-property-price-review-for-n8n-manual-kit/ ($99 one-time)

## Search terms

Measured on 2026-12-25 with Whop's public catalog API `GET https://api.whop.com/api/v1/products?query=<term>&first=100` (the live store search, 100 per page; shorter totals where the API returned fewer).

- n8n workflow: rank before: not found of first 100 results
- real estate automation: rank before: not found of first 100 results
- italy real estate: rank before: not found of first 100 results
- notion template: rank before: not found of first 100 results
- casa.it: rank before: not found of 7 results
- proptech: rank before: not found of 14 results

## Rivals

Opened live on Whop on 2026-12-25:

- [n8n Workflow Template Pack — 12 Flows](https://whop.com/hightechenterprise/n8n-workflow-template-pack-12-flows/): "Copy-paste n8n automations — YouTube to Telegram, AI replies, lead capture"; $29 one-time; 0 members, no reviews; leads with 12 importable n8n workflow blueprints in a Files experience and 2 gallery images.
- [10 n8n Workflow Templates Pack](https://whop.com/ai-learnix/10-n8n-workflow-templates-pack/): "10 ready-to-import n8n workflow templates to automate your business on autopilot"; $39 one-time; 0 members, no reviews; leads with 10 JSON workflows and a 28-page setup guide PDF in a Files experience.
- [N8N - 6000 Workflow Templates](https://whop.com/digital-glitzy/n8n-6k-worflows/): "Automate Smarter: 6000+ n8n Workflows!!"; $15 one-time; 1 member, no reviews; leads with a 6000-workflow volume library across 57+ categories, 3 gallery images and an N8N Templates experience.
- [n8n automization Guide](https://whop.com/n8n-workflow-automization/n8n-automization-guide/): "Master n8n: Build High-Level Autonomous Systems & Kill the Zapier Tax"; €29.99 one-time; 0 members, no reviews; leads with a self-hosted n8n manual, public forum and member chat.
- [Automation Workflow Pack](https://whop.com/nexusai-labs-ce23/automation-workflow-pack-nx/): "Escalation and tracking workflows you can paste into your helpdesk"; $79 one-time; 0 members, no reviews; leads with a helpdesk support workflows and SOP document pack across 3 experiences.
- [Real Estate Automation](https://whop.com/real-estate-automation/real-estate-automation/): "Earn 40% on Real Estate Deals Without Doing Real Estate Work"; free; 146 members, 4 reviews, 5.0 average; leads with a real estate lead-generation training community and weekly calls, not a downloadable workflow kit.
- [N8N PowerPack](https://whop.com/blinde-os/n8n-powerpack-eb/): "Stop wasting time building workflows from scratch."; $2 one-time; 179 members, 2 reviews, 5.0 average; leads with 1000+ pre-made n8n automations and plug-and-play workflow imports.

## Applied

- Title: Casa.it property price review for n8n (manual kit). The duplicate check found the existing Whop product `prod_rUv24Pt14LLWn` created for this staged kit, so the product was completed in place instead of creating a second listing.
- Headline: Casa.it Ops Pack: Italy real estate n8n & Notion workflow kit (61 characters).
- Description: states the $99 one-time price, the five included files (3-node n8n workflow JSON, 600-row sample CSV, Notion blueprint, ROI calculator CSV, playbook), the synthetic-CSV limit and no scraping credits, works with n8n/Notion/Sheets, one-time purchase and 60-day money-back guarantee. No off-platform checkout links.
- Why: generic n8n template packs on Whop sell volume (10, 12 or 6000 workflows) at $15-$39 and real estate rivals sell lead communities rather than a workflow deliverable. Our listing is the only Casa.it-specific kit combining an importable n8n workflow, a 600-row schema-check CSV, a Notion property pipeline blueprint and an ROI calculator at $99 one-time, and the buyer gets the 7,340-byte ZIP directly inside the Whop Downloads experience.

## Feature baseline

Read on the live Whop pages and catalog API on 2026-12-25; our checks are in `tests/test_casa_it_ops_whop_listing.py` and `tests/test_casa_it_ops_pack.py`.

- Instant downloadable deliverable inside a Whop product experience: baseline (4 of 5 n8n/automation file-pack rivals: 12 Flows, 10 Pack, 6000 Templates and the $79 Automation Workflow Pack); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py` and live Whop API readback (`art_N0cceQTV5VKgpC` attachment `file_MB5DWRD5XYVHi`, 7,340 bytes, SHA-256 `830539c02d2f7696236a0d911cf4bbc1f0128826dc1207cb46f6d2386239ae34`).
- Importable n8n workflow JSON: baseline (4 of 5: 12 Flows, 10 Pack, 6000 Templates and N8N PowerPack); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py` and `tests/test_casa_it_ops_pack.py`.
- Setup guide or playbook shipped with the files: baseline (3 of 5: 12 Flows includes setup steps, 10 Pack includes a 28-page setup guide PDF, 6000 Templates includes quick-start docs); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py` and `tests/test_casa_it_ops_pack.py`.
- 600-row structured sample CSV for schema and formula testing: differentiator (none of the five file-pack rivals ships a domain CSV dataset); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py`.
- Notion property pipeline blueprint: differentiator (none of the rivals names a Notion database blueprint); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py`.
- ROI payback calculator CSV: differentiator (none of the rivals ships an editable payback model); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py`.
- Casa.it and Italy real estate domain focus: differentiator (the n8n template packs are generic and the real estate leaders are lead-gen communities); ours: yes, tested by `tests/test_casa_it_ops_whop_listing.py`.

## AI search (GEO/AEO)

- What is the Casa.it Ops Pack for n8n?: answered by the description opening line and WHAT YOU GET bullets: a $99 one-time Italy real estate kit with a 3-node n8n workflow, 600-row sample CSV, Notion blueprint, ROI calculator and playbook.
- How much does the Casa.it Ops Pack cost?: answered by the live Whop checkout and description: $99 one-time, no subscription, 60-day money-back guarantee.
- Does the Casa.it Ops Pack include live Casa.it listings or scraping credits?: answered by the WHAT IT IS NOT paragraph: the 600-row CSV is synthetic schema-check data, not a live dump, and no scraping compute, proxies or hosted feeds are included.
- What files are in the Casa.it Ops Pack ZIP?: answered by the Downloads experience article and description: `casa-it-ops-pack_workflow.json`, `casa-it-ops-pack_sample_600.csv`, `NOTION_TEMPLATE.md`, `casa-it-ops-pack_calculator.csv` and `PLAYBOOK.md` in a 7.17 KB ZIP.
- Does the workflow work with n8n and Notion?: answered by the description compatibility line: n8n, Notion, and Google Sheets or Excel for the CSV files.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
