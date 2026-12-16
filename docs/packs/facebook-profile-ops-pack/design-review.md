# Facebook Profile Ops Pack landing page: design review

Date: 2026-12-16

## UI skills read

- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`

## Live competitor screenshots studied

All captured at 1440x900 with Chromium on 2026-12-16 and opened for visual review.

- `competitor-screenshots/apify-facebook-pages-1440.png` from https://apify.com/apify/facebook-pages-scraper: Apify Store dark chrome, a compact title block with rating 4.7 (59) and price "from $5.40 / 1,000 pages" in the left rail, and the README starting with "What is Facebook Pages Scraper?".
- `competitor-screenshots/apify-facebook-posts-1440.png` from https://apify.com/apify/facebook-posts-scraper: same search-page pattern, "from $2.00 / 1,000 posts", 4.7 (235), 159K users and 1.2K bookmarked.
- `competitor-screenshots/apify-profile-scraper-1440.png` from https://apify.com/apivault_labs/facebook-profile-scraper: a community actor with a long keyword-heavy title, 4.2 (3), "from $2.50 / 1,000 results" and output presets explained in the first paragraph.
- `competitor-screenshots/n8n-facebook-template-1440.png` from https://n8n.io/workflows/15794-create-facebook-posts-and-images-with-google-gemini-and-facebook-graph-api/: light template page, a workflow preview image below the title and a cookie dialog over the left rail.
- `competitor-screenshots/gumroad-notion-social-1440.png` from https://grafyko.gumroad.com/l/social_media_mastermind: yellow hero mockup, "Name a fair price" field and "I want this!" button; shows the low-price Notion-template shelf the paid pack sits beside.

## Category-grounded direction

Facebook profile operations work is a worklist triage sheet, not a card grid. The page uses a cool light ground, deep ink, one blue accent and a terminal panel showing the real CLI summary. The explainer is an asymmetric two-column layout: plain rule-separated rules on the left and a real four-row worklist excerpt on the right. The paid pack panel uses a left accent rule on a light surface instead of a dark box. No uppercase tracked eyebrow, no numbered feature cards, no sticky glass header, no gradients, no stock imagery.

## Truth fixes in this change

- The worklist excerpt row for `FB-1003` now lists every flag the CLI emits for that row (`missing_username, low_engagement, missing_contact, stale_profile, unverified_profile`) instead of dropping two.
- The calculator no longer has a "Last post within 30 days" checkbox that could award 15 points while days since last post was 60. The 15 active-within-30-days points now come from the days input, matching the CLI rule (`days_since <= 30`), and order of checks uses normal Jinja-escaped text (plain JS string), not server placeholders.

## Viewport and crawler results

- Light: 1440, 1024, 768, 430, 390 and 375 px, no sideways overflow, no clipped identifiers.
- Dark: 1440 and 390 px, body background `#0C1118`, no sideways overflow.
- Crawl route pass (temporary routes entry, restored after the run): see `changes/job_fbb5610fcb574d44.md`.
- Own Playwright spec: 9/9 passed, including calculator states, JSON-LD, attribution and dark mode.
- Starter unit tests: 23/23 passed.
