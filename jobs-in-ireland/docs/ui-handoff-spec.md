# Visual UI Handoff Spec: `jobs-in-ireland/`

This non-Codex session built and tested the complete backend/data pipeline, verified DETE 2025-2026 employer counts, live public ATS dataset, unit tests, competitor research, and launch/outreach drafts. Per the standing Venture Build Visual UI Guard, visual UI authoring is handed off to Codex (`gpt-6.3-astra` High) on this branch/PR.

## Exact Visual Scope & Files to Create/Update

1. **`jobs-in-ireland/index.html`** (plus optional `jobs-in-ireland/style.css` if split, or self-contained like `jobs-in-netherlands/index.html`)
   - Data sources (already committed & verified in this PR):
     - `jobs-in-ireland/data/thresholds.json` (1 March 2026 MAR thresholds: €40,904 CSEP degree, €68,911 non-list, €36,848 grad, €36,605 General; official `enterprise.gov.ie` & `citizensinformation.ie` URLs; plain `"not legal advice"` disclaimer)
     - `jobs-in-ireland/data/sample-jobs.json` (120 active <=120-day English Ireland jobs from 276 scanned across 25 DETE 2025-2026 employers; 56 with stated EUR salary = 20.3% coverage; direct live ATS apply URLs)
   - Required UI features (from brief):
     - **Zero login, zero account wall:** every job listing, filter, salary flag, CSOL tag, DETE permit count, and direct employer ATS apply link is completely open with no sign-in or profile creation.
     - **Exact Ireland county/city filter:** `All Ireland`, `Dublin`, `Cork`, `Galway`, `Limerick`, `Remote Ireland` using exact county matching (never leaking other counties, zero 100 km radius cap).
     - **Interactive 1 March 2026 MAR threshold switcher:** `CSEP Degree (€40,904)`, `CSEP High / non-list (€68,911)`, `CSEP Grad (€36,848)`, `General (€36,605)` updating per-job pass/range/below/unstated badges, plus a `Salary stated only` toggle and `CSOL match only` toggle and text search input.
     - **Every job card displays:** title, employer name, verified DETE 2025-2026 permit count linking to `enterprise.gov.ie`, exact county/location, posted date (`YYYY-MM-DD`, <=120 days), 2026 MAR salary badge, CSOL tag (`CSOL match` + category when matched), and direct HTTPS ATS apply link (`target="_blank" rel="noopener"`).
     - **Official 1 March 2026 MAR reference table** + **Measured Salary Coverage** summary (56/276 = 20.3% across 25 DETE employers) + **Visible FAQ** + prominent plain **"Not legal or immigration advice"** disclaimer linking DETE (`enterprise.gov.ie`) and Citizens Information (`citizensinformation.ie`).
     - **Optional weekly-alert waitlist box only:** email input + submit button posting to `/api/public/capture/widget.js` or `mailto:` / GTM `waitlist_signup` event (match `jobs-in-netherlands/index.html` attribution pattern with `gclid`/`utm_*` preservation and `IE_DISABLE_FUNNEL_FORWARD` safe test mode).
     - **SEO / AEO / JSON-LD:** `CollectionPage` + `FAQPage` matching only visible page text, canonical meta, clean responsive typography (no generic purple AI gradient, no generic cream/forest-green/serif template; crisp tabular job-board craft inspired by Built In / Remote OK).
     - **Note on `index.html` and `e2e/routes.json`:** `e2e/routes.json` is currently owned by open PR #113 and `index.html` is currently owned by open PR #93 — do NOT edit those two files until they merge (or keep `jobs-in-ireland/` standalone with its own `e2e/flows-ireland.spec.ts`).

2. **`e2e/flows-ireland.spec.ts`**
   - Verify desktop (1440px) and mobile (390px) rendering with zero sideways overflow, zero console/page errors, zero broken assets.
   - Verify `@live` read-only flow: page loads, shows DETE permit counts, 1 March 2026 MAR thresholds (€40,904 / €68,911 / €36,848 / €36,605), posted dates (<=120 days), direct HTTPS ATS apply links, CSOL tags, and plain non-legal-advice disclaimer.
   - Verify exact county filter (`Dublin` excludes `Remote Ireland`-only; `Remote Ireland` shows only remote Ireland roles; `Cork` shows empty state cleanly if 0 Cork roles in current sample).
   - Verify MAR threshold switcher changes badges accurately and optional waitlist form validates and submits cleanly without gating any job listing.
   - Save paired `-1440.png` and `-390.png` screenshots into `$SCREENSHOT_DIR`.
