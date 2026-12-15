---
date: 2026-12-15
job: job_c14fa2c2fdde461c
repo: benthepythondev00.github.io
kind: portfolio
---
Published the Best Buy & Price Change Monitor Ops Pack buyer guide and sample preview at listingrail.com/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/, with a prominent live link to benthepythondev/bestbuy-scraper on Apify, the verified actor facts (155 total users, 43 monthly active users, from $3.20 per 1,000 results, onlyChanges/monitorId tracking up to 5,000 SKUs over 90 days without browser scraping), the n8n Bright Data template source, and the $79 Gumroad checkout (/l/opwcmp). Added it to the /packs/ hub (12 packs), packs/llms.txt, sitemap-packs.xml, and the listingrail.com root llms.txt + sitemap.xml deploy block.
Files: `scripts/build_packs_hub.py`, `scripts/deploy_packs_to_listingrail.py`, `tests/test_packs_hub.py`, `packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/index.html`, `packs/index.html`, `packs/llms.txt`, `packs/sitemap-packs.xml`, `docs/packs/best-buy-price-change-monitor-ops-pack/listing-research.md`, `changes/job_c14fa2c2fdde461c.md`.
Deploy: GitHub Pages on merge; listingrail.com/packs sync updates root llms.txt and sitemap.xml via deploy_packs_to_listingrail.py.
Blocker: none.
Next: verify live GET and HEAD return HTTP 200 for the new page, packs/llms.txt, listingrail.com/llms.txt, sitemap-packs.xml and listingrail.com/sitemap.xml after deploy.
