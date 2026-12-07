#!/usr/bin/env python3
"""Build the static Netherlands IND-sponsor jobs & 2026 HSM salary-threshold page."""
from __future__ import annotations

import html
import json
import math
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "jobs-in-netherlands" / "data"
THRESHOLDS_PATH = DATA_DIR / "thresholds.json"
SAMPLE_JOBS_PATH = DATA_DIR / "sample-jobs.json"
OUT_HTML_PATH = ROOT / "jobs-in-netherlands" / "index.html"
GTM_ID = "GTM-PQG7BMFT"
SITE_URL = "https://benthepythondev00.github.io/jobs-in-netherlands/"

STIPEND_RE = re.compile(
    r"\b(learning budget|training|development budget|home office|wellness|stipend|per hour|per uur|hourly|revenue|million|billion|travel allowance|phone|wifi)\b",
    re.I,
)
MONTHLY_RE = re.compile(r"\b(per month|a month|/mo\b|/month|monthly|per maand|p/m)\b", re.I)
ANNUAL_RE = re.compile(r"\b(per year|a year|per annum|/yr\b|/year|annually|annual|p/a|base salary)\b", re.I)
INCL_HOLIDAY_RE = re.compile(r"\b(incl\.?|including|inclusief)\s*(8%\s*)?(holiday|vakantiegeld)", re.I)
EXCL_HOLIDAY_RE = re.compile(r"\b(excl\.?|excluding|exclusief)\s*(8%\s*)?(holiday|vakantiegeld)", re.I)
UP_TO_RE = re.compile(r"\b(up to|capped at|max\.?|maximum)\b", re.I)

AMOUNT_TOKEN_RE = re.compile(
    r"(?:€|EUR\s*)\s*(\d{1,3}(?:[.,]\d{3})+|\d{4,6}|\d{2,3}(?:[.,]\d+)?\s*[kK])\b"
    r"|(?<=[\-\–\—])\s*(\d{1,3}(?:[.,]\d{3})+|\d{4,6}|\d{2,3}(?:[.,]\d+)?\s*[kK])\b"
)


def _parse_amount(raw: str) -> float | None:
    s = raw.strip().replace(" ", "")
    mult = 1.0
    if s.lower().endswith("k"):
        mult = 1000.0
        s = s[:-1]
    if "," in s and "." in s:
        # e.g. 5.400,00 or 5,400.00
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
            s = "".join(parts)
    elif "," in s:
        parts = s.split(",")
        if len(parts[-1]) == 3 and all(p.isdigit() for p in parts):
            s = "".join(parts)
        else:
            s = s.replace(",", ".")
    try:
        val = float(s) * mult
    except ValueError:
        return None
    return val if math.isfinite(val) and val > 0 else None


def parse_eur_salary(text: str | None) -> dict[str, Any] | None:
    """Parse a EUR salary string into structured period, min/max amounts, and holiday allowance flag.

    Returns None for unstated salaries, hourly student wages, or non-salary stipends.
    """
    if not text or not text.strip():
        return None
    if STIPEND_RE.search(text):
        return None

    nums: list[float] = []
    for m in AMOUNT_TOKEN_RE.finditer(text):
        tok = m.group(1) or m.group(2)
        if not tok:
            continue
        val = _parse_amount(tok)
        if val is not None:
            nums.append(val)

    if not nums:
        return None

    # Filter implausible non-salary numbers (< €1,500 or > €600,000)
    nums = [n for n in nums if 1500 <= n <= 600000]
    if not nums:
        return None

    lo = min(nums[:2])
    hi = max(nums[:2]) if len(nums) >= 2 else lo

    if MONTHLY_RE.search(text):
        period = "monthly"
    elif ANNUAL_RE.search(text):
        period = "annual"
    else:
        period = "annual" if hi >= 20000 else "monthly"

    # Guard against period mismatch (e.g. €1,800/yr or €95,000/mo)
    if period == "monthly" and hi > 25000:
        period = "annual"
    if period == "annual" and hi < 20000:
        return None

    holiday_included: bool | None = None
    if INCL_HOLIDAY_RE.search(text):
        holiday_included = True
    elif EXCL_HOLIDAY_RE.search(text):
        holiday_included = False

    is_capped = bool(UP_TO_RE.search(text)) and len(nums) == 1
    return {
        "period": period,
        "min_eur": round(lo),
        "max_eur": round(hi),
        "holiday_included": holiday_included,
        "is_capped": is_capped,
        "raw": text.strip(),
    }


def evaluate_threshold(
    parsed: dict[str, Any] | None,
    thresholds: dict[str, Any],
    band_id: str,
    assume_annual_incl_holiday: bool = True,
) -> dict[str, Any]:
    """Compare a parsed EUR salary against a 2026 IND Kennismigrant / Blue Card band."""
    bands = {b["id"]: b for b in thresholds["bands"]}
    if band_id not in bands:
        raise KeyError(f"Unknown threshold band: {band_id}")
    band = bands[band_id]
    target = int(band["monthly_eur"])

    if not parsed:
        return {
            "status": "unstated",
            "band_id": band_id,
            "target_monthly_eur": target,
            "monthly_min_eur": None,
            "monthly_max_eur": None,
            "delta_min_eur": None,
            "badge_label": "Salary not stated",
            "detail": "IND-recognised sponsor; verify salary against your age band before applying.",
        }

    div_incl = float(thresholds.get("annual_divisor_incl_holiday", 12.96))
    div_excl = float(thresholds.get("annual_divisor_excl_holiday", 12.0))
    hol_rate = float(thresholds.get("holiday_allowance_rate", 0.08))

    if parsed["period"] == "monthly":
        if parsed["holiday_included"] is True:
            m_min = round(parsed["min_eur"] / (1.0 + hol_rate))
            m_max = round(parsed["max_eur"] / (1.0 + hol_rate))
        else:
            m_min = int(parsed["min_eur"])
            m_max = int(parsed["max_eur"])
    else:
        incl = parsed["holiday_included"]
        if incl is None:
            incl = assume_annual_incl_holiday
        divisor = div_incl if incl else div_excl
        m_min = round(parsed["min_eur"] / divisor)
        m_max = round(parsed["max_eur"] / divisor)

    delta_min = m_min - target
    delta_max = m_max - target

    if parsed.get("is_capped"):
        if m_max >= target:
            status = "range"
            badge = f"Up to €{m_max:,}/mo (clears {band['short_label']})"
            detail = f"Posted cap reaches €{m_max:,}/mo excl. holiday allowance vs €{target:,}/mo IND bar."
        else:
            status = "below"
            badge = f"Below {band['short_label']} (€{target:,}/mo)"
            detail = f"Cap is €{abs(delta_max):,}/mo below the €{target:,}/mo IND bar."
    elif m_min >= target:
        status = "pass"
        badge = f"Passes {band['short_label']} (+€{delta_min:,}/mo)" if delta_min > 0 else f"Passes {band['short_label']}"
        detail = f"€{m_min:,}/mo excl. holiday allowance clears the €{target:,}/mo IND bar."
    elif m_max >= target:
        status = "range"
        badge = f"Range crosses {band['short_label']}"
        detail = f"Top of range (€{m_max:,}/mo) clears €{target:,}/mo; bottom (€{m_min:,}/mo) is €{abs(delta_min):,}/mo short."
    else:
        status = "below"
        badge = f"Below {band['short_label']} (-€{abs(delta_max):,}/mo)"
        detail = f"Top of range (€{m_max:,}/mo) is €{abs(delta_max):,}/mo below the €{target:,}/mo IND bar."

    return {
        "status": status,
        "band_id": band_id,
        "target_monthly_eur": target,
        "monthly_min_eur": m_min,
        "monthly_max_eur": m_max,
        "delta_min_eur": delta_min,
        "badge_label": badge,
        "detail": detail,
    }


def esc(val: Any) -> str:
    return html.escape(str(val), quote=True)


def attribution_head_html() -> str:
    """Google Tag Manager (GTM-PQG7BMFT) + first-party gclid/UTM capture persisted through waitlist."""
    return (
        f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});"
        f"var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
        f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})"
        f"(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        "<script>(function(){try{var p=new URLSearchParams(window.location.search);"
        "var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];"
        "var st=JSON.parse(localStorage.getItem('nl_hsm_attrib')||'{}');var ch=false;"
        "ks.forEach(function(k){var v=p.get(k);if(v){st[k]=v;ch=true;}});"
        "if(ch){st.captured_at=new Date().toISOString();localStorage.setItem('nl_hsm_attrib',JSON.stringify(st));}"
        "window.__NL_HSM_ATTRIB__=st;"
        "}catch(e){}})();</script>"
    )


def build_page(thresholds: dict[str, Any], sample_data: dict[str, Any]) -> str:
    default_band = "hsm_30_plus"
    jobs = sample_data["jobs"]
    audit = sample_data["audit"]
    measured_at = sample_data["measured_at"]
    ind_count = int(sample_data["ind_register_count"])

    enriched: list[dict[str, Any]] = []
    for j in jobs:
        parsed = parse_eur_salary(j.get("salary_text"))
        eval_default = evaluate_threshold(parsed, thresholds, default_band, assume_annual_incl_holiday=True)
        enriched.append({**j, "parsed": parsed, "eval_default": eval_default})

    employers = sorted({j["employer"] for j in enriched})
    pass_default = sum(1 for j in enriched if j["eval_default"]["status"] == "pass")
    range_default = sum(1 for j in enriched if j["eval_default"]["status"] == "range")
    stated_count = sum(1 for j in enriched if j["parsed"] is not None)

    title = "Netherlands IND-sponsor jobs with 2026 Kennismigrant salary badges"
    desc = (
        f"Live sample of {len(enriched)} Netherlands jobs at {len(employers)} IND-recognised sponsors, "
        f"checked automatically against 2026 IND Kennismigrant salary thresholds (€5,942/mo 30+, "
        f"€4,357/mo under 30, €3,122/mo zoekjaar). Measured salary coverage: {audit['salary_coverage_pct']}%."
    )

    collection_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": title,
        "url": SITE_URL,
        "dateModified": measured_at,
        "description": desc,
        "isBasedOn": [
            thresholds["source_url"],
            thresholds["register_url"],
        ],
    }
    faq_items = [
        (
            "What are the 2026 IND Kennismigrant salary thresholds in the Netherlands?",
            "From 1 January to 31 December 2026, the official IND gross monthly salary minimums (excluding 8% holiday allowance) are €5,942/month for applicants aged 30 or older, €4,357/month for applicants under 30, and €3,122/month under the reduced salary criterion for Orientation Year (zoekjaar) graduates. The standard European Blue Card threshold is €5,942/month.",
        ),
        (
            "Does the 8% Dutch holiday allowance (vakantiegeld) count toward the IND threshold?",
            "No. The IND checks gross monthly SV salary excluding the statutory 8% holiday allowance. When a Dutch job lists an annual salary that includes 8% holiday allowance, you divide by 12.96 (not 12) to find the base monthly figure the IND checks.",
        ),
        (
            "How many Dutch IND-sponsor job postings actually state a salary?",
            f"In our {measured_at} audit of {audit['total_nl_postings_scanned']} live Netherlands postings across {audit['employers_scanned']} IND-recognised sponsors on Greenhouse, Ashby, Recruitee and SmartRecruiters, only {audit['postings_with_base_eur_salary']} postings ({audit['salary_coverage_pct']}%) stated a full-time EUR base or OTE salary. That is why this board pairs threshold badges with verified IND KvK sponsor status.",
        ),
        (
            "How do you verify that an employer can sponsor a Highly Skilled Migrant visa?",
            f"Every employer on this page is matched against the official IND Public Register of Recognised Sponsors ({ind_count:,} organisations as of {measured_at}) and displays its Dutch Chamber of Commerce (KvK) registration number.",
        ),
    ]
    faq_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faq_items
        ],
    }

    band_buttons = []
    for b in thresholds["bands"]:
        pressed = "true" if b["id"] == default_band else "false"
        active_cls = " band-btn is-active" if b["id"] == default_band else " band-btn"
        band_buttons.append(
            f'<button type="button" class="{active_cls.strip()}" data-band="{esc(b["id"])}" '
            f'aria-pressed="{pressed}">'
            f'<span class="band-name">{esc(b["label"])}</span>'
            f'<span class="band-amt">€{b["monthly_eur"]:,}/mo</span>'
            f"</button>"
        )

    employer_opts = ['<option value="">All verified sponsors</option>'] + [
        f'<option value="{esc(emp.lower())}">{esc(emp)}</option>' for emp in employers
    ]

    job_rows = []
    for j in enriched:
        ev = j["eval_default"]
        parsed = j["parsed"]
        status = ev["status"]
        p_period = parsed["period"] if parsed else ""
        p_min = parsed["min_eur"] if parsed else ""
        p_max = parsed["max_eur"] if parsed else ""
        p_hol = "" if not parsed or parsed["holiday_included"] is None else ("1" if parsed["holiday_included"] else "0")
        p_cap = "1" if parsed and parsed.get("is_capped") else "0"
        ote_flag = "1" if j.get("is_ote") else "0"

        if parsed:
            if ev["monthly_min_eur"] == ev["monthly_max_eur"]:
                monthly_txt = f"≈ €{ev['monthly_min_eur']:,}/mo excl. 8%"
            else:
                monthly_txt = f"≈ €{ev['monthly_min_eur']:,}–€{ev['monthly_max_eur']:,}/mo excl. 8%"
            ote_note = " · OTE (base + variable)" if j.get("is_ote") else ""
            salary_cell = (
                f'<div class="sal-raw">{esc(j["salary_text"])}</div>'
                f'<div class="sal-mo" data-role="monthly-eq">{esc(monthly_txt)}{esc(ote_note)}</div>'
            )
        else:
            salary_cell = (
                '<div class="sal-raw sal-none">Not stated in posting</div>'
                '<div class="sal-mo" data-role="monthly-eq">Ask recruiter for base monthly gross excl. 8%</div>'
            )

        search_blob = f"{j['title']} {j['employer']} {j['ind_legal_name']} {j['location']} {j['kvk']}".lower()
        ats_label = j["ats"].capitalize()
        job_rows.append(
            f'<li class="job-row" '
            f'data-id="{esc(j["id"])}" '
            f'data-employer="{esc(j["employer"].lower())}" '
            f'data-status="{esc(status)}" '
            f'data-period="{esc(p_period)}" '
            f'data-min="{esc(p_min)}" '
            f'data-max="{esc(p_max)}" '
            f'data-hol="{esc(p_hol)}" '
            f'data-cap="{esc(p_cap)}" '
            f'data-ote="{esc(ote_flag)}" '
            f'data-text="{esc(search_blob)}">'
            f'<div class="job-main">'
            f'<h3 class="job-title"><a href="{esc(j["apply_url"])}" target="_blank" rel="noopener" data-qa-skip>{esc(j["title"])}</a></h3>'
            f'<p class="job-meta">'
            f'<span class="emp-name">{esc(j["employer"])}</span>'
            f'<span class="sep" aria-hidden="true">/</span>'
            f'<span>{esc(j["location"])}</span>'
            f'<span class="sep" aria-hidden="true">/</span>'
            f'<span class="kvk">IND {esc(j["ind_legal_name"])} (KvK {esc(j["kvk"])})</span>'
            f"</p>"
            f"</div>"
            f'<div class="job-sal">{salary_cell}</div>'
            f'<div class="job-verdict">'
            f'<span class="badge badge-{esc(status)}" data-role="badge">{esc(ev["badge_label"])}</span>'
            f'<a class="apply-link" href="{esc(j["apply_url"])}" target="_blank" rel="noopener" data-qa-skip>Apply on {esc(ats_label)}</a>'
            f"</div>"
            f"</li>"
        )

    threshold_rows = []
    for b in thresholds["bands"]:
        threshold_rows.append(
            f"<tr>"
            f"<td class=\"cat-cell\"><strong>{esc(b['label'])}</strong><div class=\"td-note\">{esc(b['note'])}</div></td>"
            f"<td class=\"num\" data-label=\"Monthly excl. 8%\">€{b['monthly_eur']:,}</td>"
            f"<td class=\"num\" data-label=\"Annual (×12)\">€{b['annual_excl_holiday_eur']:,}</td>"
            f"<td class=\"num\" data-label=\"Annual incl. 8% (×12.96)\">€{b['annual_incl_holiday_eur']:,}</td>"
            f"</tr>"
        )

    faq_html = []
    for q, a in faq_items:
        faq_html.append(f'<div class="faq-item"><h3>{esc(q)}</h3><p>{esc(a)}</p></div>')

    thresholds_js = json.dumps(thresholds, ensure_ascii=False)

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <link rel="canonical" href="{esc(SITE_URL)}" />
  <meta name="robots" content="noindex,follow" />
  <meta name="color-scheme" content="light dark" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(SITE_URL)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta name="twitter:card" content="summary" />
  <link rel="icon" href="../favicon.ico" />
  <link rel="preload" href="../jobs-in-germany/fonts/public-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin />
  {attribution_head_html()}
  <script type="application/ld+json">{json.dumps(collection_ld, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
  <style>
    @font-face {{
      font-family: "Public Sans";
      src: url(../jobs-in-germany/fonts/public-sans-latin-wght-normal.woff2) format("woff2");
      font-weight: 100 900;
      font-display: swap;
    }}
    :root {{
      --bg: #f6f8fa;
      --surface: #ffffff;
      --surface-alt: #eef2f6;
      --ink: #0f172a;
      --muted: #475569;
      --border: #d5dde6;
      --border-strong: #0f172a;
      --accent: #1b4f9c;
      --accent-hover: #143c78;
      --signal: #c84b11;
      --signal-bg: #fff3ec;
      --pass-ink: #0e6245;
      --pass-bg: #e6f4ee;
      --pass-bd: #9ad3bc;
      --range-ink: #854d0e;
      --range-bg: #fef3c7;
      --range-bd: #e5c068;
      --below-ink: #991b1b;
      --below-bg: #fdecec;
      --below-bd: #e5a9a9;
      --unstated-ink: #475569;
      --unstated-bg: #f1f5f9;
      --unstated-bd: #cbd5e1;
      --focus: #1b4f9c;
    }}
    @media (prefers-color-scheme: dark) {{
      :root {{
        --bg: #0c121a;
        --surface: #131c28;
        --surface-alt: #1a2535;
        --ink: #f1f5f9;
        --muted: #94a3b8;
        --border: #29384d;
        --border-strong: #64748b;
        --accent: #7cb0ff;
        --accent-hover: #a5c9ff;
        --signal: #f97316;
        --signal-bg: #2d1b10;
        --pass-ink: #6ee7b7;
        --pass-bg: #0b2e22;
        --pass-bd: #1d6b4f;
        --range-ink: #fcd34d;
        --range-bg: #332508;
        --range-bd: #855e12;
        --below-ink: #fca5a5;
        --below-bg: #361316;
        --below-bd: #7f292f;
        --unstated-ink: #cbd5e1;
        --unstated-bg: #1e293b;
        --unstated-bd: #3b4c63;
        --focus: #7cb0ff;
      }}
    }}
    * {{ box-sizing: border-box; }}
    html {{ -webkit-text-size-adjust: 100%; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font: 400 1rem/1.55 "Public Sans", system-ui, -apple-system, sans-serif;
      font-variant-numeric: tabular-nums;
    }}
    a {{ color: var(--accent); text-underline-offset: 0.2em; }}
    a:hover {{ color: var(--accent-hover); }}
    :focus-visible {{ outline: 2px solid var(--focus); outline-offset: 2px; border-radius: 2px; }}
    .skip {{
      position: absolute; left: -9999px; top: 0;
      background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 20;
    }}
    .skip:focus {{ left: 12px; top: 12px; }}
    .wrap {{ max-width: 1120px; margin: 0 auto; padding: 0 20px; }}

    /* Top bar */
    .topbar {{
      background: var(--surface);
      border-bottom: 1px solid var(--border);
    }}
    .topbar-inner {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 16px; min-height: 56px; flex-wrap: wrap; padding: 10px 0;
    }}
    .brand {{
      display: inline-flex; align-items: center; gap: 10px;
      font-weight: 700; font-size: 0.95rem; color: var(--ink); text-decoration: none;
    }}
    .brand-bar {{
      width: 4px; height: 20px; background: var(--signal); display: inline-block;
    }}
    .top-nav {{ display: flex; align-items: center; gap: 18px; flex-wrap: wrap; font-size: 0.9rem; }}
    .top-nav a {{ color: var(--muted); text-decoration: none; font-weight: 500; }}
    .top-nav a:hover {{ color: var(--ink); }}
    .top-cta {{
      background: var(--accent); color: #ffffff !important;
      padding: 8px 14px; border-radius: 4px; font-weight: 600 !important; min-height: 38px;
      display: inline-flex; align-items: center;
    }}
    @media (prefers-color-scheme: dark) {{
      .top-cta {{ background: #2563eb; color: #ffffff !important; }}
    }}

    /* Header & direct answer */
    header.hero {{ padding: 36px 0 24px; }}
    h1 {{
      font-size: clamp(1.85rem, 3.8vw, 2.75rem);
      line-height: 1.08;
      letter-spacing: -0.025em;
      font-weight: 750;
      margin: 0 0 14px;
      max-width: 24ch;
      text-wrap: balance;
    }}
    .lede {{
      font-size: 1.0625rem;
      max-width: 68ch;
      margin: 0 0 20px;
      color: var(--ink);
    }}
    .lede strong {{ font-weight: 650; }}

    /* Summary telemetry strip */
    .metrics {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 1px;
      background: var(--border);
      border: 1px solid var(--border);
      margin-bottom: 24px;
    }}
    .metric {{
      background: var(--surface);
      padding: 14px 16px;
    }}
    .metric-val {{
      font-size: 1.35rem;
      font-weight: 750;
      line-height: 1.15;
      color: var(--ink);
    }}
    .metric-lbl {{
      font-size: 0.8125rem;
      color: var(--muted);
      margin-top: 4px;
    }}

    /* Age-band selector (the live interactive control) */
    .band-panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-left: 4px solid var(--signal);
      padding: 18px 20px;
      margin-bottom: 20px;
    }}
    .band-head {{
      display: flex; align-items: baseline; justify-content: space-between;
      gap: 12px; flex-wrap: wrap; margin-bottom: 12px;
    }}
    .band-head h2 {{
      font-size: 1rem; font-weight: 700; margin: 0;
    }}
    .band-note {{ font-size: 0.875rem; color: var(--muted); margin: 0; }}
    .band-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 8px;
    }}
    .band-btn {{
      appearance: none;
      text-align: left;
      background: var(--bg);
      color: var(--ink);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 12px 14px;
      min-height: 56px;
      cursor: pointer;
      display: flex;
      flex-direction: column;
      gap: 2px;
      font: inherit;
      transition: border-color 140ms ease, background-color 140ms ease;
    }}
    .band-btn:hover {{ border-color: var(--accent); }}
    .band-btn.is-active {{
      background: var(--ink);
      color: var(--surface);
      border-color: var(--ink);
    }}
    .band-name {{ font-size: 0.9rem; font-weight: 650; }}
    .band-amt {{ font-size: 0.85rem; opacity: 0.85; }}
    .band-sub {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 12px; flex-wrap: wrap; margin-top: 14px; padding-top: 12px;
      border-top: 1px solid var(--border);
      font-size: 0.875rem;
    }}
    .hol-toggle {{
      display: inline-flex; align-items: center; gap: 8px; cursor: pointer;
      min-height: 36px;
    }}
    .hol-toggle input {{ width: 18px; height: 18px; accent-color: var(--accent); margin: 0; }}
    .active-summary {{ font-weight: 600; color: var(--ink); }}

    /* Filter bar */
    .filters {{
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 14px 16px;
      margin-bottom: 16px;
    }}
    .filter-grid {{
      display: grid;
      grid-template-columns: 1.5fr 1fr 1fr;
      gap: 12px;
      align-items: end;
    }}
    label.field {{
      display: grid; gap: 5px; font-size: 0.8125rem; font-weight: 600; color: var(--muted);
    }}
    input[type="search"], input[type="email"], input[type="text"], select {{
      font: inherit;
      font-size: 0.95rem;
      color: var(--ink);
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 9px 11px;
      min-height: 44px;
      width: 100%;
    }}
    .filter-foot {{
      display: flex; align-items: center; justify-content: space-between;
      gap: 12px; flex-wrap: wrap; margin-top: 12px; font-size: 0.875rem; color: var(--muted);
    }}
    .reset-btn {{
      appearance: none; background: transparent; color: var(--accent);
      border: 1px solid var(--border); border-radius: 4px;
      padding: 6px 12px; min-height: 36px; font: inherit; font-weight: 600; cursor: pointer;
    }}
    .reset-btn:hover {{ border-color: var(--accent); }}

    /* Job ledger */
    .ledger-head {{
      display: grid;
      grid-template-columns: 2.2fr 1.2fr 1.2fr;
      gap: 16px;
      padding: 10px 16px;
      font-size: 0.8125rem;
      font-weight: 650;
      color: var(--muted);
      border-bottom: 2px solid var(--border-strong);
    }}
    ol.jobs {{
      list-style: none;
      margin: 0;
      padding: 0;
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 0;
    }}
    .job-row {{
      display: grid;
      grid-template-columns: 2.2fr 1.2fr 1.2fr;
      gap: 16px;
      align-items: center;
      padding: 16px;
      border-bottom: 1px solid var(--border);
    }}
    .job-row:last-child {{ border-bottom: 0; }}
    .job-row[hidden] {{ display: none; }}
    .job-title {{
      font-size: 1.02rem;
      font-weight: 650;
      line-height: 1.3;
      margin: 0 0 4px;
      overflow-wrap: anywhere;
    }}
    .job-title a {{ color: var(--ink); text-decoration: none; }}
    .job-title a:hover {{ color: var(--accent); text-decoration: underline; }}
    .job-meta {{
      margin: 0;
      font-size: 0.875rem;
      color: var(--muted);
      overflow-wrap: anywhere;
    }}
    .emp-name {{ font-weight: 600; color: var(--ink); }}
    .sep {{ margin: 0 6px; opacity: 0.5; }}
    .kvk {{ font-size: 0.8125rem; }}
    .sal-raw {{ font-size: 0.92rem; font-weight: 600; color: var(--ink); }}
    .sal-none {{ color: var(--muted); font-weight: 500; }}
    .sal-mo {{ font-size: 0.8125rem; color: var(--muted); margin-top: 2px; }}
    .job-verdict {{
      display: flex; flex-direction: column; align-items: flex-end; gap: 8px;
      text-align: right;
    }}
    .badge {{
      display: inline-block;
      font-size: 0.8125rem;
      font-weight: 650;
      padding: 4px 10px;
      border-radius: 3px;
      border: 1px solid transparent;
      line-height: 1.3;
    }}
    .badge-pass {{ color: var(--pass-ink); background: var(--pass-bg); border-color: var(--pass-bd); }}
    .badge-range {{ color: var(--range-ink); background: var(--range-bg); border-color: var(--range-bd); }}
    .badge-below {{ color: var(--below-ink); background: var(--below-bg); border-color: var(--below-bd); }}
    .badge-unstated {{ color: var(--unstated-ink); background: var(--unstated-bg); border-color: var(--unstated-bd); }}
    .apply-link {{ font-size: 0.85rem; font-weight: 600; }}
    .empty-state {{
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 28px 20px;
      text-align: left;
    }}
    .empty-state p {{ margin: 0 0 12px; }}

    /* Waitlist section */
    section.waitlist {{
      margin: 44px 0;
      background: var(--surface);
      border: 1px solid var(--border);
      border-top: 4px solid var(--accent);
      padding: 28px 24px;
    }}
    .waitlist-grid {{
      display: grid;
      grid-template-columns: 1fr 1.15fr;
      gap: 28px;
      align-items: start;
    }}
    .waitlist h2 {{
      font-size: 1.5rem;
      line-height: 1.18;
      letter-spacing: -0.02em;
      margin: 0 0 10px;
    }}
    .waitlist p {{ margin: 0 0 12px; max-width: 54ch; }}
    .waitlist-facts {{
      margin: 14px 0 0;
      padding-left: 18px;
      color: var(--muted);
      font-size: 0.92rem;
    }}
    .waitlist-facts li {{ margin-bottom: 6px; }}
    .wl-form {{ display: grid; gap: 14px; }}
    .wl-row {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    fieldset.wtp {{
      border: 1px solid var(--border);
      border-radius: 4px;
      padding: 12px 14px;
      margin: 0;
    }}
    fieldset.wtp legend {{
      font-size: 0.8125rem; font-weight: 650; color: var(--muted); padding: 0 6px;
    }}
    .wtp-opt {{
      display: flex; align-items: flex-start; gap: 10px; padding: 6px 0; cursor: pointer;
      font-size: 0.92rem;
    }}
    .wtp-opt input {{ width: 18px; height: 18px; margin: 2px 0 0; accent-color: var(--accent); flex: none; }}
    .submit-btn {{
      appearance: none;
      background: var(--accent);
      color: #ffffff;
      border: 0;
      border-radius: 4px;
      padding: 12px 20px;
      min-height: 46px;
      font: inherit;
      font-weight: 650;
      cursor: pointer;
      justify-self: start;
    }}
    .submit-btn:hover {{ background: var(--accent-hover); }}
    @media (prefers-color-scheme: dark) {{
      .submit-btn {{ background: #2563eb; color: #ffffff; }}
      .submit-btn:hover {{ background: #1d4ed8; }}
    }}
    .wl-error {{ color: var(--below-ink); font-size: 0.875rem; font-weight: 600; margin: 0; }}
    .wl-done {{
      background: var(--pass-bg);
      border: 1px solid var(--pass-bd);
      color: var(--pass-ink);
      padding: 16px;
      border-radius: 4px;
    }}
    .wl-done p {{ margin: 0 0 10px; color: var(--ink); }}
    .wl-mailto {{
      display: inline-flex; align-items: center; min-height: 44px;
      background: var(--ink); color: var(--surface) !important;
      text-decoration: none; font-weight: 650; padding: 10px 16px; border-radius: 4px;
    }}

    /* Reference sections */
    section.ref {{
      margin: 44px 0;
      padding-top: 28px;
      border-top: 1px solid var(--border);
    }}
    section.ref h2 {{
      font-size: 1.45rem;
      letter-spacing: -0.02em;
      margin: 0 0 12px;
    }}
    .table-wrap {{ overflow-x: auto; }}
    table.ref-table {{
      width: 100%;
      border-collapse: collapse;
      background: var(--surface);
      border: 1px solid var(--border);
      font-size: 0.9375rem;
    }}
    table.ref-table th, table.ref-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }}
    table.ref-table th {{
      background: var(--surface-alt);
      font-weight: 650;
      font-size: 0.85rem;
    }}
    table.ref-table th.num, table.ref-table td.num {{ text-align: right; white-space: nowrap; }}
    .td-note {{ font-size: 0.8125rem; color: var(--muted); margin-top: 3px; max-width: 44ch; }}

    .audit-box {{
      background: var(--surface);
      border: 1px solid var(--border);
      padding: 20px;
      margin-top: 16px;
      max-width: 74ch;
    }}
    .audit-box p {{ margin: 0 0 10px; }}
    .audit-box p:last-child {{ margin-bottom: 0; }}

    .faq-list {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px 28px;
      margin-top: 16px;
    }}
    .faq-item h3 {{ font-size: 1rem; margin: 0 0 6px; line-height: 1.3; }}
    .faq-item p {{ margin: 0; color: var(--muted); font-size: 0.9375rem; }}

    footer {{
      margin-top: 56px;
      padding: 24px 0 44px;
      border-top: 1px solid var(--border);
      font-size: 0.875rem;
      color: var(--muted);
    }}
    footer p {{ margin: 0 0 8px; max-width: 78ch; }}

    @media (max-width: 860px) {{
      .metrics {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .band-grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
      .filter-grid {{ grid-template-columns: 1fr; }}
      .ledger-head {{ display: none; }}
      .job-row {{ grid-template-columns: 1fr; gap: 10px; }}
      .job-verdict {{ align-items: flex-start; text-align: left; flex-direction: row; flex-wrap: wrap; justify-content: space-between; width: 100%; }}
      .waitlist-grid {{ grid-template-columns: 1fr; }}
      .wl-row {{ grid-template-columns: 1fr; }}
      .faq-list {{ grid-template-columns: 1fr; }}
    }}
    @media (max-width: 600px) {{
      table.ref-table thead {{ display: none; }}
      table.ref-table, table.ref-table tbody, table.ref-table tr, table.ref-table td {{ display: block; width: 100%; }}
      table.ref-table tr {{ padding: 14px 14px 10px; border-bottom: 1px solid var(--border); }}
      table.ref-table tr:last-child {{ border-bottom: 0; }}
      table.ref-table td {{ padding: 4px 0; border: 0; }}
      table.ref-table td.cat-cell {{ padding-bottom: 8px; margin-bottom: 6px; border-bottom: 1px solid var(--border); }}
      table.ref-table td.num {{ display: flex; justify-content: space-between; align-items: baseline; gap: 12px; text-align: right; white-space: normal; font-weight: 600; }}
      table.ref-table td.num::before {{ content: attr(data-label); color: var(--muted); font-weight: 500; text-align: left; }}
    }}
  </style>
</head>
<body>
  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
  <a class="skip" href="#main" data-qa-skip>Skip to job board</a>

  <div class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="./"><span class="brand-bar" aria-hidden="true"></span>NL Kennismigrant Jobs</a>
      <nav class="top-nav" aria-label="Page sections">
        <a href="#board">Sample jobs</a>
        <a href="#thresholds">2026 IND bar</a>
        <a href="#coverage">Salary coverage</a>
        <a href="#faq">FAQ</a>
        <a class="top-cta" href="#waitlist">Join weekly alert waitlist</a>
      </nav>
    </div>
  </div>

  <header class="hero wrap">
    <h1>Dutch IND-sponsor jobs checked against your 2026 salary bar</h1>
    <p class="lede">
      In 2026, a Dutch Highly Skilled Migrant (<em>kennismigrant</em>) permit requires an IND-recognised sponsor and a gross monthly salary excluding 8% holiday allowance of <strong>€5,942</strong> (30+), <strong>€4,357</strong> (under 30), or <strong>€3,122</strong> (zoekjaar graduate). Pick your age band below to see which live sponsor postings clear your threshold.
    </p>

    <div class="metrics" aria-label="Snapshot summary">
      <div class="metric">
        <div class="metric-val" id="m-pass">{pass_default}</div>
        <div class="metric-lbl" id="m-pass-lbl">Sample jobs pass 30+ (€5,942/mo)</div>
      </div>
      <div class="metric">
        <div class="metric-val" id="m-range">{range_default}</div>
        <div class="metric-lbl">Ranges crossing your bar</div>
      </div>
      <div class="metric">
        <div class="metric-val">{audit['salary_coverage_pct']}%</div>
        <div class="metric-lbl">Measured EUR salary coverage ({audit['postings_with_base_eur_salary']}/{audit['total_nl_postings_scanned']})</div>
      </div>
      <div class="metric">
        <div class="metric-val">{ind_count:,}</div>
        <div class="metric-lbl">Official IND sponsors indexed ({measured_at})</div>
      </div>
    </div>
  </header>

  <main id="main" class="wrap">
    <section class="band-panel" aria-labelledby="band-heading">
      <div class="band-head">
        <h2 id="band-heading">Select your 2026 IND age band</h2>
        <p class="band-note">Badges and monthly equivalents recalculate immediately across all {len(enriched)} sample jobs.</p>
      </div>
      <div class="band-grid" role="group" aria-label="2026 IND salary threshold bands">
        {''.join(band_buttons)}
      </div>
      <div class="band-sub">
        <label class="hol-toggle">
          <input type="checkbox" id="annual-incl-hol" checked />
          <span>Assume annual salaries include 8% <em>vakantiegeld</em>&nbsp;(÷ 12.96)</span>
        </label>
        <span class="active-summary" id="active-summary" aria-live="polite">Showing 30 or older threshold: €5,942/mo gross excl. 8% holiday allowance</span>
      </div>
    </section>

    <section id="board" aria-labelledby="board-heading">
      <h2 id="board-heading" style="position:absolute;left:-9999px;">Sample IND-recognised sponsor jobs</h2>
      <form class="filters" role="search" aria-label="Filter Dutch sponsor jobs" onsubmit="return false">
        <div class="filter-grid">
          <label class="field">Search title, sponsor, city or KvK
            <input id="q" type="search" placeholder="e.g. Data Scientist, Amsterdam, TicketSwap" autocomplete="off" />
          </label>
          <label class="field">Threshold status
            <select id="status-filter">
              <option value="">All statuses ({len(enriched)})</option>
              <option value="pass">Passes my threshold</option>
              <option value="pass_or_range">Passes or range crosses</option>
              <option value="stated">Any stated EUR salary ({stated_count})</option>
              <option value="below">Below my threshold</option>
              <option value="unstated">Salary not stated</option>
            </select>
          </label>
          <label class="field">IND-recognised sponsor
            <select id="employer-filter">
              {''.join(employer_opts)}
            </select>
          </label>
        </div>
        <div class="filter-foot">
          <span id="result-count" aria-live="polite">Showing {len(enriched)} of {len(enriched)} live IND-sponsor sample jobs</span>
          <button type="button" class="reset-btn" id="reset-filters">Reset filters</button>
        </div>
      </form>

      <div class="ledger-head" aria-hidden="true">
        <div>Role, IND sponsor &amp; KvK</div>
        <div>Posted salary &amp; monthly base</div>
        <div style="text-align:right;">2026 IND badge &amp; apply</div>
      </div>
      <ol class="jobs" id="job-list">
        {''.join(job_rows)}
      </ol>
      <div class="empty-state" id="empty-state" hidden>
        <p><strong>No sample jobs match those filters.</strong></p>
        <button type="button" class="reset-btn" id="empty-reset">Clear filters</button>
      </div>
    </section>

    <section class="waitlist" id="waitlist" aria-labelledby="waitlist-heading">
      <div class="waitlist-grid">
        <div>
          <h2 id="waitlist-heading">Get the weekly Kennismigrant alert when new sponsor jobs pass your bar</h2>
          <p>
            Checking IND sponsor status and dividing annual Dutch salaries by 12.96 takes hours every week. We are testing a weekly digest that watches public ATS feeds of IND-recognised sponsors and emails only new Netherlands roles that fit your age band.
          </p>
          <ul class="waitlist-facts">
            <li>Filtered to your exact 2026 IND age band (€5,942, €4,357, or €3,122/mo).</li>
            <li>Every employer verified against the official IND Public Register with KvK number.</li>
            <li>Direct links to the employer's ATS page; no recruiter middlemen.</li>
          </ul>
        </div>
        <div>
          <form class="wl-form" id="waitlist-form" novalidate>
            <label class="field">Work or personal email
              <input id="wl-email" name="email" type="email" required placeholder="you@example.com" autocomplete="email" />
            </label>
            <div class="wl-row">
              <label class="field">Your 2026 IND band
                <select id="wl-band" name="band">
                  <option value="hsm_30_plus">30 or older (€5,942/mo)</option>
                  <option value="hsm_under_30">Under 30 (€4,357/mo)</option>
                  <option value="hsm_reduced">Zoekjaar / Reduced (€3,122/mo)</option>
                  <option value="eu_blue_card">EU Blue Card (€5,942/mo)</option>
                </select>
              </label>
              <label class="field">Role or city (optional)
                <input id="wl-role" name="role" type="text" placeholder="e.g. Backend, Amsterdam" />
              </label>
            </div>
            <fieldset class="wtp">
              <legend>Which alert format would you use?</legend>
              <label class="wtp-opt">
                <input type="radio" name="plan" value="free_weekly" checked />
                <span><strong>Free weekly digest</strong> — Sunday summary of new salary-verified IND sponsor roles.</span>
              </label>
              <label class="wtp-opt">
                <input type="radio" name="plan" value="paid_9eur_instant" />
                <span><strong>€9/mo instant alert</strong> — Same-day email as soon as a posting clears my threshold.</span>
              </label>
            </fieldset>
            <p class="wl-error" id="wl-error" hidden></p>
            <button type="submit" class="submit-btn">Request weekly alert access</button>
          </form>
          <div class="wl-done" id="wl-done" hidden>
            <p><strong>Saved your alert preferences.</strong> Because this test page runs with zero backend, click below to send your prefilled waitlist email so we add you to the first cohort:</p>
            <a id="wl-mailto" class="wl-mailto" href="mailto:benthepythondev0@gmail.com?subject=WEB-NL-HSM-WAITLIST" data-qa-skip>Send waitlist email</a>
          </div>
        </div>
      </div>
    </section>

    <section class="ref" id="thresholds" aria-labelledby="thresholds-heading">
      <h2 id="thresholds-heading">Official 2026 IND Kennismigrant salary thresholds</h2>
      <p style="max-width:68ch;">
        Published by the <a href="{esc(thresholds['source_url'])}" target="_blank" rel="noopener" data-qa-skip>Immigration and Naturalisation Service (IND)</a>, valid {thresholds['effective_from']} to {thresholds['effective_to']}. Amounts are gross monthly social-security (SV) salary excluding the mandatory 8% holiday allowance (<em>vakantiegeld</em>).
      </p>
      <div class="table-wrap">
        <table class="ref-table">
          <thead>
            <tr>
              <th>Permit category</th>
              <th class="num">Monthly excl. 8%</th>
              <th class="num">Annual (×12)</th>
              <th class="num">Annual incl. 8% (×12.96)</th>
            </tr>
          </thead>
          <tbody>
            {''.join(threshold_rows)}
          </tbody>
        </table>
      </div>
    </section>

    <section class="ref" id="coverage" aria-labelledby="coverage-heading">
      <h2 id="coverage-heading">Measured salary coverage in Dutch IND-sponsor postings</h2>
      <div class="audit-box">
        <p>
          <strong>Real-world finding ({measured_at}):</strong> We scanned <strong>{audit['total_nl_postings_scanned']} live Netherlands postings</strong> across <strong>{audit['employers_scanned']} IND-recognised sponsors</strong> (Adyen, Catawiki, Databricks, Datadog, Effectory, Elastic, Fastned, Flow Traders, GitLab, IMC Trading, Mollie, Nebius, Snowflake, Stripe, TicketSwap, Vandebron and Vattenfall) using their public ATS feeds.
        </p>
        <p>
          Only <strong>{audit['postings_with_base_eur_salary']} of {audit['total_nl_postings_scanned']} postings ({audit['salary_coverage_pct']}%)</strong> stated a full-time EUR base or OTE salary. The other {audit['total_nl_postings_scanned'] - audit['postings_with_base_eur_salary']} postings omit salary entirely or mention only benefits such as €1,200–€3,000 learning budgets, which our parser explicitly excludes.
        </p>
        <p>
          This sample page shows all {stated_count} salary-stating roles alongside {len(enriched) - stated_count} unstated roles from major IND sponsors so you can see exact threshold badges today and tell us whether a weekly alert is worth building further.
        </p>
      </div>
    </section>

    <section class="ref" id="faq" aria-labelledby="faq-heading">
      <h2 id="faq-heading">Frequently asked questions</h2>
      <div class="faq-list">
        {''.join(faq_html)}
      </div>
    </section>
  </main>

  <footer class="wrap">
    <p>
      Sources: <a href="{esc(thresholds['source_url'])}" target="_blank" rel="noopener" data-qa-skip>IND Required Amounts 2026</a>,
      <a href="{esc(thresholds['register_url'])}" target="_blank" rel="noopener" data-qa-skip>IND Public Register of Recognised Sponsors</a> ({ind_count:,} organisations, checked {measured_at}), and employers' public ATS feeds (Greenhouse, Ashby, Recruitee, SmartRecruiters).
    </p>
    <p>
      Not affiliated with the IND. Informational tool only; not legal or immigration advice. Always confirm fixed guaranteed base salary and sponsorship eligibility with the employer before signing.
      Sister pages: <a href="../jobs-in-germany/">Jobs in Germany</a> · <a href="../jobs-in-denmark/">Jobs in Denmark</a> · <a href="../">benthepythondev</a>.
    </p>
  </footer>

  <script>
    const THRESHOLDS = {thresholds_js};
    const BANDS = Object.fromEntries(THRESHOLDS.bands.map((b) => [b.id, b]));
    let activeBand = "{default_band}";
    let assumeAnnualInclHol = true;

    const $ = (id) => document.getElementById(id);
    const jobEls = [...document.querySelectorAll(".job-row")];
    const bandBtns = [...document.querySelectorAll(".band-btn")];

    function fmtEur(n) {{
      return "€" + Math.round(n).toLocaleString("en-US");
    }}

    function evalJob(el) {{
      const band = BANDS[activeBand];
      const target = band.monthly_eur;
      const period = el.dataset.period;
      if (!period) {{
        return {{
          status: "unstated",
          badge: "Salary not stated",
          monthlyText: "Ask recruiter for base monthly gross excl. 8%"
        }};
      }}
      const lo = Number(el.dataset.min);
      const hi = Number(el.dataset.max);
      const holFlag = el.dataset.hol;
      const isCap = el.dataset.cap === "1";
      const isOte = el.dataset.ote === "1";
      const divIncl = THRESHOLDS.annual_divisor_incl_holiday || 12.96;
      const divExcl = THRESHOLDS.annual_divisor_excl_holiday || 12.0;
      const holRate = THRESHOLDS.holiday_allowance_rate || 0.08;

      let mMin, mMax;
      if (period === "monthly") {{
        if (holFlag === "1") {{
          mMin = Math.round(lo / (1 + holRate));
          mMax = Math.round(hi / (1 + holRate));
        }} else {{
          mMin = Math.round(lo);
          mMax = Math.round(hi);
        }}
      }} else {{
        const incl = holFlag === "" ? assumeAnnualInclHol : (holFlag === "1");
        const div = incl ? divIncl : divExcl;
        mMin = Math.round(lo / div);
        mMax = Math.round(hi / div);
      }}

      const oteSuffix = isOte ? " · OTE (base + variable)" : "";
      const monthlyText = (mMin === mMax ? `≈ ${{fmtEur(mMin)}}/mo excl. 8%` : `≈ ${{fmtEur(mMin)}}–${{fmtEur(mMax)}}/mo excl. 8%`) + oteSuffix;

      const dMin = mMin - target;
      const dMax = mMax - target;
      let status, badge;
      if (isCap) {{
        if (mMax >= target) {{
          status = "range";
          badge = `Up to ${{fmtEur(mMax)}}/mo (clears ${{band.short_label}})`;
        }} else {{
          status = "below";
          badge = `Below ${{band.short_label}} (${{fmtEur(target)}}/mo)`;
        }}
      }} else if (mMin >= target) {{
        status = "pass";
        badge = dMin > 0 ? `Passes ${{band.short_label}} (+${{fmtEur(dMin)}}/mo)` : `Passes ${{band.short_label}}`;
      }} else if (mMax >= target) {{
        status = "range";
        badge = `Range crosses ${{band.short_label}}`;
      }} else {{
        status = "below";
        badge = `Below ${{band.short_label}} (-${{fmtEur(Math.abs(dMax))}}/mo)`;
      }}
      return {{ status, badge, monthlyText }};
    }}

    function updateAll() {{
      const band = BANDS[activeBand];
      let passCount = 0;
      let rangeCount = 0;
      for (const el of jobEls) {{
        const res = evalJob(el);
        el.dataset.status = res.status;
        if (res.status === "pass") passCount++;
        if (res.status === "range") rangeCount++;
        const badgeEl = el.querySelector('[data-role="badge"]');
        badgeEl.textContent = res.badge;
        badgeEl.className = "badge badge-" + res.status;
        const moEl = el.querySelector('[data-role="monthly-eq"]');
        if (moEl) moEl.textContent = res.monthlyText;
      }}
      $("m-pass").textContent = String(passCount);
      $("m-pass-lbl").textContent = `Sample jobs pass ${{band.short_label}} (${{fmtEur(band.monthly_eur)}}/mo)`;
      $("m-range").textContent = String(rangeCount);
      $("active-summary").textContent = `Showing ${{band.label}} threshold: ${{fmtEur(band.monthly_eur)}}/mo gross excl. 8% holiday allowance`;
      applyFilters();
    }}

    function applyFilters() {{
      const q = $("q").value.trim().toLowerCase();
      const st = $("status-filter").value;
      const emp = $("employer-filter").value;
      let visible = 0;
      for (const el of jobEls) {{
        let ok = true;
        if (emp && el.dataset.employer !== emp) ok = false;
        if (ok && st) {{
          const cur = el.dataset.status;
          if (st === "pass_or_range") ok = cur === "pass" || cur === "range";
          else if (st === "stated") ok = cur !== "unstated";
          else ok = cur === st;
        }}
        if (ok && q && !el.dataset.text.includes(q)) ok = false;
        el.hidden = !ok;
        if (ok) visible++;
      }}
      $("result-count").textContent = `Showing ${{visible}} of ${{jobEls.length}} live IND-sponsor sample jobs`;
      $("empty-state").hidden = visible > 0;
    }}

    bandBtns.forEach((btn) => {{
      btn.addEventListener("click", () => {{
        activeBand = btn.dataset.band;
        bandBtns.forEach((b) => {{
          const on = b.dataset.band === activeBand;
          b.classList.toggle("is-active", on);
          b.setAttribute("aria-pressed", on ? "true" : "false");
        }});
        $("wl-band").value = activeBand;
        updateAll();
      }});
    }});

    $("annual-incl-hol").addEventListener("change", (e) => {{
      assumeAnnualInclHol = e.target.checked;
      updateAll();
    }});

    $("q").addEventListener("input", applyFilters);
    $("status-filter").addEventListener("change", applyFilters);
    $("employer-filter").addEventListener("change", applyFilters);

    function resetFilters() {{
      $("q").value = "";
      $("status-filter").value = "";
      $("employer-filter").value = "";
      applyFilters();
    }}
    $("reset-filters").addEventListener("click", resetFilters);
    $("empty-reset").addEventListener("click", resetFilters);

    // Waitlist form (zero-backend static test with localStorage + GTM dataLayer + mailto)
    function restoreWaitlist() {{
      try {{
        const saved = JSON.parse(localStorage.getItem("nl_hsm_waitlist") || "null");
        if (saved && saved.email) {{
          $("wl-email").value = saved.email;
          if (saved.band && BANDS[saved.band]) $("wl-band").value = saved.band;
          if (saved.role) $("wl-role").value = saved.role;
          const radio = document.querySelector(`input[name="plan"][value="${{saved.plan}}"]`);
          if (radio) radio.checked = true;
          showWaitlistDone(saved);
        }}
      }} catch (e) {{}}
    }}

    function showWaitlistDone(rec) {{
      const attrib = window.__NL_HSM_ATTRIB__ || {{}};
      const refParts = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"]
        .filter((k) => attrib[k])
        .map((k) => `${{k}}=${{attrib[k]}}`);
      const bandLabel = BANDS[rec.band] ? `${{BANDS[rec.band].label}} (€${{BANDS[rec.band].monthly_eur}}/mo)` : rec.band;
      const bodyLines = [
        `Email: ${{rec.email}}`,
        `2026 IND band: ${{bandLabel}}`,
        `Role/City: ${{rec.role || "(any)"}}`,
        `Preferred alert: ${{rec.plan === "paid_9eur_instant" ? "€9/mo instant daily alert" : "Free weekly digest"}}`,
        refParts.length ? `Attribution: ${{refParts.join("&")}}` : ""
      ].filter(Boolean).join("\\n");
      const mailto = "mailto:benthepythondev0@gmail.com?subject=" +
        encodeURIComponent("WEB-NL-HSM-WAITLIST " + rec.band) +
        "&body=" + encodeURIComponent(bodyLines);
      $("wl-mailto").href = mailto;
      $("wl-done").hidden = false;
    }}

    $("waitlist-form").addEventListener("submit", (e) => {{
      e.preventDefault();
      const email = $("wl-email").value.trim();
      const errEl = $("wl-error");
      if (!email || !/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(email)) {{
        errEl.textContent = "Enter a valid email address to join the weekly alert waitlist.";
        errEl.hidden = false;
        $("wl-email").focus();
        return;
      }}
      errEl.hidden = true;
      const planEl = document.querySelector('input[name="plan"]:checked');
      const rec = {{
        email,
        band: $("wl-band").value,
        role: $("wl-role").value.trim(),
        plan: planEl ? planEl.value : "free_weekly",
        saved_at: new Date().toISOString()
      }};
      try {{ localStorage.setItem("nl_hsm_waitlist", JSON.stringify(rec)); }} catch (err) {{}}
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({{
        event: "waitlist_signup",
        product: "jobs-in-netherlands",
        band: rec.band,
        plan: rec.plan,
        gclid: (window.__NL_HSM_ATTRIB__ || {{}}).gclid || ""
      }});
      showWaitlistDone(rec);
    }});

    updateAll();
    restoreWaitlist();
  </script>
</body>
</html>
"""


def main() -> None:
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    sample_data = json.loads(SAMPLE_JOBS_PATH.read_text(encoding="utf-8"))
    html_out = build_page(thresholds, sample_data)
    OUT_HTML_PATH.write_text(html_out, encoding="utf-8")
    print(f"Wrote {OUT_HTML_PATH} ({len(html_out):,} bytes)")


if __name__ == "__main__":
    main()
