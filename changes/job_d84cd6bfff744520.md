---
date: 2026-12-09
job: job_d84cd6bfff744520
repo: benthepythondev00.github.io
kind: upgrade
---
Audited the SKU Audit Pack against its own claims and fixed five truth gaps a buyer would hit: 505 of 750 sample rows were stamped in 2027, no row was ever out_of_stock although the Notion watchlist filters it, the margin-squeeze view had no rows under 30%, the calculator CSV held pasted numbers (and after conversion, column-B formula refs instead of column C default_value), and the n8n Code node passed compare_at_price off as landed cost. Rebased on main, fixed all six calculator formulas to column C with real 2D-grid spreadsheet evaluation tests (50 unit tests pass), and verified the Playwright flows and crawler at 1440/390 plus 375/430/768/1024 and dark mode.
Files: scripts/build_ecom_pricing_pack.py, tests/test_ecom_pricing_pack.py, data/ecom-catalog-pricing-pack/preview.csv, ecom-catalog-pricing-pack/index.html, e2e/flows-ecom-catalog-pricing-pack.spec.ts, changes/job_d84cd6bfff744520.md
Deploy: GitHub Pages after merge; then scripts/update_ecom_pack_listing.py --execute uploads the rebuilt ZIP and copy to the live Gumroad listing, --cover attaches the cover, --check reads it back
Blocker: none
Next: run the Gumroad updater after merge, read the product back, and add /ecom-catalog-pricing-pack/ to sitemap.xml once PR #93 lands
