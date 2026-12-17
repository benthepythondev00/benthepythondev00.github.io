# Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit

> Production TypeScript Manifest V3 Chrome extension starter kit with direct Stripe Payment Links, zero-dependency Node 22+ HMAC-SHA256 licensing server, 7-day offline grace cache, and Chrome Web Store API v2 CI.

- Canonical product page: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/
- CWS API v2 setup guide: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/guide/
- Direct Gumroad checkout: https://benthepythondev.gumroad.com/l/hwrbbv
- Storefront: https://benthepythondev.gumroad.com/
- Free MIT client sample: https://github.com/benthepythondev00/mv3-stripe-license-lite
- Price: $39.00 one-time (Solo, 1 developer) / $119.00 one-time (Team / Agency, up to 10 developers)
- Archive size: 38.2 KB (chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip)
- Verified: 2026-12-17

## What is included

1. **Manifest V3 Extension (TypeScript + esbuild):** Popup UI with Free/Pro states, direct Stripe Payment Link checkout tagged with `?client_reference_id=<installKey>`, billing-email multi-device restore, `chrome.storage.sync` options page, ephemeral-safe background service worker with `chrome.alarms` license refresh, content script example, and a 7-day offline grace cache.
2. **Self-Hosted Direct Stripe Licensing Server (Node 22+ TypeScript, zero dependencies):** Raw-body HMAC-SHA256 webhook verification with `crypto.timingSafeEqual`, 5-minute replay window, event deduplication, peppered HMAC-SHA256 digests for buyer emails and install keys (no raw PII stored on disk), clean canceled-subscription-to-lifetime upgrade path, per-IP rate limiting, `Dockerfile`, and `setup-stripe.mjs`.
3. **Chrome Web Store API v2 CLI and GitHub Actions CI:** Targets `chromewebstore.googleapis.com/upload/v2` and `/v2/:publish` with OAuth2 refresh-token exchange, async upload polling, manifest permission-diff guard, and tag-triggered `release-cws.yml`.
4. **Tests Included:** Vitest unit and HTTP contract test suite plus a Playwright unpacked Chrome extension E2E test suite.

## Cost benchmark (verified Dec 2026)

- Solo License ($39 once): 0% ongoing middleware fee; breaks even vs a 5% wrapper after $780 in cumulative sales.
- Team License ($119 once): up to 10 developers, 0% ongoing middleware fee; breaks even vs a 5% wrapper after $2,380 in sales.
- ExtensionPay (ExtPay.js): $0 upfront + 5% forever on top of Stripe ($1,200/yr at $2,000/mo revenue; $3,000/yr at $5,000/mo revenue).
- Shipped (SaaS + Extension): $207 once (Lemon Squeezy setup, no CWS API v2 CI).
- TurboStarter: $244 to $524 promo ($349 to $749 list) multi-platform bundle.

## Pinterest Visual Catalog & Feeds

- Pin 1 (product): Chrome Extension MV3 + Direct Stripe Licensing Starter Kit ($39) | PNG: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-mv3-stripe-architecture-2x3.png | WebP: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-mv3-stripe-architecture-2x3.webp
- Pin 2 (article): Chrome Web Store API v2 GitHub Actions CI & Permission-Diff Guide | PNG: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-cws-v2-ci-pipeline-2x3.png | WebP: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-cws-v2-ci-pipeline-2x3.webp
- Pin 3 (product): $39 Direct Stripe MV3 Kit vs 5% Middleware & $207-$524 Boilerplates | PNG: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-zero-cut-cost-benchmark-2x3.png | WebP: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pin-zero-cut-cost-benchmark-2x3.webp
- Pinterest Catalog CSV: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pinterest-catalog.csv
- Pinterest Catalog RSS/XML: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/catalog.xml
- Visual Catalog JSON Manifest: https://listingrail.com/packs/chrome-extension-mv3-starter-kit/pinterest-catalog.json

## FAQ

### Does this starter kit require ExtensionPay or another 5% middleware?

No. Payments go straight to your own Stripe account via Stripe Payment Links tagged with ?client_reference_id=<installKey> and verified by your self-hosted Node 22+ HMAC-SHA256 webhook server, with 0% ongoing third-party middleware fees.

### Does it work after the Chrome Web Store API v1 retirement?

Yes. Every upload, status check, and publish command targets chromewebstore.googleapis.com/upload/v2 and /v2/:publish with OAuth2 refresh-token exchange, async upload polling, and a manifest permission-diff guard.

### How does it handle canceled subscriptions upgrading to a lifetime plan?

The self-hosted server tracks entitlement transitions cleanly per peppered email and install key digest, so buyers who cancel a monthly subscription and purchase lifetime access stay unlocked and can restore on multiple browsers using their billing email.

### What runtime and dependencies are required?

Node 22 or newer for the TypeScript esbuild extension build, Vitest unit and HTTP contract tests, Playwright unpacked extension E2E suite, and the zero-dependency licensing server (Dockerfile included).

### What is the difference between the $39 Solo and $119 Team licenses?

Solo ($39 one-time) covers 1 developer for unlimited personal and commercial Chrome or Chromium extensions. Team / Agency ($119 one-time) covers up to 10 developers for unlimited internal and client extensions.

### Can I inspect the MV3 install-key licensing code before buying?

Yes. The open-source MIT sample package mv3-stripe-license-lite is public on GitHub and embedded verbatim in the code inspector on this page so you can verify createInstallKey, Payment Link tagging, and license checks first.

Independent developer starter kit. Not affiliated with Google LLC, Chrome Web Store, Stripe, Inc., or ExtensionPay.
