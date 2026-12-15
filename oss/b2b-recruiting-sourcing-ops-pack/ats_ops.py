#!/usr/bin/env python3
"""ats-ops: turn recruiting sourcing exports into a clean ATS handoff.

Reads CSV or JSON candidate exports (including the 5-column schema shipped in the
B2B Recruiting Sourcing & ATS Ops Pack), normalizes columns and pipeline stages,
drops duplicates, flags bad data instead of crashing, and writes:
  candidates.jsonl   canonical records
  ats_handoff.json   ATS-ready payload
  notion.csv         Notion-importable table (Requisition ID, Role / Entity, ...)
  report.json        counts and warnings

Standard library only. Python 3.11+.

Paid sibling pack (n8n workflow, 600-row sample, Notion blueprint, ROI sheet):
https://benthepythondev.gumroad.com/l/ncfbzg?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

VERSION = "1.0.0"
PACK_PRICE_USD = Decimal("79")
PACK_URL = (
    "https://benthepythondev.gumroad.com/l/ncfbzg"
    "?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"
)
PACK_DEFAULTS = {
    "hours_saved_weekly": Decimal("4.5"),
    "hourly_rate_usd": Decimal("75"),
    "replaced_saas_monthly_usd": Decimal("129"),
}

# canonical field -> accepted header spellings (compared lowercased, spaces/underscores/hyphens collapsed)
ALIASES: dict[str, tuple[str, ...]] = {
    "candidate_id": ("candidate id", "id", "candidate", "profile id", "profile url"),
    "candidate_name": ("candidate name", "entity name", "name", "full name", "candidate"),
    "role": ("role", "job title", "title", "position"),
    "requisition_id": ("requisition id", "req id", "requisition", "req"),
    "stage": ("stage", "status", "pipeline stage"),
    "email": ("email", "email address", "e mail", "candidate email"),
    "source": ("source", "channel", "board", "origin"),
    "comp_amount": ("comp amount", "metric value", "salary", "comp", "compensation"),
    "currency": ("currency", "curr"),
    "captured_at": ("captured at", "captured", "timestamp", "created at", "date"),
}

PIPELINE_STAGES = (
    "sourced",
    "screened",
    "submitted",
    "interview",
    "offer",
    "hired",
    "rejected",
    "unknown",
)

STAGE_ALIASES = {
    "sourced": "sourced", "new": "sourced", "lead": "sourced", "prospect": "sourced",
    "imported": "sourced", "added": "sourced",
    "screened": "screened", "screen": "screened", "phone screen": "screened",
    "review": "screened", "contacted": "screened", "replied": "screened",
    "submitted": "submitted", "submit": "submitted", "submitted to client": "submitted",
    "sent": "submitted", "client review": "submitted",
    "interview": "interview", "interviewing": "interview", "onsite": "interview",
    "technical": "interview", "final": "interview",
    "offer": "offer", "offered": "offer", "offer extended": "offer",
    "hired": "hired", "placed": "hired", "accepted": "hired", "won": "hired",
    "rejected": "rejected", "declined": "rejected", "withdrawn": "rejected",
    "lost": "rejected", "archived": "rejected",
}

NOTION_HEADERS = (
    "Requisition ID",
    "Role / Entity",
    "Comp Metric",
    "Currency",
    "Captured Timestamp",
    "Pipeline Stage",
)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
EMPTY_TOKENS = {"", "null", "none", "nan"}


def _norm_key(text: str) -> str:
    return re.sub(r"[\s_\-]+", " ", text.strip().lower())


ALIAS_LOOKUP = {
    _norm_key(alias): canonical
    for canonical, names in ALIASES.items()
    for alias in (canonical, *names)
}


def _clean(value) -> str:
    if value is None:
        return ""
    text = str(value).strip()
    return "" if text.lower() in EMPTY_TOKENS else text


def _parse_csv(text: str) -> list[dict]:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("input CSV has no header row")
    return [dict(row) for row in reader]


def load_rows(path: str) -> list[dict]:
    """Load rows from a .csv/.json file, or stdin when path is '-'."""
    if path == "-":
        raw = sys.stdin.read()
    else:
        p = Path(path)
        if not p.is_file():
            raise FileNotFoundError(f"input file not found: {path}")
        raw = p.read_text(encoding="utf-8-sig")
    stripped = raw.lstrip()
    is_json = path.lower().endswith(".json") or stripped.startswith(("[", "{"))
    if not is_json:
        return _parse_csv(raw)
    data = json.loads(raw)
    if isinstance(data, dict):
        for key in ("rows", "candidates", "items", "data"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            raise ValueError("JSON input must be a list or an object with rows/candidates/items/data")
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError("JSON input must be a list of objects")
    return data


def _pick(row: dict, canonical: str) -> str:
    for key, value in row.items():
        if _norm_key(str(key)) in ALIAS_LOOKUP and ALIAS_LOOKUP[_norm_key(str(key))] == canonical:
            cleaned = _clean(value)
            if cleaned:
                return cleaned
    return ""


def _normalize_stage(raw: str) -> str:
    if not raw:
        return "sourced"
    return STAGE_ALIASES.get(_norm_key(raw), "unknown")


def _normalize_email(raw: str) -> str | None:
    if not raw:
        return None
    lowered = raw.strip().lower()
    return lowered if EMAIL_RE.match(lowered) else None


def _normalize_comp(raw: str) -> Decimal | None:
    if not raw:
        return None
    cleaned = re.sub(r"[,\s$€£¥]", "", raw)
    if not cleaned:
        return None
    try:
        value = Decimal(cleaned)
    except InvalidOperation:
        return None
    if not value.is_finite():
        return None
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _normalize_timestamp(raw: str) -> str | None:
    if not raw:
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.strftime("%Y-%m-%dT%H:%M:%S") + "Z"
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slug(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:40].upper() or "UNASSIGNED"


def _currency(raw: str) -> str:
    return raw.strip().upper() if raw else "USD"


def normalize(rows: list[dict]) -> dict:
    """Normalize rows, dedupe and collect warnings. Deterministic for a given input."""
    records: list[dict] = []
    duplicates: list[dict] = []
    warnings: list[dict] = []
    by_email: dict[str, str] = {}
    by_name_role: dict[tuple[str, str], tuple[str, str]] = {}

    def warn(row_number: int, code: str, detail: str) -> None:
        warnings.append({"row": row_number, "code": code, "detail": detail})

    for index, row in enumerate(rows, start=1):
        candidate_id = _pick(row, "candidate_id")
        if not candidate_id:
            candidate_id = f"ROW-{index:04d}"
            warn(index, "missing_candidate_id", "assigned row-based id")
        name = _pick(row, "candidate_name")
        if not name:
            warn(index, "missing_candidate_name", "candidate name is empty")
        role = _pick(row, "role")
        if not role:
            warn(index, "missing_role", "role is empty")
        stage_raw = _pick(row, "stage")
        stage = _normalize_stage(stage_raw)
        if stage == "unknown":
            warn(index, "unknown_stage", f"unmapped stage {stage_raw!r}")
        email_raw = _pick(row, "email")
        email = _normalize_email(email_raw)
        if email_raw and not email:
            warn(index, "invalid_email", "email dropped from the handoff")
        elif not email_raw:
            warn(index, "missing_email", "no email on the row")
        source = _pick(row, "source") or "import"
        comp_raw = _pick(row, "comp_amount")
        comp = _normalize_comp(comp_raw)
        if comp_raw and comp is None:
            warn(index, "invalid_comp", f"comp {comp_raw!r} is not a number")
        elif comp is not None and comp < 0:
            warn(index, "negative_comp", f"comp {comp} is negative")
        currency = _currency(_pick(row, "currency"))
        if not re.fullmatch(r"[A-Z]{3}", currency):
            warn(index, "invalid_currency", f"currency {currency!r} is not a 3-letter code")
        timestamp_raw = _pick(row, "captured_at")
        captured_at = _normalize_timestamp(timestamp_raw)
        if timestamp_raw and captured_at is None:
            warn(index, "invalid_timestamp", f"timestamp {timestamp_raw!r} is not ISO 8601")
        elif not timestamp_raw:
            warn(index, "missing_timestamp", "no captured_at value")
        requisition_id = _pick(row, "requisition_id") or f"REQ-{_slug(role or name)}"

        record = {
            "candidate_id": candidate_id,
            "candidate_name": name,
            "role": role,
            "requisition_id": requisition_id,
            "stage": stage,
            "stage_raw": stage_raw,
            "email": email,
            "source": source,
            "comp_amount": None if comp is None else f"{comp:.2f}",
            "currency": currency,
            "captured_at": captured_at,
        }

        name_role = (name.lower(), role.lower())
        duplicate_of = None
        reason = ""
        if email and email in by_email:
            duplicate_of, reason = by_email[email], "email"
        elif name and role and name_role in by_name_role:
            kept_id, kept_email = by_name_role[name_role]
            if not email or not kept_email:
                duplicate_of, reason = kept_id, "name_role"

        if duplicate_of:
            duplicates.append({
                "row": index,
                "candidate_id": candidate_id,
                "duplicate_of": duplicate_of,
                "reason": reason,
                "email": email or "",
                "candidate_name": name,
                "role": role,
            })
            continue
        if email:
            by_email[email] = candidate_id
        if name and role:
            by_name_role.setdefault(name_role, (candidate_id, email or ""))
        records.append(record)

    stage_counts = {stage: 0 for stage in PIPELINE_STAGES}
    currency_counts: dict[str, int] = {}
    for record in records:
        stage_counts[record["stage"]] += 1
        currency_counts[record["currency"]] = currency_counts.get(record["currency"], 0) + 1
    warning_counts: dict[str, int] = {}
    for item in warnings:
        warning_counts[item["code"]] = warning_counts.get(item["code"], 0) + 1

    return {
        "records": records,
        "duplicates": duplicates,
        "report": {
            "tool": "ats-ops",
            "version": VERSION,
            "rows_read": len(rows),
            "accepted": len(records),
            "duplicates": len(duplicates),
            "stage_counts": stage_counts,
            "currency_counts": dict(sorted(currency_counts.items())),
            "warnings_count": len(warnings),
            "warning_counts": dict(sorted(warning_counts.items())),
            "warnings": warnings,
            "paid_pack": {"name": "B2B Recruiting Sourcing & ATS Ops Pack", "price_usd": "79.00", "url": PACK_URL},
        },
    }


def handoff_payload(result: dict) -> dict:
    fields = (
        "candidate_id", "candidate_name", "role", "requisition_id", "stage",
        "email", "source", "comp_amount", "currency", "captured_at",
    )
    return {
        "generated_by": f"ats-ops {VERSION}",
        "count": len(result["records"]),
        "candidates": [{key: record[key] for key in fields} for record in result["records"]],
    }


def _write_notion_csv(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(NOTION_HEADERS)
        for record in records:
            writer.writerow([
                record["requisition_id"],
                record["role"] or record["candidate_name"],
                record["comp_amount"] or "",
                record["currency"],
                record["captured_at"] or "",
                record["stage"],
            ])


def _write_duplicates_csv(path: Path, duplicates: list[dict]) -> None:
    headers = ("row", "candidate_id", "duplicate_of", "reason", "email", "candidate_name", "role")
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers, lineterminator="\n")
        writer.writeheader()
        writer.writerows(duplicates)


def cmd_normalize(args) -> int:
    try:
        rows = load_rows(args.input)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ats-ops: {exc}", file=sys.stderr)
        return 2
    result = normalize(rows)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "candidates.jsonl").open("w", encoding="utf-8") as handle:
        for record in result["records"]:
            handle.write(json.dumps(record, sort_keys=True) + "\n")
    (out_dir / "ats_handoff.json").write_text(
        json.dumps(handoff_payload(result), indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    _write_notion_csv(out_dir / "notion.csv", result["records"])
    _write_duplicates_csv(out_dir / "duplicates.csv", result["duplicates"])
    (out_dir / "report.json").write_text(
        json.dumps(result["report"], indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    summary = {
        "rows_read": result["report"]["rows_read"],
        "accepted": result["report"]["accepted"],
        "duplicates": result["report"]["duplicates"],
        "warnings_count": result["report"]["warnings_count"],
        "out": str(out_dir),
    }
    print(json.dumps(summary, sort_keys=True))
    if args.strict and (result["report"]["warnings_count"] or result["report"]["duplicates"]):
        return 1
    return 0


def cmd_audit(args) -> int:
    try:
        rows = load_rows(args.input)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ats-ops: {exc}", file=sys.stderr)
        return 2
    result = normalize(rows)
    print(json.dumps(result["report"], indent=2, sort_keys=True))
    if args.strict and (result["report"]["warnings_count"] or result["report"]["duplicates"]):
        return 1
    return 0


def payback(
    hours_saved_weekly: Decimal = PACK_DEFAULTS["hours_saved_weekly"],
    hourly_rate_usd: Decimal = PACK_DEFAULTS["hourly_rate_usd"],
    replaced_saas_monthly_usd: Decimal = PACK_DEFAULTS["replaced_saas_monthly_usd"],
    pack_price_usd: Decimal = PACK_PRICE_USD,
) -> dict:
    """Monthly value and payback for the default pack assumptions (52 weeks / 12 months)."""
    monthly_time_value = hours_saved_weekly * hourly_rate_usd * Decimal("52") / Decimal("12")
    monthly_benefit = monthly_time_value + replaced_saas_monthly_usd
    if monthly_benefit > 0:
        payback_days = pack_price_usd * Decimal("30.4375") / monthly_benefit
    else:
        payback_days = Decimal("0")
    first_year_net = monthly_benefit * Decimal("12") - pack_price_usd

    def money(value: Decimal) -> float:
        return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    return {
        "hours_saved_weekly": float(hours_saved_weekly),
        "hourly_rate_usd": float(hourly_rate_usd),
        "replaced_saas_monthly_usd": float(replaced_saas_monthly_usd),
        "pack_price_usd": float(pack_price_usd),
        "monthly_time_value_usd": money(monthly_time_value),
        "monthly_benefit_usd": money(monthly_benefit),
        "payback_days": money(payback_days),
        "first_year_net_usd": money(first_year_net),
    }


def cmd_payback(args) -> int:
    result = payback(
        Decimal(str(args.hours_saved_weekly)),
        Decimal(str(args.hourly_rate)),
        Decimal(str(args.saas_monthly)),
        Decimal(str(args.pack_price)),
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ats-ops",
        description="Normalize recruiting sourcing exports into a duplicate-free ATS handoff.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    norm = sub.add_parser("normalize", help="write candidates.jsonl, ats_handoff.json, notion.csv, duplicates.csv and report.json")
    norm.add_argument("input", help="CSV or JSON export, or - for stdin")
    norm.add_argument("--out", default="ats-ops-out", help="output directory (default: ats-ops-out)")
    norm.add_argument("--strict", action="store_true", help="exit 1 when there are duplicates or warnings")
    norm.set_defaults(func=cmd_normalize)

    audit = sub.add_parser("audit", help="print the data-quality report without writing files")
    audit.add_argument("input", help="CSV or JSON export, or - for stdin")
    audit.add_argument("--strict", action="store_true", help="exit 1 when there are duplicates or warnings")
    audit.set_defaults(func=cmd_audit)

    pay = sub.add_parser("payback", help="model monthly value and payback for the pack assumptions")
    pay.add_argument("--hours-saved-weekly", type=float, default=float(PACK_DEFAULTS["hours_saved_weekly"]))
    pay.add_argument("--hourly-rate", type=float, default=float(PACK_DEFAULTS["hourly_rate_usd"]))
    pay.add_argument("--saas-monthly", type=float, default=float(PACK_DEFAULTS["replaced_saas_monthly_usd"]))
    pay.add_argument("--pack-price", type=float, default=float(PACK_PRICE_USD))
    pay.set_defaults(func=cmd_payback)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
