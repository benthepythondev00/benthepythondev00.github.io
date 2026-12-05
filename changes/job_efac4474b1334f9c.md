---
date: 2026-12-05
job: job_efac4474b1334f9c
repo: benthepythondev00.github.io
kind: portfolio
---
Retired the search surfaces this deindexed host still served: Search Console has 0 of 162 sitemap URLs indexed, and the engine publishes pSEO on owned domains now (pseo_domain_routing.avoidHosts). 43 pages left sitemap.xml (114 to 71 URLs): the 5 /api-kits/ pages keep serving with a canonical to their listingrail.com/api-kits/ copies (4 were self-canonical, 1 already fixed; the pages were 99.8% identical and drifting), and 38 how-to/guide/MCP pages are noindex,follow (reachable, nothing deleted, no inbound link broken). llms.txt points at the owned kits and guides; the live offer, data and jobs pages stay indexable.
Files: scripts/retire_stale_copies.py (new, with --check), tests/test_retire_stale_copies.py (new), tests/test_craigslist_indexing.py, llms.txt, sitemap.xml, 42 pages (4 canonical, 38 robots meta; the fifth kit page was already correct).
Deploy: GitHub Pages on merge to main; read back https://benthepythondev00.github.io/sitemap.xml and the five api-kits canonical tags.
Blocker: none
Next: the jobs boards (jobs-in-germany/, jobs-in-denmark/) stay on this host because the jobs product has no owned domain; moving them to a subdomain of an owned site is its own job. The Search Console property stays: 71 pages still live here.
