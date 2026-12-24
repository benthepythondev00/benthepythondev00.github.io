# Launch plan: Free Notion SaaS Onboarding & Billing Review Template (Notion Marketplace)

Date: 2026-12-24

## Day 1
- Engine job: merge the PR, allow GitHub Pages to deploy, and verify HTTP 200 on:
  - `https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/`
  - `https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/saas-onboarding-billing-notion-template.zip`
  - `https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/first-invoices-change-review-sample.csv`
  - `https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/onboarding-invoice-queue-sample.csv`
- Ben (one `needs_ben` cookie step): log in to Notion once in the engine live browser (`web_notion_com` session) at `https://www.notion.com/login`.
- Engine after Ben's login: create standalone Notion page `SaaS Onboarding & Billing Review Board`, import the four files from `products/saas-onboarding-billing-ops-pack/notion/notion-template.zip` via Settings -> Import -> Markdown & CSV, convert the 5 formula columns, add the 5 operational views, publish as a Notion Site with **Duplicate as template** enabled, then submit via `https://app.notion.com/profile/templates` using the fields in `products/saas-onboarding-billing-ops-pack/notion/listing.json` (free, `en-US`, Work / Operations, tags, descriptions, screenshots at 1920x1200 and 1125x2436).
- Engine after Notion Marketplace approval: verify `https://www.notion.com/templates/<slug>` returns HTTP 200 and visibly links to `https://benthepythondev.gumroad.com/l/iaftw`, then call `/record_route` with that public Notion URL and update `status.json` to `verified_public: true`.

## Day 2-7
- Engine check: verify direct kit downloads remain HTTP 200 and check Notion Creator Dashboard submission status at `https://app.notion.com/profile/templates`.
- Engine check (day 7): record Notion template duplications (`marketplaceListing.installation_count`), direct kit downloads and Gumroad `iaftw` paid conversions separately, plus Notion internal search rank reads for `saas onboarding billing`, `saas billing reconciliation` and `invoice reconciliation`.

## Measurement
- Staged preview URL: live HTTP 200 on GitHub Pages on merge.
- Notion Marketplace listing: submitted after Ben completes the one-time Notion login step; route recorded only after public `https://www.notion.com/templates/<slug>` verification.
- First use: measured separately via Notion `installation_count` and direct kit downloads (no prior traffic requirement).
- Paid conversion: Gumroad `iaftw` ($89 one-time USD) sales count and `utm_source=notion_template_kit` / `gclid` referrals. Price stays $89 one-time, zero new spend.
