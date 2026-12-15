---
date: 2026-12-15
job: job_b0ff3301ffb944dd
repo: benthepythondev00.github.io
kind: portfolio
---
Added NLWeb v0.55 POST /ask and Schema.org MCP POST /mcp endpoints for all 15 live Gumroad books, with a generated catalog snapshot, zero-dependency Node server, landing page, llms.txt/agents.md/OpenAPI discovery files, tests and Netlify deploy script; linked the endpoints from books/llms.txt and books/README.md.
Files: books/nlweb/ (core.cjs, server.cjs, data.json, index.html, README.md, llms.txt, agents.md, openapi.json, robots.txt, sitemap.xml, .well-known/nlweb.json), scripts/build_books_nlweb.py, scripts/deploy_books_nlweb.py, scripts/build_books_webmcp.py, books/llms.txt, books/README.md, tests/test_books_nlweb.py, changes/job_b0ff3301ffb944dd.md.
Deploy: Netlify site benthepythondev-books-nlweb via scripts/deploy_books_nlweb.py --apply; repo changes ship on GitHub Pages.
Blocker: none
Next: after merge run scripts/deploy_books_nlweb.py --apply --verify and record the verified live URL in ecosystem_dist.record_asset.
