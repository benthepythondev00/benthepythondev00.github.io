#!/usr/bin/env python3
"""B2B lead enrichment ops starter: local CLI and read-only JSON API.

Zero third-party dependencies. Normalizes company domains, deduplicates account
rows, scores enrichment completeness, plans a BYO-provider waterfall under a
budget and merges enrichment results without clobbering existing fields.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import threading
import urllib.parse
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

VERSION = "1.0.0"
ASSET_ROOT = Path(__file__).resolve().parent
DEFAULT_WATERFALL = ASSET_ROOT / "templates" / "waterfall.json"

REQUIRED_COLUMNS = ("account_id", "company_name", "company_domain")
OPTIONAL_COLUMNS = ("contact_email", "industry", "employee_band", "tech_stack_signal", "crm_id", "updated_at")
ENRICHMENT_FIELDS = ("contact_email", "industry", "employee_band", "tech_stack_signal", "crm_id")
FIELD_WEIGHTS = {
    "contact_email": 30,
    "industry": 20,
    "employee_band": 20,
    "tech_stack_signal": 15,
    "crm_id": 15,
}
EMPLOYEE_BANDS = ("1-10", "11-50", "51-200", "201-500", "501-1000", "1000+")
STATUSES = ("VERIFIED", "NEEDS_REVIEW", "INCOMPLETE")
PRIORITY_ACTIONS = {
    "contact_email": "Find and verify a work email",
    "industry": "Classify the company industry",
    "employee_band": "Fill the employee headcount band",
    "tech_stack_signal": "Detect the technology stack",
    "crm_id": "Link the account in your CRM",
}
AUDIT_COLUMNS = [
    "account_id",
    "company_name",
    "company_domain",
    "canonical_domain",
    "contact_email",
    "industry",
    "employee_band",
    "tech_stack_signal",
    "crm_id",
    "updated_at",
    "completeness_score",
    "enrichment_status",
    "missing_fields",
    "priority_action",
    "enrichment_source",
    "confidence_score",
    "last_synced",
]
PROVENANCE_COLUMNS = ("enrichment_source", "confidence_score", "last_synced")
COMPUTED_COLUMNS = ("canonical_domain", "completeness_score", "enrichment_status", "missing_fields", "priority_action")
KNOWN_COLUMNS = set(REQUIRED_COLUMNS) | set(OPTIONAL_COLUMNS) | set(COMPUTED_COLUMNS) | set(PROVENANCE_COLUMNS)
PLAN_CSV_COLUMNS = [
    "account_id",
    "canonical_domain",
    "enrichment_status",
    "missing_fields",
    "providers",
    "fields_covered",
    "unresolved_fields",
    "lookups",
    "estimated_cost_usd",
    "budget_status",
]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
DOMAIN_RE = re.compile(
    r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+$"
)


class LeadOpsError(ValueError):
    """Validation error with one or more readable messages."""

    def __init__(self, errors: Sequence[str]):
        self.errors = [str(e) for e in errors]
        super().__init__("\n".join(self.errors))


def _as_of(value: Optional[str]) -> date:
    if value is None or value == "":
        return date.today()
    if not DATE_RE.match(str(value)):
        raise LeadOpsError([f"--as-of: expected YYYY-MM-DD, got {value!r}"])
    try:
        return date.fromisoformat(str(value))
    except ValueError as exc:
        raise LeadOpsError([f"--as-of: invalid date {value!r}"]) from exc


def normalize_domain(raw) -> str:
    """Turn a domain or URL into a lowercase host without scheme, path or leading www."""
    text = str(raw if raw is not None else "").strip()
    if not text:
        raise ValueError("company_domain is required")
    candidate = text if "://" in text else "http://" + text
    try:
        parsed = urllib.parse.urlparse(candidate)
        host = parsed.hostname
    except ValueError:
        host = None
    host = (host or "").strip().lower().rstrip(".")
    if host.startswith("www."):
        host = host[4:]
    if not host or not DOMAIN_RE.match(host):
        raise ValueError(f"company_domain is not a valid domain: {text!r}")
    return host


def normalize_email(raw) -> str:
    text = str(raw if raw is not None else "").strip()
    if not text:
        return ""
    if not EMAIL_RE.match(text):
        raise ValueError(f"contact_email is not a valid email: {text!r}")
    return text.lower()


def normalize_tech_stack(raw) -> str:
    text = str(raw if raw is not None else "").strip()
    if not text:
        return ""
    seen = set()
    tokens = []
    for part in re.split(r"[;|]", text):
        token = " ".join(part.split())
        if not token:
            continue
        key = token.lower()
        if key in seen:
            continue
        seen.add(key)
        tokens.append(token)
    tokens.sort(key=lambda item: item.lower())
    return "; ".join(tokens)


def _parse_updated_at(raw, line: int) -> str:
    text = str(raw if raw is not None else "").strip()
    if not text:
        return ""
    if not DATE_RE.match(text):
        raise ValueError(f"line {line}: updated_at must be YYYY-MM-DD")
    try:
        date.fromisoformat(text)
    except ValueError:
        raise ValueError(f"line {line}: updated_at must be a valid date") from None
    return text


def _parse_confidence(raw, line: int) -> float:
    text = str(raw if raw is not None else "").strip()
    if text == "":
        return 1.0
    try:
        value = float(text)
    except ValueError:
        raise ValueError(f"line {line}: confidence_score must be a number from 0 to 1") from None
    if value != value or value < 0 or value > 1:
        raise ValueError(f"line {line}: confidence_score must be between 0 and 1")
    return value


def _apply_metrics(row: dict) -> dict:
    missing = []
    score = 0
    for field in ENRICHMENT_FIELDS:
        value = str(row.get(field) or "").strip()
        if value:
            score += FIELD_WEIGHTS[field]
        else:
            missing.append(field)
    row["completeness_score"] = score
    if score == 100:
        row["enrichment_status"] = "VERIFIED"
    elif score >= 50:
        row["enrichment_status"] = "NEEDS_REVIEW"
    else:
        row["enrichment_status"] = "INCOMPLETE"
    row["missing_fields"] = missing
    row["priority_action"] = PRIORITY_ACTIONS[missing[0]] if missing else "Ready for CRM sync"
    return row


def _clean_row(raw: dict, line: int) -> dict:
    errors = []
    values = {}
    for col in REQUIRED_COLUMNS:
        text = " ".join(str(raw.get(col) or "").split())
        if not text:
            errors.append(f"line {line}: {col} is required")
        values[col] = text
    try:
        values["canonical_domain"] = normalize_domain(raw.get("company_domain"))
    except ValueError as exc:
        errors.append(f"line {line}: {exc}")
        values["canonical_domain"] = ""

    for col in ("contact_email", "industry", "employee_band", "tech_stack_signal", "crm_id", "updated_at"):
        values[col] = str(raw.get(col) or "").strip()

    if values["contact_email"]:
        try:
            values["contact_email"] = normalize_email(values["contact_email"])
        except ValueError as exc:
            errors.append(f"line {line}: {exc}")
    if values["employee_band"]:
        if values["employee_band"] not in EMPLOYEE_BANDS:
            errors.append(
                f"line {line}: employee_band must be one of {', '.join(EMPLOYEE_BANDS)}"
            )
    if values["tech_stack_signal"]:
        values["tech_stack_signal"] = normalize_tech_stack(values["tech_stack_signal"])
    try:
        values["updated_at"] = _parse_updated_at(values["updated_at"], line)
    except ValueError as exc:
        errors.append(str(exc))

    values["enrichment_source"] = str(raw.get("enrichment_source") or "").strip()
    values["confidence_score"] = str(raw.get("confidence_score") or "").strip()
    if values["confidence_score"]:
        try:
            _parse_confidence(values["confidence_score"], line)
        except ValueError as exc:
            errors.append(str(exc))
    values["last_synced"] = str(raw.get("last_synced") or "").strip()
    if values["last_synced"]:
        if not DATE_RE.match(values["last_synced"]):
            errors.append(f"line {line}: last_synced must be YYYY-MM-DD")
        else:
            try:
                date.fromisoformat(values["last_synced"])
            except ValueError:
                errors.append(f"line {line}: last_synced must be a valid date")

    if errors:
        raise LeadOpsError(errors)
    extras = {}
    for key, value in raw.items():
        if key not in KNOWN_COLUMNS:
            extras[key] = "" if value is None else str(value)
    values["_extras"] = extras
    values["_line"] = line
    _apply_metrics(values)
    values["_score"] = values["completeness_score"]
    return values


def _read_csv_rows(path: Path, label: str) -> Tuple[List[dict], List[str]]:
    try:
        handle = open(path, newline="", encoding="utf-8-sig")
    except OSError as exc:
        raise LeadOpsError([f"{label}: cannot read {path}: {exc}"]) from exc
    with handle:
        reader = csv.DictReader(handle)
        headers = list(reader.fieldnames or [])
        rows = []
        for raw in reader:
            if raw is None or all(str(v or "").strip() == "" for v in raw.values()):
                continue
            rows.append({"_raw": raw, "_line": reader.line_num})
        return rows, headers


def load_accounts(path: Path | str) -> Tuple[List[dict], dict, List[str]]:
    path = Path(path)
    raw_rows, headers = _read_csv_rows(path, "accounts")
    errors = []
    missing = [col for col in REQUIRED_COLUMNS if col not in headers]
    if missing:
        raise LeadOpsError([f"header: missing required columns: {', '.join(missing)}"])
    if not raw_rows:
        raise LeadOpsError(["accounts: no data rows found"])

    extra_columns: List[str] = []
    for header in headers:
        if header not in KNOWN_COLUMNS and header not in extra_columns:
            extra_columns.append(header)

    parsed = []
    seen_ids: Dict[str, int] = {}
    for item in raw_rows:
        line = item["_line"]
        try:
            row = _clean_row(item["_raw"], line)
        except LeadOpsError as exc:
            errors.extend(exc.errors)
            continue
        account_id = row["account_id"]
        if account_id in seen_ids:
            errors.append(
                f"line {line}: duplicate account_id {account_id!r} (first seen on line {seen_ids[account_id]})"
            )
            continue
        seen_ids[account_id] = line
        row["_line"] = line
        parsed.append(row)

    if errors:
        raise LeadOpsError(errors)

    groups: Dict[str, List[dict]] = {}
    for row in parsed:
        groups.setdefault(row["canonical_domain"], []).append(row)

    kept: List[dict] = []
    duplicates_removed = 0
    for domain, group in groups.items():
        if len(group) == 1:
            kept.append(group[0])
            continue
        # Stable selection: richest row first, then latest updated_at, then smallest account_id.
        ordered = sorted(group, key=lambda item: item["account_id"])
        ordered.sort(key=lambda item: (item["_score"], item["updated_at"] or ""), reverse=True)
        primary = ordered[0]
        for other in group:
            if other is primary:
                continue
            duplicates_removed += 1
            for field in ENRICHMENT_FIELDS:
                if not primary.get(field) and other.get(field):
                    primary[field] = other[field]
            for key, value in other.get("_extras", {}).items():
                if not primary["_extras"].get(key) and value:
                    primary["_extras"][key] = value
            if not primary.get("enrichment_source") and other.get("enrichment_source"):
                primary["enrichment_source"] = other["enrichment_source"]
            if not primary.get("confidence_score") and other.get("confidence_score"):
                primary["confidence_score"] = other["confidence_score"]
            if not primary.get("last_synced") and other.get("last_synced"):
                primary["last_synced"] = other["last_synced"]
            if not primary.get("updated_at") and other.get("updated_at"):
                primary["updated_at"] = other["updated_at"]
        _apply_metrics(primary)
        primary.pop("_score", None)
        kept.append(primary)

    kept.sort(key=lambda item: item["_line"])
    for row in kept:
        row.pop("_score", None)

    summary = build_summary(kept, input_rows=len(raw_rows), duplicates_removed=duplicates_removed)
    return kept, summary, extra_columns


def build_summary(rows: Sequence[dict], *, input_rows: int, duplicates_removed: int) -> dict:
    status_counts = {status: 0 for status in STATUSES}
    missing_counts = {field: 0 for field in ENRICHMENT_FIELDS}
    total_score = 0
    for row in rows:
        status_counts[row["enrichment_status"]] += 1
        total_score += int(row["completeness_score"])
        for field in row["missing_fields"]:
            missing_counts[field] += 1
    average = round(total_score / len(rows), 1) if rows else 0.0
    return {
        "input_rows": input_rows,
        "accounts": len(rows),
        "duplicates_removed": duplicates_removed,
        "average_completeness": average,
        "status_counts": status_counts,
        "missing_field_counts": missing_counts,
        "ready_for_crm": status_counts["VERIFIED"],
    }


def account_json(row: dict) -> dict:
    out = {
        "account_id": row["account_id"],
        "company_name": row["company_name"],
        "company_domain": row["company_domain"],
        "canonical_domain": row["canonical_domain"],
        "contact_email": row["contact_email"],
        "industry": row["industry"],
        "employee_band": row["employee_band"],
        "tech_stack_signal": row["tech_stack_signal"],
        "crm_id": row["crm_id"],
        "updated_at": row["updated_at"],
        "completeness_score": int(row["completeness_score"]),
        "enrichment_status": row["enrichment_status"],
        "missing_fields": list(row["missing_fields"]),
        "priority_action": row["priority_action"],
        "enrichment_source": row.get("enrichment_source", ""),
        "confidence_score": float(row["confidence_score"]) if row.get("confidence_score") else None,
        "last_synced": row.get("last_synced", ""),
    }
    for key, value in (row.get("_extras") or {}).items():
        if key not in out:
            out[key] = value
    return out


def audit_json(rows: Sequence[dict], summary: dict) -> dict:
    return {"summary": summary, "accounts": [account_json(row) for row in rows]}


def _csv_value(row: dict, column: str):
    if column == "missing_fields":
        return ",".join(row["missing_fields"])
    if column == "completeness_score":
        return int(row["completeness_score"])
    if column == "confidence_score":
        value = row.get("confidence_score", "")
        return value
    return row.get(column, "")


def write_accounts_csv(path: Path | str, rows: Sequence[dict], extra_columns: Sequence[str] = ()) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    columns = list(AUDIT_COLUMNS) + [c for c in extra_columns if c not in AUDIT_COLUMNS]
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            out = {col: _csv_value(row, col) for col in AUDIT_COLUMNS}
            for col in columns:
                if col not in out:
                    out[col] = (row.get("_extras") or {}).get(col, "")
            writer.writerow(out)


def audit_markdown(rows: Sequence[dict], summary: dict) -> str:
    lines = [
        "# B2B Lead Enrichment Ops audit",
        "",
        f"- Input rows: {summary['input_rows']}",
        f"- Unique accounts: {summary['accounts']}",
        f"- Duplicates merged: {summary['duplicates_removed']}",
        f"- Average completeness: {summary['average_completeness']:.1f} / 100",
        (
            "- Status counts: "
            + ", ".join(f"{status} {summary['status_counts'][status]}" for status in STATUSES)
        ),
        f"- Ready for CRM sync: {summary['ready_for_crm']}",
        "",
        "## Missing fields",
        "",
        "| Field | Accounts missing |",
        "| --- | --- |",
    ]
    for field in ENRICHMENT_FIELDS:
        lines.append(f"| {field} | {summary['missing_field_counts'][field]} |")
    lines.extend(
        [
            "",
            "## Accounts",
            "",
            "| Account | Canonical domain | Score | Status | Missing fields | Priority action |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for row in rows:
        missing = ", ".join(row["missing_fields"]) if row["missing_fields"] else "none"
        lines.append(
            f"| {row['account_id']} | {row['canonical_domain']} | {row['completeness_score']} | "
            f"{row['enrichment_status']} | {missing} | {row['priority_action']} |"
        )
    lines.append("")
    return "\n".join(lines)


def json_text(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def _decimal(value, label: str) -> Decimal:
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label} must be a number") from None
    if not number.is_finite() or number < 0:
        raise ValueError(f"{label} must be a non-negative number")
    return number


def load_waterfall_config(path: Optional[Path | str] = None) -> dict:
    config_path = Path(path) if path else DEFAULT_WATERFALL
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise LeadOpsError([f"config: cannot read {config_path}: {exc}"]) from exc
    except json.JSONDecodeError as exc:
        raise LeadOpsError([f"config: invalid JSON: {exc}"]) from exc
    if not isinstance(raw, dict):
        raise LeadOpsError(["config: expected a JSON object"])
    errors = []
    unknown = sorted(set(raw) - {"budget_usd", "providers"})
    if unknown:
        errors.append(f"config: unknown keys: {', '.join(unknown)}")
    budget = Decimal("0")
    if "budget_usd" in raw:
        try:
            budget = _decimal(raw["budget_usd"], "config budget_usd")
        except ValueError as exc:
            errors.append(str(exc))
    provider_rows = raw.get("providers")
    providers = []
    if not isinstance(provider_rows, list) or not provider_rows:
        errors.append("config: providers must be a non-empty list")
    else:
        names = set()
        for index, item in enumerate(provider_rows, start=1):
            prefix = f"config provider {index}"
            if not isinstance(item, dict):
                errors.append(f"{prefix}: expected an object")
                continue
            unknown_p = sorted(set(item) - {"name", "fields", "cost_per_call", "priority", "requires"})
            if unknown_p:
                errors.append(f"{prefix}: unknown keys: {', '.join(unknown_p)}")
            name = str(item.get("name") or "").strip()
            if not name:
                errors.append(f"{prefix}: name is required")
            elif name in names:
                errors.append(f"{prefix}: duplicate provider name {name!r}")
            names.add(name)

            fields = item.get("fields")
            clean_fields = []
            if not isinstance(fields, list) or not fields:
                errors.append(f"{prefix}: fields must be a non-empty list")
            else:
                for field in fields:
                    if field not in ENRICHMENT_FIELDS:
                        errors.append(f"{prefix}: unknown field {field!r}")
                    elif field not in clean_fields:
                        clean_fields.append(field)
                if not clean_fields and not any(field not in ENRICHMENT_FIELDS for field in fields):
                    errors.append(f"{prefix}: fields must list at least one enrichment field")

            cost = Decimal("0")
            try:
                cost = _decimal(item.get("cost_per_call", 0), f"{prefix} cost_per_call")
            except ValueError as exc:
                errors.append(str(exc))

            priority_raw = item.get("priority", index)
            try:
                priority = Decimal(str(priority_raw))
                if not priority.is_finite():
                    raise InvalidOperation
            except (InvalidOperation, ValueError, TypeError):
                errors.append(f"{prefix}: priority must be a number")
                priority = Decimal(index)

            requires = item.get("requires", ["company_domain"])
            clean_requires = []
            allowed_requires = {"company_domain", "company_name", *ENRICHMENT_FIELDS}
            if not isinstance(requires, list) or not requires:
                errors.append(f"{prefix}: requires must be a non-empty list")
            else:
                for req in requires:
                    if req not in allowed_requires:
                        errors.append(f"{prefix}: unknown requires value {req!r}")
                    elif req not in clean_requires:
                        clean_requires.append(req)

            providers.append(
                {
                    "name": name,
                    "fields": clean_fields,
                    "cost": cost,
                    "priority": priority,
                    "requires": clean_requires,
                }
            )
    if errors:
        raise LeadOpsError(errors)
    return {"budget_usd": budget, "providers": providers}


def _config_json(config: dict) -> dict:
    return {
        "budget_usd": float(config["budget_usd"]),
        "providers": [
            {
                "name": p["name"],
                "fields": list(p["fields"]),
                "cost_per_call": float(p["cost"]),
                "priority": int(p["priority"]) if p["priority"] == int(p["priority"]) else float(p["priority"]),
                "requires": list(p["requires"]),
            }
            for p in config["providers"]
        ],
    }


def _requirements_met(provider: dict, account: dict) -> bool:
    for req in provider["requires"]:
        if req == "company_domain":
            if not account.get("canonical_domain"):
                return False
        elif req == "company_name":
            if not account.get("company_name"):
                return False
        elif not account.get(req):
            return False
    return True


def _money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def plan_waterfall(
    rows: Sequence[dict],
    config: dict,
    *,
    budget_override: Optional[Decimal] = None,
) -> dict:
    budget = budget_override if budget_override is not None else config["budget_usd"]
    if budget < 0:
        raise LeadOpsError(["budget must be a non-negative number"])
    providers = sorted(config["providers"], key=lambda p: (p["priority"], p["cost"], p["name"]))
    spent = Decimal("0")
    plans = []
    total_lookups = 0
    complete_accounts = 0
    accounts_planned = 0
    budget_capped_accounts = 0
    gaps_before = 0

    for row in rows:
        missing_before = list(row["missing_fields"])
        gaps_before += len(missing_before)
        still = list(missing_before)
        providers_used: List[str] = []
        fields_covered: List[str] = []
        lookups = 0
        cost = Decimal("0")
        budget_capped = False
        if not missing_before:
            complete_accounts += 1
        for provider in providers:
            if not still:
                break
            if not _requirements_met(provider, row):
                continue
            targets = [field for field in provider["fields"] if field in still]
            if not targets:
                continue
            price = provider["cost"]
            if price > 0 and spent + price > budget:
                budget_capped = True
                continue
            spent += price
            cost += price
            lookups += 1
            providers_used.append(provider["name"])
            for field in targets:
                if field not in fields_covered:
                    fields_covered.append(field)
            still = [field for field in still if field not in targets]
        unresolved = [field for field in missing_before if field not in fields_covered]
        if not missing_before:
            status = "COMPLETE"
        elif not providers_used:
            status = "BUDGET_CAPPED" if budget_capped else "UNRESOLVED"
        elif unresolved:
            status = "PARTIAL"
        else:
            status = "PLANNED"
        if lookups:
            accounts_planned += 1
        total_lookups += lookups
        if budget_capped:
            budget_capped_accounts += 1
        plans.append(
            {
                "account_id": row["account_id"],
                "canonical_domain": row["canonical_domain"],
                "enrichment_status": row["enrichment_status"],
                "missing_fields": missing_before,
                "providers": providers_used,
                "fields_covered": fields_covered,
                "unresolved_fields": unresolved,
                "lookups": lookups,
                "estimated_cost_usd": float(_money(cost)),
                "budget_status": status,
                "budget_capped": budget_capped,
            }
        )

    gaps_covered = sum(len(p["fields_covered"]) for p in plans)
    gaps_unresolved = sum(len(p["unresolved_fields"]) for p in plans)
    total_cost = _money(spent)
    budget_money = _money(budget)
    summary = {
        "accounts": len(rows),
        "complete_accounts": complete_accounts,
        "accounts_planned": accounts_planned,
        "budget_capped_accounts": budget_capped_accounts,
        "lookups": total_lookups,
        "total_estimated_cost": float(total_cost),
        "budget_usd": float(budget_money),
        "remaining_budget": float(_money(budget - spent)),
        "gaps_before": gaps_before,
        "gaps_covered": gaps_covered,
        "gaps_unresolved": gaps_unresolved,
    }
    return {
        "summary": summary,
        "config": _config_json({**config, "budget_usd": budget}),
        "plans": plans,
    }


def write_plan_csv(path: Path | str, plans: Sequence[dict]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=PLAN_CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for plan in plans:
            writer.writerow(
                {
                    "account_id": plan["account_id"],
                    "canonical_domain": plan["canonical_domain"],
                    "enrichment_status": plan["enrichment_status"],
                    "missing_fields": ",".join(plan["missing_fields"]),
                    "providers": ",".join(plan["providers"]),
                    "fields_covered": ",".join(plan["fields_covered"]),
                    "unresolved_fields": ",".join(plan["unresolved_fields"]),
                    "lookups": plan["lookups"],
                    "estimated_cost_usd": f"{plan['estimated_cost_usd']:.2f}",
                    "budget_status": plan["budget_status"],
                }
            )


def _load_results(path: Path | str) -> List[dict]:
    path = Path(path)
    raw_rows, headers = _read_csv_rows(path, "results")
    if not raw_rows:
        raise LeadOpsError(["results: no data rows found"])
    if "account_id" not in headers and "company_domain" not in headers:
        raise LeadOpsError(["header: results needs an account_id or company_domain column"])
    enrichment_headers = [col for col in ENRICHMENT_FIELDS if col in headers]
    if not enrichment_headers:
        raise LeadOpsError(
            ["header: results needs at least one enrichment column: " + ", ".join(ENRICHMENT_FIELDS)]
        )
    errors = []
    parsed = []
    for item in raw_rows:
        line = item["_line"]
        raw = item["_raw"]
        account_id = str(raw.get("account_id") or "").strip()
        domain_raw = str(raw.get("company_domain") or "").strip()
        if not account_id and not domain_raw:
            errors.append(f"line {line}: account_id or company_domain is required")
            domain = ""
        else:
            try:
                domain = normalize_domain(domain_raw) if domain_raw else ""
            except ValueError as exc:
                errors.append(f"line {line}: {exc}")
                domain = ""
        try:
            confidence = _parse_confidence(raw.get("confidence_score"), line)
        except ValueError as exc:
            errors.append(str(exc))
            confidence = 1.0
        fields = {}
        for field in ENRICHMENT_FIELDS:
            value = str(raw.get(field) or "").strip()
            if not value:
                continue
            if field == "contact_email":
                try:
                    value = normalize_email(value)
                except ValueError as exc:
                    errors.append(f"line {line}: {exc}")
                    continue
            elif field == "employee_band" and value not in EMPLOYEE_BANDS:
                errors.append(
                    f"line {line}: employee_band must be one of {', '.join(EMPLOYEE_BANDS)}"
                )
                continue
            elif field == "tech_stack_signal":
                value = normalize_tech_stack(value)
            fields[field] = value
        source = str(raw.get("enrichment_source") or "csv_import").strip() or "csv_import"
        parsed.append(
            {
                "_line": line,
                "account_id": account_id,
                "canonical_domain": domain,
                "confidence_score": confidence,
                "enrichment_source": source,
                "fields": fields,
            }
        )
    if errors:
        raise LeadOpsError(errors)
    return parsed


def apply_results(
    rows: List[dict],
    results: Sequence[dict],
    *,
    min_confidence: float = 0.7,
    overwrite: bool = False,
    as_of: Optional[date] = None,
) -> Tuple[List[dict], dict]:
    as_of = as_of or date.today()
    by_id = {row["account_id"]: row for row in rows}
    by_domain = {row["canonical_domain"]: row for row in rows}
    applied = []
    skipped = []
    fields_updated_total = 0
    accounts_updated = set()
    applied_rows = 0
    unchanged_rows = 0
    low_confidence_rows = 0
    no_match_rows = 0

    for result in results:
        if result["confidence_score"] < min_confidence:
            low_confidence_rows += 1
            skipped.append(
                {
                    "line": result["_line"],
                    "reason": "low_confidence",
                    "account_id": result["account_id"],
                    "confidence_score": result["confidence_score"],
                }
            )
            continue
        target = by_id.get(result["account_id"]) if result["account_id"] else None
        if target is None and result["canonical_domain"]:
            target = by_domain.get(result["canonical_domain"])
        if target is None:
            no_match_rows += 1
            skipped.append(
                {
                    "line": result["_line"],
                    "reason": "no_match",
                    "account_id": result["account_id"],
                    "company_domain": result["canonical_domain"],
                }
            )
            continue
        updated_fields = []
        for field, value in result["fields"].items():
            current = str(target.get(field) or "").strip()
            if not current:
                target[field] = value
                updated_fields.append(field)
            elif current != value and overwrite:
                target[field] = value
                updated_fields.append(field)
        if not updated_fields:
            unchanged_rows += 1
            continue
        fields_updated_total += len(updated_fields)
        accounts_updated.add(target["account_id"])
        applied_rows += 1
        target["enrichment_source"] = result["enrichment_source"]
        target["confidence_score"] = f"{result['confidence_score']:.2f}"
        target["last_synced"] = as_of.isoformat()
        _apply_metrics(target)
        target.pop("_score", None)
        applied.append(
            {
                "line": result["_line"],
                "account_id": target["account_id"],
                "fields": updated_fields,
                "enrichment_source": result["enrichment_source"],
                "confidence_score": round(result["confidence_score"], 2),
            }
        )

    summary = {
        "result_rows": len(results),
        "applied_rows": applied_rows,
        "unchanged_rows": unchanged_rows,
        "low_confidence_rows": low_confidence_rows,
        "no_match_rows": no_match_rows,
        "fields_updated": fields_updated_total,
        "accounts_updated": len(accounts_updated),
        "min_confidence": min_confidence,
        "overwrite": bool(overwrite),
        "as_of": as_of.isoformat(),
    }
    return rows, {"summary": summary, "applied": applied, "skipped": skipped}


def schema_object() -> dict:
    return {
        "version": VERSION,
        "required_columns": list(REQUIRED_COLUMNS),
        "optional_columns": list(OPTIONAL_COLUMNS),
        "computed_columns": list(COMPUTED_COLUMNS),
        "enrichment_fields": list(ENRICHMENT_FIELDS),
        "weights": dict(FIELD_WEIGHTS),
        "employee_bands": list(EMPLOYEE_BANDS),
        "statuses": {
            "VERIFIED": "completeness_score is 100",
            "NEEDS_REVIEW": "completeness_score is 50 to 99",
            "INCOMPLETE": "completeness_score is below 50",
        },
        "missing_field_priority": list(ENRICHMENT_FIELDS),
        "routes": {
            "GET /accounts": "All normalized accounts. Filters: status, missing, industry, domain.",
            "GET /accounts/{account_id}": "One normalized account by account_id.",
            "GET /summary": "Counts, average completeness and missing field frequencies.",
            "GET /waterfall": "Budgeted enrichment waterfall plan. Optional query: budget (USD, 0 or more).",
            "GET /schema": "This schema object.",
            "GET /health": "Health check with account count and version.",
        },
        "note": (
            "Scores are transparent rules over the supplied CSV columns. The CLI does not call "
            "any enrichment provider or verify email deliverability."
        ),
    }


def make_handler(
    rows: Sequence[dict],
    summary: dict,
    config: dict,
) -> type:
    class LeadOpsHandler(BaseHTTPRequestHandler):
        server_version = f"leadops/{VERSION}"

        def log_message(self, fmt, *args):  # keep stdout clean for scripts and tests
            return

        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def _error(self, status: int, message: str) -> None:
            self._send(status, {"error": message})

        def do_GET(self):  # noqa: N802
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = urllib.parse.parse_qs(parsed.query)
            if path == "/health":
                self._send(200, {"status": "ok", "accounts": len(rows), "version": VERSION})
                return
            if path == "/schema":
                self._send(200, schema_object())
                return
            if path == "/summary":
                self._send(200, summary)
                return
            if path == "/accounts":
                selected = list(rows)
                status_filter = (query.get("status") or [""])[0].strip().upper()
                if status_filter:
                    selected = [r for r in selected if r["enrichment_status"] == status_filter]
                missing_filter = (query.get("missing") or [""])[0].strip()
                if missing_filter:
                    if missing_filter not in ENRICHMENT_FIELDS:
                        self._error(400, f"unknown missing field: {missing_filter}")
                        return
                    selected = [r for r in selected if missing_filter in r["missing_fields"]]
                industry = (query.get("industry") or [""])[0].strip().lower()
                if industry:
                    selected = [r for r in selected if r["industry"].lower() == industry]
                domain = (query.get("domain") or [""])[0].strip()
                if domain:
                    try:
                        canonical = normalize_domain(domain)
                    except ValueError:
                        canonical = domain.lower().removeprefix("www.")
                    selected = [r for r in selected if r["canonical_domain"] == canonical]
                self._send(200, {"count": len(selected), "accounts": [account_json(r) for r in selected]})
                return
            if path.startswith("/accounts/"):
                account_id = urllib.parse.unquote(path[len("/accounts/"):])
                for row in rows:
                    if row["account_id"] == account_id:
                        self._send(200, account_json(row))
                        return
                self._send(404, {"error": "account not found", "account_id": account_id})
                return
            if path == "/waterfall":
                budget_raw = (query.get("budget") or [None])[0]
                try:
                    budget_override = _decimal(budget_raw, "budget") if budget_raw is not None else None
                except ValueError as exc:
                    self._error(400, str(exc))
                    return
                try:
                    payload = plan_waterfall(rows, config, budget_override=budget_override)
                except LeadOpsError as exc:
                    self._error(400, "; ".join(exc.errors))
                    return
                self._send(200, payload)
                return
            self._send(404, {"error": "not found", "path": path})

    return LeadOpsHandler


def serve(rows: Sequence[dict], summary: dict, config: dict, host: str = "127.0.0.1", port: int = 8765):
    handler = make_handler(rows, summary, config)
    server = ThreadingHTTPServer((host, port), handler)
    return server


def _print_errors(errors: Sequence[str]) -> None:
    for error in errors:
        print(f"error: {error}", file=sys.stderr)


def cmd_audit(args) -> int:
    try:
        rows, summary, extra_columns = load_accounts(args.accounts)
    except LeadOpsError as exc:
        _print_errors(exc.errors)
        return 2
    if args.csv:
        write_accounts_csv(args.csv, rows, extra_columns)
    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_text(audit_json(rows, summary)), encoding="utf-8")
    report = audit_markdown(rows, summary)
    if args.md:
        path = Path(args.md)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(report, encoding="utf-8")
    if not args.quiet:
        print(report, end="")
    return 0


def cmd_waterfall(args) -> int:
    try:
        rows, _, _ = load_accounts(args.accounts)
        config = load_waterfall_config(args.config)
        budget_override = None
        if args.budget is not None:
            try:
                budget_override = _decimal(args.budget, "--budget")
            except ValueError as exc:
                raise LeadOpsError([str(exc)]) from exc
        payload = plan_waterfall(rows, config, budget_override=budget_override)
    except LeadOpsError as exc:
        _print_errors(exc.errors)
        return 2
    if args.csv:
        write_plan_csv(args.csv, payload["plans"])
    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_text(payload), encoding="utf-8")
    if not args.quiet:
        s = payload["summary"]
        print(
            f"Accounts: {s['accounts']} | complete {s['complete_accounts']} | planned {s['accounts_planned']} | "
            f"lookups {s['lookups']} | estimated cost ${s['total_estimated_cost']:.2f} of ${s['budget_usd']:.2f} | "
            f"gaps {s['gaps_before']} before, {s['gaps_unresolved']} unresolved"
        )
    return 0


def cmd_apply(args) -> int:
    try:
        rows, _, extra_columns = load_accounts(args.accounts)
        results = _load_results(args.results)
        as_of = _as_of(args.as_of)
        if not (0 <= args.min_confidence <= 1):
            raise LeadOpsError(["--min-confidence must be between 0 and 1"])
        rows, report = apply_results(
            rows,
            results,
            min_confidence=args.min_confidence,
            overwrite=args.overwrite,
            as_of=as_of,
        )
    except LeadOpsError as exc:
        _print_errors(exc.errors)
        return 2
    write_accounts_csv(args.out, rows, extra_columns)
    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_text(report), encoding="utf-8")
    if not args.quiet:
        s = report["summary"]
        print(
            f"Result rows: {s['result_rows']} | applied {s['applied_rows']} | unchanged {s['unchanged_rows']} | "
            f"low confidence {s['low_confidence_rows']} | no match {s['no_match_rows']} | "
            f"fields updated {s['fields_updated']} across {s['accounts_updated']} accounts"
        )
    return 0


def cmd_serve(args) -> int:
    try:
        rows, summary, _ = load_accounts(args.accounts)
        config = load_waterfall_config(args.config)
    except LeadOpsError as exc:
        _print_errors(exc.errors)
        return 2
    server = serve(rows, summary, config, args.host, args.port)
    print(f"leadops listening on http://{args.host}:{server.server_address[1]} ({len(rows)} accounts)")
    sys.stdout.flush()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lead_ops.py",
        description="Normalize, audit, plan and merge B2B account enrichment data from CSV.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="Normalize domains, merge duplicates and score completeness")
    audit.add_argument("accounts", help="Accounts CSV")
    audit.add_argument("--csv", help="Write normalized and scored accounts CSV")
    audit.add_argument("--md", help="Write Markdown report")
    audit.add_argument("--json", help="Write JSON report")
    audit.add_argument("--quiet", action="store_true", help="Do not print the Markdown report")
    audit.set_defaults(func=cmd_audit)

    waterfall = sub.add_parser("waterfall", help="Plan BYO-provider enrichment lookups under a budget")
    waterfall.add_argument("accounts", help="Accounts CSV")
    waterfall.add_argument("--config", help=f"Waterfall config JSON (default {DEFAULT_WATERFALL.name})")
    waterfall.add_argument("--budget", help="Override budget in USD")
    waterfall.add_argument("--csv", help="Write plan CSV")
    waterfall.add_argument("--json", help="Write plan JSON")
    waterfall.add_argument("--quiet", action="store_true", help="Do not print the summary line")
    waterfall.set_defaults(func=cmd_waterfall)

    apply = sub.add_parser("apply", help="Merge enrichment results into accounts without clobbering fields")
    apply.add_argument("accounts", help="Accounts CSV")
    apply.add_argument("results", help="Enrichment results CSV")
    apply.add_argument("--out", required=True, help="Write merged accounts CSV")
    apply.add_argument("--json", help="Write apply report JSON")
    apply.add_argument("--min-confidence", type=float, default=0.7, help="Minimum confidence_score to apply")
    apply.add_argument("--overwrite", action="store_true", help="Replace existing values when results differ")
    apply.add_argument("--as-of", help="Date stored in last_synced (YYYY-MM-DD, default today)")
    apply.add_argument("--quiet", action="store_true", help="Do not print the summary line")
    apply.set_defaults(func=cmd_apply)

    serve_cmd = sub.add_parser("serve", help="Serve a read-only local JSON API")
    serve_cmd.add_argument("accounts", help="Accounts CSV")
    serve_cmd.add_argument("--config", help="Waterfall config JSON")
    serve_cmd.add_argument("--host", default="127.0.0.1")
    serve_cmd.add_argument("--port", type=int, default=8765)
    serve_cmd.set_defaults(func=cmd_serve)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
