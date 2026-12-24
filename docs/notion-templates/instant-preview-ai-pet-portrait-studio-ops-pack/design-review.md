# Design review: Free Notion Pet Portrait Print-Readiness Template

2026-12-24
Page: `notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/index.html`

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
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/crown-and-paw-1440.png` (https://www.crownandpaw.com/)
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/west-and-willow-1440.png` (https://www.westandwillow.com/)
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/printify-1440.png` (https://printify.com/)
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/notion-templates-1440.png` (https://www.notion.com/templates)
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/notion-search-pet-portrait-1440.png` (https://www.notion.com/templates/search?query=pet%20portrait)

### Findings and concrete choices informed by the skills and screenshots
- Crown & Paw and West & Willow lead with emotional consumer photography, pink or burgundy pill CTAs, seasonal gift styling and preview or revision promises. Printify uses industrial uppercase display type with a lime accent and product collage. The Notion Marketplace is a dense gallery grid, and its pet portrait search returns one unrelated template. Copying any of those looks would be both generic and wrong for a free Notion import kit.
- The host language is the repo's flat architectural print-ticket and spec-sheet system (paper `#f5f4ef`, ink `#171715`, signal yellow `#f5be2e`, Space Grotesk display, Public Sans body, JetBrains Mono data) used in `packs/packs.css` and the existing Notion template pages. This page keeps the host header, 2px rules, square corners, status tags and ledger tables, and adds one purpose-built print-ticket device: fixture orders as paper tickets beside the live print-readiness checker and a print-size reference strip.
- Idea: the delivered workflow's pixel-to-print check becomes the page's working device. The checker (`rule.js` + `app.js`) uses the exact delivered n8n arithmetic and updates Effective PPI, Print Status, Reason, note and validation error as the visitor types. It is the only interactive control besides native download links and the exact checkout link.
- Concrete look-and-fix choice from the rendered screen: the first desktop screenshot showed the long direct answer pushing the download and $79 checkout buttons below the 390px mobile fold. The two-button CTA row was moved directly under the H1, keeping the answer block below it with its source line; the second mobile screenshot shows both actions above the fold. Section screenshots also exposed cramped fixture tables, a clipped formula block and mid-word breaks in the 24-row ledger. The fixes replaced fixture tables with print-ticket cards, wrapped the formula code block, moved Views to full width, added nowrap to numeric and status tokens, and added width rules to the properties table. The final screenshots show no clipped text and no horizontal overflow.
- Anti-slop choices: no centered generic hero, no gradient or shadow cards, no icon-feature three-column row, no pill badge above headings, no numbered eyebrows, no emoji, no purple or emerald accents, no reviews, ratings or invented performance claims. Data density is intentional: the 24-row ledger is rendered server-side for crawlers and phones, and mobile collapses the ledger rows into labeled blocks.
- Accessibility and layout: one H1, skip link, visible focus outlines, 44px form controls, semantic header/nav/main/section/footer, aria-live checker output, labeled inputs, reduced-motion fallback, equal outer margins, no horizontal overflow at 1440 or 390.

### Rendered QA screenshots inspected
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/qa/desktop-1440.png`
- `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/qa/mobile-390.png`
- `notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/og.png` (1200x630 social card)

### Verified local checks
- `python3 scripts/build_notion_pet_portrait_template.py --dry-run` and `--check` pass (17 generated files, 24 sample rows, 13/8/3 counts, 3 formulas, JSON-LD valid, exact checkout link present).
- `python3 -m unittest tests.test_notion_pet_portrait_template` (14 tests OK: builder sync, exact delivered ZIP identities, unchanged shipped stub, workflow node parity on 3 fixture rows and all 450 sample rows, boundaries and validation, 24-row CSV counts, Notion formulas and setup truth, JSON-LD, exact checkout, staged lifecycle, no dashes).
- `node --test tests/test_notion_pet_portrait_template.mjs` (5 tests pass: browser rule parity, rotation and rounding boundaries, invalid input error text, CSV parser, public sample counts).
- Local Playwright-core run at 1440x900 and 390x844 against the static server: HTTP 200, 0 console or page errors, 24 sample rows, checker transitions 300 print_ready, 100 insufficient_resolution, manual_review absent_image, 200 print_ready, invalid input error text, 4 Gumroad checkout links with gclid and all five utm parameters propagated and checkout_start pushed with price 79, all 11 assets return HTTP 200, no page or table-wrapper horizontal overflow, mobile 390 fits.
