"""Core parsing, validation, hygiene, deliverability and ICP scoring for outboundops."""

from __future__ import annotations

import copy
import csv
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

REQUIRED_LEAD_COLUMNS = ("lead_id", "email", "company_domain", "industry", "employees", "title")
OPTIONAL_LEAD_COLUMNS = ("company_name", "revenue_band", "tech_stack")
REQUIRED_DOMAIN_COLUMNS = (
    "domain",
    "sent_30d",
    "bounced_30d",
    "complained_30d",
    "spf",
    "dkim",
    "dmarc",
    "warmup_days",
)
OPTIONAL_DOMAIN_COLUMNS = ("daily_cap",)

TRUE_VALUES = ("pass", "true", "yes", "1")
FALSE_VALUES = ("fail", "false", "no", "0")
AUTH_FIELDS = ("spf", "dkim", "dmarc")
ACTION_ORDER = ("scale", "ramp", "warmup", "fix_auth", "pause")
REASON_ORDER = (
    "invalid_email",
    "suppressed",
    "duplicate",
    "role_based",
    "free_provider",
    "disposable_domain",
    "domain_mismatch",
)

EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$")

ROLE_LOCAL_PARTS = frozenset(
    {
        "info",
        "sales",
        "support",
        "admin",
        "billing",
        "hello",
        "contact",
        "team",
        "marketing",
        "hr",
        "careers",
        "jobs",
        "office",
        "accounts",
        "finance",
        "noreply",
        "no-reply",
        "postmaster",
        "webmaster",
        "help",
        "service",
        "customerservice",
        "press",
        "media",
        "legal",
    }
)
FREE_EMAIL_DOMAINS = frozenset(
    {
        "gmail.com",
        "googlemail.com",
        "yahoo.com",
        "yahoo.co.uk",
        "outlook.com",
        "hotmail.com",
        "live.com",
        "icloud.com",
        "me.com",
        "aol.com",
        "gmx.com",
        "gmx.net",
        "proton.me",
        "protonmail.com",
        "mail.com",
        "yandex.com",
    }
)
GMAIL_DOMAINS = frozenset({"gmail.com", "googlemail.com"})
DISPOSABLE_DOMAINS = frozenset(
    {
        "mailinator.com",
        "guerrillamail.com",
        "10minutemail.com",
        "tempmail.com",
        "temp-mail.org",
        "yopmail.com",
        "throwawaymail.com",
        "sharklasers.com",
        "trashmail.com",
        "getnada.com",
        "dispostable.com",
        "fakeinbox.com",
        "maildrop.cc",
        "mintemail.com",
        "spam4.me",
        "mailnesia.com",
        "discard.email",
        "emailondeck.com",
    }
)

DEFAULT_CONFIG = {
    "target_industries": ["b2b saas", "logistics", "manufacturing", "professional services"],
    "employee_min": 50,
    "employee_max": 500,
    "target_revenue_bands": ["$1m-$10m", "$10m-$50m"],
    "target_tech": ["hubspot", "salesforce", "shopify", "netsuite", "stripe billing"],
    "senior_titles": ["ceo", "founder", "owner", "chief", "vp", "vice president", "head", "director"],
    "influencer_titles": ["manager", "lead", "revops", "operations"],
    "weights": {
        "industry": 25,
        "size": 20,
        "size_near": 10,
        "revenue": 15,
        "title": 20,
        "influencer_title": 10,
        "tech_per_match": 5,
        "tech_cap": 15,
    },
    "bands": {"a": 75, "b": 50, "c": 25},
    "daily_cap_default": 40,
}

LIST_CONFIG_KEYS = ("target_industries", "target_revenue_bands", "target_tech", "senior_titles", "influencer_titles")
INT_CONFIG_KEYS = ("employee_min", "employee_max", "daily_cap_default")
WEIGHT_KEYS = tuple(DEFAULT_CONFIG["weights"].keys())
BAND_KEYS = tuple(DEFAULT_CONFIG["bands"].keys())


class ValidationError(ValueError):
    """Raised when an input file or config does not match the outboundops schema."""

    def __init__(self, errors: List[str]):
        self.errors = errors
        super().__init__("; ".join(errors))


@dataclass(frozen=True)
class Lead:
    lead_id: str
    email: str
    company_domain: str
    industry: str
    employees: int
    title: str
    company_name: str = ""
    revenue_band: str = ""
    tech_stack: Tuple[str, ...] = ()
    row_number: int = 0


@dataclass(frozen=True)
class SendingDomain:
    domain: str
    sent_30d: int
    bounced_30d: int
    complained_30d: int
    spf: bool
    dkim: bool
    dmarc: bool
    warmup_days: int
    daily_cap: Optional[int] = None
    row_number: int = 0


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _merge_config(base: Dict[str, object], override: object, path: str = "") -> Dict[str, object]:
    if not isinstance(override, dict):
        raise ValidationError([f"config {path or 'root'}: expected an object"])
    unknown = sorted(set(override) - set(base))
    if unknown:
        raise ValidationError([f"config {path or 'root'}: unknown key(s): {', '.join(unknown)}"])
    merged = copy.deepcopy(base)
    for key, value in override.items():
        child_path = f"{path}.{key}" if path else key
        if isinstance(base[key], dict):
            if not isinstance(value, dict):
                raise ValidationError([f"config {child_path}: expected an object"])
            merged[key] = _merge_config(base[key], value, child_path)
        else:
            merged[key] = value
    return merged


def load_config(path: Optional[Path] = None) -> Dict[str, object]:
    config: Dict[str, object] = copy.deepcopy(DEFAULT_CONFIG)
    if path is not None:
        try:
            raw_text = path.read_text(encoding="utf-8")
        except OSError as exc:
            raise ValidationError([f"config: cannot read {path}: {exc}"]) from exc
        try:
            raw = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            raise ValidationError([f"config: invalid JSON in {path}: {exc}"]) from exc
        config = _merge_config(DEFAULT_CONFIG, raw)

    errors: List[str] = []
    for key in LIST_CONFIG_KEYS:
        value = config[key]
        if not isinstance(value, list) or not value or not all(isinstance(item, str) and item.strip() for item in value):
            errors.append(f"config {key}: expected a non-empty list of strings")
        else:
            config[key] = [item.strip().lower() for item in value]
    for key in INT_CONFIG_KEYS:
        value = config[key]
        if not _is_int(value) or value < (1 if key == "daily_cap_default" else 0):
            errors.append(f"config {key}: expected a non-negative whole number")
    if _is_int(config["employee_min"]) and _is_int(config["employee_max"]):
        if config["employee_min"] > config["employee_max"]:
            errors.append("config employee_min: must not exceed employee_max")
    for key in WEIGHT_KEYS:
        value = config["weights"][key]
        if not _is_int(value) or value < 0:
            errors.append(f"config weights.{key}: expected a whole number >= 0")
    for key in BAND_KEYS:
        value = config["bands"][key]
        if not _is_int(value) or value < 0:
            errors.append(f"config bands.{key}: expected a whole number >= 0")
    bands = config["bands"]
    if all(_is_int(bands[key]) for key in BAND_KEYS):
        if not (bands["a"] > bands["b"] > bands["c"]):
            errors.append("config bands: expected a > b > c")
    if errors:
        raise ValidationError(errors)
    return config


def is_valid_email(raw: str) -> bool:
    email = (raw or "").strip()
    if not email or len(email) > 254 or email.count("@") != 1:
        return False
    if not EMAIL_RE.match(email):
        return False
    local, domain = email.rsplit("@", 1)
    if not local or len(local) > 64 or local.startswith(".") or local.endswith(".") or ".." in local:
        return False
    labels = domain.split(".")
    if any(not label or len(label) > 63 or label.startswith("-") or label.endswith("-") for label in labels):
        return False
    return True


def normalize_email(raw: str) -> str:
    return (raw or "").strip().lower()


def canonical_email(raw: str) -> str:
    email = normalize_email(raw)
    if "@" not in email:
        return email
    local, domain = email.rsplit("@", 1)
    local = local.split("+", 1)[0]
    if domain in GMAIL_DOMAINS:
        local = local.replace(".", "")
    return f"{local}@{domain}"


def email_domain(raw: str) -> str:
    email = normalize_email(raw)
    return email.rsplit("@", 1)[1] if "@" in email else ""


def domain_matches(email_dom: str, company_domain: str) -> bool:
    company = normalize_email(company_domain).lstrip("@")
    if not company:
        return False
    return email_dom == company or email_dom.endswith("." + company)


def _split_tech(value: str) -> Tuple[str, ...]:
    seen: List[str] = []
    for item in re.split(r"[;|,]", value or ""):
        cleaned = item.strip().lower()
        if cleaned and cleaned not in seen:
            seen.append(cleaned)
    return tuple(seen)


def _parse_int(value: str, field: str, errors: List[str], *, minimum: int = 0) -> Optional[int]:
    try:
        number = int(value)
    except (TypeError, ValueError):
        errors.append(f"{field}: expected a whole number, got {value!r}")
        return None
    if number < minimum:
        errors.append(f"{field}: expected an integer >= {minimum}, got {value!r}")
        return None
    return number


def _parse_boolish(value: str, field: str, errors: List[str]) -> Optional[bool]:
    cleaned = (value or "").strip().lower()
    if cleaned in TRUE_VALUES:
        return True
    if cleaned in FALSE_VALUES:
        return False
    errors.append(f"{field}: expected pass/fail (or true/false), got {value!r}")
    return None


def _read_csv_rows(path: Path) -> Tuple[List[Dict[str, str]], List[str]]:
    try:
        handle = path.open(newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise ValidationError([f"file: cannot read {path}: {exc}"]) from exc
    with handle:
        reader = csv.DictReader(handle)
        headers = [h.strip() for h in (reader.fieldnames or [])]
        rows: List[Dict[str, str]] = []
        for raw in reader:
            row = {key.strip(): (value or "").strip() for key, value in raw.items() if key is not None}
            rows.append(row)
    return rows, headers


def read_leads(path: Path, *, strict_email: bool = True) -> List[Lead]:
    rows, headers = _read_csv_rows(path)
    missing = [c for c in REQUIRED_LEAD_COLUMNS if c not in headers]
    if missing:
        raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])

    errors: List[str] = []
    leads: List[Lead] = []
    seen_ids: Dict[str, int] = {}
    for line_no, row in enumerate(rows, start=2):
        errors_before = len(errors)
        prefix = f"row {line_no}"

        lead_id = row.get("lead_id", "")
        if not lead_id:
            errors.append(f"{prefix}: lead_id is empty")
        elif lead_id in seen_ids:
            errors.append(f"{prefix}: duplicate lead_id {lead_id!r} (first on row {seen_ids[lead_id]})")
        else:
            seen_ids[lead_id] = line_no

        email = row.get("email", "")
        if not email:
            errors.append(f"{prefix}: email is empty")
        elif strict_email and not is_valid_email(email):
            errors.append(f"{prefix}: email is not a valid address, got {email!r}")

        company_domain = normalize_email(row.get("company_domain", ""))
        if not company_domain:
            errors.append(f"{prefix}: company_domain is empty")
        industry = row.get("industry", "")
        if not industry:
            errors.append(f"{prefix}: industry is empty")
        title = row.get("title", "")
        if not title:
            errors.append(f"{prefix}: title is empty")

        employees = _parse_int(row.get("employees", ""), f"{prefix} employees", errors, minimum=0)

        if len(errors) > errors_before:
            continue
        leads.append(
            Lead(
                lead_id=lead_id,
                email=email,
                company_domain=company_domain,
                industry=industry,
                employees=employees if employees is not None else 0,
                title=title,
                company_name=row.get("company_name", ""),
                revenue_band=row.get("revenue_band", ""),
                tech_stack=_split_tech(row.get("tech_stack", "")),
                row_number=line_no,
            )
        )

    if errors:
        raise ValidationError(errors)
    return leads


def read_domains(path: Path) -> List[SendingDomain]:
    rows, headers = _read_csv_rows(path)
    missing = [c for c in REQUIRED_DOMAIN_COLUMNS if c not in headers]
    if missing:
        raise ValidationError([f"header: missing required column(s): {', '.join(missing)}"])

    errors: List[str] = []
    domains: List[SendingDomain] = []
    seen: Dict[str, int] = {}
    for line_no, row in enumerate(rows, start=2):
        errors_before = len(errors)
        prefix = f"row {line_no}"

        domain = normalize_email(row.get("domain", ""))
        if not domain:
            errors.append(f"{prefix}: domain is empty")
        elif domain in seen:
            errors.append(f"{prefix}: duplicate domain {domain!r} (first on row {seen[domain]})")
        else:
            seen[domain] = line_no

        sent = _parse_int(row.get("sent_30d", ""), f"{prefix} sent_30d", errors)
        bounced = _parse_int(row.get("bounced_30d", ""), f"{prefix} bounced_30d", errors)
        complained = _parse_int(row.get("complained_30d", ""), f"{prefix} complained_30d", errors)
        warmup = _parse_int(row.get("warmup_days", ""), f"{prefix} warmup_days", errors)
        if sent is not None and bounced is not None and bounced > sent:
            errors.append(f"{prefix}: bounced_30d cannot exceed sent_30d")
        if sent is not None and complained is not None and complained > sent:
            errors.append(f"{prefix}: complained_30d cannot exceed sent_30d")

        auth: Dict[str, Optional[bool]] = {}
        for field in AUTH_FIELDS:
            auth[field] = _parse_boolish(row.get(field, ""), f"{prefix} {field}", errors)

        daily_cap: Optional[int] = None
        if row.get("daily_cap", "") != "":
            daily_cap = _parse_int(row.get("daily_cap", ""), f"{prefix} daily_cap", errors, minimum=1)

        if len(errors) > errors_before:
            continue
        domains.append(
            SendingDomain(
                domain=domain,
                sent_30d=sent if sent is not None else 0,
                bounced_30d=bounced if bounced is not None else 0,
                complained_30d=complained if complained is not None else 0,
                spf=bool(auth["spf"]),
                dkim=bool(auth["dkim"]),
                dmarc=bool(auth["dmarc"]),
                warmup_days=warmup if warmup is not None else 0,
                daily_cap=daily_cap,
                row_number=line_no,
            )
        )

    if errors:
        raise ValidationError(errors)
    return domains


def read_suppressions(path: Path) -> Dict[str, set]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ValidationError([f"file: cannot read {path}: {exc}"]) from exc
    emails = set()
    domains = set()
    for raw_line in text.splitlines():
        entry = raw_line.strip()
        if not entry or entry.startswith("#"):
            continue
        entry = entry.lower()
        if entry.startswith("@"):
            domain = entry[1:].lstrip("*.")
            if domain:
                domains.add(domain)
        elif "@" in entry:
            emails.add(canonical_email(entry))
        else:
            domain = entry.lstrip("*.")
            if domain:
                domains.add(domain)
    return {"emails": emails, "domains": domains}


def lead_to_dict(lead: Lead) -> Dict[str, object]:
    return {
        "lead_id": lead.lead_id,
        "company_name": lead.company_name,
        "email": lead.email,
        "company_domain": lead.company_domain,
        "industry": lead.industry,
        "employees": lead.employees,
        "title": lead.title,
        "revenue_band": lead.revenue_band,
        "tech_stack": "; ".join(lead.tech_stack),
    }


def clean_leads(leads: Sequence[Lead], suppressions: Optional[Dict[str, set]] = None) -> Dict[str, object]:
    suppressions = suppressions or {"emails": set(), "domains": set()}
    clean: List[Dict[str, object]] = []
    suppressed: List[Dict[str, object]] = []
    counts = {reason: 0 for reason in REASON_ORDER}
    seen_canonical = set()

    for lead in leads:
        reasons: List[str] = []
        email = normalize_email(lead.email)
        if not is_valid_email(email):
            reasons.append("invalid_email")
            row = lead_to_dict(lead)
            row["reasons"] = reasons
            suppressed.append(row)
            counts["invalid_email"] += 1
            continue

        local, domain = email.rsplit("@", 1)
        canonical = canonical_email(email)
        if canonical in suppressions["emails"] or any(
            domain == blocked or domain.endswith("." + blocked)
            for blocked in suppressions["domains"]
        ):
            reasons.append("suppressed")
        if canonical in seen_canonical:
            reasons.append("duplicate")
        else:
            seen_canonical.add(canonical)
        if local.split("+", 1)[0] in ROLE_LOCAL_PARTS:
            reasons.append("role_based")
        if domain in FREE_EMAIL_DOMAINS:
            reasons.append("free_provider")
        if domain in DISPOSABLE_DOMAINS:
            reasons.append("disposable_domain")
        if lead.company_domain and not domain_matches(domain, lead.company_domain):
            reasons.append("domain_mismatch")

        if reasons:
            row = lead_to_dict(lead)
            row["reasons"] = reasons
            suppressed.append(row)
            for reason in reasons:
                counts[reason] += 1
        else:
            row = lead_to_dict(lead)
            row["canonical_email"] = canonical
            row["reasons"] = []
            clean.append(row)

    return {
        "summary": {
            "total": len(leads),
            "clean": len(clean),
            "suppressed": len(suppressed),
        },
        "by_reason": counts,
        "clean": clean,
        "suppressed": suppressed,
    }


def _title_matches(title_lower: str, keywords: Sequence[str]) -> List[str]:
    hits = []
    for keyword in keywords:
        pattern = r"(?<![a-z0-9])" + re.escape(keyword.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, title_lower):
            hits.append(keyword.lower())
    return hits


def score_lead(lead: Lead, config: Dict[str, object]) -> Dict[str, object]:
    weights = config["weights"]
    signals: List[Dict[str, object]] = []

    def add(reason: str, points: int, detail: str = "") -> None:
        if points > 0:
            signal: Dict[str, object] = {"reason": reason, "points": points}
            if detail:
                signal["detail"] = detail
            signals.append(signal)

    industry = lead.industry.strip().lower()
    if industry in config["target_industries"]:
        add("target_industry", weights["industry"], industry)

    employee_min = config["employee_min"]
    employee_max = config["employee_max"]
    if employee_min <= lead.employees <= employee_max:
        add("employee_band", weights["size"], f"{lead.employees} employees")
    elif employee_min * 0.5 <= lead.employees <= employee_max * 2:
        add("employee_near_band", weights["size_near"], f"{lead.employees} employees")

    revenue = lead.revenue_band.strip().lower()
    if revenue and revenue in config["target_revenue_bands"]:
        add("target_revenue", weights["revenue"], revenue)

    title_lower = lead.title.strip().lower()
    senior_hits = _title_matches(title_lower, config["senior_titles"])
    if senior_hits:
        add("senior_title", weights["title"], senior_hits[0])
    else:
        influencer_hits = _title_matches(title_lower, config["influencer_titles"])
        if influencer_hits:
            add("influencer_title", weights["influencer_title"], influencer_hits[0])

    target_tech = set(config["target_tech"])
    tech_hits = sorted({item for item in lead.tech_stack if item in target_tech})
    if tech_hits:
        tech_points = min(weights["tech_cap"], weights["tech_per_match"] * len(tech_hits))
        add("tech_stack", tech_points, ", ".join(tech_hits))

    score = min(100, sum(int(signal["points"]) for signal in signals))
    bands = config["bands"]
    if score >= bands["a"]:
        tier = "A"
    elif score >= bands["b"]:
        tier = "B"
    elif score >= bands["c"]:
        tier = "C"
    else:
        tier = "D"

    row = lead_to_dict(lead)
    row["icp_score"] = score
    row["icp_tier"] = tier
    row["signals"] = signals
    return row


def score_leads(leads: Sequence[Lead], config: Dict[str, object]) -> List[Dict[str, object]]:
    rows = [score_lead(lead, config) for lead in leads]
    rows.sort(key=lambda row: (-int(row["icp_score"]), str(row["lead_id"])))
    return rows


def icp_report(
    leads: Sequence[Lead],
    config: Dict[str, object],
    *,
    suppressions: Optional[Dict[str, set]] = None,
) -> Dict[str, object]:
    hygiene = clean_leads(leads, suppressions)
    by_id = {lead.lead_id: lead for lead in leads}
    clean_objects = [by_id[row["lead_id"]] for row in hygiene["clean"]]
    scored = score_leads(clean_objects, config)
    tier_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    for row in scored:
        tier_counts[str(row["icp_tier"])] += 1
    return {
        "summary": {
            "total_leads": hygiene["summary"]["total"],
            "clean_leads": hygiene["summary"]["clean"],
            "hygiene_suppressed": hygiene["summary"]["suppressed"],
            "tier_counts": tier_counts,
        },
        "leads": scored,
    }


def analyze_domains(domains: Sequence[SendingDomain], config: Dict[str, object]) -> List[Dict[str, object]]:
    results: List[Dict[str, object]] = []
    for item in domains:
        bounce_raw = item.bounced_30d / item.sent_30d * 100 if item.sent_30d > 0 else 0.0
        complaint_raw = item.complained_30d / item.sent_30d * 100 if item.sent_30d > 0 else 0.0
        bounce_rate = round(bounce_raw, 2)
        complaint_rate = round(complaint_raw, 2)
        failed_auth = [field for field in AUTH_FIELDS if not getattr(item, field)]

        score = 100 - 15 * len(failed_auth)
        for threshold, penalty in ((5.0, 40), (2.0, 25), (1.0, 10)):
            if bounce_raw >= threshold:
                score -= penalty
                break
        for threshold, penalty in ((0.5, 35), (0.3, 25), (0.1, 10)):
            if complaint_raw >= threshold:
                score -= penalty
                break
        for threshold, penalty in ((7, 20), (14, 10), (21, 5)):
            if item.warmup_days < threshold:
                score -= penalty
                break
        score = max(0, min(100, int(score)))

        base_cap = item.daily_cap if item.daily_cap is not None else int(config["daily_cap_default"])
        if failed_auth:
            action = "fix_auth"
            daily_cap = 0
            next_step = "Fix SPF, DKIM and DMARC authentication before sending."
        elif bounce_raw >= 5.0 or complaint_raw >= 0.3:
            action = "pause"
            daily_cap = 0
            next_step = "Pause this domain and investigate the bounce or complaint spike."
        elif item.warmup_days < 14:
            action = "warmup"
            daily_cap = min(base_cap, 10)
            next_step = "Keep volume low until warmup reaches 14 days."
        elif item.warmup_days < 21 or score < 70:
            action = "ramp"
            daily_cap = min(base_cap, 20)
            next_step = "Ramp volume gradually and recheck rates after 7 days."
        else:
            action = "scale"
            daily_cap = base_cap
            next_step = "Send at the configured daily cap."

        results.append(
            {
                "domain": item.domain,
                "sent_30d": item.sent_30d,
                "bounced_30d": item.bounced_30d,
                "complained_30d": item.complained_30d,
                "bounce_rate_pct": bounce_rate,
                "complaint_rate_pct": complaint_rate,
                "spf": item.spf,
                "dkim": item.dkim,
                "dmarc": item.dmarc,
                "failed_auth": failed_auth,
                "warmup_days": item.warmup_days,
                "health_score": score,
                "action": action,
                "daily_cap": daily_cap,
                "next_step": next_step,
            }
        )
    results.sort(key=lambda row: (-int(row["health_score"]), str(row["domain"])))
    return results


def deliverability_report(domains: Sequence[SendingDomain], config: Dict[str, object]) -> Dict[str, object]:
    rows = analyze_domains(domains, config)
    actions = {action: 0 for action in ACTION_ORDER}
    for row in rows:
        actions[row["action"]] += 1
    return {
        "summary": {
            "domains": len(rows),
            "active_domains": sum(1 for row in rows if row["daily_cap"] > 0),
            "blocked_domains": sum(1 for row in rows if row["daily_cap"] == 0),
            "daily_capacity": sum(int(row["daily_cap"]) for row in rows),
            "total_sent_30d": sum(int(row["sent_30d"]) for row in rows),
            "actions": actions,
        },
        "domains": rows,
    }


def build_plan(
    leads: Sequence[Lead],
    domains: Sequence[SendingDomain],
    as_of: date,
    config: Dict[str, object],
    *,
    suppressions: Optional[Dict[str, set]] = None,
    days: int = 5,
    min_tier: str = "C",
) -> Dict[str, object]:
    if not _is_int(days) or days < 1:
        raise ValidationError(["--days: expected a whole number >= 1"])
    tier_order = {"A": 0, "B": 1, "C": 2, "D": 3}
    if min_tier not in tier_order:
        raise ValidationError(["--min-tier: expected one of A, B, C, D"])

    hygiene = clean_leads(leads, suppressions)
    domain_rows = analyze_domains(domains, config)
    by_id = {lead.lead_id: lead for lead in leads}
    clean_objects = [by_id[row["lead_id"]] for row in hygiene["clean"]]
    scored = score_leads(clean_objects, config)

    eligible: List[Dict[str, object]] = []
    below_floor: List[Dict[str, object]] = []
    tier_counts = {"A": 0, "B": 0, "C": 0, "D": 0}
    for row in scored:
        tier = str(row["icp_tier"])
        tier_counts[tier] += 1
        if tier_order[tier] <= tier_order[min_tier]:
            eligible.append(row)
        else:
            below_floor.append(
                {
                    "lead_id": row["lead_id"],
                    "email": row["email"],
                    "icp_score": row["icp_score"],
                    "icp_tier": tier,
                }
            )

    sending = [row for row in domain_rows if row["daily_cap"] > 0]
    queue: List[Dict[str, object]] = []
    index = 0
    for day in range(1, days + 1):
        remaining = {row["domain"]: int(row["daily_cap"]) for row in sending}
        while index < len(eligible) and any(value > 0 for value in remaining.values()):
            for domain_row in sending:
                if index >= len(eligible):
                    break
                domain = str(domain_row["domain"])
                if remaining[domain] <= 0:
                    continue
                row = eligible[index]
                index += 1
                queue.append(
                    {
                        "lead_id": row["lead_id"],
                        "email": row["email"],
                        "company_domain": row["company_domain"],
                        "icp_score": row["icp_score"],
                        "icp_tier": row["icp_tier"],
                        "assigned_domain": domain,
                        "day": day,
                    }
                )
                remaining[domain] -= 1

    unassigned = [
        {
            "lead_id": row["lead_id"],
            "email": row["email"],
            "icp_score": row["icp_score"],
            "icp_tier": row["icp_tier"],
        }
        for row in eligible[index:]
    ]
    daily_capacity = sum(int(row["daily_cap"]) for row in sending)

    return {
        "as_of": as_of.isoformat(),
        "days": days,
        "min_tier": min_tier,
        "summary": {
            "total_leads": hygiene["summary"]["total"],
            "clean_leads": hygiene["summary"]["clean"],
            "hygiene_suppressed": hygiene["summary"]["suppressed"],
            "below_icp_floor": len(below_floor),
            "eligible_leads": len(eligible),
            "queued_leads": len(queue),
            "unassigned_capacity": len(unassigned),
            "daily_capacity": daily_capacity,
            "total_capacity": daily_capacity * days,
            "tier_counts": tier_counts,
        },
        "domains": [
            {
                "domain": row["domain"],
                "health_score": row["health_score"],
                "action": row["action"],
                "daily_cap": row["daily_cap"],
            }
            for row in domain_rows
        ],
        "queue": queue,
        "skipped": {
            "hygiene": [
                {"lead_id": row["lead_id"], "email": row["email"], "reasons": row["reasons"]}
                for row in hygiene["suppressed"]
            ],
            "below_icp_floor": below_floor,
            "unassigned_capacity": unassigned,
        },
    }
