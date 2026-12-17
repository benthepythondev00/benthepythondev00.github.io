---
date: 2026-12-17
job: job_ca56f09f91de47be
repo: benthepythondev00.github.io
kind: portfolio
---
Added owned-domain Pinterest Product & Article Rich Pin landing pages, three bespoke 2:3 visual search catalog mockups (1400x2100 PNG + 1000x1500 WebP), CSV/XML/JSON Pinterest Catalog feeds, Markdown twin, interactive 37-tab workbook preview + bundle savings calculator, GTM + first-party gclid/utm attribution, and quota-safe Zernio Pinterest syndication tooling for Cellwork Complete 3-Suite Collection ($79 one-time, save $18 vs $97 solo, Gumroad /l/cellwork-all-three-suite).
Files: `scripts/build_cellwork_all_three_pinterest_assets.py`, `scripts/syndicate_cellwork_all_three_pinterest.py`, `scripts/deploy_packs_to_listingrail.py`, `packs/cellwork-all-three-suite/**`, `packs/cellwork-all-three-suite.md`, `packs/llms.txt`, `packs/sitemap-packs.xml`, `tests/test_cellwork_all_three_pinterest_rich_pins.py`, `e2e/cellwork-all-three-pinterest-rich-pins.spec.ts`, `changes/job_ca56f09f91de47be.md`.
Benchmark: studied live 1440px Playwright screenshots of Tiller (`tiller.com`), Wave (`waveapps.com`), Monarch Money (`monarchmoney.com`), and Vertex42 (`vertex42.com/ExcelTemplates/wedding-planner.html`); UI & SEO skills read: `/home/paseo/.claude/skills/{frontend-design,impeccable,design-taste-frontend,design-anti-slop,ui-ux-pro-max,redesign-existing-projects,seo-page,seo-content,seo-geo,seo-schema,seo-programmatic,seo-images}/SKILL.md`.
Deploy: Deploys to `https://listingrail.com/packs/cellwork-all-three-suite/` and `/guide/` via `scripts/deploy_packs_to_listingrail.py --apply`, with sibling-preserving llms.txt and sitemap-packs.xml merges.
Blocker: None for owned-domain Rich Pins & catalog deployment (`scripts/build_packs_hub.py` is owned by open PR #196; Zernio API key lives on OVH host rather than Contabo worker, so Pin 1 Zernio syndication & hub registration are queued as follow-ups).
Next: Merge PR, deploy to `listingrail.com/packs/`, verify HTTP 200 live on all Rich Pin URLs, 2:3 PNG/WebP assets, and feeds, then syndicate Pin 1 from OVH via `scripts/syndicate_cellwork_all_three_pinterest.py --publish`.
