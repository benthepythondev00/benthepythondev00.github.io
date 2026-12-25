# Clip Export Readiness for Douyin Ops — Google Sheets Add-on

Free, offline Google Sheets Editor Add-on built from the verified V2 rules of the [Douyin Video & Downloader Ops Pack](https://benthepythondev.gumroad.com/l/uandnc) ($59 one-time).

## What is included

- `appsscript.json` — Minimal-scope Apps Script manifest (`spreadsheets.currentonly`, `script.container.ui`; no external network requests).
- `Evaluator.gs` — Deterministic clip export readiness evaluator and 4 custom Sheets formulas (`DOUYIN_EXPORT_STATUS`, `DOUYIN_EXPORT_ELIGIBLE`, `DOUYIN_EXPORT_REASON`, `DOUYIN_AUDIT_RANGE`).
- `Code.gs` — Add-on menu, Granular OAuth Consent guard (`checkSheetsAuthorization`), batch active-sheet auditor, 3-row sample loader, and editable ROI calculator generator.
- `Sidebar.html` — Native Google Sheets sidebar UI.
- `listing.json` — Complete Google Workspace Marketplace SDK store listing copy, scope justifications, legal URLs, and asset paths.

## Quick manual install in any Google Sheet (2 minutes)

1. Open Google Sheets and create or open your clip inventory sheet.
2. Click **Extensions > Apps Script**.
3. Open **Project Settings** and check **Show "appsscript.json" manifest file in editor**, then paste `appsscript.json`.
4. Paste `Evaluator.gs`, `Code.gs`, and `Sidebar.html` (as an HTML file named `Sidebar`).
5. Save, reload Google Sheets, and open **Extensions > Douyin Clip Export Audit** (or **Douyin Clip Ops**).

## Disclosure

All sample clip records are synthetic. This add-on creates an offline export readiness checklist only; no video downloader, bypass, or scraper is included, and no spreadsheet data leaves Google Sheets.
