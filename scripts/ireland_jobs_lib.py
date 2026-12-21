"""Core parsing, normalization, and 2026 MAR / CSOL evaluation for Ireland permit-ready jobs.

Public ATS JSON parsers (Greenhouse, Lever, Ashby, SmartRecruiters, Teamtailor,
Workable, Recruitee), 120-day expiry cutoff, exact Ireland county/city normalization,
English-language filter, DETE 2025-2026 permit join, 1 March 2026 MAR salary checks,
and Critical Skills Occupations List (CSOL) tagging.
"""

from __future__ import annotations

import html
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "jobs-in-ireland" / "data"
THRESHOLDS_PATH = DATA_DIR / "thresholds.json"
DETE_EMPLOYERS_PATH = DATA_DIR / "dete-employers.json"
SAMPLE_JOBS_PATH = DATA_DIR / "sample-jobs.json"

MAX_POSTING_AGE_DAYS = 120

PRIMARY_LOCATION_FILTERS = (
    "All Ireland",
    "Dublin",
    "Cork",
    "Galway",
    "Limerick",
    "Remote Ireland",
)

# Canonical Republic of Ireland counties / primary cities (exact match, no 100 km radius leakage)
IRELAND_COUNTIES: dict[str, tuple[str, ...]] = {
    "Dublin": (
        "dublin",
        "sandyford",
        "leopardstown",
        "blanchardstown",
        "swords",
        "dun laoghaire",
        "dún laoghaire",
        "tallaght",
        "clondalkin",
        "citywest",
        "cherrywood",
        "eastpoint",
        "co. dublin",
        "county dublin",
    ),
    "Cork": ("cork", "kinsale", "ringaskiddy", "little island", "ballincollig", "carrigaline", "co. cork", "county cork"),
    "Galway": ("galway", "oranmore", "parkmore", "co. galway", "county galway"),
    "Limerick": ("limerick", "raheen", "castletroy", "plassey", "co. limerick", "county limerick"),
    "Waterford": ("waterford", "co. waterford", "county waterford"),
    "Kildare": ("kildare", "leixlip", "naas", "maynooth", "newbridge", "celbridge", "co. kildare"),
    "Meath": ("meath", "navan", "dunboyne", "ashbourne", "co. meath"),
    "Wicklow": ("wicklow", "bray", "greystones", "arklow", "co. wicklow"),
    "Clare": ("clare", "shannon", "ennis", "co. clare"),
    "Kerry": ("kerry", "tralee", "killarney", "co. kerry"),
    "Kilkenny": ("kilkenny", "co. kilkenny"),
    "Sligo": ("sligo", "co. sligo"),
    "Mayo": ("mayo", "castlebar", "westport", "ballina", "co. mayo"),
    "Donegal": ("donegal", "letterkenny", "co. donegal"),
    "Louth": ("louth", "dundalk", "drogheda", "co. louth"),
    "Wexford": ("wexford", "enniscorthy", "co. wexford"),
    "Tipperary": ("tipperary", "clonmel", "nenagh", "thurles", "co. tipperary"),
    "Westmeath": ("westmeath", "athlone", "mullingar", "co. westmeath"),
    "Offaly": ("offaly", "tullamore", "co. offaly"),
    "Carlow": ("carlow", "co. carlow"),
    "Laois": ("laois", "portlaoise", "co. laois"),
    "Cavan": ("cavan", "co. cavan"),
    "Monaghan": ("monaghan", "co. monaghan"),
    "Leitrim": ("leitrim", "carrick-on-shannon", "co. leitrim"),
    "Longford": ("longford", "co. longford"),
    "Roscommon": ("roscommon", "co. roscommon"),
}

# Explicit exclusions for false-positive "Dublin, OH/CA" or Northern Ireland (UK visa regime, not Irish DETE)
NON_ROI_EXCLUSIONS = (
    "dublin, oh",
    "dublin, ohio",
    "dublin, ca",
    "dublin, california",
    "dublin, ga",
    "dublin, tx",
    "dublin, va",
    "dublin, pa",
    "northern ireland",
    "belfast",
    "derry",
    "londonderry",
    "antrim",
    "armagh",
    "tyrone",
    "fermanagh",
)

IRELAND_COUNTRY_MARKERS = (
    "ireland",
    ", ie",
    "(ie)",
    " - ie",
    "republic of ireland",
    "éire",
    "eire",
)

# Non-English title/snippet indicators
NON_ENGLISH_MARKERS = re.compile(
    r"\b(?:gesucht|stellenangebot|m/w/d|f/h|h/f|cdi|cdd|alternance|stage|vacature|"
    r"medewerker|gezocht|werkstudent|vollzeit|teilzeit|entwickler|ingenieurin|"
    r"desarrollador|ingeniero|técnico|prácticas|tirocinio|sviluppatore|"
    r"kierownik|programista|anstellung|berufserfahrung|deutschkenntnisse|"
    r"fließend deutsch|maîtrise du français)\b",
    re.I,
)

# Critical Skills Occupations List (CSOL) SOC-2010 keyword buckets (informational match only, not legal advice)
CSOL_RULES: tuple[tuple[str, str, re.Pattern[str]], ...] = (
    (
        "SOC 2136/2135/2139",
        "ICT & Software Engineering",
        re.compile(
            r"\b(?:software|backend|back-end|frontend|front-end|full[- ]?stack|platform|"
            r"site reliability|sre|devops|devsecops|cloud|infrastructure|systems? engineer|"
            r"distributed systems|ml|machine learning|ai engineer|research engineer|"
            r"research scientist|data engineer|data scientist|analytics engineer|"
            r"security engineer|cyber ?security|infosec|application security|appsec|"
            r"solutions? architect|enterprise architect|technical architect|network engineer|"
            r"qa engineer|quality engineer|automation engineer|test engineer|mobile engineer|"
            r"ios engineer|android engineer|firmware|embedded|compiler|database administrator|"
            r"dba|engineering manager|head of engineering|vp of engineering|principal engineer|"
            r"staff engineer|tech lead|developer|programmer|it manager|it director)\b",
            re.I,
        ),
    ),
    (
        "SOC 2121-2129",
        "Engineering & Industrial",
        re.compile(
            r"\b(?:mechanical engineer|electrical engineer|electronics engineer|"
            r"civil engineer|structural engineer|chemical engineer|process engineer|"
            r"manufacturing engineer|industrial engineer|automation controls|robotics engineer|"
            r"validation engineer|bioprocess|semiconductor|asic|fpga|hardware engineer|"
            r"design engineer|reliability engineer|quality assurance engineer)\b",
            re.I,
        ),
    ),
    (
        "SOC 2111-2119",
        "Natural & Life Sciences",
        re.compile(
            r"\b(?:biochemist|biologist|biotechnologist|microbiologist|chemist|"
            r"clinical research|bioinformatics|computational biology|pharmacologist|"
            r"regulatory affairs|physicist|epidemiologist|laboratory scientist)\b",
            re.I,
        ),
    ),
    (
        "SOC 2421/2424/2425",
        "Finance, Actuarial & Risk",
        re.compile(
            r"\b(?:actuary|actuarial|chartered accountant|tax manager|tax director|"
            r"audit manager|financial controller|quantitative analyst|quant|"
            r"risk analyst|risk manager|credit risk|compliance officer|treasury manager)\b",
            re.I,
        ),
    ),
    (
        "SOC 2211-2232",
        "Health & Medical Professionals",
        re.compile(
            r"\b(?:doctor|physician|medical practitioner|pharmacist|registered nurse|"
            r"midwife|radiographer|physiotherapist|occupational therapist|"
            r"speech and language therapist|dietitian|psychologist|optometrist)\b",
            re.I,
        ),
    ),
    (
        "SOC 2431-2434",
        "Architecture, Surveying & Construction Management",
        re.compile(
            r"\b(?:architect|quantity surveyor|chartered surveyor|construction project manager|"
            r"town planner|urban planner|bim manager)\b",
            re.I,
        ),
    ),
    (
        "SOC 2134/3545",
        "Technical Product & Specialist Sales",
        re.compile(
            r"\b(?:technical product manager|product manager|product designer|"
            r"ux designer|ui/ux|solutions? engineer|sales engineer|pre-?sales engineer|"
            r"customer solutions? architect|technical account manager|forward deployed engineer)\b",
            re.I,
        ),
    ),
)

# Salary extraction patterns (EUR only; excludes stipends, revenue, hourly rates)
STIPEND_EXCLUSION_RE = re.compile(
    r"\b(?:budget|stipend|allowance|learning|training|wellness|home[- ]?office|"
    r"equipment|commuter|relocation|referral|sign[- ]?on|signing bonus|tuition|"
    r"education|revenue|arr|funding|valuation|raised|million|billion|per hour|/hr|"
    r"hourly|per day|daily rate|per week)\b",
    re.I,
)

EUR_AMOUNT_TOKEN = r"(?:€|EUR\s*)(\d{1,3}(?:[,\.]\d{3})+|\d{2,6}(?:\.\d+)?)\s*([kK])?"
EUR_RANGE_RE = re.compile(
    EUR_AMOUNT_TOKEN + r"\s*(?:[-–—]|to|and)\s*(?:€|EUR\s*)?(\d{1,3}(?:[,\.]\d{3})+|\d{2,6}(?:\.\d+)?)\s*([kK])?",
    re.I,
)
EUR_SINGLE_RE = re.compile(EUR_AMOUNT_TOKEN, re.I)
MONTHLY_RE = re.compile(r"\b(?:per\s+month|/mo\b|/month|monthly|p\.?m\.?)\b", re.I)
ANNUAL_RE = re.compile(r"\b(?:per\s+year|per\s+annum|/yr\b|/year|annual(?:ly)?|p\.?a\.?|base\s+salary|ote)\b", re.I)
OTE_RE = re.compile(r"\b(?:ote|on[- ]?target\s+earnings?|base\s*\+\s*variable|commission)\b", re.I)


def strip_html(raw: str | None) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<script.*?</script>|<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_posted_date(value: Any) -> date | None:
    """Parse ISO strings, RFC timestamps, or epoch ms/seconds into a UTC date."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        ts = float(value)
        if ts <= 0:
            return None
        if ts > 1e11:  # milliseconds
            ts /= 1000.0
        try:
            return datetime.fromtimestamp(ts, tz=timezone.utc).date()
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        if s.isdigit():
            return parse_posted_date(int(s))
        # Handle ISO 8601 (with or without Z / offset)
        iso = s.replace("Z", "+00:00")
        try:
            return datetime.fromisoformat(iso).date()
        except ValueError:
            pass
        m = re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
        if m:
            try:
                return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            except ValueError:
                return None
    return None


def is_within_cutoff(posted: date | None, reference_date: date, max_age_days: int = MAX_POSTING_AGE_DAYS) -> bool:
    """Return True iff posted date exists, is not absurdly in the future (>2d), and age <= max_age_days."""
    if posted is None:
        return False
    age = (reference_date - posted).days
    return -2 <= age <= max_age_days


def is_valid_direct_ats_url(url: str | None) -> bool:
    """Require a direct HTTPS URL with a non-empty host (no relative/empty/javascript links)."""
    if not url or not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme == "https" and bool(parsed.netloc) and "." in parsed.netloc


def is_english_posting(title: str, description: str = "") -> bool:
    """Return True for English-language postings, False for non-English postings."""
    title_clean = (title or "").strip()
    if not title_clean:
        return False
    if NON_ENGLISH_MARKERS.search(title_clean):
        return False
    # Check description sample only for strong non-English boilerplate
    if description:
        sample = description[:600]
        hits = NON_ENGLISH_MARKERS.findall(sample)
        if len(hits) >= 2:
            return False
    return True


def normalize_ireland_location(raw_location: str | None) -> dict[str, Any] | None:
    """Normalize an ATS location string to exact Republic of Ireland county/city or Remote Ireland.

    Returns None if the location is outside the Republic of Ireland (e.g., Dublin, OH or Belfast, UK).
    Never applies a radius cap and never leaks one county into another.
    """
    if not raw_location or not isinstance(raw_location, str):
        return None
    loc = re.sub(r"\s+", " ", raw_location).strip()
    if not loc:
        return None
    low = loc.lower()

    # Reject US Dublins and Northern Ireland (UK visa regime) unless Republic of Ireland is also explicitly listed
    if any(excl in low for excl in NON_ROI_EXCLUSIONS):
        # Allow multi-location strings only if they explicitly name an ROI marker like "Dublin, Ireland"
        if not re.search(r"\b(?:dublin|cork|galway|limerick|waterford),?\s*(?:ireland|ie)\b", low):
            return None

    has_ireland_marker = any(m in low for m in IRELAND_COUNTRY_MARKERS) or bool(
        re.search(r"\b(?:ie|irl)\b", low)
    )
    is_remote = bool(re.search(r"\bremote\b|\bwork from home\b|\banywhere in ireland\b", low))

    matched_counties: list[str] = []
    for county, aliases in IRELAND_COUNTIES.items():
        for alias in aliases:
            if re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", low):
                matched_counties.append(county)
                break

    if matched_counties:
        # Guard against "Dublin" alone without Ireland context when a US state code is present
        if matched_counties == ["Dublin"] and not has_ireland_marker:
            if re.search(r"\b(?:oh|ca|ga|tx|va|pa|usa|united states)\b", low):
                return None
            # Require explicit Ireland marker or unambiguously Irish alias (e.g., Sandyford/Dublin 2/D02)
            if not re.search(r"\b(?:dublin\s*\d+|d\d{2}|sandyford|leopardstown|blanchardstown|swords|tallaght|citywest|cherrywood|eastpoint)\b", low):
                return None
        primary_county = matched_counties[0]
        return {
            "county": primary_county,
            "is_remote": is_remote,
            "filter_bucket": primary_county if primary_county in ("Dublin", "Cork", "Galway", "Limerick") else "Other Ireland",
            "matched_counties": matched_counties,
            "raw_location": loc,
        }

    if has_ireland_marker:
        if is_remote:
            return {
                "county": "Remote Ireland",
                "is_remote": True,
                "filter_bucket": "Remote Ireland",
                "matched_counties": [],
                "raw_location": loc,
            }
        # Generic "Ireland" location (e.g. "Ireland" or "Hybrid - Ireland")
        return {
            "county": "Remote Ireland" if "hybrid" not in low else "All Ireland",
            "is_remote": False,
            "filter_bucket": "Remote Ireland" if "remote" in low else "All Ireland",
            "matched_counties": [],
            "raw_location": loc,
        }

    return None


def _parse_numeric_token(num_str: str, k_suffix: str | None) -> int | None:
    s = num_str.strip()
    if k_suffix:
        try:
            return int(round(float(s.replace(",", "")) * 1000))
        except ValueError:
            return None
    # Handle European dot-thousands (e.g. 60.000) vs standard comma-thousands (60,000)
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+", s):
        s = s.replace(".", "")
    else:
        s = s.replace(",", "")
    try:
        return int(round(float(s)))
    except ValueError:
        return None


def parse_eur_salary(text: str | None) -> dict[str, Any] | None:
    """Extract an annual EUR salary (or range) from a job snippet or salary string.

    Converts monthly salaries to annual (*12). Rejects stipends, hourly rates, and
    non-salary financial figures.
    """
    if not text or not isinstance(text, str):
        return None

    # Split into sentences/clauses so a nearby stipend sentence does not taint a real salary line
    clauses = re.split(r"[\n\r;•]|(?<=\.)\s+", text)
    for clause in clauses:
        if "€" not in clause and not re.search(r"\bEUR\b", clause, re.I):
            continue
        if STIPEND_EXCLUSION_RE.search(clause):
            continue

        is_monthly = bool(MONTHLY_RE.search(clause))
        is_annual = bool(ANNUAL_RE.search(clause))
        is_ote = bool(OTE_RE.search(clause))

        m_range = EUR_RANGE_RE.search(clause)
        if m_range:
            lo = _parse_numeric_token(m_range.group(1), m_range.group(2))
            hi = _parse_numeric_token(m_range.group(3), m_range.group(4))
            if lo is None or hi is None:
                continue
            if lo > hi:
                lo, hi = hi, lo
            period = "monthly" if (is_monthly and not is_annual) or (hi <= 15000 and is_monthly) else "annual"
            if period == "monthly":
                if not (1500 <= lo <= 25000 and 1500 <= hi <= 30000):
                    continue
                annual_min, annual_max = lo * 12, hi * 12
            else:
                if not (20000 <= lo <= 600000 and 20000 <= hi <= 800000):
                    continue
                annual_min, annual_max = lo, hi
            return {
                "annual_min_eur": annual_min,
                "annual_max_eur": annual_max,
                "period": period,
                "is_ote": is_ote,
                "salary_text": m_range.group(0).strip() + (" (OTE)" if is_ote else ""),
            }

        m_single = EUR_SINGLE_RE.search(clause)
        if m_single:
            val = _parse_numeric_token(m_single.group(1), m_single.group(2))
            if val is None:
                continue
            period = "monthly" if (is_monthly and not is_annual) else "annual"
            if period == "monthly":
                if not (1500 <= val <= 25000):
                    continue
                annual_val = val * 12
            else:
                if not (20000 <= val <= 600000):
                    continue
                annual_val = val
            return {
                "annual_min_eur": annual_val,
                "annual_max_eur": annual_val,
                "period": period,
                "is_ote": is_ote,
                "salary_text": m_single.group(0).strip() + (" (OTE)" if is_ote else ""),
            }

    return None


def evaluate_mar_2026(salary: dict[str, Any] | None, thresholds: dict[str, Any]) -> dict[str, Any]:
    """Check a parsed EUR salary against all 1 March 2026 Ireland MAR thresholds."""
    bands = thresholds.get("bands", [])
    if not salary:
        return {
            "status": "unstated",
            "meets_bands": [],
            "range_bands": [],
            "by_band": {b["id"]: "unstated" for b in bands},
            "highest_band": None,
        }

    lo = int(salary["annual_min_eur"])
    hi = int(salary["annual_max_eur"])
    by_band: dict[str, str] = {}
    meets: list[str] = []
    in_range: list[str] = []

    for band in bands:
        bid = band["id"]
        req = int(band["annual_eur"])
        if lo >= req:
            by_band[bid] = "pass"
            meets.append(bid)
        elif hi >= req:
            by_band[bid] = "range"
            in_range.append(bid)
        else:
            by_band[bid] = "below"

    # Highest band met cleanly (by descending annual_eur)
    highest = None
    for band in sorted(bands, key=lambda b: int(b["annual_eur"]), reverse=True):
        if by_band.get(band["id"]) == "pass":
            highest = band["id"]
            break

    if meets:
        overall = "pass"
    elif in_range:
        overall = "range"
    else:
        overall = "below"

    return {
        "status": overall,
        "meets_bands": meets,
        "range_bands": in_range,
        "by_band": by_band,
        "highest_band": highest,
    }


def tag_csol_occupation(title: str, department: str = "") -> dict[str, Any]:
    """Tag whether a job title likely maps to Ireland's Critical Skills Occupations List (CSOL).

    Informational heuristic only (not legal advice).
    """
    haystack = f"{title or ''} {department or ''}".strip()
    for soc_group, category, pattern in CSOL_RULES:
        if pattern.search(haystack):
            return {
                "csol_match": True,
                "csol_category": category,
                "csol_soc_group": soc_group,
                "csol_note": "Informational title match only (not legal advice). Confirm exact SOC 2010 code on enterprise.gov.ie.",
            }
    return {
        "csol_match": False,
        "csol_category": None,
        "csol_soc_group": None,
        "csol_note": "No automatic CSOL title match; may still qualify under EUR 68,911 CSEP or General Employment Permit. Confirm on enterprise.gov.ie.",
    }


# ---------------------------------------------------------------------------
# Public ATS JSON Parsers (7 supported ATS providers)
# ---------------------------------------------------------------------------

def parse_greenhouse_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("jobs", []) or []:
        loc = (item.get("location") or {}).get("name") or ""
        depts = [d.get("name", "") for d in (item.get("departments") or []) if isinstance(d, dict)]
        posted = parse_posted_date(item.get("first_published") or item.get("updated_at"))
        content = strip_html(item.get("content"))
        jobs.append(
            {
                "external_id": str(item.get("id", "")),
                "title": (item.get("title") or "").strip(),
                "location_raw": loc.strip(),
                "department": ", ".join(x for x in depts if x),
                "posted_date": posted,
                "apply_url": (item.get("absolute_url") or "").strip(),
                "description": content,
                "ats": "greenhouse",
            }
        )
    return jobs


def parse_lever_jobs(payload: list[dict[str, Any]]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload or []:
        cats = item.get("categories") or {}
        loc = cats.get("location") or ""
        if not loc and item.get("workplaceType") == "remote":
            loc = "Remote"
        posted = parse_posted_date(item.get("createdAt"))
        desc_parts = [
            strip_html(item.get("descriptionPlain") or item.get("description")),
            strip_html(item.get("additionalPlain") or item.get("additional")),
        ]
        jobs.append(
            {
                "external_id": str(item.get("id", "")),
                "title": (item.get("text") or "").strip(),
                "location_raw": loc.strip(),
                "department": (cats.get("department") or cats.get("team") or "").strip(),
                "posted_date": posted,
                "apply_url": (item.get("hostedUrl") or item.get("applyUrl") or "").strip(),
                "description": " ".join(p for p in desc_parts if p),
                "ats": "lever",
            }
        )
    return jobs


def parse_ashby_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("jobs", []) or []:
        loc = item.get("location") or ""
        secondary = [s.get("location", "") for s in (item.get("secondaryLocations") or []) if isinstance(s, dict)]
        if secondary and "ireland" not in loc.lower():
            for sec in secondary:
                if "ireland" in sec.lower() or "dublin" in sec.lower():
                    loc = sec
                    break
        if item.get("isRemote") and "remote" not in loc.lower():
            loc = f"Remote - {loc}" if loc else "Remote"
        posted = parse_posted_date(item.get("publishedAt") or item.get("updatedAt"))
        comp = item.get("compensation") or {}
        comp_summary = comp.get("compensationTierSummary") or ""
        desc = strip_html(item.get("descriptionPlain") or item.get("descriptionHtml"))
        if comp_summary:
            desc = f"{comp_summary}. {desc}"
        jobs.append(
            {
                "external_id": str(item.get("id", "")),
                "title": (item.get("title") or "").strip(),
                "location_raw": loc.strip(),
                "department": (item.get("department") or item.get("team") or "").strip(),
                "posted_date": posted,
                "apply_url": (item.get("jobUrl") or item.get("applyUrl") or "").strip(),
                "description": desc,
                "ats": "ashby",
            }
        )
    return jobs


def parse_smartrecruiters_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("content", []) or []:
        loc_obj = item.get("location") or {}
        parts = [loc_obj.get("city") or "", loc_obj.get("region") or "", loc_obj.get("country") or ""]
        loc = ", ".join(p.strip() for p in parts if p and p.strip())
        if loc_obj.get("remote") and "remote" not in loc.lower():
            loc = f"Remote, {loc}" if loc else "Remote"
        posted = parse_posted_date(item.get("releasedDate"))
        dept = (item.get("department") or {}).get("label") or ""
        company_id = (item.get("company") or {}).get("identifier") or ""
        job_id = str(item.get("id", ""))
        apply_url = item.get("applyUrl") or (
            f"https://jobs.smartrecruiters.com/{company_id}/{job_id}" if company_id and job_id else ""
        )
        jobs.append(
            {
                "external_id": job_id,
                "title": (item.get("name") or "").strip(),
                "location_raw": loc,
                "department": dept.strip(),
                "posted_date": posted,
                "apply_url": apply_url.strip(),
                "description": strip_html(item.get("jobAd", {}).get("sections", {}).get("jobDescription", {}).get("text")),
                "ats": "smartrecruiters",
            }
        )
    return jobs


def parse_teamtailor_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("data", []) or []:
        attrs = item.get("attributes") or {}
        links = item.get("links") or {}
        loc = attrs.get("location") or attrs.get("remote-status") or ""
        posted = parse_posted_date(attrs.get("created-at") or attrs.get("updated-at"))
        apply_url = links.get("careersite-job-url") or links.get("careersite-job-apply-url") or ""
        jobs.append(
            {
                "external_id": str(item.get("id", "")),
                "title": (attrs.get("title") or "").strip(),
                "location_raw": str(loc).strip(),
                "department": str(attrs.get("department") or "").strip(),
                "posted_date": posted,
                "apply_url": str(apply_url).strip(),
                "description": strip_html(attrs.get("body")),
                "ats": "teamtailor",
            }
        )
    return jobs


def parse_workable_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("results", payload.get("jobs", [])) or []:
        loc_obj = item.get("location") or {}
        if isinstance(loc_obj, dict):
            parts = [loc_obj.get("city") or "", loc_obj.get("region") or "", loc_obj.get("country") or ""]
            loc = ", ".join(p.strip() for p in parts if p and p.strip())
        else:
            loc = str(loc_obj)
        if item.get("remote") and "remote" not in loc.lower():
            loc = f"Remote, {loc}" if loc else "Remote"
        posted = parse_posted_date(item.get("published") or item.get("published_on") or item.get("created_at"))
        apply_url = item.get("url") or item.get("application_url") or ""
        jobs.append(
            {
                "external_id": str(item.get("shortcode") or item.get("id") or ""),
                "title": (item.get("title") or "").strip(),
                "location_raw": loc,
                "department": ", ".join(item.get("department") or [])
                if isinstance(item.get("department"), list)
                else str(item.get("department") or "").strip(),
                "posted_date": posted,
                "apply_url": str(apply_url).strip(),
                "description": strip_html(item.get("description")),
                "ats": "workable",
            }
        )
    return jobs


def parse_recruitee_jobs(payload: dict[str, Any]) -> list[dict[str, Any]]:
    jobs: list[dict[str, Any]] = []
    for item in payload.get("offers", []) or []:
        parts = [item.get("city") or "", item.get("state_name") or "", item.get("country") or ""]
        loc = item.get("location") or ", ".join(p.strip() for p in parts if p and p.strip())
        if item.get("remote") and "remote" not in loc.lower():
            loc = f"Remote, {loc}" if loc else "Remote"
        posted = parse_posted_date(item.get("published_at") or item.get("created_at"))
        salary_parts = []
        if item.get("min_salary") or item.get("max_salary"):
            cur = item.get("salary_currency") or "EUR"
            lo = item.get("min_salary") or ""
            hi = item.get("max_salary") or ""
            period = item.get("salary_period") or "year"
            salary_parts.append(f"{cur} {lo} - {hi} per {period}")
        desc = " ".join(salary_parts + [strip_html(item.get("description")), strip_html(item.get("requirements"))]).strip()
        jobs.append(
            {
                "external_id": str(item.get("id", "")),
                "title": (item.get("title") or "").strip(),
                "location_raw": str(loc).strip(),
                "department": str(item.get("department") or "").strip(),
                "posted_date": posted,
                "apply_url": str(item.get("careers_url") or item.get("careers_apply_url") or "").strip(),
                "description": desc,
                "ats": "recruitee",
            }
        )
    return jobs


ATS_PARSERS = {
    "greenhouse": parse_greenhouse_jobs,
    "lever": parse_lever_jobs,
    "ashby": parse_ashby_jobs,
    "smartrecruiters": parse_smartrecruiters_jobs,
    "teamtailor": parse_teamtailor_jobs,
    "workable": parse_workable_jobs,
    "recruitee": parse_recruitee_jobs,
}


def normalize_and_enrich_job(
    raw_job: dict[str, Any],
    employer_meta: dict[str, Any],
    thresholds: dict[str, Any],
    reference_date: date,
    max_age_days: int = MAX_POSTING_AGE_DAYS,
) -> dict[str, Any] | None:
    """Apply all filters (Ireland location, English, <=120d posted date, valid direct ATS URL)
    and enrich with DETE 2025-2026 permit counts, 2026 MAR check, and CSOL tag.
    """
    loc_info = normalize_ireland_location(raw_job.get("location_raw"))
    if loc_info is None:
        return None

    title = (raw_job.get("title") or "").strip()
    desc = raw_job.get("description") or ""
    if not is_english_posting(title, desc):
        return None

    posted = raw_job.get("posted_date")
    if isinstance(posted, str):
        posted = parse_posted_date(posted)
    if not is_within_cutoff(posted, reference_date, max_age_days=max_age_days):
        return None

    apply_url = (raw_job.get("apply_url") or "").strip()
    if not is_valid_direct_ats_url(apply_url):
        return None

    salary = parse_eur_salary(desc)
    mar_eval = evaluate_mar_2026(salary, thresholds)
    csol = tag_csol_occupation(title, raw_job.get("department") or "")

    slug_part = re.sub(r"[^a-z0-9]+", "-", f"{employer_meta['name']}-{raw_job.get('external_id') or title}".lower()).strip("-")
    return {
        "id": slug_part[:96],
        "title": title,
        "employer": employer_meta["name"],
        "dete_legal_names": employer_meta["dete_legal_names"],
        "dete_permits_2026": int(employer_meta["permits_2026"]),
        "dete_permits_2025": int(employer_meta["permits_2025"]),
        "dete_permits_2025_2026": int(employer_meta["permits_2025_2026"]),
        "dete_source_url": thresholds["sources"]["statistics_2026_url"],
        "county": loc_info["county"],
        "location_bucket": loc_info["filter_bucket"],
        "is_remote": bool(loc_info["is_remote"]),
        "location_raw": loc_info["raw_location"],
        "department": raw_job.get("department") or "",
        "ats": raw_job.get("ats") or employer_meta.get("ats") or "",
        "posted_date": posted.isoformat(),
        "age_days": (reference_date - posted).days,
        "apply_url": apply_url,
        "salary_text": salary["salary_text"] if salary else None,
        "annual_min_eur": salary["annual_min_eur"] if salary else None,
        "annual_max_eur": salary["annual_max_eur"] if salary else None,
        "is_ote": bool(salary["is_ote"]) if salary else False,
        "mar_2026": mar_eval,
        "csol_match": csol["csol_match"],
        "csol_category": csol["csol_category"],
        "csol_soc_group": csol["csol_soc_group"],
        "disclaimer": "Not legal advice. Verify eligibility on enterprise.gov.ie.",
    }


def filter_jobs(
    jobs: list[dict[str, Any]],
    *,
    county: str = "All Ireland",
    band_id: str | None = None,
    csol_only: bool = False,
    salary_only: bool = False,
    query: str = "",
) -> list[dict[str, Any]]:
    """Exact county/city filter (never leaks other counties), MAR band filter, CSOL filter, and text search."""
    q = (query or "").strip().lower()
    out: list[dict[str, Any]] = []
    for job in jobs:
        if county and county != "All Ireland":
            if county == "Remote Ireland":
                if not (job.get("county") == "Remote Ireland" or job.get("is_remote")):
                    continue
            else:
                if job.get("county") != county:
                    continue
        if csol_only and not job.get("csol_match"):
            continue
        if salary_only and job.get("annual_min_eur") is None:
            continue
        if band_id:
            status = (job.get("mar_2026") or {}).get("by_band", {}).get(band_id)
            if status not in ("pass", "range"):
                continue
        if q:
            hay = f"{job.get('title', '')} {job.get('employer', '')} {job.get('county', '')} {job.get('department', '')}".lower()
            if q not in hay:
                continue
        out.append(job)
    return out
