---
date: 2026-12-05
job: job_b86bfd8a50ed4a07
repo: benthepythondev00.github.io
kind: portfolio
---

https://alerts.listingrail.com/monitors/tech-hiring-stack-alerts/ passes every indexability check the brief names: 200, no noindex meta or X-Robots-Tag, self canonical, robots.txt allows /monitors/, listed in the sitemap robots.txt declares, 2 inbound links from the site root, 6,296 chars of server-rendered text. Google Search Console says "URL is unknown to Google" while the sitemap has been downloaded (2026-12-03, 6 URLs, 0 indexed, 0 errors), so nothing on the page blocks it. Fixed the checker that produces that verdict: for a directory-style URL it searched for inbound links inside the page itself, so a page linking to itself passed on its own links. It now reads the enclosing directory and drops the page from its own sources. IndexNow ping sent with the host's own key file.
Files: scripts/site_index_check.py, tests/test_site_index_check.py, changes/job_b86bfd8a50ed4a07.md
Deploy: nothing to deploy (static tooling); IndexNow ping sent from this job for the one URL
Blocker: none
Next: read GSC URL inspection again in 14 days; if it still says unknown, the lever is inbound links from listingrail.com, not tags
