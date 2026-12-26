# Design review: Free Notion MAP Violation & Stockout Tracker

Date: 2026-12-24
Page: `notion-templates/competitor-price-stock-map-violation-ops-pack/index.html`

## Competitor-first UI process
### UI skills read in full before editing
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`
- SEO skills read: `/home/paseo/.claude/skills/seo-page/SKILL.md`, `seo-content/SKILL.md`, `seo-geo/SKILL.md`, `seo-schema/SKILL.md`, `seo-agentic/SKILL.md`, `seo-programmatic/SKILL.md`, `seo-images/SKILL.md`

### Competitor screenshots captured and inspected (1440x900)
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/competitors/prisync-1440.png` (https://prisync.com/)
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/competitors/price2spy-1440.png` (https://www.price2spy.com/)
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/competitors/competera-1440.png` (https://competera.ai/)
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/competitors/repricer-1440.png` (https://www.repricer.com/)

### Findings and concrete choices informed by the skills and screenshots
- Prisync leads with a centered headline and email capture on a large empty white field; Price2Spy pairs a left headline with crowded dashboard imagery; Competera and Repricer lean on dark enterprise hero panels. All four are subscription SaaS pages, so a copied layout would be both generic and wrong for a free Notion import kit.
- The host language is the repo's flat architectural ledger and spec sheet system (paper `#f5f4ef`, ink `#171715`, signal yellow `#f5be2e`, Space Grotesk display, Public Sans body, JetBrains Mono data) used in `packs/packs.css`. This page keeps the host header, 2px rule borders, square corners, status tags and ledger tables, and adds one purpose-built block: the row classifier beside the 3-row fixture output.
- One live thing on the page: the row classifier (`rule.js` + `app.js`) uses the exact delivered workflow arithmetic and updates gap, signal, note and validation error as the visitor types. It is the only interactive control besides native download links, so there is no dead control or hover-only menu.
- Anti-slop choices: no centered generic hero, no gradient or shadow cards, no icon-feature 3-column row, no pill badge above headings, no emoji, no purple or emerald accents, no fake stats or ratings. Data density is intentional: the 24-row ledger is rendered server-side for crawlers and phones, and mobile collapses the ledger rows into labeled blocks.
- Accessibility and layout: one H1, skip link, visible focus outlines, 44px form controls, semantic header/nav/main/section/footer, aria-live classifier output, reduced-motion fallback, no horizontal overflow at 1440 or 390.

### Rendered QA screenshots inspected
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/qa/desktop-1440.png`
- `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/qa/mobile-390.png`
- `notion-templates/competitor-price-stock-map-violation-ops-pack/og.png` (1200x630 social card)

### Verified local checks
- `python3 -m unittest tests.test_notion_map_violation_template` (builder sync, exact delivered ZIP identity, workflow node parity on 3 fixture rows and 600 sample rows, 24-row CSV counts, JSON-LD, exact checkout link, no dashes, staged lifecycle).
- `node --test tests/test_notion_map_violation_template.mjs` (browser rule parity, rounding boundaries, invalid input error text, CSV parser on all 24 rows).
- `python3 scripts/build_notion_map_violation_template.py --dry-run` and `--check` pass.
- Playwright desktop 1440x900 and mobile 390x844: no console errors, no sideways overflow, classifier updates, attribution propagation to the exact $99 checkout link, downloads return 200; screenshots saved above.
