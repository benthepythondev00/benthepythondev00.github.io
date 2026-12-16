#!/usr/bin/env python3
"""relocate-ops: local CLI for relocation job snapshots.

Audit a Relocate.me-style job export, diff two snapshots into a change review,
shortlist visa-sponsored roles and model payback for the Relocate.me Jobs Ops Pack.
Standard library only. No network calls, accounts or API keys.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

VERSION = "1.0.0"
GENERATED_BY = f"relocate-ops {VERSION}"
PACK_URL = "https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"

FIELDS = (
    "job_id",
    "title",
    "employer",
    "country",
    "city",
    "remote",
    "visa_sponsorship",
    "salary",
    "currency",
    "url",
    "posted_at",
    "closes_at",
    "captured_at",
    "source",
)

ALIASES = {
    "jobid": "job_id",
    "id": "job_id",
    "reference": "job_id",
    "ref": "job_id",
    "jobreference": "job_id",
    "referencenumber": "job_id",
    "title": "title",
    "jobtitle": "title",
    "position": "title",
    "role": "title",
    "employer": "employer",
    "company": "employer",
    "companyname": "employer",
    "entityname": "employer",
    "country": "country",
    "countrycode": "country",
    "destinationcountry": "country",
    "city": "city",
    "location": "city",
    "place": "city",
    "remote": "remote",
    "isremote": "remote",
    "workfromhome": "remote",
    "homeoffice": "remote",
    "visasponsorship": "visa_sponsorship",
    "visa": "visa_sponsorship",
    "visasupported": "visa_sponsorship",
    "relocationsupport": "visa_sponsorship",
    "relocation": "visa_sponsorship",
    "salary": "salary",
    "metricvalue": "salary",
    "compamount": "salary",
    "compensation": "salary",
    "annualsalary": "salary",
    "currency": "currency",
    "curr": "currency",
    "url": "url",
    "link": "url",
    "joburl": "url",
    "applyurl": "url",
    "applicationurl": "url",
    "postedat": "posted_at",
    "publishedat": "posted_at",
    "dateposted": "posted_at",
    "createdat": "posted_at",
    "closesat": "closes_at",
    "expiresat": "closes_at",
    "closingdate": "closes_at",
    "validuntil": "closes_at",
    "capturedat": "captured_at",
    "fetchedat": "captured_at",
    "captured": "captured_at",
    "timestamp": "captured_at",
    "date": "captured_at",
    "source": "source",
    "board": "source",
    "channel": "source",
}

REVIEW_FIELDS = (
    "title",
    "employer",
    "country",
    "city",
    "remote",
    "visa_sponsorship",
    "salary",
    "currency",
    "url",
    "posted_at",
    "closes_at",
    "source",
)

TRUE_VALUES = {"true", "1", "yes", "ja", "y", "t"}
FALSE_VALUES = {"false", "0", "no", "nein", "n", "f", ""}


def header_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", str(name or "").lower())


def parse_timestamp(value: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        if len(text) == 10 and text[4] == "-" and text[7] == "-":
            parsed = datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        else:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                parsed = parsed.replace(tzinfo=timezone.utc)
            parsed = parsed.astimezone(timezone.utc)
    except ValueError:
        return None
    return parsed.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_date(value: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    try:
        return datetime.strptime(text, "%Y-%m-%d").strftime("%Y-%m-%d")
    except ValueError:
        return None


def parse_salary(value: str) -> str:
    text = str(value or "").strip()
    if not text:
        return ""
    if "," in text and "." not in text:
        cleaned = text.replace(",", ".")
    else:
        cleaned = text.replace(",", "")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        return None
    return str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def parse_bool(value: str):
    text = str(value or "").strip().lower()
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    return None


def read_rows(path: str):
    if path == "-":
        text = sys.stdin.read()
        name = "stdin"
    else:
        name = path
        text = Path(path).read_text(encoding="utf-8")
    stripped = text.lstrip()
    if stripped.startswith("[") or stripped.startswith("{"):
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "jobs", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
            else:
                raise ValueError("JSON object must contain a rows, jobs, items or data array")
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects or an object with a rows array")
        rows = []
        for index, row in enumerate(data, start=1):
            if not isinstance(row, dict):
                raise ValueError(f"JSON row {index} is not an object")
            rows.append((index, {str(k): ("" if v is None else v) for k, v in row.items()}))
        return name, rows
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise ValueError("CSV input has no header row")
    rows = []
    for index, row in enumerate(reader, start=2):
        rows.append((index, {str(k): ("" if v is None else v) for k, v in row.items()}))
    return name, rows


def normalize_row(raw: dict, row_number: int, generated_id: str) -> tuple[dict, list[dict]]:
    warnings: list[dict] = []

    def warn(code: str, field: str) -> None:
        warnings.append({"row": row_number, "code": code, "field": field})

    data = {field: "" for field in FIELDS}
    present = set()
    for key, value in raw.items():
        canonical = ALIASES.get(header_key(key))
        if canonical:
            data[canonical] = str(value or "").strip()
            present.add(canonical)

    job_id = data["job_id"]
    if not job_id:
        job_id = generated_id
        warn("missing_job_id", "job_id")

    title = data["title"]
    if "title" in present and not title:
        warn("missing_title", "title")

    remote = parse_bool(data["remote"])
    if remote is None:
        warn("invalid_remote", "remote")
        remote = False

    visa = parse_bool(data["visa_sponsorship"])
    if visa is None:
        warn("invalid_visa", "visa_sponsorship")
        visa = False

    salary = parse_salary(data["salary"])
    if salary is None:
        warn("invalid_salary", "salary")
        salary = ""
    elif salary.startswith("-") and Decimal(salary) < 0:
        warn("negative_salary", "salary")

    currency = data["currency"].upper() or "EUR"
    if not re.fullmatch(r"[A-Z]{3}", currency):
        warn("invalid_currency", "currency")

    url = data["url"]
    if url and not re.match(r"^https?://", url, re.I):
        warn("invalid_url", "url")
        url = ""

    posted_at = parse_timestamp(data["posted_at"])
    if posted_at is None:
        warn("invalid_timestamp", "posted_at")
        posted_at = ""

    closes_at = parse_date(data["closes_at"])
    if closes_at is None:
        warn("invalid_date", "closes_at")
        closes_at = ""

    captured_at = parse_timestamp(data["captured_at"])
    if captured_at is None:
        warn("invalid_timestamp", "captured_at")
        captured_at = ""

    record = {
        "job_id": job_id,
        "title": title,
        "employer": data["employer"],
        "country": data["country"].upper() if len(data["country"]) <= 3 else data["country"],
        "city": data["city"],
        "remote": remote,
        "visa_sponsorship": visa,
        "salary": salary,
        "currency": currency,
        "url": url,
        "posted_at": posted_at,
        "closes_at": closes_at,
        "captured_at": captured_at,
        "source": data["source"] or "import",
    }
    return record, warnings


def normalize_rows(rows):
    jobs = []
    duplicates = []
    warnings = []
    seen = {}
    for row_number, raw in rows:
        record, row_warnings = normalize_row(raw, row_number, f"ROLE-{len(jobs) + 1:04d}")
        job_id = record["job_id"]
        if job_id in seen:
            duplicates.append({
                "row": row_number,
                "job_id": job_id,
                "duplicate_of_row": seen[job_id],
                "reason": "job_id",
            })
            continue
        seen[job_id] = row_number
        jobs.append(record)
        warnings.extend(row_warnings)
    return jobs, duplicates, warnings


def build_report(rows_read: int, jobs: list[dict], duplicates: list[dict], warnings: list[dict]) -> dict:
    warning_counts = Counter(item["code"] for item in warnings)
    countries = Counter(job["country"] or "unknown" for job in jobs)
    currencies = Counter(job["currency"] or "unknown" for job in jobs)
    remote_counts = Counter("remote" if job["remote"] else "onsite" for job in jobs)
    visa_counts = Counter("visa" if job["visa_sponsorship"] else "no_visa" for job in jobs)
    return {
        "accepted": len(jobs),
        "duplicates": len(duplicates),
        "rows_read": rows_read,
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "country_counts": dict(sorted(countries.items())),
        "currency_counts": dict(sorted(currencies.items())),
        "remote_counts": dict(sorted(remote_counts.items())),
        "visa_counts": dict(sorted(visa_counts.items())),
        "warnings": warnings,
        "duplicate_rows": duplicates,
    }


def load_snapshot(path: str):
    name, rows = read_rows(path)
    jobs, duplicates, warnings = normalize_rows(rows)
    report = build_report(len(rows), jobs, duplicates, warnings)
    return name, jobs, report


def compare_snapshots(old_jobs: list[dict], new_jobs: list[dict]) -> list[dict]:
    old_by_id = {job["job_id"]: job for job in old_jobs}
    new_by_id = {job["job_id"]: job for job in new_jobs}
    changes = []

    def row(job: dict, change_type: str, changed_fields: dict | None = None) -> dict:
        return {
            "job_id": job["job_id"],
            "change_type": change_type,
            "title": job["title"],
            "employer": job["employer"],
            "country": job["country"],
            "city": job["city"],
            "remote": job["remote"],
            "visa_sponsorship": job["visa_sponsorship"],
            "salary": job["salary"],
            "currency": job["currency"],
            "url": job["url"],
            "posted_at": job["posted_at"],
            "closes_at": job["closes_at"],
            "changed_fields": changed_fields or {},
        }

    for job_id in sorted(set(old_by_id) | set(new_by_id)):
        old = old_by_id.get(job_id)
        new = new_by_id.get(job_id)
        if old is None and new is not None:
            changes.append(row(new, "new"))
        elif new is None and old is not None:
            changes.append(row(old, "closed"))
        elif old is not None and new is not None:
            diff = {}
            for field in REVIEW_FIELDS:
                if old.get(field) != new.get(field):
                    diff[field] = {"from": old.get(field), "to": new.get(field)}
            if diff:
                changes.append(row(new, "changed", diff))
    order = {"new": 0, "changed": 1, "closed": 2}
    changes.sort(key=lambda item: (order[item["change_type"]], item["job_id"]))
    return changes


def summarize_changes(changes: list[dict], old_jobs: list[dict], new_jobs: list[dict]) -> dict:
    counts = Counter(item["change_type"] for item in changes)
    common = set(job["job_id"] for job in old_jobs) & set(job["job_id"] for job in new_jobs)
    changed_ids = {item["job_id"] for item in changes if item["change_type"] == "changed"}
    return {
        "added": counts["new"],
        "changed": counts["changed"],
        "closed": counts["closed"],
        "unchanged": len(common) - len(changed_ids),
    }


def format_value(value) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value) if value not in (None, "") else "not provided"


def render_review_md(old_name: str, new_name: str, old_report: dict, new_report: dict, summary: dict, changes: list[dict]) -> str:
    lines = [
        "# Relocation job change review",
        "",
        f"Generated by {GENERATED_BY}.",
        "",
        f"- Old snapshot: `{old_name}` ({old_report['rows_read']} rows read, {old_report['accepted']} accepted, "
        f"{old_report['warnings_count']} warnings)",
        f"- New snapshot: `{new_name}` ({new_report['rows_read']} rows read, {new_report['accepted']} accepted, "
        f"{new_report['warnings_count']} warnings)",
        "",
        "| Change | Roles |",
        "| --- | --- |",
        f"| Added | {summary['added']} |",
        f"| Changed | {summary['changed']} |",
        f"| Closed | {summary['closed']} |",
        f"| Unchanged | {summary['unchanged']} |",
        "",
        "## Added roles",
        "",
    ]
    groups = {"new": "Added roles", "changed": "Changed roles", "closed": "Closed roles"}
    for change_type in ("new", "changed", "closed"):
        if change_type != "new":
            lines.extend([f"## {groups[change_type]}", ""])
        items = [item for item in changes if item["change_type"] == change_type]
        if not items:
            lines.append(f"No {change_type} roles." if change_type != "closed" else "No closed roles.")
            lines.append("")
            continue
        for item in items:
            salary = f"{item['salary']} {item['currency']}" if item["salary"] else "salary not provided"
            visa = "visa sponsorship yes" if item["visa_sponsorship"] else "visa sponsorship no"
            label = item["title"] or "(untitled role)"
            lines.append(f"- **{item['job_id']}** {label} at {item['employer'] or 'unknown employer'} "
                         f"({item['country'] or 'unknown country'}, {visa}, {salary})")
            if item["url"]:
                lines.append(f"  - URL: {item['url']}")
            if change_type == "changed":
                for field, values in item["changed_fields"].items():
                    lines.append(f"  - {field}: {format_value(values['from'])} -> {format_value(values['to'])}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def write_review(out_dir: str, old_name: str, new_name: str, old_jobs, new_jobs, old_report, new_report):
    changes = compare_snapshots(old_jobs, new_jobs)
    summary = summarize_changes(changes, old_jobs, new_jobs)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    payload = {
        "generated_by": GENERATED_BY,
        "old": old_name,
        "new": new_name,
        "summary": summary,
        "changes": changes,
    }
    (out / "changes.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    csv_buffer = io.StringIO()
    writer = csv.writer(csv_buffer, lineterminator="\n")
    writer.writerow([
        "Job ID", "Change Type", "Title", "Employer", "Country", "City", "Remote",
        "Visa Sponsorship", "Salary", "Currency", "Changed Fields", "URL",
    ])
    for item in changes:
        writer.writerow([
            item["job_id"],
            item["change_type"],
            item["title"],
            item["employer"],
            item["country"],
            item["city"],
            "true" if item["remote"] else "false",
            "true" if item["visa_sponsorship"] else "false",
            item["salary"],
            item["currency"],
            "; ".join(item["changed_fields"].keys()),
            item["url"],
        ])
    (out / "changes.csv").write_text(csv_buffer.getvalue(), encoding="utf-8")

    (out / "review.md").write_text(
        render_review_md(old_name, new_name, old_report, new_report, summary, changes), encoding="utf-8"
    )

    warnings = [{**item, "snapshot": old_name} for item in old_report["warnings"]] + [
        {**item, "snapshot": new_name} for item in new_report["warnings"]
    ]
    warning_counts = Counter(item["code"] for item in warnings)
    report = {
        "generated_by": GENERATED_BY,
        "old": old_name,
        "new": new_name,
        "summary": summary,
        "rows_old": old_report["rows_read"],
        "rows_new": new_report["rows_read"],
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "warnings": warnings,
        "old_report": old_report,
        "new_report": new_report,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return summary, out


def filter_jobs(jobs: list[dict], args) -> list[dict]:
    selected = []
    country = (args.country or "").strip().upper()
    currency = (args.currency or "").strip().upper()
    minimum = None
    if args.min_salary is not None:
        minimum = Decimal(str(args.min_salary))
    for job in jobs:
        if country and (job["country"] or "").upper() != country:
            continue
        if args.visa_only and not job["visa_sponsorship"]:
            continue
        if args.remote_only and not job["remote"]:
            continue
        if currency and (job["currency"] or "").upper() != currency:
            continue
        if minimum is not None:
            if not job["salary"]:
                continue
            if Decimal(job["salary"]) < minimum:
                continue
        selected.append(job)
    return selected


def render_shortlist(selected: list[dict], fmt: str, filters: dict) -> str:
    if fmt == "json":
        return json.dumps({"count": len(selected), "filters": filters, "jobs": selected}, indent=2) + "\n"
    if fmt == "csv":
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow([
            "job_id", "title", "employer", "country", "city", "remote",
            "visa_sponsorship", "salary", "currency", "url",
        ])
        for job in selected:
            writer.writerow([
                job["job_id"], job["title"], job["employer"], job["country"], job["city"],
                "true" if job["remote"] else "false",
                "true" if job["visa_sponsorship"] else "false",
                job["salary"], job["currency"], job["url"],
            ])
        return buffer.getvalue()
    if not selected:
        return "No roles match these filters.\n"
    rows = [
        (
            job["job_id"],
            job["country"] or "-",
            "yes" if job["visa_sponsorship"] else "no",
            f"{job['salary']} {job['currency']}" if job["salary"] else "not provided",
            f"{job['title'] or '(untitled role)'} @ {job['employer'] or 'unknown employer'}",
        )
        for job in selected
    ]
    headers = ("JOB ID", "COUNTRY", "VISA", "SALARY", "ROLE")
    widths = [max(len(headers[i]), *(len(row[i]) for row in rows)) for i in range(4)]
    lines = ["  ".join(headers[i].ljust(widths[i]) for i in range(4)) + "  " + headers[4]]
    for row in rows:
        lines.append("  ".join(row[i].ljust(widths[i]) for i in range(4)) + "  " + row[4])
    return "\n".join(lines) + "\n"


def compute_payback(hours_saved_weekly: Decimal, hourly_rate: Decimal, saas_monthly: Decimal, pack_price: Decimal) -> dict:
    weeks = Decimal(52)
    months = Decimal(12)
    days = Decimal(30)

    def money(value: Decimal) -> str:
        return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))

    time_value = hours_saved_weekly * weeks / months * hourly_rate
    monthly_benefit = time_value + saas_monthly
    payback_days = None if monthly_benefit <= 0 else pack_price / (monthly_benefit / days)
    first_year = monthly_benefit * months - pack_price
    return {
        "inputs": {
            "hours_saved_weekly": str(hours_saved_weekly),
            "hourly_rate_usd": str(hourly_rate),
            "saas_monthly_usd": str(saas_monthly),
            "pack_price_usd": str(pack_price),
            "weeks_per_year": "52",
        },
        "monthly_time_value_usd": money(time_value),
        "monthly_benefit_usd": money(monthly_benefit),
        "payback_days": None if payback_days is None else money(payback_days),
        "first_year_net_usd": money(first_year),
        "pack_url": PACK_URL,
    }


def call_error(message: str) -> int:
    print(f"relocate-ops: {message}", file=sys.stderr)
    return 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="relocate-ops",
        description="Audit, diff and shortlist Relocate.me-style relocation job snapshots locally.",
    )
    parser.add_argument("--version", action="version", version=GENERATED_BY)
    sub = parser.add_subparsers(dest="command", required=True)

    audit = sub.add_parser("audit", help="validate a job export and print a JSON quality report")
    audit.add_argument("input", help="CSV or JSON file, or - for stdin")
    audit.add_argument("--strict", action="store_true", help="exit 1 when duplicates or warnings exist")

    review = sub.add_parser("review", help="diff two snapshots into a manual change review")
    review.add_argument("old", help="older snapshot (CSV or JSON)")
    review.add_argument("new", help="newer snapshot (CSV or JSON)")
    review.add_argument("--out", required=True, help="directory for changes.json, changes.csv, review.md and report.json")
    review.add_argument("--strict", action="store_true", help="exit 1 when duplicates or warnings exist")

    shortlist = sub.add_parser("shortlist", help="filter relocation roles by country, visa, remote and salary")
    shortlist.add_argument("input", help="CSV or JSON file, or - for stdin")
    shortlist.add_argument("--country", help="two-letter country code such as DE or NL")
    shortlist.add_argument("--visa-only", action="store_true", help="keep roles with visa sponsorship")
    shortlist.add_argument("--remote-only", action="store_true", help="keep remote roles")
    shortlist.add_argument("--min-salary", help="minimum annual salary in the selected currency")
    shortlist.add_argument("--currency", help="three-letter currency code such as EUR")
    shortlist.add_argument("--format", choices=("table", "json", "csv"), default="table")

    payback = sub.add_parser("payback", help="model time saved and payback for the $79 ops pack")
    payback.add_argument("--hours-saved-weekly", default="5")
    payback.add_argument("--hourly-rate", default="45")
    payback.add_argument("--saas-monthly", default="0")
    payback.add_argument("--pack-price", default="79")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "audit":
            _, jobs, report = load_snapshot(args.input)
            print(json.dumps(report, indent=2, sort_keys=True))
            if args.strict and (report["duplicates"] or report["warnings_count"]):
                return 1
            return 0

        if args.command == "review":
            old_name, old_jobs, old_report = load_snapshot(args.old)
            new_name, new_jobs, new_report = load_snapshot(args.new)
            summary, out = write_review(args.out, old_name, new_name, old_jobs, new_jobs, old_report, new_report)
            result = {
                "added": summary["added"],
                "changed": summary["changed"],
                "closed": summary["closed"],
                "out": str(out),
                "rows_new": new_report["rows_read"],
                "rows_old": old_report["rows_read"],
                "unchanged": summary["unchanged"],
                "warnings_count": old_report["warnings_count"] + new_report["warnings_count"],
            }
            print(json.dumps(result))
            if args.strict and (result["warnings_count"] or old_report["duplicates"] or new_report["duplicates"]):
                return 1
            return 0

        if args.command == "shortlist":
            _, jobs, _ = load_snapshot(args.input)
            selected = filter_jobs(jobs, args)
            filters = {
                "country": args.country,
                "visa_only": args.visa_only,
                "remote_only": args.remote_only,
                "min_salary": args.min_salary,
                "currency": args.currency,
            }
            sys.stdout.write(render_shortlist(selected, args.format, filters))
            return 0

        if args.command == "payback":
            try:
                result = compute_payback(
                    Decimal(str(args.hours_saved_weekly)),
                    Decimal(str(args.hourly_rate)),
                    Decimal(str(args.saas_monthly)),
                    Decimal(str(args.pack_price)),
                )
            except InvalidOperation as exc:
                return call_error(f"invalid payback number: {exc}")
            print(json.dumps(result, indent=2))
            return 0

        return call_error(f"unknown command {args.command}")
    except FileNotFoundError as exc:
        return call_error(f"file not found: {exc.filename}")
    except (ValueError, InvalidOperation, json.JSONDecodeError) as exc:
        return call_error(str(exc))


if __name__ == "__main__":
    sys.exit(main())
