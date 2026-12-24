# Design review: Free Notion Vintage Audio Flip Ledger & Parts-Bin Template

Date: 2026-12-24
Page: `notion-templates/vintage-audio-flip-ledger/index.html`

## Competitor-first UI process
### UI skills read in full before editing
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`
- SEO skills read: `/home/paseo/.claude/skills/seo-page/SKILL.md`, `seo-content/SKILL.md`, `seo-geo/SKILL.md`, `seo-schema/SKILL.md`, `seo-agentic/SKILL.md`, `seo-programmatic/SKILL.md`, `seo-images/SKILL.md`, `seo-sitemap/SKILL.md`

### Competitor screenshots captured and inspected (1440x900)
- `docs/notion-templates/vintage-audio-flip-ledger/competitors/tiller-money-1440.png` (https://www.tillerhq.com/)
- `docs/notion-templates/vintage-audio-flip-ledger/competitors/notion-templates-1440.png` (https://www.notion.com/templates)
- `docs/notion-templates/vintage-audio-flip-ledger/competitors/reverb-sell-1440.png` (https://reverb.com/sell)

### Findings and concrete choices informed by the skills and screenshots
- Tiller pairs a clean light hero with spreadsheet product imagery and one forest-green action; Notion Marketplace is a dense gallery of template cards with price tags; Reverb Sell uses real instrument photography and a dark utility header. All three are SaaS, gallery or retail surfaces, so copying any of their layouts would be wrong for an importable free Notion kit with a live calculator.
- The host language is the repo's flat architectural ledger and spec sheet system (paper `#f5f4ef`, ink `#171715`, signal yellow `#f5be2e`, Space Grotesk display, Public Sans body, JetBrains Mono data). This page keeps the host header, 2px rule borders, square corners, status tags and ledger tables, and adds one purpose-built block: the max-buy worksheet beside the worked receiver breakdown, using the exact row 1 numbers from the $9 spreadsheet.
- One live thing on the page: the bench max-buy worksheet (`rule.js` + `app.js`) updates Expected max buy, Worst-case max buy, Verdict, Net profit and Effective $/hr as the visitor types, with the exact boundary rules and validation message. It is the only interactive control besides native download links and the checkout links, so there is no dead control or hover-only menu.
- Anti-slop choices: no centered generic hero, no gradient or shadow cards, no icon-feature 3-column row, no pill badge above headings, no emoji, no purple or emerald accents, no fake stats or ratings. Data density is intentional: the 25-row ledger, 9 parts presets and 12 inspection checks are rendered server-side for crawlers and phones; mobile collapses the ledger rows into two-column labeled blocks with the unit name spanning the row.
- Accessibility and layout: one H1, skip link, visible focus outlines, 44px form controls, semantic header/nav/main/section/footer, aria-live worksheet output, reduced-motion fallback, no horizontal overflow at 1440 or 390.

### Rendered QA screenshots inspected
- `docs/notion-templates/vintage-audio-flip-ledger/qa/desktop-1440.png`
- `docs/notion-templates/vintage-audio-flip-ledger/qa/mobile-390.png`
- `notion-templates/vintage-audio-flip-ledger/og.png` (1200x630 social card)

### Verified local checks
- `python3 -m unittest tests.test_notion_vintage_audio_flip_ledger` (builder sync, formula parity on all 25 rows, boundaries and validation, deterministic zip, CSV row counts, USPS table rows, JSON-LD, exact checkout link, no dashes, staged lifecycle).
- `node --test tests/test_notion_vintage_audio_flip_ledger.mjs` (browser rule parity on all 25 rows, worked example, channel fees, rounding boundaries, validation error text, CSV parsing).
- `python3 scripts/build_notion_vintage_audio_flip_ledger.py --dry-run` and `--check` pass.
- `bash /home/paseo/.claude/skills/seo/scripts/claude-seo run page_checks.py --file notion-templates/vintage-audio-flip-ledger/index.html` -> 0 findings across 45 checks.
- Playwright desktop 1440x900 and mobile 390x844: no console errors, no sideways overflow, worksheet updates, boundary verdicts, attribution propagation to the exact $9 checkout link, all downloads return 200; screenshots saved above.
