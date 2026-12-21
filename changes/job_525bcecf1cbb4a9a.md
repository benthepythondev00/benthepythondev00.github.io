---
date: 2026-12-20
job: job_525bcecf1cbb4a9a
repo: benthepythondev00.github.io
kind: upgrade
---
Built the non-UI GitHub open-core funnel for the SaaS Onboarding & Billing Ops Pack ($89, Gumroad /l/iaftw, sold as SaaS onboarding and billing review for n8n manual kit): public MIT starter repo https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack with the zero-dependency Python CLI and local JSON API billingops.py (review first-invoices-paid observations by id and unit with inclusive 10 percent change flags, reconcile onboarding invoices by stage and separate open Invoice Check totals by currency, evaluate a 2-column time-budget workbook safely, serve /health, /schema, /summary, /observations, /observations/{id}, /series and /changes), OpenAPI 3.1, Postman Collection v2.1, public Postman workspace https://www.postman.com/benthepythondev0/saas-onboarding-billing-ops-pack-starter/overview, Skills.sh listing https://www.skills.sh/benthepythondev00/oss-saas-onboarding-billing-ops-pack/saas-onboarding-billing-ops, SKILL.md plus skills mirror, context7.json, apis.json, llms.txt, fictional samples with committed outputs, CI workflows and 14 starter tests; mirrored the bundle under oss-saas-onboarding-billing-ops-pack/ with 6 repo tests.
Files: oss-saas-onboarding-billing-ops-pack/*, tests/test_oss_saas_onboarding_billing_ops_pack.py, changes/job_525bcecf1cbb4a9a.md.
Deploy: public starter repo live at https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack (14/14 tests pass in a clean clone); Postman public workspace and collection live; Skills.sh listing live; site repo snapshot deploys with this PR on merge.
Blocker: Context7 indexing requires a Context7 API key not yet held (POST /api/v2/add/repo/github returns HTTP 401); APIs.io is a manual form; APIs.guru requires a public web API so a localhost CLI starter is not eligible.
Next: after Ben supplies context7-api-key.txt, POST https://context7.com/api/v2/add/repo/github with docsRepoUrl https://github.com/benthepythondev00/oss-saas-onboarding-billing-ops-pack, then submit the public apis.json to APIs.io if desired.
