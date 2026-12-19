# Instagram Highlights audit

A free, manual checklist for social media coordinators. It flags broken links and stale offers before routine checks. Select a cover, edit the name, date, finding and owner, then copy the sorted list. **Start blank** clears the sample. Undo restores the previous list until the next edit. The editor keeps review data in memory.

The [Instagram Highlights Ops Pack](https://benthepythondev.gumroad.com/l/jlufkn) is a separate offline workflow kit with synthetic data. No Instagram account, live data, scraping, API access or platform endorsement is involved.

## Reproduce the review

Python 3, Node 22 and Playwright with Chromium are sufficient. From this directory, the following builds a local document, checks the public offer and runs Gumroad's nonpublishing sanitizer. The token comes from GUMROAD_TOKEN or the existing private Gumroad token file. Omit --dry-run for a fully offline build. The fonts are the repository's existing Space Grotesk and IBM Plex Sans assets with their licenses embedded.

```sh
export IE_DISABLE_FUNNEL_FORWARD=1 IE_FUNNEL_STEP_URL=http://127.0.0.1:9/qa-isolated IE_PUBLIC_CAPTURE_URL=http://127.0.0.1:9/qa-isolated
export AUDIT_BUILD="$TMPDIR/site"
python3 build.py --out "$AUDIT_BUILD" --dry-run
node --test review.test.cjs
cp audit.spec.cjs "$TMPDIR/"
cd "$TMPDIR"
npx playwright test audit.spec.cjs --workers=1
```

Open the generated index.html locally to use the standalone build. The page.json payload contains the page slug, search fields and self-contained HTML fragment. The sanitized.html file reproduces what the preview API accepted. Browser tests intercept requests locally and simulate the opaque sandbox. GTM and capture scripts are stubbed. The dry run never creates a page or modifies the profile.

## Verification and release limits

The sample uses fictional records relative to today's local date. At 30 days, Offers and Bookings need immediate fixes, Studio needs review and FAQs stays current. At 60 days Studio moves to Keep. Missing dates require review. The date comparison uses UTC calendar days to avoid daylight saving offsets.

The target is https://benthepythondev.gumroad.com/instagram-highlights-audit. The route returned 404 before staging. The existing [buyer guide](https://listingrail.com/packs/best-instagram-highlights-ops-n8n-workflow-template/) answers a separate n8n purchasing question. Search intent is an Instagram Highlights audit checklist, informed by [Instagram audit guidance](https://minter.io/blog/how-to-run-an-instagram-audit/) and [profile audit examples](https://www.iconosquare.com/blog/instagram-audit). No invented traffic estimates or changes to listing tags.

**Hold publication.** The [storefront indexing rule](https://github.com/antiwork/gumroad/blob/main/test/integration/storefront_slugged_page_noindex_test.rb) applies to standalone pages and their frames. This seller's home page returned X-Robots-Tag noindex. The [Gumroad wrapper](https://github.com/antiwork/gumroad/blob/main/app/controllers/user_pages_controller.rb) embeds a fixed path and the [sandbox](https://github.com/antiwork/gumroad/blob/main/app/controllers/concerns/renders_custom_html_pages.rb) blocks external analytics, network capture and durable storage. The seller cannot manage root robots.txt or llms.txt. A standalone product link can carry default campaign parameters. Incoming query propagation and attribution through purchase remain unverified.

An approved first-party host would need its own canonical URL, indexable route, discovery links, working consent and capture endpoint, and live verification before release. The first-party build includes GTM-PQG7BMFT and the capture widget loader. It retains gclid and five UTM fields for up to 30 days and forwards them to the two links for the same offer. Measure highlights_first_use once per page on the first edit, interval change or copy attempt, then highlights_offer_click. Count paid conversions only from verified Gumroad paid sales for jlufkn with matching attribution. Exclude refunds, test orders and QA traffic. Zero baseline sales. No tool traffic or paid conversions have been observed. Never count clicks as orders.

Only after external checks pass should the engine record the live asset and organic route for product prd_2d7b8b52fa804e35, channel micro_tool, business factory_bundles and asset tool-instagram-highlights-ops-pack.
