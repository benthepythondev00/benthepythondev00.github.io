---
date: 2026-12-25
job: job_bedb6b4b40b24cb0
repo: benthepythondev00.github.io
kind: portfolio
---
Audited `https://getfeedrail.com/store/tools/upgrade-craigslist-real-estate-scraper-calculator` for indexability: HTTP 200 across standard, Googlebot, Bingbot, OAI-SearchBot, GPTBot, PerplexityBot, Claude-SearchBot, and ClaudeBot UAs; no `noindex` meta or `X-Robots-Tag`; exact self-referencing canonical; allowed by `getfeedrail.com/robots.txt`; listed in `https://getfeedrail.com/store/sitemap.xml` (line 104, 112 URLs, 0 indexed, 3 errors in GSC `sc-domain:getfeedrail.com`) and `/store/llms.txt` (line 115); 1,474 chars of SSR body text with SoftwareApplication JSON-LD and HTTP 200 sample CSV; 1 internal link on `https://getfeedrail.com/store/tools`; GSC URL Inspection reports `NEUTRAL` / `URL is unknown to Google`. Added contextual inbound links from `how-to-get-craigslist-real-estate-listings-data.html` and `n8n-craigslist-price-alert-template.html` with no new content or second page.
Files: `how-to-get-craigslist-real-estate-listings-data.html`, `n8n-craigslist-price-alert-template.html`, `changes/job_bedb6b4b40b24cb0.md`
Deploy: GitHub Pages on merge to main; post-merge IndexNow ping for the two updated `benthepythondev00.github.io` linking pages + GSC sitemap resubmission for `https://getfeedrail.com/store/sitemap.xml`
Blocker: `https://getfeedrail.com/a3ab643955c6b2e0a81a1b27035a56ae.txt` returns HTTP 404 (no IndexNow key served on `getfeedrail.com`), so direct IndexNow pings for `getfeedrail.com` URLs are blocked until FeedRail serves a key file; `/store/sitemap.xml` also mixes 5 cross-host URLs (`vault.heldandtold.com` x3, `income.146-59-68-85.nip.io` x2) causing 3 GSC sitemap errors, `getfeedrail.com/` homepage has 0 links to `/store/tools`, and the live title still contains the internal `Upgrade ` prefix.
Next: Serve an IndexNow key file on `getfeedrail.com`, clean cross-host URLs from `/store/sitemap.xml`, link `/store/tools` from `getfeedrail.com/`, strip the internal `Upgrade ` title prefix on FeedRail, then re-check GSC URL Inspection on 2027-01-08.
