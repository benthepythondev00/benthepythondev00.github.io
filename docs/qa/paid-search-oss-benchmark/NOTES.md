# Paid search OSS starter UI benchmark and after review

Captured on 2026-12-16 at 1440x900 with Chromium (Playwright). Live pages, first viewport, no edits.

## Live pages inspected

| Screenshot | URL | What was taken from it |
| --- | --- | --- |
| `stripe-docs.jpg` | https://docs.stripe.com/ | Real dark code example anchored beside a plain heading and short prose; documentation-first hierarchy with no card grid. |
| `vercel-cli.jpg` | https://vercel.com/docs/cli | Three-column docs layout: persistent left section nav, readable main column, plain code blocks and inline code chips. |
| `github-cli.jpg` | https://cli.github.com/ | The live terminal command and output are the hero visual; strong two-line headline and one clear install action. |
| `optmyzr-pricing.jpg` | https://www.optmyzr.com/pricing/ | Category contrast: PPC tools lead with a single decision panel and a single primary action. |
| `opteo-pricing.jpg` | https://www.opteo.com/pricing/ | Generous spacing and one clear headline; no decorative chrome competing with the proposition. |

## Design decisions applied

- Self-hosted IBM Plex Sans (400, 600) and IBM Plex Mono (400) replace the default system stack.
- Short two-line H1 (`negkw-ops: paid search waste CLI`) and a real terminal sample run replace the uppercase eyebrow and three-card stat row.
- Docs layout with a sticky section nav and full-width tables replaces the rounded card grid and numbered step circles.
- Flat cool-grey surface; no gradients, no shadows, no dark CTA band. The bottom CTA panel uses the page surface tone.
- Added `prefers-color-scheme: dark` tokens and `color-scheme: light dark`.
- Mobile tables scroll horizontally inside `.table-wrap`; code identifiers use `white-space: nowrap`.
- Added GTM-PQG7BMFT and `attrib.js` first-party gclid and UTM capture forwarded onto Gumroad checkout links.

## After review (committed screenshots in `after/`)

- `paid-search-oss-1440-light.jpg`: 1440 light. One H1, two lines, IBM Plex loaded, terminal to the right, docs nav left, tables aligned, no overflow.
- `paid-search-oss-1440-dark.jpg`: 1440 dark. Same hierarchy and accent family, readable muted text, code block stays darker than the page.
- `paid-search-oss-390-light.jpg`: 390 light. Two-line H1, stacked actions, terminal scrolls inside its block, tables scroll inside their wrappers without page overflow.
- `paid-search-oss-390-dark.jpg`: 390 dark. Same layout, dark tokens applied, no clipped controls or invisible text.

Playwright widths checked: 375, 390, 430, 768, 1024, 1440 in light and dark. No page-level sideways overflow, no broken images, no 4xx/5xx requests, no console errors.
