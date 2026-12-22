# APEC Jobs Ops Pack V2 store artwork: design review

Date: 2026-12-22

## UI skill files read

- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`

## Live competitor screenshots studied

All captured with Playwright Chromium at 1440x900 and 390x844 on 2026-12-22 and opened for visual review. Screenshots live in `docs/packs/apec-jobs-ops-pack/competitors/`.

| Competitor | Live URL | Screenshots | 1440 result | 390 result |
| --- | --- | --- | --- | --- |
| 460+ Tech & Automation Agency Systems | https://automatewithbishal.gumroad.com/l/tech-automation-agency-tools | `competitors/tech-automation-agency-1440.png`, `competitors/tech-automation-agency-390.png` | White store frame around a full-bleed purple/teal cover with a busy bonus-badge stack and huge quote text; three price tiers ($128+) sit below the cover. | Cover fills the top of the screen, long title wraps under it, tier card and red buy button are visible without zooming. |
| Workflow Blueprints: Full Library | https://hoxy.gumroad.com/l/workflow-blueprints-library | `competitors/workflow-blueprints-library-1440.png`, `competitors/workflow-blueprints-library-390.png` | Cream Gumroad frame, 3D library-object cover illustration, clear display title, single pink $127 price and button; the product image does the explaining. | Cover image first, title and one pink price/action block stacked under it; no horizontal overflow and the price stays visible. |
| AI Operator Vault | https://acquisitionai.gumroad.com/l/ypial | `competitors/ai-operator-vault-1440.png`, `competitors/ai-operator-vault-390.png` | Dark green/black cover with two portraits, giant compressed all-caps title, glowing purple icon badges and a long value stack; proof chips compete with the headline. | Cover crops tightly, title and pink buy button appear early, value bullets become dense small text; the badge pile feels cramped. |
| Ultimate n8n Workflow Pack | https://elitesolutions1.gumroad.com/l/Ultimaten8nWorkflowPack | `competitors/ultimate-n8n-workflow-pack-1440.png`, `competitors/ultimate-n8n-workflow-pack-390.png` | Dark navy cover with oversized orange "2,000+" volume claim, white all-caps headline, gray feature chips and a single green price/CTA. | Cover remains readable at full width, title wraps to four lines, green price and buy CTA stack cleanly below. |
| n8n template: Track target company job postings | https://n8n.io/workflows/22539-track-target-company-job-postings-with-apify-and-google-sheets/ | `competitors/n8n-job-postings-template-1440.png`, `competitors/n8n-job-postings-template-390.png` | Light docs page with a compact template title, node chips, creator line and a short description; the page is text-led, with no oversized marketing cover. | Single-column heading and template details remain at phone width, though the cookie banner covers the first CTA row. |

Captured competitor context: the top Gumroad listings lead with a single strong cover and a visible price, but several lean on dark neon gradients, all-caps volume claims, glow badges, and crowded value stacks. The n8n.io template page is the opposite: restrained and information-first.

## Category-grounded direction

The APEC Jobs Ops Pack is a French executive vacancy diff ledger, not a generic automation bundle. The V2 artwork uses a clean paper-and-ink docket with one cobalt accent, a serif display face (`P052`) for the product name and a sans body (`Roboto`) for the evidence; the real three-row sample output is the hero proof. There are no gradients, graph-paper grids, corner crop marks, middle-dot meta chrome, uppercase eyebrows, numbered cards or raw snake_case status pills. Human status labels (`Repost`, `Closed role`, `New role`) sit above a muted technical `event_type` key so the buyer sees the outcome first and the workflow key second. The dark preview uses the same hierarchy with tone-step panels and arrows joining the three workflow nodes.

What we took from each competitor:

- 460+ and Ultimate n8n: lead with the product name at storefront-thumbnail scale and keep the price visible; reject their volume claims, badge stacks and crowded feature chips.
- Workflow Blueprints: let one bespoke product visual carry the cover instead of a wall of text; use our actual sample-output table as that visual.
- AI Operator Vault: keep a strong one-screen promise, but reject the dark neon/glow treatment and compressed all-caps headline.
- n8n.io template: keep the node names and columns plain and factual, and reject its text-only storefront thumbnail weakness by adding a real product proof table.

## QA fixes applied

- Added the missing `.note` CSS rule in `_hero_template()` so the sample-node footnote renders at 9px muted text instead of browser-default 16px black text; added a regression test that every class used in both templates has a CSS rule.
- Joined the three workflow node cards with `<div class="arrow"></div>` connectors in both templates; added a regression test for two arrows and three nodes.
- Removed graph-paper background gradients, corner crop marks, all middle-dot meta chrome, all-caps snapshot labels and raw snake_case status pills; added a regression test for the banned chrome and human status labels.
- Pointed `HERO_PUBLIC_URL`, `PREVIEW_PUBLIC_URL`, `config/apec-jobs-ops-pack.json` and `data/gumroad-covers/apec-jobs-ops-pack.json` at the stable GitHub Pages cover URLs; added a regression test rejecting `raw.githubusercontent.com` and commit-SHA URLs.
- Re-rendered both 2000x2000 PNGs, inspected them, and replaced the live Gumroad cover with the updated hero.

## Viewport and crawler results

- Store artwork: both 2000x2000 PNGs rendered with zero DOM overflow; inspected at full size.
- Live Gumroad listing: 1440x900 and 390x844 screenshots captured after the cover update (`review/live-gumroad-listing-1440.png`, `review/live-gumroad-listing-390.png`); both viewports have `scrollWidth - innerWidth = 0`, no broken images, and show the V2 cover, product title and $79 price.
- Buyer guide: 1440x900 and 390x844 screenshots captured (`review/buyer-guide-1440.png`, `review/buyer-guide-390.png`); both have `scrollWidth - innerWidth = 0` and no broken images. Existing guide HTML/CSS was not edited by this non-Codex worker and still needs the visual UI handoff noted in the change record.
- Unit suite: `python3 -m unittest discover -s tests` passed 1481 tests (3 skipped, 0 failures).
- Playwright flows: `npx playwright test e2e/flows.spec.ts --workers=1` passed 10/10.
- Playwright crawler: `e2e/crawl.spec.ts` ran with `--workers=1`; the first 16 routes passed, then `/cellwork/calculators/wedding-budget/` at 1440px failed once on the external Gumroad link "The 3-suite collection" not responding inside the 1.5s popup window on the shared sandbox network, and passed on rerun (2/2 including its dark look). No route, HTML or CSS was changed by this job, so the full crawler is left to the engine's fresh-clone QA run.
