# UI review and competitor benchmark

Reviewed on 2026-12-15 and 2026-12-16 before and after the page redesign. Both pages are `/oss/` and `/oss/b2b-recruiting-sourcing-ops-pack/`.

## UI skill files read

- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/reference/craft-floor.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`

Rules applied: no eyebrow labels or all-caps chrome, no gradient hero, no uniform card kit, no decorative numbered circles, no accordion FAQ, self-hosted typefaces rather than default system sans, one accent field for the closing CTA, cohesive `prefers-color-scheme: dark` tokens, 44 px mobile nav and footer targets, and the real CLI output as hero material.

## Competitor visual benchmark

Live pages captured with headless Chromium at 1440 x 900 and 390 x 844 on 2026-12-15. Greenhouse, Ashby and Lever are established ATS category leaders with multi-million-dollar ARR, well above the $100k MRR threshold. Stripe Docs is the developer-docs reference.

| Competitor | Live URL | Screenshots | What was studied and applied |
| --- | --- | --- | --- |
| Greenhouse | https://www.greenhouse.com/ | `competitors/greenhouse-1440.png`, `competitors/greenhouse-390.png` | One oversized serif headline as the single hero event, generous whitespace, restrained nav and one dominant action. Applied: self-hosted Newsreader display, one hero statement, one primary CTA. Did not copy the green and cream palette. |
| Ashby | https://www.ashbyhq.com/ | `competitors/ashby-1440.png`, `competitors/ashby-390.png` | Single clear proposition, minimal top navigation, one high-contrast accent button, proof presented calmly below the headline. Applied: plain single-column argument, one accent color, no competing calls to action. |
| Lever | https://www.lever.co/ | `competitors/lever-1440.png`, `competitors/lever-390.png` | Results grouped as real content, not decorative cards; clear dual path (product and pricing). Applied: sample run facts in a plain definition list and tables with rules instead of boxed stat cards. |
| Stripe Docs | https://docs.stripe.com/ | `competitors/stripe-docs-1440.png`, `competitors/stripe-docs-390.png` | Dense documentation navigation, real command output and code as the primary visual material, light ground with a dark code surface. Applied: the hero shows the actual `ats-ops` sample run in a dark code panel, with plain schema and output tables below. |

Capture metadata is in `competitors/*.json` (URL, HTTP status, page title, capture date).

## Page redesign changes

- Replaced the system-sans stack with self-hosted Newsreader (display), IBM Plex Sans (body) and JetBrains Mono (code) in `oss/fonts/`.
- Removed the all-caps eyebrow with middle dots, the linear gradient hero, the three bordered stat cards, the numbered step circles, the lone dark CTA band, the accordion FAQ and the uniform rounded card kit.
- Added shared `oss/oss.css` with light and dark tokens under `prefers-color-scheme: dark`, a solid accent field for the closing CTA, plain ruled tables, a stage rail and always-visible FAQ items.
- Added shared `oss/attrib.js` plus GTM `GTM-PQG7BMFT` on both pages, capturing `gclid` and `utm_*` into sessionStorage and a first-party cookie and copying them onto every Gumroad link.
- Mobile nav and footer links have 44 px minimum height at 390 px.

## Viewport and crawler results

| Check | Result |
| --- | --- |
| 1440 px light (`preview-1440.png`) | HTTP 200, 1 h1, 0 sideways overflow, 0 broken images, 0 console or network errors, Newsreader and IBM Plex Sans loaded |
| 390 px light (`preview-390.png`) | HTTP 200, 0 sideways overflow, 0 console errors, nav links 44 px, footer links 44 px |
| 390 px dark (`preview-390-dark.png`) | Dark tokens active (`rgb(11, 16, 24)` body), 0 sideways overflow, 0 console errors |
| 375, 430, 768, 1024 px | 0 sideways overflow on both `/oss/` and `/oss/b2b-recruiting-sourcing-ops-pack/` |
| Attribution | `?gclid=...&utm_source=...` captured into cookie and sessionStorage, propagated to all Gumroad links, `pricing_view` and `checkout_start` pushed to `dataLayer` |
| Playwright | 6/6 tests in `e2e/b2b-recruiting-oss.spec.ts` passed |
| Crawler | `/oss/` and `/oss/b2b-recruiting-sourcing-ops-pack/` added to `e2e/routes.json`; 16/16 crawler tests passed on both routes (375-1440 px, light and dark); `e2e/flows.spec.ts` 10/10 passed |
