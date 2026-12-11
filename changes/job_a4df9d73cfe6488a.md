---
date: 2026-12-11
job: job_a4df9d73cfe6488a
repo: benthepythondev00.github.io
kind: portfolio
---
Shipped the WebMCP client-side agent tools (`document.modelContext.registerTool`) rollout for all 15 live Gumroad `books` products under `/books/`, paired with a deterministic 1-page printable SVG maze generator, machine-readable discovery files, GTM `GTM-PQG7BMFT` + `gclid`/`utm_*` attribution passthrough, and unit + Playwright E2E tests.

Files: books/index.html, books/style.css, books/attrib.js, books/maze-generator.js, books/webmcp.js, books/catalog.json, books/webmcp-manifest.json, books/llms.txt, books/README.md, scripts/build_books_webmcp.py, sitemap-books.xml, robots.txt, tests/test_books_webmcp.py, e2e/books-webmcp.spec.ts, changes/job_a4df9d73cfe6488a.md
Deploy: GitHub Pages at https://benthepythondev00.github.io/books/ (attribution & checkout target https://benthepythondev.gumroad.com/)
Blocker: none
Next: Record live asset URL in ecosystem_dist.record_asset after GitHub Pages serves HTTP 200.
