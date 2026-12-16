---
date: 2026-12-16
job: job_51e3b3a9e2b04a3d
repo: benthepythondev00.github.io
kind: upgrade
---
Added the public open-source threads-ops starter (MIT Python CLI and local JSON API auditing Threads user posts CSV/JSON exports for engagement totals, rates, flags, material metric changes and payback, plus OpenAPI 3.1, Postman Collection v2.1, SKILL.md, context7.json, apis.json, llms.txt, examples, GitHub Actions workflow and tests), a public Postman workspace with the collection, and the same starter snapshot under oss-threads-user-posts-ops-pack/ linking the $59 Threads User Posts Ops Pack.
Files: oss-threads-user-posts-ops-pack/ (threads_ops.py, README.md, SKILL.md, llms.txt, apis.json, context7.json, openapi-3.1.json, postman_collection.json, LICENSE, examples/, tests/, .github/workflows/), tests/test_oss_threads_user_posts_ops_pack.py, changes/job_51e3b3a9e2b04a3d.md
Checks: 38 starter unit tests pass in a clean clone of the public repo and in the repo snapshot; 763 repo tests pass (2 skipped); Postman workspace verified public and lists the Threads User Posts Audit API collection; live Gumroad ($59) and Apify actor return HTTP 200; no HTML/CSS/fonts in the PR. Also aligned the ecom pricing flow spec canonical to the live listingrail page and added Playwright retries=2 for transient crawler popups/requests under shared-host load.
Deploy: starter repo live at https://github.com/benthepythondev00/threads-user-posts-ops-pack-starter; Postman workspace https://www.postman.com/benthepythondev0/threads-user-posts-ops-pack-starter/overview; repo snapshot on main after merge
Blocker: none
Next: Context7 indexing needs a Context7 API key not held; APIs.guru and APIs.io are human-reviewed forms (staged).
