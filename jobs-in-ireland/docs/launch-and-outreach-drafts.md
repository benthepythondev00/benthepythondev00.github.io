# Launch & Outreach Drafts: Ireland Permit-Ready English Jobs

Status: DRAFTS ONLY for Ben's review and approval. Never post on Reddit automatically; outreach emails go out only after Ben approves the exact text.

---

## 1. Product Hunt Draft

- **Name:** Ireland Permit-Ready Jobs
- **Tagline (<=60 chars):** English jobs in Ireland checked against 2026 DETE pay bars
- **URL:** https://benthepythondev00.github.io/jobs-in-ireland/
- **Topics:** Hiring, Developer Tools, Remote Work, Productivity
- **Description:**
  Most international job seekers applying to Ireland waste weeks on roles at companies that never sponsor permits, or on expired aggregator links that do not show salary.

  Ireland Permit-Ready Jobs pulls live English-language openings directly from public ATS boards (Greenhouse, Ashby, SmartRecruiters, Lever, Teamtailor, Workable, Recruitee) of employers verified in Ireland's official DETE 2025-2026 Permits Issued to Companies data (36,794 permits across 9,096 employers Jan-Nov 2026; 31,044 permits in 2025).

  Every listing shows:
  - Posted date with a strict 120-day cutoff and direct link to the employer's live ATS page
  - Exact Ireland county/city filtering (All Ireland, Dublin, Cork, Galway, Limerick, Remote Ireland) with no cross-county leakage
  - Verified DETE 2025-2026 permit count linked to enterprise.gov.ie
  - Automatic check against the 1 March 2026 Minimum Annual Remuneration thresholds (€40,904 CSEP with degree, €68,911 non-list CSEP, €36,848 CSEP graduate, €36,605 General Employment Permit)
  - Critical Skills Occupations List (CSOL) title tag plus official DETE and Citizens Information links

  Zero login, zero account wall, and completely free to browse. Informational data only, not legal or immigration advice.

---

## 2. AlternativeTo Draft (Alternative to Relocate.me and VisaJobs.ie)

- **Name:** Ireland Permit-Ready Jobs
- **URL:** https://benthepythondev00.github.io/jobs-in-ireland/
- **Alternative to:** Relocate.me, VisaJobs.ie
- **License / Pricing:** Free (optional weekly email alert waitlist; no login required)
- **Short description:**
  Free, no-login board of active English-language jobs in Ireland sourced directly from public ATS endpoints of employers verified in DETE 2025-2026 employment permit statistics. Every card displays the posted date (dropped after 120 days), exact Ireland county/city, DETE permit count with an enterprise.gov.ie link, a Critical Skills Occupations List (CSOL) tag, and an automatic check against Ireland's 1 March 2026 salary thresholds (€40,904 / €68,911 / €36,848 / €36,605). Unlike Relocate.me (which locks most roles behind a paid subscription) and VisaJobs.ie (which prompts for account sign-in), every listing and direct employer ATS apply link is open without an account.

---

## 3. BetaList Draft

- **Name:** Ireland Permit-Ready Jobs
- **Pitch (<=140 chars):** Open, no-login Ireland job board matching live ATS roles to DETE permit counts and 1 March 2026 salary thresholds.
- **URL:** https://benthepythondev00.github.io/jobs-in-ireland/
- **Details:**
  Built for non-EEA engineers, scientists, and specialists relocating to Ireland. Instead of scraping behind walls or paywalling company names, we read public ATS JSON boards from employers present in DETE's 2025-2026 Permits Issued to Companies spreadsheets, drop postings older than 120 days, normalize counties cleanly, and check stated EUR salaries against Ireland's 1 March 2026 Minimum Annual Remuneration thresholds. Browse every role and apply directly on the employer's ATS without creating an account, or join the optional weekly-alert waitlist.

---

## 4. Hacker News Show HN Draft

- **Title:** Show HN: Open board of Ireland jobs matched to DETE permit data and 2026 pay bars
- **URL:** https://benthepythondev00.github.io/jobs-in-ireland/
- **First comment:**
  I built a static, no-login job board for English-language roles in Ireland at employers that appear in DETE's public 2025-2026 Permits Issued to Companies spreadsheets (36,794 permits issued across 9,096 employers Jan-Nov 2026; 31,044 in 2025).

  How it works:
  - Pulls live postings from public ATS JSON endpoints (Greenhouse, Ashby, SmartRecruiters, Lever, etc.) and links straight to the employer's ATS apply page.
  - Drops postings older than 120 days based on the ATS posted date.
  - Normalizes locations to exact Ireland counties/cities (Dublin, Cork, Galway, Limerick, Remote Ireland) without radius leakage or US "Dublin, OH/CA" false positives.
  - Parses stated EUR salaries and compares them against Ireland's 1 March 2026 Minimum Annual Remuneration thresholds (€40,904 CSEP with degree, €68,911 non-list CSEP, €36,848 recent graduate CSEP, €36,605 General Employment Permit).
  - Tags likely Critical Skills Occupations List (CSOL) matches and links directly to enterprise.gov.ie and Citizens Information (informational only, not legal advice).

  In today's crawl across 25 DETE-verified employers with public ATS boards, 276 active Ireland postings passed the 120-day filter and 56 stated a EUR salary (20.3%). Everything is open without an account; there is only an optional weekly-alert waitlist box if you want new matches by email. Feedback on the county parser or CSOL matching is welcome.

---

## 5. Plain-Text Outreach Drafts (For Ben's Approval Only)

### Outreach Draft 1: Irish University International Career Centres (e.g. Trinity, UCD, UCC, University of Galway)

```text
Subject: Free no-login Ireland permit-ready jobs list for international graduates

Hi [Name or Career Services Team],

I put together a free, no-login page that tracks active English-language jobs in Ireland at employers listed in DETE's 2025 and 2026 Permits Issued to Companies data:
https://benthepythondev00.github.io/jobs-in-ireland/

Each listing pulls straight from the company's public ATS board, drops anything older than 120 days, links directly to the employer's application page, and checks any stated EUR salary against Ireland's 1 March 2026 Minimum Annual Remuneration thresholds (including the €36,848 recent graduate CSEP threshold and €40,904 standard CSEP threshold). Every card also links to the official DETE and Citizens Information pages with a clear note that it is informational data only and not immigration advice.

If you maintain a resources page for Stamp 1G or international graduates looking for sponsoring employers, feel free to share it if you find it useful.

Best regards,
Ben
```

### Outreach Draft 2: Ireland Relocation & Critical Skills Guide Authors / Blogs

```text
Subject: Resource for your Ireland Critical Skills permit guide (2026 MAR thresholds + live ATS roles)

Hi [Name],

I read your guide on moving to Ireland on a Critical Skills Employment Permit and thought a free tool I built might be useful to your readers:
https://benthepythondev00.github.io/jobs-in-ireland/

It matches live English-language openings from public ATS boards (Greenhouse, Ashby, SmartRecruiters, Lever) against DETE's 2025 and 2026 Permits Issued to Companies counts, filters out postings older than 120 days, and checks stated EUR salaries against the 1 March 2026 thresholds (€40,904 CSEP with degree, €68,911 non-list, €36,848 graduate, €36,605 General).

There is no login wall, no paywall, and every role links directly to the employer's own ATS page alongside official enterprise.gov.ie and Citizens Information references.

Happy for you to include it in your guide if it fits.

Best regards,
Ben
```

### Outreach Draft 3: International Tech Communities & Relocation Newsletters

```text
Subject: Open dataset of live Ireland jobs at DETE permit-issuing employers (20.3% salary coverage)

Hi [Name],

I ran a crawl of public ATS boards for 25 employers that appear in Ireland's DETE 2025 and 2026 employment permit statistics and published the open results here:
https://benthepythondev00.github.io/jobs-in-ireland/

Across 276 active English-language Ireland roles posted within the last 120 days, 56 published a EUR salary (20.3%). Each job card shows the employer's verified DETE permit count from enterprise.gov.ie, a Critical Skills Occupations List tag, exact Ireland county filtering, and an automatic check against the 1 March 2026 salary thresholds.

Everything is open without an account and links straight to the employer's live ATS page. If your readers are looking at tech or engineering moves to Ireland this year, feel free to pass it along.

Best regards,
Ben
```
