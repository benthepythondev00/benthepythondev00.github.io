# Zumper Rental Ops Pack visual benchmark

Reviewed on 2026-12-16 with Playwright (Chromium 1255) at 1440x900 and 390x844 before the redesign.
Screenshots and captured page facts live in `docs/zumper-rental-ops-pack/competitors/`.

## Competitor screenshots studied

| Competitor | URLs captured | Screenshots | 1440 result | 390 result |
| --- | --- | --- | --- | --- |
| RentCast | https://www.rentcast.io/ | `competitors/rentcast-1440.png`, `competitors/rentcast-390.png` | White ground, centered headline "Look up rent prices and grow your rental property portfolio." over a live product screenshot, one blue primary CTA and one outline CTA. Copy leads with a plain rent lookup job, not a slogan. | Header collapses to wordmark plus hamburger; both CTAs stack full width above the product screenshot. |
| HelloData | https://www.hellodata.ai/ | `competitors/hellodata-1440.png`, `competitors/hellodata-390.png` | Split hero: left headline "Multifamily Market Analysis: Automated", proof line with 38,000+ professionals, two high-contrast CTAs (indigo and orange), right side a dense real dashboard screenshot. Dark stat band closes the first view. | Single column; logo and hamburger row; both CTAs stay side by side, dashboard screenshot below, then the dark stat band. |
| DealCheck | https://www.dealcheck.net/ | `competitors/dealcheck-1440.png`, `competitors/dealcheck-390.png` | Blue full-bleed hero, white headline "Analyze any investment property in seconds.", green primary CTA, product UI mockup (desktop plus phone) as the proof image. Header links are plain uppercase but sparse. | Full-bleed blue hero, centered headline and paragraph, store badge CTAs, phone UI crop below fold. |

Captured facts (`competitors/facts.json`): RentCast uses Fira Sans display and Roboto body on `rgb(255,255,255)`; HelloData uses Nunito Sans on `rgb(254,254,254)`; DealCheck uses Open Sans on `rgb(255,255,255)`. None uses a generic Inter system stack.

## What the page took from the benchmark

- RentCast: lead with the actual product output above the fold instead of a decorative illustration. Our hero terminal shows the real `rentops.py` audit output.
- HelloData: make the numeric proof line plain and specific, and keep the first-screen action unmistakable. We kept the calculator action in the hero but reduced the page to one primary checkout action per screen.
- DealCheck: use category-specific language ("rental listings", "net effective rent", "city median") rather than generic SaaS claims. We removed the numbered feature-card grid and replaced it with a two-column spec sheet.

## What we deliberately changed after the QA review

- Removed the tracked uppercase eyebrow (`FREE MIT STARTER + LOCAL API`) and moved that fact into the supporting copy and metadata row.
- Replaced the 3-column numbered card grid (`01 / SCORE`, `02 / TRIAGE`, `03 / AUTOMATE`) with a left heading plus right spec sheet.
- Replaced the dark gradient `.pack-box` with a flat panel using the page surface tokens.
- Replaced the default Inter stack with self-hosted Space Grotesk (display), IBM Plex Sans (body) and JetBrains Mono (code) from `zumper-rental-ops-pack/fonts/`.
- Added `prefers-color-scheme: dark` token overrides for every surface, text, accent and code token.
- Replaced the snake_case pill chips with human-readable flag labels alongside the technical key, and updated the calculator verdict to print "Human label (technical_key)".
- Turned `.code-block` into a real `<pre>` with `white-space: pre` at desktop and tablet widths so the three shell commands stay on three lines; narrow screens use `pre-wrap` to avoid page overflow.
- Added `.col-name` with `white-space: nowrap` on formula table column names so identifiers no longer split mid-word inside `.table-scroll`.
- Raised header navigation and footer links to 44px and 40px minimum tap heights.

## UI SKILL.md files read

- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`
- `/home/paseo/.claude/skills/seo-page/SKILL.md`
- `/home/paseo/.claude/skills/seo-content/SKILL.md`
- `/home/paseo/.claude/skills/seo-geo/SKILL.md`
- `/home/paseo/.claude/skills/seo-schema/SKILL.md`
- `/home/paseo/.claude/skills/seo-programmatic/SKILL.md`
- `/home/paseo/.claude/skills/seo-images/SKILL.md`
