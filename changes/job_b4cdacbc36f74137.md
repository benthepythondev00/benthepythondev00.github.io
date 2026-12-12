---
date: 2026-12-11
job: job_b4cdacbc36f74137
repo: benthepythondev00.github.io
kind: upgrade
---
Launched the SSR Cellwork trade bookkeeping page at /cellwork/trade-bookkeeping/ with a free one-quarter Trade P&L & Job-Costing starter (.xlsx, Google Sheets import), a sourced Cellwork vs Wave Pro vs Vertex42 comparison, contractor FAQ, and Gumroad CTAs, because Gumroad pages are invisible to non-JS crawlers [mem_59345927e5a0401f].
Files: cellwork/trade-bookkeeping/index.html, style.css, cellwork-trade-pl-starter.xlsx, scripts/build_cellwork_trade_starter.py, tests/test_cellwork_trade_bookkeeping_page.py, e2e/cellwork-trade-bookkeeping.spec.ts, e2e/routes.json, sitemap.xml, llms.txt, index.html (one nav link)
Deploy: GitHub Pages on merge to main (no deployCommand in manifest; static site, Pages deploys itself)
Blocker: none; sitemap.xml/llms.txt/index.html also touched by PR #93 and e2e/routes.json by PR #113 - one-line additions, trivial rebase if needed
Next: measure organic impressions, starter downloads and Gumroad visits at day 7/14/30; consider publishing a copyable Google Sheets ID if a Google account is provided (import path works today)

## QA fix round (independent QA job_9b857c2ade7b481e findings)

### UI skills read (exact paths)
- /home/paseo/.claude/skills/impeccable/SKILL.md
- /home/paseo/.claude/skills/design-taste-frontend/SKILL.md
- /home/paseo/.claude/skills/design-anti-slop/SKILL.md
- /home/paseo/.claude/skills/frontend-design/SKILL.md
- /home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md (design-system search run for "contractor bookkeeping accounting SaaS": trust blue #2563EB + orange CTA #EA580C, Plus Jakarta Sans)

### Live $100k+ MRR competitor screenshots studied (1440px, captured and visually inspected 2026-12-11)
Committed under changes/job_b4cdacbc36f74137-benchmark/:
- wave-1440.png — Wave pricing (waveapps.com/pricing): white ground, navy serif headline, single bold blue pill CTA and pricing cards above the fold.
- freshbooks-1440.png — FreshBooks pricing (freshbooks.com/pricing): white ground, navy sans headline, guarantee line directly under the headline, green Buy Now pills and price cards above the fold.
- xero-1440.png — Xero pricing (xero.com/us/pricing): white ground, navy bold sans headline, checkmark trust row, blue pill CTA and tier cards above the fold.
(QuickBooks timed out and Jobber served a Cloudflare bot check during capture; Wave, FreshBooks and Xero are the three inspected benchmarks.)
Shared craft adopted: clean white ground, navy ink, one sans family, pill CTAs, trust/guarantee proof and a product visual (live spreadsheet preview) above the fold.

### Fixes
- Attribution: captured gclid/utm_source/utm_medium/utm_campaign/utm_term/utm_content now overwrite the hardcoded page UTMs on every a[data-buy] link (removed the !u.searchParams.has(k) guard). E2E asserts every buy link carries the ad values and none keeps utm_source=cellwork_trade_bookkeeping after an ad landing.
- Mobile fold: hero now carries both the free-starter .btn.primary and the paid .btn.buy above the fold at 390x844; E2E asserts boundingBox bottom <= 844 for both real buttons (not the header text link).
- Design: replaced the warm-cream (#fbf8f1) + forest-green (#2c5844) + Georgia + system-ui stylesheet with white/navy/trust-blue/orange, Plus Jakarta Sans (Google Fonts), pill buttons, and an above-the-fold live Trade P&L preview card with the cover image and real worked numbers ($49,200 / $18,600 / $12,000).
- Copy: snake_case tab labels replaced with plain names (Quarter P&L, Job Costing) in page copy, in the starter builder, and in the shipped .xlsx sheet names (including Print_Titles defined names).
- Tests: 4 new python truth tests (attribution overwrite, design-system tokens absent/present, no snake_case copy, benchmark screenshots + skill citations recorded).
