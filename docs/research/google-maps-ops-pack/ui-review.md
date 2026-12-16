# Google Maps Ops Pack landing page: UI review and evidence

Date: 2026-12-16
Page: `/google-maps-ops-pack/`

## Competitor screenshots reviewed

Captured live at 1440x900 with Chromium and inspected visually before revising the page:

| Screenshot | Live page | What I took from it |
| --- | --- | --- |
| `docs/research/google-maps-ops-pack/brightlocal-pricing-1440.png` | https://www.brightlocal.com/pricing/ | Clear price-first headline, plain navigation and a plan chooser. Avoided its three equal plan cards; kept the direct price and plain nav language. |
| `docs/research/google-maps-ops-pack/localfalcon-home-1440.png` | https://www.localfalcon.com/ | A product visual carries the hero instead of a row of feature cards; headline names the job and two actions sit together. Used the same idea with the real CLI output panel. |
| `docs/research/google-maps-ops-pack/apify-google-maps-1440.png` | https://apify.com/compass/crawler-google-places | Dark developer page: a technical report panel, visible stats and a README-style document body. Informed the flat dark hero output panel and the developer files table. |
| `docs/research/google-maps-ops-pack/whitespark-home-1440.png` | https://whitespark.ca/ | Deep navy hero carrying real interface fragments as proof. Took the dark hero field and real sample output, not its marketing illustration. |
| `docs/research/google-maps-ops-pack/localo-home-1440.png` | https://localo.com/ | Product UI on the right of the hero, short supporting copy and plain metric strip. Matched the two-column audit report and stat blocks. |

## UI skills applied

Loaded and applied, with the exact skill files:

- `/home/paseo/.claude/skills/frontend-design/SKILL.md`: one distinct type system, no decorative eyebrows, no numbered markers, no generic card kit.
- `/home/paseo/.claude/skills/impeccable/SKILL.md`: verify in bounded passes, remove resting shadows, no gradients, no glass, state and dark-mode craft.
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`: no ALL-CAPS eyebrows, no monospace labels, no index numbering, no uniform card grids, equal outer margins, real content and a live calculator.
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`: semantic colour tokens, 44px tap targets, same brand in light and dark mode, helpful form states.
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`: contrast checks, touch targets, form labels, focus rings, responsive layout and dark-mode contrast.

## Changes made after the review

- Self-hosted variable fonts in `google-maps-ops-pack/fonts/` (`public-sans-latin-wght-normal.woff2` for body, `space-grotesk-latin-wght-normal.woff2` for display) with local `@font-face` rules and preload. No external font link and no system-sans fallback as the design face.
- Removed the tracked ALL-CAPS eyebrow and the four pill badges from the OG image; regenerated `google-maps-ops-pack/og.png` at 1200x630 with a real sample audit panel.
- Replaced the three-column numbered card grid with an editorial split: a real sample audit table on the left and three plain explanatory blocks on the right.
- Styled the calculator controls deliberately: custom select chevron, no native number spinners, 2px input borders, token focus ring, 46px min height, 8px radius and consistent Public Sans type.
- Added full dark-mode tokens under `@media (prefers-color-scheme: dark)` plus dark-mode select chevron and surface tokens; contrast measured below.
- Converted the shell commands to `<pre class="code-block"><code>` with `white-space: pre` at every width.
- Gave `.table-scroll table` a 560px minimum width and `white-space: nowrap` to first-column code identifiers so column names stay intact on phones.
- Added `scroll-margin-top` to sections (96px desktop, 132px mobile) so anchor jumps clear the sticky header.
- Raised navigation and footer link tap targets to 44px minimum.

## Viewport results

Measured in Chromium after the final edits with Playwright (spec `e2e/oss-google-maps-ops-pack.spec.ts`, 8 tests pass):

| Check | 1440px light | 1440px dark | 390px light | 390px dark |
| --- | --- | --- | --- | --- |
| Public Sans loaded | yes | yes | yes | yes |
| Space Grotesk loaded | yes | yes | yes | yes |
| Body text contrast | 14.87:1 | 15.98:1 | 14.87:1 | 15.98:1 |
| Input text contrast | 16.42:1 | 15.14:1 | 16.42:1 | 15.14:1 |
| Page horizontal overflow | none | none | none | none |
| Code block white-space | pre | pre | pre | pre |
| Code block lines / height | 3 / 103px | 3 / 103px | 3 / 98px | 3 / 98px |
| First-column identifier white-space / height | nowrap / 20px | nowrap / 20px | nowrap / 20px | nowrap / 20px |
| Nav link min height | 44px | 44px | 44px | 44px |
| Footer link min height | 44px | 44px | 44px | 44px |
| Calculator anchor: header bottom / heading top | n/a | n/a | 104px / 201px | 104px / 201px |

Additional widths checked in the same suite: 1024, 768, 430 and 375px light, all with zero sideways overflow and the calculator visible. Screenshots at 1440 and 390 in light and dark mode were opened and checked for clipping, contrast and control sizing.
