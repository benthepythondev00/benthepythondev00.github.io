# Recruiter capacity calculator for job posting reviews

A recruiter can check whether the weekly review budget covers new job posting changes and a backlog. The free calculator uses four whole numbers. No file, login or applicant information is needed. The separate [APEC Jobs Ops Pack](https://benthepythondev.gumroad.com/l/schtlh) is a $79 manual review kit. Its synthetic data does not represent live Apec listings.

## Try the example

Start with 72 changes waiting, 18 new changes each week, six minutes per review and 180 team minutes per week. There are 30 complete review slots, 12 of them available for the backlog. The closing queue falls to 60, 48, 36, 24, 12 and finally zero. Choose **Use 216 min/week** to clear it in four weeks.

**Copy weekly plan as CSV** produces six rows plus headings. If the browser denies clipboard access, copy the selected text into a spreadsheet and split on commas. **Reset example** restores the initial workload. The inputs stay in the page.

This is a constant workload model. Changes arrive before each weekly review session. Unused minutes expire and the team cannot review more changes than it has. With no spare slots, a positive backlog never clears. The minimum weekly budget for a four week deadline is the time for all new changes plus a quarter of the starting backlog rounded up to whole reviews.

## Build and verification

Run from the repository root with Python 3.10+, Node, the locked Playwright dependencies and Chromium. The build reuses the repository's OFL licensed IBM Plex Sans. It emits a Gumroad HTML fragment outside the public site tree. Only the dry run needs a seller credential. The browser test intercepts the wrapper and frame locally, blocks external requests and tests both restricted clipboard access and the native product destination.

```sh
export IE_DISABLE_FUNNEL_FORWARD=1 IE_FUNNEL_STEP_URL=http://127.0.0.1:9/qa-isolated IE_PUBLIC_CAPTURE_URL=http://127.0.0.1:9/qa-isolated
python3 tools/apec-jobs-ops-pack/build.py --output "$TMPDIR/apec.html"
node --test tests/test_apec_forecast.cjs
python3 -B -m unittest discover -s tests -p 'test_apec*.py'
npx playwright test e2e/apec-capacity.spec.ts --workers=1
python3 tools/apec-jobs-ops-pack/build.py --dry-run --output "$TMPDIR/apec-preview.html"
APEC_PREVIEW="$TMPDIR/apec-preview.html" APEC_SHOTS="$TMPDIR" npx playwright test e2e/apec-capacity.spec.ts --workers=1
```

## Evidence and release hold, 18 December 2026

[Dry run](qa/dry-run.json) · [Desktop](qa/review-1440.png) · [Mobile](qa/review-390.png) · [Mobile plan](qa/plan-390.png)

The seller API showed one matching published product, zero sales and zero standalone pages. The [existing guide](https://listingrail.com/packs/best-apec-jobs-ops-n8n-workflow-template/) answers product questions. The new page addresses workload planning. The [intended address](https://benthepythondev.gumroad.com/tool-apec-jobs-ops-pack) returned 404. No page was created.

The storefront sent X-Robots-Tag noindex. Gumroad's [page controller](https://github.com/antiwork/gumroad/blob/main/app/controllers/user_pages_controller.rb) applies the [storefront indexing rule](https://github.com/antiwork/gumroad/blob/main/app/controllers/application_controller.rb) to both the wrapper and frame. The rule clears after seller compliance or a qualifying paid sale. The [preview sanitizer](https://github.com/antiwork/gumroad/blob/main/app/services/ai/page_sanitizer.rb) removed GTM and the consent widget. The [frame policy](https://github.com/antiwork/gumroad/blob/main/app/controllers/concerns/renders_custom_html_pages.rb) blocks external requests and persistent first party storage. Gumroad controls root discovery files and the wrapper. Robots.txt permits the path, the favicon resolves and /llms.txt returns 404.

The distribution owner should recheck on 2026-12-25 at 09:00 UTC. Keep the release on hold until the host supports indexing, consent, attribution and event delivery. Only after a ship decision and successful host checks may the engine use the create-only mode with the reviewed preview hash. It repeats preflight and verifies the stored page. Confirm anonymous HTTP 200 on the wrapper, iframe and assets, crawler access, visible checkout, schema and worked example before recording a live asset or organic route.

## Search and measurement

Search intent was checked on 2026-12-18 against [recruiter capacity planning](https://www.ashbyhq.com/blog/recruiting/recruiter-capacity-planning) and [recruiter capacity calculator](https://www.hirexl.ai/tools/recruiter-capacity-calculator) results. This page focuses on weekly job posting review capacity, accounting for new arrivals and unused minutes. It makes no hiring forecast. No new product, marketplace tags, tracking links or profile changes.

Measure first use once per page on a valid workload edit, applying the four week budget or requesting a CSV. The local data layer event is `apec_forecast_first_use`. Count `apec_offer_click` separately. The checkout receives the six allowed campaign fields when available, plus a tool reference. Verify persistent attribution through opt-in and checkout before release. Count only distinct successful nonrefunded $79 product sales with verified tool attribution. An outbound click is insufficient. Report attributed purchases per first use over the same cohort and window, excluding probes. No live first use or conversion was measured.
