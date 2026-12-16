# Free MIT Sample: MV3 Direct Stripe Install-Key Client

This sample file (`license-client-sample.ts`) is taken directly from the MIT-licensed companion repository [`mv3-stripe-license-lite`](https://github.com/benthepythondev00/mv3-stripe-license-lite) so you can inspect the client-side licensing pattern before purchasing the full starter kit.

## What This Sample Shows

- `createInstallKey(length = 32)`: generates a URL-safe random install key using `crypto.getRandomValues` (safe in MV3 service workers and popups).
- `buildStripePaymentLink(paymentLinkUrl, installKey)`: attaches `?client_reference_id=<installKey>` to a Stripe Payment Link so your webhook server can map the completed checkout back to the extension install.
- `checkInstallLicense(serverBaseUrl, productKey, installKey)`: verifies license state against your self-hosted licensing endpoint without third-party payment middleware.

## Full Starter Kit Documentation

Read the full architecture breakdown, server security model, Chrome Web Store API v2 CI workflow, and licensing options:
- https://benthepythondev00.github.io/books/chrome-extension-mv3-starter-kit.md?utm_source=whop_sample&utm_medium=starter_sample&utm_campaign=mv3_starter_kit
