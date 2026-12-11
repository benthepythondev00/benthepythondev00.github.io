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
