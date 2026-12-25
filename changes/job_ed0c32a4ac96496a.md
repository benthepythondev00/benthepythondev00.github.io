---
date: 2026-12-25
job: job_ed0c32a4ac96496a
repo: benthepythondev00.github.io
kind: storefront
---
Added the missing indexable Listingrail SSR buyer page (/packs/cellwork-wedding-suite/), 15-minute setup guide (/packs/cellwork-wedding-suite/guide/), standalone 2:3 Pinterest visual catalog (3 PNG/WebP pins + CSV/XML/JSON feeds), ungated Excel starter copy, and Markdown twin for Cellwork Wedding Budget & Planning Suite ($39 one-time, 14 tabs, 225 formulas, 100-page A4 PDF in English and German, 60-day guarantee, personal & single-business license terms, GTM-PQG7BMFT + first-party gclid/UTM capture, and GDPR inline capture widget).
Updated packs/sitemap-packs.xml, packs/llms.txt, packs/index.html, packs/index.md, books/cellwork-wedding-suite.md, and scripts/deploy_packs_to_listingrail.py so the suite matches sibling Cellwork pages without touching files owned by open PRs.
Beat leaders (opened Dec 2026): Vertex42 ($9.95 personal / $97 pro; gap: no 100-page printable binder or German edition) -> 14 linked tabs + 100-page A4 PDF in EN+DE at $39 once; The Knot (225,597 US ratings, 4.85, free) & Zola (99,941 US ratings, 4.91, free; App Store reviews cite cluttered UI and inaccurate budget tabs) -> offline zero-macro Excel/Google Sheets workbook + live forecaster; Tiller ($99/yr = $297/3yr; gap: recurring fee, not wedding-specific) -> $39 one-time ownership with 60-day guarantee.
UI skills read: /home/paseo/.codex/skills/frontend-design/SKILL.md, /home/paseo/.claude/skills/impeccable/SKILL.md, /home/paseo/.claude/skills/design-taste-frontend/SKILL.md, /home/paseo/.claude/skills/design-anti-slop/SKILL.md, /home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md, /home/paseo/.claude/skills/redesign-existing-projects/SKILL.md. SEO skills read: seo-geo, seo-agentic, seo-schema, seo-content, seo-programmatic, seo-cluster, seo-competitor-pages.
Competitor screenshots inspected (1440px): Vertex42 Wedding Planner, Tiller Pricing, WithJoy. Rendered QA screenshots inspected at 1440px and 390px with 0 horizontal overflow and verified interactive forecaster.
Files: scripts/build_cellwork_wedding_pinterest_assets.py, packs/cellwork-wedding-suite/*, packs/cellwork-wedding-suite.md, packs/sitemap-packs.xml, packs/llms.txt, packs/index.html, packs/index.md, books/cellwork-wedding-suite.md, scripts/deploy_packs_to_listingrail.py, tests/test_cellwork_wedding_pack_page.py, changes/job_ed0c32a4ac96496a.md
Deploy: pending PR merge and scripts/deploy_packs_to_listingrail.py --apply to Contabo (/opt/listingrail/app/site/packs/)
Blocker: none
Next: merge PR, deploy /packs/ to Listingrail via scripts/deploy_packs_to_listingrail.py --apply, and verify HTTP 200 on /packs/cellwork-wedding-suite/ and /packs/cellwork-wedding-suite/guide/
Manifest fields missing and not guessed: storeIds, testCommand, deployCommand
