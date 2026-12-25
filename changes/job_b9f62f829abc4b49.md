---
date: 2026-12-25
job: job_b9f62f829abc4b49
repo: benthepythondev00.github.io
kind: portfolio
---
Audited `https://getfeedrail.com/store/tools/us-metro-building-permits-calculator` for indexability: HTTP 200 across Googlebot/Bingbot/OAI-SearchBot/GPTBot/PerplexityBot/Claude-SearchBot/ClaudeBot, no `noindex` meta or `X-Robots-Tag`, self-canonical, allowed in `/robots.txt`, listed in `/store/sitemap.xml` (submitted in GSC `sc-domain:getfeedrail.com`, 0 warnings/0 errors, 109 submitted/0 indexed), linked from `/store/tools` and `/store/llms.txt`, and 1,428 chars of SSR body text. GSC URL Inspection reports `NEUTRAL` / `URL is unknown to Google`; resubmitted `/store/sitemap.xml` in GSC. `scripts/site_index_check.py` (with #339's slashless parent catalog fallback) passes all 7 live checks.
Files: changes/job_b9f62f829abc4b49.md
Deploy: not deployed (audit record + live GSC sitemap resubmission; no `getfeedrail.com` page edited in this repo)
Blocker: `https://getfeedrail.com/a3ab643955c6b2e0a81a1b27035a56ae.txt` returns 404 (no IndexNow key served on `getfeedrail.com`), so IndexNow cannot accept a ping for that host until a key file is served on `getfeedrail.com`. Also `/store/tools` has 0 links from `https://getfeedrail.com/` homepage and `/store/sitemap.xml` mixes 5 cross-host URLs (`income.146-59-68-85.nip.io`, `vault.heldandtold.com`).
Next: serve an IndexNow key on `getfeedrail.com`, link `/store/tools` from `getfeedrail.com/` homepage, clean cross-host URLs from `/store/sitemap.xml`, ping IndexNow, and re-check GSC URL inspection on 2027-01-08.
