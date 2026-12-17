# Expired domain price checker

This free companion to the [Expired Domains Ops Pack](https://benthepythondev.gumroad.com/l/yvjml) answers one question for agency buyers. Which saved prices have fallen enough to warrant a fresh look? It uses CSV observations supplied by the visitor. No live lookup, domain appraisal, bidding, registration or external data license is involved.

## Example

In the sample, birch.example moves from 100 to 110 to 82 USD. Only the last two observations count. The drop is 28 / 110, or 25.45%. With a minimum of 15% and a ceiling of 100 USD, birch.example and loop.example qualify. North.example fell by 25% but still costs 120 USD.

Select **Paste CSV**, replace the sample with the pack CSV including its header, then select **Check prices**. The 400 records form 134 histories. At the same limits 13 match, 120 exceed the ceiling and one has a single observation. Set each currency's ceiling separately. **Copy the shortlist** opens a plain text selection for review. The buyer can compare the current auction and renewal terms before acting.

The script accepts quoted CSV, ISO times with zones, positive prices with at most two decimals, and a stable name per ID and currency. It rejects conflicting prices for one instant. A price equal to the ceiling and a drop equal to the threshold qualify. Unchanged prices never qualify. The time series is local to this tab.

## Build and verification

No runtime dependencies. The Python 3 builder joins the page fragment, CSS and JavaScript for Gumroad's standalone Pages API. The repo contains no deployable HTML route for this tool. Run from the repository root with the usual isolated QA environment. The default dry run uses the existing Gumroad token for product and page reads and the non-publishing sanitizer. The offline mode skips network access.

```sh
export IE_DISABLE_FUNNEL_FORWARD=1 IE_FUNNEL_STEP_URL=http://127.0.0.1:9/qa-isolated IE_PUBLIC_CAPTURE_URL=http://127.0.0.1:9/qa-isolated
python3 scripts/expired_domain_checker.py --offline --output "$TMPDIR/local.html"
python3 scripts/expired_domain_checker.py --dry-run --output "$TMPDIR/preview.html"
node --test tests/test_expired_domain_checker.mjs
python3 -m unittest discover -s tests -p 'test_expired_domain*.py'
CHECKER_PREVIEW="$TMPDIR/preview.html" CHECKER_SHOTS="$TMPDIR" npx playwright test e2e/expired-domain-checker.spec.ts --workers=1
```

The operator only uses the publish mode after the engine grants ship and all holds clear. The argument to `--publish` is the tested sanitizer SHA256. The builder rechecks the offer, storefront robots header, duplicates and digest. A single create request sends the original source through the store sanitizer with the search title and description. Readback must match the tested preview. Never create a second page to repair an existing one.

## Distribution hold, 2026-12-17

The [storefront](https://benthepythondev.gumroad.com/) responds with HTTP 200 and X-Robots-Tag noindex. The paid offer responds with HTTP 200 without that header. Gumroad applies its [storefront eligibility rule](https://github.com/antiwork/gumroad/blob/main/app/controllers/application_controller.rb#L379-L387) to [both standalone page responses](https://github.com/antiwork/gumroad/blob/main/app/controllers/user_pages_controller.rb#L23). The rule clears after a genuine paid sale or a compliant review. No purchase, account change or request for an exception is part of this job.

The [Gumroad sandbox](https://github.com/antiwork/gumroad/blob/main/app/controllers/concerns/renders_custom_html_pages.rb#L88-L103) blocks Google Tag Manager GTM-PQG7BMFT, the external /api/public/capture/widget.js and persistent first-party storage. The UI uses Gumroad's optional follow form. The checkout link forwards only gclid and five UTM fields when present in the same-store referrer or URL. Without those it identifies this tool as the referral. Persistence after handoff and native subscription delivery remain unverified. No paid traffic. Gumroad owns robots.txt, /llms.txt and the canonical wrapper. The WebApplication JSON-LD belongs to the embedded document.

Income Engine should recheck eligibility on 2027-01-17, or earlier on a confirmed change. The first public verification must check the wrapper and embed for HTTP 200 and indexability, run the sample, follow the exact offer and check the purchase handoff. Until then keep the asset staged and the organic route uncredited. After launch check monthly for first use separately from attributed paid sales. Visits, samples and QA do not establish buyer use.
