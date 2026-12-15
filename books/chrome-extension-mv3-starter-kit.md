# Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit

> Production Manifest V3 Chrome extension template with direct Stripe license verification and Chrome Web Store API v2 publishing scripts.

- **Price:** $39.00 one-time, instant digital download
- **Format:** Source Code (.zip), Markdown Docs
- **Audience:** developers
- **Category:** developer-kits
- **Buy on Gumroad:** https://benthepythondev.gumroad.com/l/hwrbbv?utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=books
- **Catalog JSON:** https://benthepythondev00.github.io/books/catalog.json
- **Markdown index:** https://benthepythondev00.github.io/books/index.md
- **llms.txt:** https://benthepythondev00.github.io/books/llms.txt
- **Verified:** 2026-12-15 against the live Gumroad listing

## What it is

The Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit is a TypeScript starter package for building and selling Manifest V3 Chrome extensions without a third-party licensing wrapper. It includes a MV3 extension, a self-hosted Stripe licensing server, a Chrome Web Store API v2 CLI and GitHub Actions workflow, plus unit and end-to-end tests.

## What you get

- Manifest V3 extension in TypeScript with esbuild: popup Free/Pro states, Stripe Payment Link checkout, billing-email restore, options page in chrome.storage.sync, ephemeral-safe service worker with chrome.alarms license refresh, content script example, and a 7-day offline grace cache
- Self-hosted direct Stripe licensing server (Node 22+ TypeScript, zero dependencies): raw-body HMAC-SHA256 webhook verification, 5-minute replay window, event deduplication, peppered HMAC-SHA256 hashing for buyer emails and install keys, per-IP rate limiting, Dockerfile, and setup-stripe.mjs
- Chrome Web Store API v2 CLI and GitHub Actions CI targeting chromewebstore.googleapis.com upload/v2 and publish, with OAuth2 refresh-token exchange, async upload polling, and a manifest permission-diff guard
- Vitest unit and HTTP contract test suite, plus a Playwright unpacked Chrome extension E2E suite

## Editions and prices

| Edition | Price | What it adds |
| --- | --- | --- |
| Solo License | $39 one-time | 1 developer, unlimited personal and commercial Chrome extensions |
| Team / Agency License | $119 one-time | Up to 10 developers, unlimited internal and client extensions |

## Who it is for

Chrome extension developers who want to charge for an extension through their own Stripe account and publish updates through Chrome Web Store API v2.

## How to set it up and use it

1. Complete checkout on Gumroad and download the starter ZIP.
2. Install Node 22 or newer for the build, tests, and the zero-dependency licensing server.
3. Follow the included README to install dependencies and configure the extension and server.
4. Run the included setup-stripe.mjs script with your own Stripe keys to provision Products, Prices, Payment Links, and Webhooks.
5. Build and test locally with the included Vitest and Playwright suites.
6. For publishing, use the tag-triggered release-cws.yml GitHub Actions workflow or the Chrome Web Store API v2 CLI.

## FAQ

**Does this need ExtensionPay or another 5% middleware?**

No. Payments go to your own Stripe account through Stripe Payment Links and webhooks.

**Does it work after the Chrome Web Store API v1 retirement?**

Yes. Every upload, status check, and publish call uses the Chrome Web Store API v2 endpoints.

**What runtime is required?**

Node 22 or newer for the build, tests, and the zero-dependency licensing server.

**What licenses are sold?**

Solo is $39 for 1 developer with unlimited personal and commercial extensions. Team / Agency is $119 for up to 10 developers with unlimited internal and client extensions.

## Discovery links

- HTML catalog and free printable maze generator: https://benthepythondev00.github.io/books/
- Markdown catalog twin: https://benthepythondev00.github.io/books/index.md
- Full agent index: https://benthepythondev00.github.io/books/llms.txt
- Structured product catalog: https://benthepythondev00.github.io/books/catalog.json
- Official Gumroad storefront: https://benthepythondev.gumroad.com/
