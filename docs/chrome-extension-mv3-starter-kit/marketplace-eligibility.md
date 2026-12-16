# Cross-List Marketplace Eligibility Audit: Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit

Date: 2026-12-16
Product ID: `gumroad:QhckQjqR5V_BgZQpcIhHAA==`
Live Checkout URL: https://benthepythondev.gumroad.com/l/hwrbbv

## 1. Product Verification (File Type, Source, Existing Storefronts, Rights)

- **Actual file type:** Commercial TypeScript software starter kit packaged as a `.zip` archive (`dist/chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip`, 38.2 KB on Gumroad). It is **not** an ebook, printable PDF, or PLR/resellable template.
- **Source repository:** Private repo `benthepythondev00/chrome-extension-mv3-stripe-licensing-cw` (built from scratch in `starter-kit/` with `extension/`, `server/`, `cws/`, Vitest unit/contract tests, and Playwright unpacked extension E2E tests).
- **Existing free MIT sample:** Public repo `https://github.com/benthepythondev00/mv3-stripe-license-lite` (built from `oss-lite/`, MIT license, 0 stars as of 2026-12-16).
- **Existing live storefronts and discovery surfaces:**
  - **Gumroad (live paid checkout, indexed via Gumroad Discover):** `https://benthepythondev.gumroad.com/l/hwrbbv` ($39 Solo / $119 Team, published, 0 sales).
  - **GitHub (live free OSS sample):** `https://github.com/benthepythondev00/mv3-stripe-license-lite`.
  - **Owned static catalog twins (live):** `https://benthepythondev00.github.io/books/chrome-extension-mv3-starter-kit.md`, `https://benthepythondev00.github.io/books/`, `https://benthepythondev00.github.io/books/catalog.json`, `https://benthepythondev00.github.io/books/llms.txt`, and `https://benthepythondev-books-nlweb.netlify.app/books/chrome-extension-mv3-starter-kit.md`.
- **Distribution rights:** 100% original TypeScript source code authored by Ben (`benthepythondev00`). Full copyright and non-exclusive distribution rights belong to Ben. Buyer licenses (`LICENSE-SOLO.md` for 1 developer at $39, `LICENSE-TEAM.md` for up to 10 developers at $119) prohibit buyers from reselling the starter kit itself, while Gumroad is non-exclusive and imposes no cross-listing restriction on the author.
- **Reusable existing assets:** `dist/chrome-mv3-stripe-cws-starter-kit-v1.0.0.zip`, `listing/assets/cover.png`, `listing/assets/preview-architecture.png`, and `oss-lite/src/license-client.ts` (MIT).

## 2. Destination-by-Destination Eligibility Matrix

### Indexed Searchable Marketplaces (Paid Cross-Listing)

| Destination | Status | Existing Listing Check | Seller Access (Bulgaria / EU) | Fees | Exclusivity & Rights | Originality, Prohibited Content, AI Disclosure & Duplicate Limits | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Whop Marketplace** (`whop.com`, Discover) | **Eligible (#1 — Staged)** | Checked `GET api.whop.com/api/v2/products` -> 0 products (not listed). | Verified Whop API key (`whop-api-key.txt`) and saved session already exist; Whop supports 170+ countries including Bulgaria/EU payouts. | $0/mo; 2.7% + $0.30 domestic cards (+1.5% international, +1% FX if needed) per `https://docs.whop.com/fees` and `https://whop.com/pricing/`. | Non-exclusive; original developer starter kits and digital ZIPs explicitly allowed. | Original code allowed; no off-platform checkout steering (keep Whop checkout native, no Gumroad links in listing); one product listing with Solo ($39) and Team ($119) tiers to avoid duplicates. | **STAGE NOW** (lowest fees, verified seller access, indexed Discover feed, $0 upfront). |
| **itch.io** (`itch.io` Tools / Developer Assets) | **Eligible (#2 — Future)** | Not listed; no itch.io seller session in `~/.secrets`. | Open globally; supports itch.io-collected payouts (handles EU VAT) or direct Stripe/PayPal. | $0 listing; open revenue share (0–10% default) + 2.9% + $0.30 payment processing per `https://itch.io/docs/creators/faq`. | Non-exclusive; developer tools and starter kits allowed (`https://itch.io/docs/creators/quality-guidelines`). | Mandatory Generative AI disclosure field (`https://itch.io/t/3957042/generative-ai-disclosure`); must disclose accurately; one canonical project page. | **DEFER** (requires new account signup; stage only one destination per brief). |
| **CodeCanyon (Envato Market)** | **Rejected** | Not listed. | New author onboarding for Code and Themes moved to invite-only. | Flat 50% author fee effective July 1, 2026 (`https://author.envato.com/announcements/envato-market-fee-changes`). | Non-exclusive as of July 2026, but 50% cut destroys margin on a $39 kit. | Strict manual review; invite-only gate blocks self-serve listing. | **REJECT** (closed/invite-only onboarding + 50% fee). |
| **Etsy** | **Rejected** | Not listed. | Seller account/EU payouts possible, but $0.20/listing fee violates no-new-spend rule. | $0.20 listing fee + 6.5% transaction fee + payment processing. | Non-exclusive, but Creativity Standards (`https://www.etsy.com/legal/creativity/`) focus on handmade/craft/design digital goods. | Poor buyer-task fit (TypeScript MV3 + Node 22 Stripe webhook developers do not shop on Etsy for CI/licensing boilerplates) and $0.20 upfront cost. | **REJECT** (poor buyer fit + upfront listing fee). |
| **Amazon KDP** | **Rejected** | Not listed. | KDP session exists, but KDP is exclusively for books/ebooks (`https://kdp.amazon.com/en_US/help/topic/G200672390`). | N/A | N/A | A 38.2 KB `.zip` TypeScript codebase is prohibited/ineligible as a KDP book. | **REJECT** (wrong file type; not a book). |

### Checkout-Only Links (Separated from Indexed Discovery)

These platforms are **Merchant of Record / checkout links**, NOT searchable marketplaces for cold organic discovery:
- **Lemon Squeezy:** Checkout/MoR with native license keys, no indexed buyer marketplace, and restricted new seller signups.
- **Polar.sh:** Developer MoR/checkout (4% + $0.40), no indexed marketplace for cold buyer search.
- **Payhip:** 5% free-tier checkout + Stripe/PayPal fees; minimal native search discovery compared to Whop/GitHub/npm.
- **Stripe Direct Payment Links:** Owned checkout only; requires external organic traffic.

### Free Organic Indexed Entry Points (Exact Buyer Task)

1. **npm Registry (`npmjs.com`) for `mv3-stripe-license-lite`:** Checked `https://registry.npmjs.org/mv3-stripe-license-lite` -> HTTP 404 (not published yet). Free indexed search for developers querying `chrome-extension`, `manifest-v3`, `stripe-licensing`, and `chrome-web-store-api-v2`. Reuses existing MIT `oss-lite/` package (`https://docs.npmjs.com/policies/terms`).
2. **GitHub Topics & Releases on `benthepythondev00/mv3-stripe-license-lite`:** Free indexed GitHub Search discovery via topics (`chrome-extension`, `manifest-v3`, `stripe-webhooks`, `chrome-web-store-api-v2`) and a tagged `v1.0.0` release.
3. **Owned SSR HTML Landing / Comparison Page (`benthepythondev00.github.io`):** Gumroad returns 1-line non-JS HTML to AI/search crawlers; a dedicated SSR HTML guide/sample page complements the existing `.md` twin (`books/chrome-extension-mv3-starter-kit.md`) for Google Search and AI answer engines.

## 3. Staged Destination Package Summary

- **Selected destination:** Whop Marketplace (`products/chrome-extension-mv3-starter-kit/whop/`)
- **Staged files:** `listing.json`, `description.md`, `sample/license-client-sample.ts` (MIT sample from `oss-lite`), `sample/README.md` (with source-specific attribution link `?utm_source=whop_sample&utm_medium=starter_sample&utm_campaign=mv3_starter_kit`), and `status.json`.
- **Actions taken:** Staged locally in git only. Zero uploads, zero posts, zero spend, zero signups, zero outreach, zero permission changes.

## 4. Separate Status & Outcome Tracking

- **Staged:** Yes (`products/chrome-extension-mv3-starter-kit/whop/`, verified by `tests/test_chrome_mv3_crosslist_package.py`).
- **Submitted:** No (awaiting explicit publish approval / follow-up job).
- **Verified public:** No (no public Whop buyer URL exists yet; only a verified public Whop buyer URL for this exact product will count as live).
- **Outcomes (tracked separately in `status.json`):**
  - `referral`: `0` (clicks from `utm_source=whop_sample` / Whop Discover)
  - `first_use`: `0` (MIT sample clones / installs / `createInstallKey` runs)
  - `paid`: `0` (verified Whop Solo $39 or Team $119 purchases)
