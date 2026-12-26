# Notion Marketplace package: Vintage Audio Flip Ledger & Parts-Bin Cost Sheet

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel (product `prd_f94af6e4bf774a09`, target asset `vintage-audio-flip-ledger`, live checkout https://benthepythondev.gumroad.com/l/hhxapg).

## Why this package exists
The live $9 Gumroad listing ships one 20,832-byte XLSX workbook (`e2e00a04eb2a3f255f6bcec052a1448c03e74a5f1fb99fd9d6c28f7700e81bcd`) with five sheets: Start Here, Flip Ledger, Parts-Bin Cost, Inspection Log and Fee & Shipping Ref. No importable Notion template, public Notion page or Notion Custom Agent brief existed. This package turns the workbook into a free Notion kit with six databases, tested formulas, synthetic sample rows and a public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone page with setup steps, property types, formulas, views, worked example, limits and one clean attribution link.
- `template/Flip Ledger.csv`: 25 synthetic sample rows (6 BUY, 6 NEGOTIATE, 9 WALK AWAY, 4 DEAL-BREAKER) with 25 columns.
- `template/Parts-Bin Cost.csv`: 9 dated parts presets and stock value formula. Sample stock total $394.98.
- `template/Inspection Log.csv`: 12 checks including 5 structural deal-breakers.
- `template/Hidden-Fault Reserves.csv`: 5 editable planning reserves totaling $640.00.
- `template/Channel Fees.csv`: 4 channel fee notes verified 2026-12-23.
- `template/USPS 2026 Retail Rates.csv`: 140 weight rows across Priority Mail and Ground Advantage, Zones 1-9, effective 2026-09-14.
- `template/Fee Shipping Reference.md`: fee notes, nonstandard fees, lookup examples and sources.
- `template/Custom Agent - Bench Watch.md`: read-only Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the nine import files.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page: https://benthepythondev00.github.io/notion-templates/vintage-audio-flip-ledger/ (GitHub Pages after merge).

## Verified facts
- Live Gumroad listing read through the seller API on 2026-12-24: Vintage Audio Flip Ledger & Parts-Bin Cost Sheet, $9 one-time (900 cents), published, 0 sales, one XLSX file (`Vintage-Audio-Flip-Ledger-Parts-Bin-Cost-Sheet.xlsx`, 20832 bytes, SHA-256 `e2e00a04eb2a3f255f6bcec052a1448c03e74a5f1fb99fd9d6c28f7700e81bcd`).
- Delivered workbook inspected on 2026-12-24. The Flip Ledger formulas in the workbook are circular as delivered (expected max buy references worst-case max buy; worst-case references expected and Actual paid; Net profit references itself), and the worked row multiplies bench rate by the hidden-fault reserve. The Notion kit ships clean non-circular formulas that follow the Start Here rules and documents the discrepancy in `listing.json` evidence.
- The free calculator URL in the Gumroad description (`https://maxbuy.heldandtold.com/`) was checked on 2026-12-24: the certificate does not match the host name and the page returns an unrelated app titled "autopost", so this package does not link it.
- Formula parity: Python and browser evaluators match all 25 sample rows; worked example expects -$394.57 / -$1,034.57 and WALK AWAY; 6 sold rows compute Net profit and Effective $/hr.
- Notion formulas use documented `prop`, `round`, `if`, `empty`, `and` and comparison syntax checked on the live Notion formula syntax help page on 2026-12-24.

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `Vintage Audio Flip Ledger & Parts-Bin Cost Sheet`, import the nine files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, arrange the databases, paste the formulas and add the views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout https://benthepythondev.gumroad.com/l/hhxapg.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to https://benthepythondev.gumroad.com/l/hhxapg ($9 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on 2026-12-24: original content, standalone page, clear instructions, accurate descriptions and screenshots, spam-free, free listing allowed, third-party payment links supported. See `docs/notion-templates/vintage-audio-flip-ledger/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in `~/.secrets`).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $9 with 0 sales).
