# Design review: Free Notion SaaS Onboarding & Billing Review Template

2026-12-24
Page: `notion-templates/saas-onboarding-billing-ops-pack/index.html`

## Competitor-first UI process
### UI skills read in full before writing HTML/CSS
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md` and `/home/paseo/.claude/skills/impeccable/reference/craft-floor.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`
- SEO skills read in full: `/home/paseo/.claude/skills/seo-geo/SKILL.md`, `/home/paseo/.claude/skills/seo-agentic/SKILL.md`, `/home/paseo/.claude/skills/seo-schema/SKILL.md`, `/home/paseo/.claude/skills/seo-content/SKILL.md`, `/home/paseo/.claude/skills/seo-page/SKILL.md`, `/home/paseo/.claude/skills/seo-programmatic/SKILL.md`, `/home/paseo/.claude/skills/seo-images/SKILL.md`

### Competitor screenshots captured and inspected (1440x900)
- `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/stripe-billing-1440.png` (https://stripe.com/billing)
- `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/chargebee-1440.png` (https://www.chargebee.com/)
- `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/paddle-1440.png` (https://www.paddle.com/)
- `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/notion-templates-1440.png` (https://www.notion.com/templates)
- `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/notion-search-saas-onboarding-billing-1440.png` (https://www.notion.com/templates/search?query=saas%20onboarding%20billing)

### Concrete choices and rendered findings informed by the skills and screenshots
- Visual language: reused the host repo's flat architectural ledger system (`#f5f4ef` warm paper, `#ffffff` ledger surface, `#eceae1` tint step, `#171715` deep ink, `#f5be2e` signal yellow primary accent, `Space Grotesk` display, `Public Sans` body, `JetBrains Mono` strictly for numeric ledger cells, timestamps and formula expressions), echoing Paddle's restrained yellow-on-paper discipline and Chargebee's left-aligned billing data framing while explicitly rejecting Stripe's violet gradient mesh and generic AI SaaS templates.
- Signature interactive device: built a two-tab **Billing rule workbench** (`rule.js` + `app.js`) that runs the exact `billingops.py` arithmetic in the browser for both (1) the inclusive 10% first-invoices-paid change review and (2) the currency-separated onboarding invoice queue, paired with worked 4-row fixture tickets (`100 -> 120 -> 120 -> 90`) and a three-cell currency-split strip (`USD 4,200`, `EUR 1,180`, `USD 2,850` provisioning).
- Concrete rendered fixes from visual inspection:
  1. Replaced literal markdown backticks in the `Built-in 4-row fixture` heading with proper `<code>self-serve-signups-1</code>` markup after inspecting the rendered markup.
  2. Expanded both hero CTAs (`Download the free Notion kit (.zip)` and `Get the full $89 kit on Gumroad`) to full-width bars at `<=520px` after the first 390px mobile render showed mismatched button widths above the answer block.
  3. Removed the decorative thick left accent border from `.answer-block` in favor of a uniform 2px structural ledger frame, per `impeccable/reference/craft-floor.md`.
- Anti-slop gate: zero centered generic hero, zero uppercase eyebrow pills, zero 3-column icon cards, zero gradients, zero drop shadows at rest, zero emoji, zero fabricated reviews/ratings, zero em/en dashes.
- Accessibility and SEO checks: `page_checks.py` returned 0 Critical / 0 High / 0 Medium / 0 Low across 45 checks; `metadata_template.py` scored `templated: false` / `site_risk: low`; one H1 in 2 lines at both 1440px and 390px; both CTAs above the fold at 1440px and 390px; 0px horizontal overflow; GTM `GTM-PQG7BMFT` + first-party `gclid`/`utm_*` propagation verified across all Gumroad checkout links.

### Rendered QA screenshots inspected
- `docs/notion-templates/saas-onboarding-billing-ops-pack/qa/desktop-1440.png`
- `docs/notion-templates/saas-onboarding-billing-ops-pack/qa/mobile-390.png`
- `notion-templates/saas-onboarding-billing-ops-pack/og.png` (1200x630 social card)
