---
date: 2026-12-23
job: job_403b3de19eb842dc
repo: benthepythondev00.github.io
kind: portfolio
---

Published the owned SSR listing preview at https://listingrail.com/packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/ for the live Gumroad listing /l/kiqny: direct checkout link, only the two sourced n8n.io templates (n8n 9893 Google Sheets/BrowserAct/Slack MAP alerts; n8n 21451 Amazon ASIN MAP check via ScrapeHero), explicit note that the Gumroad raw fetch returned only its title so body copy is not crawlable in this check, and no invented price, review, rating or number; reused host packs.css layout, GTM-PQG7BMFT and packs.js gclid/utm capture and checked 1440px and 390px renders.
Files: scripts/build_competitor_price_stock_map_violation_ops_pack_page.py, packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/index.html, packs/llms.txt, packs/sitemap-packs.xml, packs/index.html, packs/index.md, scripts/deploy_packs_to_listingrail.py, tests/test_competitor_price_stock_map_violation_ops_pack_page.py, changes/job_403b3de19eb842dc.md.
Deploy: listingrail.com /packs/ sync after merge via scripts/deploy_packs_to_listingrail.py --apply updates packs/, packs/llms.txt, packs/sitemap-packs.xml, root llms.txt and sitemap.xml; GitHub Pages mirror deploys on merge.
Blocker: none.
Next: verify live GET and HEAD HTTP 200 on the new page, /llms.txt, /sitemap.xml and /sitemap-packs.xml after deploy; monitor AI search citations for the tracked terms.
