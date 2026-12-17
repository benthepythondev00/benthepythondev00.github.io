# Salary change calculator for job postings

A recruiting analyst can compare consecutive salary observations from authorized exports without setting up n8n. The [Relocate.me Jobs Ops Pack](https://benthepythondev.gumroad.com/l/pnjpnt) runs the same comparison on its five-column schema. The separate OSS starter focuses on a job shortlist and a fixed inspector demo. This tool accepts the analyst's own observations. No job-board data or logos are bundled.

## Use

Start with the five fictional roles in [sample.csv](sample.csv). At 10%, three changes qualify. At 11%, only two qualify. Choose **Paste or open CSV**, replace the sample and choose **Compare rows**. The first row must name each column once. Extra columns are ignored.

| Column | Meaning |
| --- | --- |
| id | Stable posting ID, unique to one job and pay basis |
| entity_name | Role label |
| metric_value | Positive pay amount, up to 12 whole digits and two decimals |
| currency | Three uppercase letters, such as EUR |
| captured_at | ISO timestamp including seconds and UTC or an offset |

Use the same pay period and measure for each ID. The tool sorts within ID and currency, collapses duplicate observations and rejects conflicting values at one instant. One observation gives no comparison. The percentage is 100 × (current − previous) / previous. The absolute value must meet the slider threshold before rounding. The chart uses the largest absolute change as the half-width scale, with a 1% minimum. Choose **Copy flagged rows** to get tab-separated output. If clipboard access is blocked, copy the selected text. A reset clears the working data.

## Verification

Run from the repository root with Python 3.10+, Node and the repository Playwright dependencies. The build reuses the OSS starter's two OFL fonts and embeds their licenses. No public HTML mirror is generated in this tree.

```sh
export IE_DISABLE_FUNNEL_FORWARD=1 IE_FUNNEL_STEP_URL=http://127.0.0.1:9/qa-isolated IE_PUBLIC_CAPTURE_URL=http://127.0.0.1:9/qa-isolated
python3 scripts/relocate_salary_page.py --build --output "$TMPDIR/salary-preview.html"
node --test tests/test_relocate_salary_page.mjs
python3 -m unittest discover -s tests -p test_relocate_salary_page.py
npx playwright test e2e/relocate-salary-page.spec.ts --workers=1
```

With the existing seller credential, the read-only check below uses the official [preview operation](https://github.com/antiwork/gumroad/blob/main/app/controllers/api/v2/users_controller.rb). This tests the same sanitizer used by standalone pages. It does not create a page. Playwright intercepts navigation locally and reproduces the opaque iframe, network restrictions and same-store referrer. No email, checkout or GTM requests leave the test browser.

```sh
python3 scripts/relocate_salary_page.py --dry-run --output "$TMPDIR/salary-sanitized.html"
RELOCATE_PREVIEW="$TMPDIR/salary-sanitized.html" npx playwright test e2e/relocate-salary-page.spec.ts --workers=1
```

## Publication hold, December 17, 2026

One active $79 product, zero standalone pages, zero sales on this product. The intended URL is https://benthepythondev.gumroad.com/tool-relocate-me-jobs-ops-pack and currently returns 404. The target [standalone page](https://gumroad.com/help/article/124-your-gumroad-profile-page) uses a free WebApplication schema inside Gumroad's frame. Gumroad owns the outer canonical, title, robots headers and root discovery files. The storefront returned X-Robots-Tag noindex. The [standalone controller](https://github.com/antiwork/gumroad/blob/main/app/controllers/user_pages_controller.rb) applies the [same header policy](https://github.com/antiwork/gumroad/blob/main/app/controllers/application_controller.rb). The [sanitizer](https://github.com/antiwork/gumroad/blob/main/app/services/ai/page_sanitizer.rb) removed GTM and the consent widget. The [frame policy](https://github.com/antiwork/gumroad/blob/main/app/controllers/concerns/renders_custom_html_pages.rb) blocks external connections and persistent first-party storage. Query forwarding works when the frame receives the full referrer. End-to-end signup and checkout persistence remains unverified.

See [dry run](qa/dry-run.json), [desktop](qa/review-1440.png), [phone](qa/review-390.png) and [tablet](qa/review-768.png). No change to the profile, product, price, held guide or checkout. No spend. No fallback domain.

The distribution owner should reassess host compatibility on 2026-12-24. Only after host support, a clean preview, a validated consent flow and ship authorization may the engine run the publisher with --apply. It creates a new slug only. Verify the public wrapper and frame, indexability, schema, native product destination, example and attribution before recording an organic route. Track first use separately from an attributed paid purchase. No use or conversion is claimed from QA.
