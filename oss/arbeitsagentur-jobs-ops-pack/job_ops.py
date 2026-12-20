#!/usr/bin/env python3
"""job-ops: turn Arbeitsagentur job exports into a clean, duplicate-free alert feed.

Reads CSV or JSON job exports (including the 5-column schema shipped in the
Arbeitsagentur Jobs Ops Pack), normalizes columns and job fields, drops repeated
job references, flags bad rows instead of crashing, and writes:

  jobs.jsonl        canonical records
  jobs_handoff.json alert-ready payload
  sheets.csv        Google Sheets-importable table
  duplicates.csv    dropped duplicate rows
  report.json       counts and warnings

The `monitor` command keeps a local state file per monitor id and emits only new
or changed jobs, mirroring the onlyChanges + monitorId pattern for an n8n run.

Standard library only. Python 3.11+.

Paid sibling pack (n8n workflow, 500-row sample, Notion blueprint, ROI sheet):
https://benthepythondev.gumroad.com/l/zepsx?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

VERSION = "1.0.0"
PACK_PRICE_USD = Decimal("99")
PACK_URL = (
    "https://benthepythondev.gumroad.com/l/zepsx"
    "?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"
)
PACK_DEFAULTS = {
    "hours_saved_weekly": Decimal("4"),
    "hourly_rate_usd": Decimal("65"),
    "replaced_saas_monthly_usd": Decimal("0"),
}

ALIASES: dict[str, tuple[str, ...]] = {
    "job_id": ("job id", "id", "reference", "ref", "reference number"),
    "title": ("title", "job title", "position"),
    "occupation": ("occupation", "beruf", "occupation label"),
    "employer": ("employer", "company", "company name", "entity name"),
    "city": ("city", "location", "ort", "work location"),
    "region": ("region", "state", "bundesland"),
    "remote": ("remote", "home office possible", "homeoffice"),
    "remote_type": ("remote type", "home office type", "homeoffice type"),
    "full_time": ("full time", "fulltime", "is full time"),
    "published_at": ("published at", "published", "date posted", "created at"),
    "entry_date": ("entry date", "start date"),
    "url": ("url", "link", "job url", "application url"),
    "salary": ("salary", "comp amount", "metric value", "compensation", "gehalt"),
    "currency": ("currency", "curr"),
    "source": ("source", "channel", "board"),
    "captured_at": ("captured at", "fetched at", "captured", "timestamp", "date"),
}

SHEETS_HEADERS = (
    "Job ID",
    "Title",
    "Occupation",
    "Employer",
    "City",
    "Region",
    "Remote",
    "Remote Type",
    "Full Time",
    "Salary",
    "Currency",
    "Published At",
    "Entry Date",
    "URL",
)

MONITOR_HEADERS = SHEETS_HEADERS + ("Change Type",)

FINGERPRINT_FIELDS = (
    "job_id",
    "title",
    "occupation",
    "employer",
    "city",
    "region",
    "remote",
    "remote_type",
    "full_time",
    "published_at",
    "entry_date",
    "url",
    "salary",
    "currency",
)

EMPTY_TOKENS = {"", "null", "none", "nan"}
TRUE_TOKENS = {"true", "1", "yes", "y", "ja", "wahr"}
FALSE_TOKENS = {"false", "0", "no", "n", "nein", "falsch"}
CURRENCY_RE = re.compile(r"^[A-Z]{3}$")

WARNING_CODES = (
    "invalid_currency",
    "invalid_date",
    "invalid_full_time",
    "invalid_remote",
    "invalid_salary",
    "invalid_timestamp",
    "invalid_url",
    "missing_job_id",
    "negative_salary",
)

CANONICAL_FIELDS = (
    "job_id",
    "title",
    "occupation",
    "employer",
    "city",
    "region",
    "remote",
    "remote_type",
    "full_time",
    "published_at",
    "entry_date",
    "url",
    "salary",
    "currency",
    "source",
    "captured_at",
)

SCHEMA_DOC = {
    "fields": list(CANONICAL_FIELDS),
    "aliases": {key: list(names) for key, names in ALIASES.items()},
    "warning_codes": list(WARNING_CODES),
    "input_formats": ["UTF-8 CSV", "JSON array or object (rows/jobs/items/data)", "5-column pack schema CSV"],
}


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
        text = sys.stdin.read()
    else:
        text = Path(path).read_text(encoding="utf-8")
    stripped = text.lstrip()
    if path.lower().endswith(".json") or stripped[:1] in ("[", "{"):
        data = json.loads(text)
        if isinstance(data, dict):
            for key in ("rows", "jobs", "items", "data"):
                if isinstance(data.get(key), list):
                    data = data[key]
                    break
        if not isinstance(data, list):
            raise ValueError("JSON input must be a list of objects or an object with a rows, jobs, items or data array")
        return [row for row in data if isinstance(row, dict)]
    return _parse_csv(text)


def _parse_bool(value: str) -> tuple[bool | None, bool]:
    """Return (value, valid). Blank is valid and yields None."""
    text = value.strip().lower()
    if not text:
        return None, True
    if text in TRUE_TOKENS:
        return True, True
    if text in FALSE_TOKENS:
        return False, True
    return None, False


def _parse_timestamp(value: str) -> str | None:
    text = value.strip()
    if not text:
        return None
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            dt = datetime.fromisoformat(text).replace(tzinfo=timezone.utc)
        else:
            dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None


def _parse_date(value: str) -> str | None:
    text = value.strip()
    if not text:
        return None
    try:
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
            return datetime.fromisoformat(text).date().isoformat()
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.date().isoformat()
    except ValueError:
        return None


def _parse_decimal(value: str) -> tuple[str | None, str | None]:
    """Return (decimal string, warning code) for a salary cell."""
    text = value.strip()
    if not text:
        return None, None
    cleaned = text.replace(",", ".")
    if cleaned.lower() in EMPTY_TOKENS:
        return None, None
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        return None, "invalid_salary"
    if not amount.is_finite():
        return None, "invalid_salary"
    amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if amount < 0:
        return format(amount, "f"), "negative_salary"
    return format(amount, "f"), None


def _map_row(row: dict, row_number: int, warnings: list[dict]) -> dict:
    canonical: dict[str, str] = {}
    for raw_key, raw_value in row.items():
        if raw_key is None:
            continue
        key = ALIAS_LOOKUP.get(_norm_key(str(raw_key)))
        if key and key not in canonical:
            canonical[key] = _clean(raw_value)

    def warn(code: str, field: str) -> None:
        warnings.append({"row": row_number, "code": code, "field": field})

    job_id = canonical.get("job_id", "")
    if not job_id:
        job_id = f"JOB-{row_number:04d}"
        warn("missing_job_id", "job_id")

    title = canonical.get("title", "")

    remote_raw = canonical.get("remote", "")
    remote, ok = _parse_bool(remote_raw)
    if not ok:
        warn("invalid_remote", "remote")
        remote = False
    remote = bool(remote)

    full_time_raw = canonical.get("full_time", "")
    full_time, ok = _parse_bool(full_time_raw)
    if not ok:
        warn("invalid_full_time", "full_time")
        full_time = False
    full_time = bool(full_time)

    published_raw = canonical.get("published_at", "")
    published_at = _parse_timestamp(published_raw) if published_raw else None
    if published_raw and published_at is None:
        warn("invalid_timestamp", "published_at")

    entry_raw = canonical.get("entry_date", "")
    entry_date = _parse_date(entry_raw) if entry_raw else None
    if entry_raw and entry_date is None:
        warn("invalid_date", "entry_date")

    url = canonical.get("url", "")
    if url and not re.match(r"^https?://", url):
        warn("invalid_url", "url")
        url = ""

    salary, salary_warning = _parse_decimal(canonical.get("salary", ""))
    if salary_warning:
        warn(salary_warning, "salary")

    currency = canonical.get("currency", "").upper() or "EUR"
    if not CURRENCY_RE.match(currency):
        warn("invalid_currency", "currency")

    captured_raw = canonical.get("captured_at", "")
    captured_at = _parse_timestamp(captured_raw) if captured_raw else None
    if captured_raw and captured_at is None:
        warn("invalid_timestamp", "captured_at")

    return {
        "job_id": job_id,
        "title": title,
        "occupation": canonical.get("occupation", ""),
        "employer": canonical.get("employer", ""),
        "city": canonical.get("city", ""),
        "region": canonical.get("region", ""),
        "remote": remote,
        "remote_type": canonical.get("remote_type", ""),
        "full_time": full_time,
        "published_at": published_at,
        "entry_date": entry_date,
        "url": url,
        "salary": salary,
        "currency": currency,
        "source": canonical.get("source", "import"),
        "captured_at": captured_at,
    }


def _fingerprint(job: dict) -> str:
    payload = {field: job.get(field) for field in FINGERPRINT_FIELDS}
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()[:16]


def normalize_rows(rows: list[dict]) -> tuple[list[dict], list[dict], list[dict]]:
    """Return (jobs, duplicates, warnings). First row wins for a repeated job id."""
    warnings: list[dict] = []
    jobs: list[dict] = []
    duplicates: list[dict] = []
    seen: dict[str, int] = {}
    for row_number, row in enumerate(rows, start=1):
        job = _map_row(row, row_number, warnings)
        job_id = job["job_id"]
        if job_id in seen:
            duplicates.append({
                "row": row_number,
                "job_id": job_id,
                "duplicate_of_row": seen[job_id],
                "reason": "job_id",
            })
            continue
        seen[job_id] = row_number
        jobs.append(job)
    return jobs, duplicates, warnings


def build_report(rows: list[dict], jobs: list[dict], duplicates: list[dict], warnings: list[dict]) -> dict:
    city_counts: dict[str, int] = {}
    currency_counts: dict[str, int] = {}
    remote_count = 0
    for job in jobs:
        city = job["city"] or "unknown"
        city_counts[city] = city_counts.get(city, 0) + 1
        currency_counts[job["currency"]] = currency_counts.get(job["currency"], 0) + 1
        if job["remote"]:
            remote_count += 1
    warning_counts: dict[str, int] = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1
    return {
        "rows_read": len(rows),
        "accepted": len(jobs),
        "duplicates": len(duplicates),
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "city_counts": dict(sorted(city_counts.items())),
        "currency_counts": dict(sorted(currency_counts.items())),
        "remote_counts": {"remote": remote_count, "onsite": len(jobs) - remote_count},
        "warnings": warnings,
        "attribution": {
            "tool": "job-ops",
            "version": VERSION,
            "license": "MIT",
            "pack_url": PACK_URL,
            "pack_price_usd": str(PACK_PRICE_USD),
        },
    }


def _write_json(path: Path, obj) -> None:
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _sheet_row(job: dict) -> dict:
    return {
        "Job ID": job["job_id"],
        "Title": job["title"],
        "Occupation": job["occupation"],
        "Employer": job["employer"],
        "City": job["city"],
        "Region": job["region"],
        "Remote": "true" if job["remote"] else "false",
        "Remote Type": job["remote_type"],
        "Full Time": "true" if job["full_time"] else "false",
        "Salary": job["salary"] or "",
        "Currency": job["currency"],
        "Published At": job["published_at"] or "",
        "Entry Date": job["entry_date"] or "",
        "URL": job["url"],
    }


def _write_csv(path: Path, headers: tuple[str, ...], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(headers), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_normalize(out: Path, jobs: list[dict], duplicates: list[dict], report: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "jobs.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for job in jobs:
            handle.write(json.dumps(job, sort_keys=True, ensure_ascii=False) + "\n")
    _write_json(out / "jobs_handoff.json", {
        "generated_by": f"job-ops {VERSION}",
        "count": len(jobs),
        "jobs": jobs,
    })
    _write_csv(out / "sheets.csv", SHEETS_HEADERS, [_sheet_row(job) for job in jobs])
    _write_csv(out / "duplicates.csv", ("row", "job_id", "duplicate_of_row", "reason"), duplicates)
    _write_json(out / "report.json", report)


def write_monitor(out: Path, changed: list[dict], duplicates: list[dict], report: dict) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with (out / "new_jobs.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for item in changed:
            record = dict(item["job"])
            record["change_type"] = item["change_type"]
            handle.write(json.dumps(record, sort_keys=True, ensure_ascii=False) + "\n")
    _write_json(out / "new_jobs.json", {
        "generated_by": f"job-ops {VERSION}",
        "monitor_id": report["monitor_id"],
        "count": len(changed),
        "jobs": [
            {**item["job"], "change_type": item["change_type"]}
            for item in changed
        ],
    })
    sheet_rows = []
    for item in changed:
        row = _sheet_row(item["job"])
        row["Change Type"] = item["change_type"]
        sheet_rows.append(row)
    _write_csv(out / "new_jobs.csv", MONITOR_HEADERS, sheet_rows)
    _write_csv(out / "duplicates.csv", ("row", "job_id", "duplicate_of_row", "reason"), duplicates)
    _write_json(out / "report.json", report)


def _load_state(path: Path) -> dict:
    if not path.exists():
        return {"version": 1, "monitor_id": "", "jobs": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), dict):
        raise ValueError(f"state file {path} is not a job-ops monitor state")
    return data


def _save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(state, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(payload)
        os.replace(tmp_name, path)
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def run_monitor(rows_list: list[dict], monitor_id: str, state_path: Path, now: str, dry_run: bool) -> tuple[list[dict], list[dict], dict, dict]:
    jobs, duplicates, warnings = normalize_rows(rows_list)
    state = _load_state(state_path)
    if state.get("monitor_id") and state["monitor_id"] != monitor_id:
        raise ValueError(
            f"state file {state_path} belongs to monitor_id {state['monitor_id']!r}, not {monitor_id!r}"
        )
    state["monitor_id"] = monitor_id
    known = state["jobs"]
    changed: list[dict] = []
    new_count = 0
    changed_count = 0
    unchanged_count = 0
    for job in jobs:
        fingerprint = _fingerprint(job)
        previous = known.get(job["job_id"])
        if previous is None:
            change_type = "new"
            new_count += 1
        elif previous.get("fingerprint") != fingerprint:
            change_type = "changed"
            changed_count += 1
        else:
            unchanged_count += 1
            previous["last_seen"] = now
            continue
        entry = dict(previous or {})
        entry["fingerprint"] = fingerprint
        if change_type == "new":
            entry["first_seen"] = now
        else:
            entry["last_changed"] = now
        entry["last_seen"] = now
        known[job["job_id"]] = entry
        changed.append({"job": job, "change_type": change_type})
    report = build_report(rows_list, jobs, duplicates, warnings)
    report.update({
        "monitor_id": monitor_id,
        "new": new_count,
        "changed": changed_count,
        "unchanged": unchanged_count,
        "state_file": str(state_path),
        "dry_run": dry_run,
    })
    return changed, duplicates, report, state


def compute_payback(
    hours_saved_weekly: Decimal,
    hourly_rate_usd: Decimal,
    replaced_saas_monthly_usd: Decimal,
    pack_price_usd: Decimal,
) -> dict:
    weeks_per_year = Decimal("52")
    days_per_month = Decimal("30.44")
    monthly_time_value = (hours_saved_weekly * hourly_rate_usd * weeks_per_year / Decimal("12")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    monthly_benefit = (monthly_time_value + replaced_saas_monthly_usd).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    if monthly_benefit > 0:
        payback_days = (pack_price_usd / (monthly_benefit / days_per_month)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        payback_days_out = format(payback_days, "f")
    else:
        payback_days_out = None
    first_year_net = (monthly_benefit * Decimal("12") - pack_price_usd).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    return {
        "inputs": {
            "hours_saved_weekly": format(hours_saved_weekly, "f"),
            "hourly_rate_usd": format(hourly_rate_usd, "f"),
            "replaced_saas_monthly_usd": format(replaced_saas_monthly_usd, "f"),
            "pack_price_usd": format(pack_price_usd, "f"),
        },
        "monthly_time_value_usd": format(monthly_time_value, "f"),
        "monthly_benefit_usd": format(monthly_benefit, "f"),
        "payback_days": payback_days_out,
        "first_year_net_usd": format(first_year_net, "f"),
        "note": "Editable model inputs, not a guarantee of savings.",
    }


def build_dataset(rows: list[dict]) -> dict:
    jobs, duplicates, warnings = normalize_rows(rows)
    return {
        "jobs": jobs,
        "duplicates": duplicates,
        "warnings": warnings,
        "report": build_report(rows, jobs, duplicates, warnings),
    }


def _filter_jobs(jobs: list[dict], query: dict[str, list[str]]) -> list[dict]:
    def first(name: str) -> str:
        values = query.get(name) or []
        return values[0].strip() if values else ""

    needle = first("q").lower()
    city = first("city").lower()
    region = first("region").lower()
    currency = first("currency").upper()
    remote_raw = first("remote")
    full_time_raw = first("full_time")
    min_salary_raw = first("min_salary")

    remote_filter = None
    if remote_raw:
        remote_filter, ok = _parse_bool(remote_raw)
        if not ok:
            raise ValueError("remote must be a boolean (true/false)")

    full_time_filter = None
    if full_time_raw:
        full_time_filter, ok = _parse_bool(full_time_raw)
        if not ok:
            raise ValueError("full_time must be a boolean (true/false)")

    min_salary = None
    if min_salary_raw:
        try:
            min_salary = Decimal(min_salary_raw.replace(",", "."))
        except InvalidOperation as exc:
            raise ValueError("min_salary must be a number") from exc
        if not min_salary.is_finite():
            raise ValueError("min_salary must be a finite number")

    out: list[dict] = []
    for job in jobs:
        if city and job["city"].lower() != city:
            continue
        if region and job["region"].lower() != region:
            continue
        if currency and job["currency"].upper() != currency:
            continue
        if remote_filter is not None and bool(job["remote"]) != remote_filter:
            continue
        if full_time_filter is not None and bool(job["full_time"]) != full_time_filter:
            continue
        if min_salary is not None:
            if not job["salary"]:
                continue
            if Decimal(job["salary"]) < min_salary:
                continue
        if needle:
            haystack = " ".join([
                job["job_id"],
                job["title"],
                job["occupation"],
                job["employer"],
                job["city"],
                job["region"],
            ]).lower()
            if needle not in haystack:
                continue
        out.append(job)
    return out


class JobOpsApiHandler(BaseHTTPRequestHandler):
    dataset: dict = {}
    tool_version: str = VERSION

    def log_message(self, format, *args):  # noqa: A002
        return

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)
        jobs = self.dataset.get("jobs", [])
        if path == "/health":
            self._send_json(200, {"status": "ok", "tool": "job-ops", "version": self.tool_version})
            return
        if path == "/schema":
            self._send_json(200, {**SCHEMA_DOC, "tool": "job-ops", "version": self.tool_version})
            return
        if path == "/summary":
            self._send_json(200, self.dataset.get("report", {}))
            return
        if path == "/jobs":
            try:
                filtered = _filter_jobs(jobs, query)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, {"total": len(jobs), "count": len(filtered), "jobs": filtered})
            return
        if path.startswith("/jobs/"):
            job_id = unquote(path[len("/jobs/"):])
            match = next((job for job in jobs if job["job_id"] == job_id), None)
            if match is None:
                self._send_json(404, {"error": "job not found", "job_id": job_id})
                return
            self._send_json(200, match)
            return
        self._send_json(404, {"error": "not found", "path": path})

    def _method_not_allowed(self) -> None:
        self._send_json(405, {"error": "method not allowed"})

    do_POST = _method_not_allowed
    do_PUT = _method_not_allowed
    do_PATCH = _method_not_allowed
    do_DELETE = _method_not_allowed


def make_server(input_path: str, host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    rows = load_rows(input_path)
    dataset = build_dataset(rows)

    class Handler(JobOpsApiHandler):
        pass

    Handler.dataset = dataset
    return ThreadingHTTPServer((host, port), Handler)


def cmd_serve(args) -> int:
    server = make_server(args.input, args.host, args.port)
    print(json.dumps({
        "tool": "job-ops",
        "version": VERSION,
        "listening": f"http://{server.server_address[0]}:{server.server_address[1]}",
        "routes": ["/health", "/schema", "/summary", "/jobs", "/jobs/{job_id}"],
    }, sort_keys=True), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def _print_json(obj) -> None:
    print(json.dumps(obj, sort_keys=True, ensure_ascii=False))


def cmd_normalize(args) -> int:
    rows = load_rows(args.input)
    jobs, duplicates, warnings = normalize_rows(rows)
    report = build_report(rows, jobs, duplicates, warnings)
    out = Path(args.out)
    write_normalize(out, jobs, duplicates, report)
    summary = {
        "accepted": len(jobs),
        "duplicates": len(duplicates),
        "out": str(out),
        "rows_read": len(rows),
        "warnings_count": len(warnings),
    }
    if args.strict and (duplicates or warnings):
        summary["strict_failed"] = True
        _print_json(summary)
        return 1
    _print_json(summary)
    return 0


def cmd_audit(args) -> int:
    rows = load_rows(args.input)
    jobs, duplicates, warnings = normalize_rows(rows)
    report = build_report(rows, jobs, duplicates, warnings)
    _print_json(report)
    if args.strict and (duplicates or warnings):
        return 1
    return 0


def cmd_monitor(args) -> int:
    rows = load_rows(args.input)
    now = args.now or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    state_path = Path(args.state)
    changed, duplicates, report, state = run_monitor(rows, args.monitor_id, state_path, now, args.dry_run)
    out = Path(args.out)
    write_monitor(out, changed, duplicates, report)
    if not args.dry_run:
        _save_state(state_path, state)
    summary = {
        "accepted": report["accepted"],
        "changed": report["changed"],
        "duplicates": report["duplicates"],
        "monitor_id": args.monitor_id,
        "new": report["new"],
        "out": str(out),
        "rows_read": report["rows_read"],
        "unchanged": report["unchanged"],
        "warnings_count": report["warnings_count"],
    }
    if args.strict and (duplicates or report["warnings_count"]):
        summary["strict_failed"] = True
        _print_json(summary)
        return 1
    _print_json(summary)
    return 0


def cmd_payback(args) -> int:
    result = compute_payback(
        Decimal(str(args.hours_saved_weekly)),
        Decimal(str(args.hourly_rate)),
        Decimal(str(args.saas_monthly)),
        Decimal(str(args.pack_price)),
    )
    _print_json(result)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="job-ops",
        description="Normalize Arbeitsagentur job exports into a clean, duplicate-free alert feed.",
    )
    parser.add_argument("--version", action="version", version=f"job-ops {VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_norm = sub.add_parser("normalize", help="Normalize rows and write handoff files.")
    p_norm.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_norm.add_argument("--out", required=True, help="Output directory")
    p_norm.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_norm.set_defaults(func=cmd_normalize)

    p_audit = sub.add_parser("audit", help="Print the report as JSON without writing files.")
    p_audit.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_audit.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_audit.set_defaults(func=cmd_audit)

    p_mon = sub.add_parser("monitor", help="Emit only new or changed jobs and update a monitor state file.")
    p_mon.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_mon.add_argument("--state", required=True, help="Path to the monitor state JSON file")
    p_mon.add_argument("--out", required=True, help="Output directory")
    p_mon.add_argument("--monitor-id", default="arbeitsagentur-jobs", help="Stable name for this saved search")
    p_mon.add_argument("--now", help="Override the run timestamp (ISO 8601, for reproducible runs)")
    p_mon.add_argument("--dry-run", action="store_true", help="Do not update the state file")
    p_mon.add_argument("--strict", action="store_true", help="Exit 1 when duplicates or warnings exist")
    p_mon.set_defaults(func=cmd_monitor)

    p_pay = sub.add_parser("payback", help="Model monthly value, payback days and first-year net.")
    p_pay.add_argument("--hours-saved-weekly", default=str(PACK_DEFAULTS["hours_saved_weekly"]))
    p_pay.add_argument("--hourly-rate", default=str(PACK_DEFAULTS["hourly_rate_usd"]))
    p_pay.add_argument("--saas-monthly", default=str(PACK_DEFAULTS["replaced_saas_monthly_usd"]))
    p_pay.add_argument("--pack-price", default=str(PACK_PRICE_USD))
    p_pay.set_defaults(func=cmd_payback)

    p_serve = sub.add_parser("serve", help="Serve normalized jobs over a local read-only JSON API.")
    p_serve.add_argument("input", help="CSV or JSON file, or - for stdin")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind address (default 127.0.0.1)")
    p_serve.add_argument("--port", type=int, default=8765, help="Port (default 8765, 0 picks a free port)")
    p_serve.set_defaults(func=cmd_serve)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"job-ops: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
