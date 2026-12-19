# US BTR Community Concession & Lease-Up Tracker — Visual Benchmark

Reviewed on 2026-12-17 with Playwright (Chromium / Google Chrome) at 1440x900 before writing HTML/CSS/UI.

## Competitor screenshots studied ($100k+ MRR leaders)

| Competitor | Live URL captured | Screenshot inspected | Visual & conversion observations |
| --- | --- | --- | --- |
| Yardi Matrix | `https://www.yardimatrix.com/` | `yardi-home-1440.png` | Institutional slate/navy authority, clear asset-class taxonomy (explicitly highlighting 461,661 SFR units across 3,063 BTR communities), but hides all pricing behind "Get in touch" / "Buy now" enterprise sales friction. |
| Zonda | `https://zondahome.com/` | `zonda-home-1440.png` | Leads immediately with real market-map & competitive-analysis visualizations rather than abstract illustrations, reinforcing trust with builders and lenders; fully demo-gated ("Book a Demo" / "Contact Sales"). |
| HelloData | `https://www.hellodata.ai/pricing` | `hellodata-1440.png` | Transparent $300/mo per-user Standard card next to Portfolio per-unit tier; strong typographic contrast on numbers, though its purple-indigo hero banner reads as generic SaaS (explicitly rejected in our design). |
| ApartmentIQ | `https://www.apartmentiq.io/` | `apartmentiq-1440.png` | Crisp white canvas with high-density property metric strip (`$2,910 Asking Rent`, `$2.65/ft²`, `7.5% Concession`), proving institutional CRE buyers scan numeric tables and concession badges first; hides pricing behind "Request a Demo". |
| RentCast | `https://www.rentcast.io/api` & `https://www.rentcast.io/pricing` | `rentcast-1440.png`, `rentcast-pricing-1440.png` | Clean light canvas, immediate live property comp preview right below the fold, transparent self-serve pricing ($0/$74/$199/$449 API; $12/mo annual app), zero concession parsing or BTR community registry. |

## Design Plan (Applied from UI Skills)

- **Base + institutional differentiation**: Reuses `/rent-drops/style.css` structural primitives and `/rent-drops/calc.mjs` net-effective math as specified in the brief, layered with `/btr-tracker/btr.css` to shift the surface into a crisp institutional credit-underwriting ledger (avoiding generic warm-cream/forest-green/serif AI templates and purple SaaS gradients):
  - **Palette (light)**: Ground `#f8fafc`, secondary surface `#eef2f6`, ink `#0f172a`, secondary ink `#334155`, muted ink `#526074`, institutional cobalt primary `#164e8c`, active concession/DSCR stress amber-rust `#b84a1b`, rule `#cbd5e1` / `#0f172a`.
  - **Palette (dark)**: Ground `#0f141c`, secondary surface `#171f2b`, ink `#edf2f7`, secondary ink `#b8c4d4`, cobalt link `#7cb3f5`, concession/DSCR accent `#f29568`, rule `#2a3647`.
  - **Typography**: Self-hosted `IBM Plex Sans` (400 & 600 from `/rent-drops/fonts/`) for headings and body text with `font-variant-numeric: tabular-nums` throughout for clean financial column alignment; `IBM Plex Mono` strictly inside `<pre><code>` blocks.
  - **Bespoke Visual Motif**: Institutional **BTR Lease-Up & DSCR Stress Modeler** + **Operator & Format Concession Concentration Bars** (visualizing real 2BR-4BR asking vs. net-effective spreads, operator exposure, and live lender DSCR covenant breach status at 1.25x / 1.15x thresholds).
  - **Anti-slop discipline**: Zero uppercase pill eyebrows above headings, zero 3-column emoji/icon cards, zero indigo/purple gradients, zero fake stats, zero numbered `01/02/03` decorative chrome, single primary CTA hierarchy, >=44px mobile tap targets.

## UI SKILL.md files read

- `/home/paseo/.codex/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
