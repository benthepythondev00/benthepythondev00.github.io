---
date: 2026-12-22
job: job_e018cfbd451943ef
repo: benthepythondev00.github.io
kind: portfolio
---
Published the existing SSR Listingrail buyer guide for the EU & UK Public Procurement Tender Alerts Ops Pack on listingrail.com/packs/ and added the brief's sourced Google site-query zero-results and AI crawler robots facts; hardened deploy verification to assert root llms.txt, sitemap.xml and sitemap-packs.xml links before reporting live.
Files: scripts/build_eu_uk_public_procurement_tender_alerts_ops_pack_page.py, packs/best-eu-uk-public-procurement-tender-alerts-ops-n8n-workflow-template/index.html, scripts/deploy_packs_to_listingrail.py, tests/test_eu_uk_public_procurement_tender_alerts_ops_pack_page.py, changes/job_e018cfbd451943ef.md.
Deploy: listingrail.com /packs/ sync after merge (scripts/deploy_packs_to_listingrail.py --apply); verify GET and HEAD HTTP 200 on the page, root llms.txt, root sitemap.xml, packs/llms.txt and sitemap-packs.xml.
Blocker: none.
Next: verify live Listingrail and GitHub Pages URLs after merge, register the slug in scripts/build_packs_hub.py EXTRA_GUIDES once PR #196 merges, and preserve /packs/ plus root discovery merges in the api-selling Listingrail deploy script follow-up.
