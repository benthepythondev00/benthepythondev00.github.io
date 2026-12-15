#!/usr/bin/env python3
"""kpi-ops: evaluate agency client KPI rows and build alert digests.

Reads CSV or JSON KPI exports, derives CPL from spend and leads, compares it with
per-client target CPL, flags data problems and writes n8n/Slack/email-ready outputs.
Standard library only; no network calls and no account required.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

VERSION = "1.0.0"
PACK_NAME = "Agency Automated Client KPI & Alerting Pack"
PACK_URL = "https://benthepythondev.gumroad.com/l/vqblwh"
BUYER_GUIDE_URL = "https://listingrail.com/packs/agency-client-kpi-alerting/"
GENERATED_BY = f"kpi-ops {VERSION}"
CENT = Decimal("0.01")
ZERO = Decimal("0")
STATE_ORDER = {"BREACH": 0, "WARN": 1, "NO_DATA": 2, "UNKNOWN": 3, "OK": 4}
STATES = ("OK", "WARN", "BREACH", "NO_DATA", "UNKNOWN")

ALIASES = {
    "client_id": (
        "client_id", "clientid", "account_id", "accountid", "id", "clientcode",
    ),
    "account_name": (
        "account_name", "accountname", "client_name", "clientname", "client",
        "name", "account",
    ),
    "channel": ("channel", "platform", "source", "network", "medium"),
    "spend_usd": (
        "spend_usd", "spend", "ad_spend", "adspend", "cost_usd", "cost",
        "amount_spent",
    ),
    "leads": (
        "leads", "lead_count", "leadcount", "conversions", "leads_count",
    ),
    "cpl_usd": (
        "cpl_usd", "cpl", "cost_per_lead", "costperlead",
        "cost_per_lead_usd",
    ),
    "target_cpl_usd": (
        "target_cpl_usd", "targetcpl", "target_cpl", "cpl_target",
        "target_cost_per_lead", "max_cpl", "target",
    ),
    "alert_state": ("alert_state", "alertstate", "alert", "status", "state"),
}

_ALIAS_LOOKUP: dict[str, str] = {}
for _canonical, _names in ALIASES.items():
    for _name in _names:
        _ALIAS_LOOKUP[re.sub(r"[^a-z0-9]", "", _name.lower())] = _canonical


def _norm_key(value: Any) -> str:
    return re.sub(r"[^a-z0-9]", "", str(value).lower())


def _map_row(raw: dict[str, Any]) -> tuple[dict[str, Any], bool]:
    mapped: dict[str, Any] = {}
    recognized = False
    for key, value in raw.items():
        if key is None:
            continue
        canonical = _ALIAS_LOOKUP.get(_norm_key(key))
        if canonical and canonical not in mapped:
            mapped[canonical] = value
            recognized = True
    return mapped, recognized


def _parse_decimal(value: Any) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    text = str(value).strip()
    if not text:
        return None
    text = text.replace("$", "").replace(",", "").replace("_", "")
    try:
        return Decimal(text)
    except InvalidOperation:
        return None


def _parse_int(value: Any) -> int | None:
    dec = _parse_decimal(value)
    if dec is None or dec != dec.to_integral_value():
        return None
    return int(dec)


def _money(value: Decimal | None) -> str:
    if value is None:
        return ""
    return str(value.quantize(CENT, rounding=ROUND_HALF_UP))


def _load_text(path: str) -> str:
    if path == "-":
        return sys.stdin.read()
    file_path = Path(path)
    if not file_path.is_file():
        raise FileNotFoundError(f"input not found: {path}")
    return file_path.read_text(encoding="utf-8-sig")


def load_rows(text: str, label: str) -> list[dict[str, Any]]:
    stripped = text.lstrip()
    if not stripped:
        raise ValueError(f"input is empty: {label}")
    if stripped[0] in "[{":
        try:
            payload = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid JSON in {label}: {exc}") from exc
        if isinstance(payload, dict):
            rows = None
            for key in ("rows", "data", "items", "alerts", "kpis", "clients"):
                candidate = payload.get(key)
                if isinstance(candidate, list):
                    rows = candidate
                    break
            if rows is None:
                raise ValueError(
                    "JSON object must contain a rows, data, items, alerts, kpis or clients array"
                )
        elif isinstance(payload, list):
            rows = payload
        else:
            raise ValueError("JSON input must be an array or an object with a rows array")
        if not all(isinstance(row, dict) for row in rows):
            raise ValueError("JSON rows must be objects")
        return rows

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError(f"CSV has no header row: {label}")
    return list(reader)


def _row_warning(warnings: list[dict[str, Any]], row: int, code: str, detail: str) -> None:
    warnings.append({"row": row, "code": code, "detail": detail})


def evaluate_row(raw: dict[str, Any], row_number: int, warn_ratio: Decimal,
                 breach_ratio: Decimal) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    mapped, recognized = _map_row(raw)
    warnings: list[dict[str, Any]] = []
    if not recognized:
        _row_warning(warnings, row_number, "no_recognized_columns",
                     "none of the headers matched a known KPI field")

    client_id = str(mapped.get("client_id") or "").strip()
    if not client_id:
        client_id = f"ROW-{row_number:04d}"
        _row_warning(warnings, row_number, "missing_client_id",
                     f"client_id missing, using {client_id}")

    account_name = str(mapped.get("account_name") or "").strip()
    channel = str(mapped.get("channel") or "").strip()
    if not channel:
        channel = "Unspecified"
        _row_warning(warnings, row_number, "missing_channel",
                     "channel missing, using Unspecified")

    spend_raw = mapped.get("spend_usd")
    spend: Decimal | None = None
    if spend_raw is None or str(spend_raw).strip() == "":
        _row_warning(warnings, row_number, "missing_spend",
                     "spend_usd is empty or absent")
    else:
        spend = _parse_decimal(spend_raw)
        if spend is None:
            _row_warning(warnings, row_number, "invalid_spend",
                         f"spend_usd is not numeric: {spend_raw!r}")
        elif spend < ZERO:
            _row_warning(warnings, row_number, "negative_spend",
                         f"spend_usd is negative: {spend_raw!r}")
            spend = None
        else:
            spend = spend.quantize(CENT, rounding=ROUND_HALF_UP)

    leads_raw = mapped.get("leads")
    leads: int | None = None
    if leads_raw is None or str(leads_raw).strip() == "":
        _row_warning(warnings, row_number, "missing_leads",
                     "leads is empty or absent")
    else:
        leads = _parse_int(leads_raw)
        if leads is None:
            _row_warning(warnings, row_number, "invalid_leads",
                         f"leads is not a whole number: {leads_raw!r}")
        elif leads < 0:
            _row_warning(warnings, row_number, "negative_leads",
                         f"leads is negative: {leads_raw!r}")
            leads = None

    target_raw = mapped.get("target_cpl_usd")
    target: Decimal | None = None
    if target_raw is None or str(target_raw).strip() == "":
        _row_warning(warnings, row_number, "missing_target",
                     "target_cpl_usd is empty or absent")
    else:
        target = _parse_decimal(target_raw)
        if target is None or target <= ZERO:
            _row_warning(warnings, row_number, "invalid_target",
                         f"target_cpl_usd must be a positive number: {target_raw!r}")
            target = None
        else:
            target = target.quantize(CENT, rounding=ROUND_HALF_UP)

    computed_cpl: Decimal | None = None
    if spend is not None and leads is not None and leads > 0:
        computed_cpl = (spend / Decimal(leads)).quantize(CENT, rounding=ROUND_HALF_UP)

    cpl_raw = mapped.get("cpl_usd")
    provided_cpl: Decimal | None = None
    if cpl_raw is not None and str(cpl_raw).strip() != "":
        provided_cpl = _parse_decimal(cpl_raw)
        if provided_cpl is None:
            _row_warning(warnings, row_number, "invalid_cpl",
                         f"cpl_usd is not numeric: {cpl_raw!r}")
        elif provided_cpl < ZERO:
            _row_warning(warnings, row_number, "negative_cpl",
                         f"cpl_usd is negative: {cpl_raw!r}")
            provided_cpl = None
        else:
            provided_cpl = provided_cpl.quantize(CENT, rounding=ROUND_HALF_UP)

    cpl = computed_cpl if computed_cpl is not None else provided_cpl
    if computed_cpl is not None and provided_cpl is not None:
        if abs(computed_cpl - provided_cpl) > CENT:
            _row_warning(
                warnings, row_number, "cpl_mismatch",
                f"provided cpl_usd {provided_cpl} differs from spend/leads {computed_cpl}",
            )

    state = "UNKNOWN"
    variance_pct: Decimal | None = None
    if leads == 0:
        state = "NO_DATA"
        _row_warning(warnings, row_number, "zero_leads",
                     "leads is 0, so cost per lead cannot be computed")
    elif cpl is None:
        state = "NO_DATA"
    elif target is None:
        state = "UNKNOWN"
    else:
        ratio = cpl / target
        variance_pct = ((cpl - target) / target * Decimal(100)).quantize(
            CENT, rounding=ROUND_HALF_UP)
        if ratio >= breach_ratio:
            state = "BREACH"
        elif ratio > warn_ratio:
            state = "WARN"
        else:
            state = "OK"

    supplied_state = str(mapped.get("alert_state") or "").strip().upper()
    if supplied_state:
        if supplied_state not in STATES:
            _row_warning(warnings, row_number, "unknown_alert_state",
                         f"unrecognized alert_state: {mapped.get('alert_state')!r}")
        elif supplied_state != state:
            _row_warning(
                warnings, row_number, "alert_state_mismatch",
                f"supplied {supplied_state}, evaluated {state}",
            )

    record = {
        "client_id": client_id,
        "account_name": account_name,
        "channel": channel,
        "spend_usd": _money(spend) if spend is not None else None,
        "leads": leads,
        "cpl_usd": _money(cpl) if cpl is not None else None,
        "target_cpl_usd": _money(target) if target is not None else None,
        "cpl_variance_pct": _money(variance_pct) if variance_pct is not None else None,
        "alert_state": state,
        "alert_state_supplied": supplied_state or None,
    }
    return record, warnings


def _dedupe_key(record: dict[str, Any]) -> tuple[str, str] | None:
    client_id = record["client_id"].strip().lower()
    channel = record["channel"].strip().lower()
    if not client_id:
        return None
    return client_id, channel


def evaluate(input_text: str, label: str, warn_ratio: Decimal,
             breach_ratio: Decimal) -> dict[str, Any]:
    raw_rows = load_rows(input_text, label)
    warnings: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    accepted: list[dict[str, Any]] = []
    seen: dict[tuple[str, str], int] = {}
    rows_read = 0

    for index, raw in enumerate(raw_rows, start=1):
        if not isinstance(raw, dict):
            continue
        if all(str(v or "").strip() == "" for v in raw.values()):
            continue
        rows_read += 1
        record, row_warnings = evaluate_row(raw, index, warn_ratio, breach_ratio)
        key = _dedupe_key(record)
        if key is not None and key in seen:
            duplicates.append({
                "row": index,
                "client_id": record["client_id"],
                "channel": record["channel"],
                "duplicate_of": seen[key],
                "reason": "client_channel",
            })
            continue
        if key is not None:
            seen[key] = index
        accepted.append(record)
        warnings.extend(row_warnings)

    # Warnings use the original data row number. Keep counts deterministic.
    warning_counts: dict[str, int] = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1

    state_counts = {state: 0 for state in STATES}
    for record in accepted:
        state_counts[record["alert_state"]] += 1

    total_spend = ZERO
    total_leads = 0
    spend_known = True
    for record in accepted:
        if record["spend_usd"] is None:
            spend_known = False
        else:
            total_spend += Decimal(record["spend_usd"])
        if record["leads"] is not None:
            total_leads += record["leads"]

    blended_cpl: Decimal | None = None
    if spend_known and total_leads > 0:
        blended_cpl = (total_spend / Decimal(total_leads)).quantize(
            CENT, rounding=ROUND_HALF_UP)

    by_client: dict[str, dict[str, Any]] = {}
    for record in accepted:
        client = by_client.setdefault(record["client_id"], {
            "client_id": record["client_id"],
            "account_name": record["account_name"],
            "channels": 0,
            "spend_usd": ZERO,
            "leads": 0,
            "spend_known": True,
            "alert_state": "OK",
        })
        if not client["account_name"] and record["account_name"]:
            client["account_name"] = record["account_name"]
        client["channels"] += 1
        if record["spend_usd"] is None:
            client["spend_known"] = False
        else:
            client["spend_usd"] += Decimal(record["spend_usd"])
        if record["leads"] is not None:
            client["leads"] += record["leads"]
        current = client["alert_state"]
        if STATE_ORDER[record["alert_state"]] < STATE_ORDER[current]:
            client["alert_state"] = record["alert_state"]

    clients: list[dict[str, Any]] = []
    for client_id in sorted(by_client):
        client = by_client[client_id]
        blended = None
        if client["spend_known"] and client["leads"] > 0:
            blended = _money(client["spend_usd"] / Decimal(client["leads"]))
        clients.append({
            "client_id": client_id,
            "account_name": client["account_name"],
            "channels": client["channels"],
            "spend_usd": _money(client["spend_usd"]) if client["spend_known"] else None,
            "leads": client["leads"],
            "blended_cpl_usd": blended,
            "alert_state": client["alert_state"],
        })

    alerts = [r for r in accepted if r["alert_state"] != "OK"]
    alerts.sort(key=lambda r: (
        STATE_ORDER[r["alert_state"]], r["client_id"].lower(), r["channel"].lower()
    ))

    return {
        "report": {
            "generated_by": GENERATED_BY,
            "thresholds": {
                "warn_ratio": str(warn_ratio),
                "breach_ratio": str(breach_ratio),
            },
            "rows_read": rows_read,
            "accepted": len(accepted),
            "duplicates": len(duplicates),
            "state_counts": state_counts,
            "warning_counts": dict(sorted(warning_counts.items())),
            "totals": {
                "spend_usd": _money(total_spend) if spend_known else None,
                "leads": total_leads,
                "blended_cpl_usd": _money(blended_cpl) if blended_cpl is not None else None,
            },
            "client_count": len(clients),
            "clients": clients,
            "warnings": warnings,
            "duplicates": duplicates,
            "pack": {"name": PACK_NAME, "price_usd": "49", "url": PACK_URL},
        },
        "accepted": accepted,
        "alerts": alerts,
    }


def _alerts_payload(result: dict[str, Any]) -> dict[str, Any]:
    report = result["report"]
    alerts = result["alerts"]
    grouped = {
        state: [row for row in alerts if row["alert_state"] == state]
        for state in ("BREACH", "WARN", "NO_DATA", "UNKNOWN")
    }
    return {
        "generated_by": GENERATED_BY,
        "thresholds": report["thresholds"],
        "summary": {
            "rows_read": report["rows_read"],
            "accepted": report["accepted"],
            "duplicates": report["duplicates"],
            "client_count": report["client_count"],
            "state_counts": report["state_counts"],
            "totals": report["totals"],
        },
        "alerts": alerts,
        "grouped": grouped,
        "pack": report["pack"],
    }


def _alert_line(row: dict[str, Any]) -> str:
    name = row["account_name"] or row["client_id"]
    cpl = f"${row['cpl_usd']}" if row["cpl_usd"] else "n/a"
    target = f"${row['target_cpl_usd']}" if row["target_cpl_usd"] else "n/a"
    variance = f" ({row['cpl_variance_pct']}%)" if row["cpl_variance_pct"] else ""
    return f"{row['client_id']} {name} [{row['channel']}]: CPL {cpl} vs target {target}{variance}"


def build_slack_payload(result: dict[str, Any]) -> dict[str, Any]:
    report = result["report"]
    counts = report["state_counts"]
    text = (
        f"Agency KPI alert digest: {counts['BREACH']} BREACH, "
        f"{counts['WARN']} WARN, {counts['NO_DATA']} NO DATA "
        f"across {report['client_count']} clients"
    )
    blocks: list[dict[str, Any]] = [
        {"type": "header", "text": {"type": "plain_text", "text": "Agency KPI Alert Digest"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": (
            f"*{counts['BREACH']} BREACH* | *{counts['WARN']} WARN* | "
            f"*{counts['NO_DATA']} NO DATA* across {report['client_count']} clients\n"
            f"Spend ${report['totals']['spend_usd'] or 'n/a'} across "
            f"{report['totals']['leads']} leads"
        )}},
    ]
    for state, title in (("BREACH", "BREACH"), ("WARN", "WARN"), ("NO_DATA", "NO DATA")):
        rows = [row for row in result["alerts"] if row["alert_state"] == state]
        if not rows:
            continue
        lines = [f"*{title}*"]
        for row in rows[:15]:
            lines.append(f"• {_alert_line(row)}")
        if len(rows) > 15:
            lines.append(f"… and {len(rows) - 15} more")
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": "\n".join(lines)}})
    blocks.append({"type": "context", "elements": [{
        "type": "mrkdwn",
        "text": (
            f"Generated by {GENERATED_BY}. "
            f"Paid pack: <{PACK_URL}?utm_source=slack_alert&utm_medium=digest&utm_campaign=factory_bundles|"
            f"{PACK_NAME} ($49 one-time)>"
        ),
    }]})
    return {"text": text, "blocks": blocks}


def build_email_digest(result: dict[str, Any]) -> str:
    report = result["report"]
    counts = report["state_counts"]
    lines = [
        f"Subject: Agency KPI alert digest: {counts['BREACH']} BREACH, "
        f"{counts['WARN']} WARN, {counts['NO_DATA']} NO DATA",
        "",
        "Agency Automated Client KPI alert digest",
        f"{report['client_count']} clients | {report['accepted']} KPI rows | "
        f"spend ${report['totals']['spend_usd'] or 'n/a'} | "
        f"{report['totals']['leads']} leads",
        "",
    ]
    for state, title in (("BREACH", "BREACH"), ("WARN", "WARN"), ("NO_DATA", "NO DATA")):
        rows = [row for row in result["alerts"] if row["alert_state"] == state]
        if not rows:
            continue
        lines.append(f"{title} ({len(rows)})")
        for row in rows:
            lines.append(f"- {_alert_line(row)}")
        lines.append("")
    if not result["alerts"]:
        lines.append("No client KPI alerts. All rows are within target.")
        lines.append("")
    lines.extend([
        f"Generated by {GENERATED_BY}.",
        f"Paid pack: {PACK_NAME} ($49 one-time): {PACK_URL}?utm_source=email_digest&utm_medium=text&utm_campaign=factory_bundles",
        f"Buyer guide: {BUYER_GUIDE_URL}",
        "",
    ])
    return "\n".join(lines)


def write_csv(path: Path, rows: list[dict[str, Any]], columns: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({column: ("" if row.get(column) is None else row[column])
                             for column in columns})


NORMALIZED_COLUMNS = [
    "client_id", "account_name", "channel", "spend_usd", "leads", "cpl_usd",
    "target_cpl_usd", "cpl_variance_pct", "alert_state",
]
ALERT_COLUMNS = NORMALIZED_COLUMNS + ["alert_state_supplied"]


def write_outputs(result: dict[str, Any], out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    report = result["report"]
    write_csv(out_dir / "normalized.csv", result["accepted"], NORMALIZED_COLUMNS)
    write_csv(out_dir / "alerts.csv", result["alerts"], ALERT_COLUMNS)
    payload = _alerts_payload(result)
    (out_dir / "alerts.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (out_dir / "slack_payload.json").write_text(
        json.dumps(build_slack_payload(result), indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    (out_dir / "email_digest.txt").write_text(
        build_email_digest(result), encoding="utf-8")


def payback_model(hours_saved_weekly: Decimal, hourly_rate: Decimal,
                  saas_monthly: Decimal, pack_price: Decimal) -> dict[str, Any]:
    monthly_time = hours_saved_weekly * hourly_rate * Decimal(52) / Decimal(12)
    monthly_benefit = monthly_time + saas_monthly
    payback_days = None
    if monthly_benefit > ZERO:
        payback_days = pack_price / (monthly_benefit / Decimal(30))
    first_year_net = monthly_benefit * Decimal(12) - pack_price
    return {
        "assumptions": {
            "hours_saved_weekly": str(hours_saved_weekly),
            "hourly_rate_usd": str(hourly_rate),
            "saas_monthly_usd": str(saas_monthly),
            "pack_price_usd": str(pack_price),
            "weeks_per_year": 52,
        },
        "monthly_time_value_usd": _money(monthly_time),
        "monthly_benefit_usd": _money(monthly_benefit),
        "payback_days": _money(payback_days) if payback_days is not None else None,
        "first_year_net_usd": _money(first_year_net),
        "pack": {"name": PACK_NAME, "price_usd": "49", "url": PACK_URL},
    }


def _positive_decimal(text: str) -> Decimal:
    value = Decimal(text)
    if value <= ZERO:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return value


def _non_negative_decimal(text: str) -> Decimal:
    value = Decimal(text)
    if value < ZERO:
        raise argparse.ArgumentTypeError("must be 0 or greater")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="kpi-ops",
        description="Evaluate agency client KPI rows and build alert digests.",
    )
    parser.add_argument("--version", action="version", version=GENERATED_BY)
    sub = parser.add_subparsers(dest="command", required=True)

    for name, help_text in (
        ("evaluate", "Evaluate KPI rows and write the alert digest files."),
        ("audit", "Evaluate KPI rows and print the JSON report without writing files."),
    ):
        cmd = sub.add_parser(name, help=help_text)
        cmd.add_argument("input", help="CSV or JSON file, or - for stdin")
        if name == "evaluate":
            cmd.add_argument("--out", required=True, help="Output directory")
        cmd.add_argument("--warn-ratio", type=_positive_decimal,
                         default=Decimal("1.0"),
                         help="CPL/target ratio above which a row is WARN (default 1.0)")
        cmd.add_argument("--breach-ratio", type=_positive_decimal,
                         default=Decimal("1.2"),
                         help="CPL/target ratio at or above which a row is BREACH (default 1.2)")
        cmd.add_argument("--strict", action="store_true",
                         help="Exit 1 when there are alerts, warnings or duplicates")

    pay = sub.add_parser("payback", help="Model payback from the pack ROI defaults.")
    pay.add_argument("--hours-saved-weekly", type=_non_negative_decimal,
                     default=Decimal("5.0"))
    pay.add_argument("--hourly-rate", type=_non_negative_decimal,
                     default=Decimal("85"))
    pay.add_argument("--saas-monthly", type=_non_negative_decimal,
                     default=Decimal("149"))
    pay.add_argument("--pack-price", type=_non_negative_decimal,
                     default=Decimal("49"))
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "payback":
        result = payback_model(
            args.hours_saved_weekly, args.hourly_rate,
            args.saas_monthly, args.pack_price,
        )
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0

    if args.breach_ratio <= args.warn_ratio:
        parser.error("--breach-ratio must be greater than --warn-ratio")

    try:
        text = _load_text(args.input)
        result = evaluate(text, args.input, args.warn_ratio, args.breach_ratio)
    except (FileNotFoundError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = result["report"]
    if args.command == "audit":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        write_outputs(result, Path(args.out))
        summary = {
            "accepted": report["accepted"],
            "breaches": report["state_counts"]["BREACH"],
            "duplicates": len(report["duplicates"]),
            "no_data": report["state_counts"]["NO_DATA"],
            "out": args.out,
            "rows_read": report["rows_read"],
            "warnings_count": len(report["warnings"]),
            "warns": report["state_counts"]["WARN"],
        }
        print(json.dumps(summary, sort_keys=True))

    if args.strict and (
        report["state_counts"]["BREACH"]
        or report["state_counts"]["WARN"]
        or report["state_counts"]["NO_DATA"]
        or report["state_counts"]["UNKNOWN"]
        or report["warnings"]
        or report["duplicates"]
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
