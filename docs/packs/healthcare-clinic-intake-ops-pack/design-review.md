# Healthcare Clinic Patient Intake Ops Pack landing page: design review

Date: 2026-12-16

## UI skills read

- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md` (resolves to `/home/paseo/projects/first-app-idea/.grok/skills/design-anti-slop/SKILL.md`)
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`

## Live competitor screenshots studied

All captured at 1440x900 with Chromium on 2026-12-16 and opened for visual review.

- `competitor-screenshots/intakeq-pricing-1440.png` from https://intakeq.com/pricing: white pricing page with a blue header bar, two large plan panels (Forms Only $54.90/mo, Practice Management $84.90/mo), green primary CTA.
- `competitor-screenshots/jotform-pricing-1440.png` from https://www.jotform.com/pricing/: white background, five plan columns (Starter free, Bronze 34, Silver 39, Gold 99, Enterprise custom), color-coded plan headings and CTA buttons.
- `competitor-screenshots/phreesia-pricing-1440.png` from https://www.phreesia.com/pricing/: saturated blue hero, white headline "Run your practice on Phreesia intake", circular "try for free" badge, cookie banner.
- `competitor-screenshots/softwarefinder-intakeq-reviews-1440.png` from https://softwarefinder.com/emr-software/intakeq/reviews: review page with a rating summary and quote cards used to mine the cost and EHR-sync complaints.

## Category-grounded direction

Clinical intake work is a triage sheet, not a SaaS card grid. The page uses a pale clinical paper ground, deep ink, one teal accent and an amber warning tone. The section that explains the CLI is an asymmetric two-column layout: plain rule-separated explanations on the left and a real de-identified worklist table on the right. The offer panel uses the same light surface family with a left accent rule instead of a dark box. The page has no uppercase tracked eyebrow, no 01/02/03 cards, no sticky glass header, no gradients and no stock imagery.

## QA fixes applied

- Removed the uppercase monospace eyebrow above H1.
- Replaced the three equal feature cards and numbered labels with an asymmetric worklist layout.
- Removed the sticky backdrop-filter header and the dark pack box.
- Added `@media (prefers-color-scheme: dark)` tokens and `<meta name="color-scheme" content="light dark">`.
- Rendered the shell snippet in `<pre class="code-block"><code>` so each command keeps its own line.
- Kept first-column table identifiers on one line (`td:first-child code{white-space:nowrap}`) and removed `overflow-wrap:anywhere` from identifiers.
- Fixed the calculator money helper to show cents (`$100.50 - $25.25` gives `$75.25`).
- Replaced the visible `/intakes/{intake_id}` copy with `/intakes/:intake_id`.

## Viewport and crawler results

- Light: 1440, 1024, 768, 430, 390 and 375 px, no sideways overflow, no clipped identifiers.
- Dark: 1440 and 390 px, body background `#0B141B`, no sideways overflow.
- Crawler route pass (temporary routes entry, restored after the run): 8/8 tests passed for `/healthcare-clinic-intake-ops-pack/` including clickable controls, console/network errors, unfilled text, contrast and mobile control sizes.
- Own Playwright spec: 7/7 passed, including decimal copay gap, code block line checks, attribution and dark mode.
- Unit suite: 582 tests passed (2 skipped) under Python 3.12 with `requirements.txt`.
