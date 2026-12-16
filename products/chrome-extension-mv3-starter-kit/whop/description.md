# Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit

Ship a paid Chrome Manifest V3 extension with direct Stripe licensing and automated Chrome Web Store API v2 publishing, without paying a 5% third-party payment wrapper fee.

Most Chrome extension templates stop at a popup and `manifest.json`. You still have to wire Stripe webhooks, handle ephemeral MV3 service workers, support multi-device license restore, and replace deprecated Chrome Web Store API v1 release scripts.

This TypeScript starter kit packages the complete setup ready to customize and deploy:

## What You Get

1. **Manifest V3 Extension (TypeScript + esbuild)**
   - Popup UI with Free and Pro states, direct Stripe Payment Link checkout (`?client_reference_id=<installKey>`), and billing-email restore.
   - Options page persisted in `chrome.storage.sync`.
   - Ephemeral-safe background service worker with `chrome.alarms` license refresh, action badge sync, and context menus.
   - Content script example plus a 7-day offline grace cache so paid users stay unlocked on flights or flaky networks.

2. **Self-Hosted Direct Stripe Licensing Server (Node 22+ TypeScript, zero dependencies)**
   - Raw-body Stripe HMAC-SHA256 webhook verification with `crypto.timingSafeEqual` and a 5-minute replay window.
   - Event deduplication and peppered HMAC-SHA256 hashing for buyer emails and install keys (no raw PII stored on disk).
   - Clean handling of canceled-subscription-to-lifetime upgrades and multi-device restore.
   - Per-IP rate limiting, `Dockerfile`, and `setup-stripe.mjs` to provision Products, Prices, Payment Links, and Webhooks in your own Stripe account.

3. **Chrome Web Store API v2 CLI & GitHub Actions CI**
   - Targets `chromewebstore.googleapis.com/upload/v2` and `/v2/:publish` with OAuth2 refresh-token exchange and async upload polling.
   - Manifest permission-diff guard that flags unexpected browser permissions before store review.
   - Tag-triggered GitHub Actions workflow (`release-cws.yml`) for typecheck, tests, packaging, upload, and submission.

4. **Tests Included**
   - Vitest unit and HTTP contract tests covering Stripe webhook signatures, replay rejection, rate limiting, offline grace, and CWS API v2 polling.
   - Playwright unpacked Chrome extension E2E test suite.

## Pricing & Licenses

- **Solo License ($39 one-time):** 1 developer, unlimited personal and commercial Chrome/Chromium extensions.
- **Team / Agency License ($119 one-time):** Up to 10 developers, unlimited internal and client extensions.

## Inspect the Free MIT Sample First

Try the open-source MV3 install-key license client before purchasing:
- Free MIT repo: https://github.com/benthepythondev00/mv3-stripe-license-lite
- Technical docs: https://benthepythondev00.github.io/books/chrome-extension-mv3-starter-kit.md?utm_source=whop_sample&utm_medium=starter_sample&utm_campaign=mv3_starter_kit

## Frequently Asked Questions

**Does this require ExtensionPay or another 5% middleware?**
No. Payments go straight to your own Stripe account through Stripe Payment Links and webhooks, with 0% ongoing middleware cut.

**Does it work with Chrome Web Store API v2?**
Yes. Every upload, status poll, and publish call uses the Chrome Web Store API v2 endpoints.

**What runtime is required?**
Node 22 or newer for the build, tests, and zero-dependency licensing server.
