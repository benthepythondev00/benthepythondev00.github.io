# Listing research: Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit (Whop)

Date: 2026-12-16
Store: Whop

## Search terms
- chrome extension boilerplate: rank before: not found of 20
- chrome extension stripe licensing: rank before: not found of 20
- manifest v3 starter kit: rank before: not found of 20
- chrome web store api v2 ci: rank before: not found of 20
- browser extension typescript template: rank before: not found of 20

## Rivals
- [ExtensionPay](https://extensionpay.com): "Monetize Chrome extensions, save weeks of work"; $0/mo + 5% transaction fee on top of Stripe ($800,000+ processed); leads with hosted `ExtPay.js` payment/login wrapper, but charges 5% forever and has open GitHub issues for canceled-subscription-to-lifetime upgrade failures (`https://github.com/Glench/ExtPay/issues/362`) and AGPL vs LGPL license conflicts (`https://github.com/Glench/ExtPay/issues/361`).
- [TurboStarter](https://turbostarter.dev): "Starter kit for AI-native founders"; $244–$524 discounted ($349–$749 list); leads with multi-platform Next.js + Expo + WXT browser extension bundle, which is 6x–13x our price and heavy for developers who only need a Chrome extension.
- [Shipped](https://shipped.club): React Chrome Extension + SaaS boilerplate; $150+ one-time; leads with React/Tailwind/Lemon Squeezy setup, but relies on Lemon Squeezy (restricted new signups) and omits direct Stripe webhook licensing and Chrome Web Store API v2 CI.
- [WXT](https://wxt.dev): "Next-gen Web Extension Framework"; Free (MIT); leads with modern MV2/MV3 build tooling and HMR, but includes no Stripe licensing server and has had Chrome Web Store submission issues (`https://github.com/wxt-dev/wxt/issues/2211`).

## Applied
- Title: Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit
- Headline: Ship a paid Chrome Manifest V3 extension with direct Stripe webhooks and Chrome Web Store API v2 CI, with 0% ongoing middleware fees.
- Description: Plain-English technical breakdown of the 4 included production modules (TypeScript MV3 extension with 7-day offline grace cache, zero-dependency Node 22+ Stripe HMAC-SHA256 licensing server with multi-device email restore, Chrome Web Store API v2 upload/publish CLI with permission-diff guard and GitHub Actions workflow, and Vitest + Playwright E2E test suites), clear Solo ($39) and Team ($119) tiers, MIT sample preview (`mv3-stripe-license-lite`), and direct FAQ. Zero off-platform checkout links (Whop-native checkout only).
- Why: Extension developers on Whop and GitHub face a gap between hosted 5% wrappers (ExtensionPay) and $150–$524 multi-platform SaaS bundles (Shipped, TurboStarter). A $39 Solo / $119 Team direct-Stripe TypeScript kit with CWS API v2 CI and a free MIT client sample fills that exact gap at 2.7% + $0.30 Whop fees instead of Gumroad's 10–30%.

## Feature baseline
- Manifest V3 popup, options page, service worker, and content script: baseline (4 of 4 rivals); ours: yes, tested by `starter-kit/extension/tests/license.test.ts` and `e2e/run-extension-e2e.mjs`
- Typed `chrome.storage.sync` + `chrome.storage.local` state persistence: baseline (3 of 4 rivals); ours: yes, tested by `starter-kit/extension/tests/license.test.ts`
- Subscription + lifetime payment checkout support: baseline (3 of 4 rivals); ours: yes, tested by `starter-kit/server/tests/server.test.ts`
- Zero ongoing third-party transaction cut (direct Stripe Payment Links + HMAC-SHA256 webhooks): differentiator (vs ExtensionPay 5% fee); ours: yes, tested by `starter-kit/server/tests/server.test.ts`
- Clean canceled-subscription-to-lifetime upgrade + billing-email multi-device restore: differentiator (fixes ExtensionPay #362); ours: yes, tested by `starter-kit/server/tests/server.test.ts`
- Chrome Web Store API v2 async upload/poll/publish CLI + permission-diff guard + GitHub Actions workflow: differentiator (fixes CWS API v1 retirement and WXT #2211 upload gap); ours: yes, tested by `starter-kit/cws/tests/cws-v2.test.ts`
- Playwright unpacked Chrome extension E2E test suite: differentiator (none of the rivals); ours: yes, tested by `e2e/run-extension-e2e.mjs` and `tests/test_chrome_mv3_crosslist_package.py`

## AI search (GEO/AEO)
- How do I monetize a Chrome Manifest V3 extension with Stripe without paying ExtensionPay's 5% fee?: answered by the opening summary and FAQ explaining direct Stripe Payment Links (`?client_reference_id=<installKey>`) and the self-hosted Node 22+ HMAC-SHA256 webhook server.
- Which Chrome extension starter kit supports Chrome Web Store API v2 in GitHub Actions?: answered by Module 3 and FAQ naming the `chromewebstore.googleapis.com/upload/v2` and `:publish` CLI with async polling and permission-diff guard.
- How much does the Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit cost?: answered by the Pricing & Licenses section ($39 one-time Solo license for 1 developer; $119 one-time Team/Agency license for up to 10 developers).
- Can I inspect the MV3 install-key licensing code before buying?: answered by the included MIT sample (`license-client-sample.ts` and `github.com/benthepythondev00/mv3-stripe-license-lite`).

## Rank after live
(day 7 and day 30 reads are appended here by the engine)
