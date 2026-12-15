#!/usr/bin/env python3
"""Build the Remote Jobs Ops Pack ZIP from the committed source files or refresh its 500-row Jobicy sample.

Product: Remote Jobs Ops Pack
Gumroad: https://benthepythondev.gumroad.com/l/wbpri ($99 one-time)

The pack ships five files in one ZIP:
  remote-jobs-ops-pack_workflow.json     4-node n8n workflow with real Jobicy request and normalization code
  remote-jobs-ops-pack_sample_500.csv    500 real Jobicy remote job rows fetched 2026-12-15
  NOTION_TEMPLATE.md                     2-database Notion blueprint with 3 saved views
  remote-jobs-ops-pack_calculator.csv    spreadsheet ROI model with live formulas
  PLAYBOOK.md                            setup guide, column dictionary, limits and license

  python3 scripts/build_remote_jobs_ops_pack.py             # rebuild the ZIP from committed files
  python3 scripts/build_remote_jobs_ops_pack.py --fetch     # refetch the 500-row Jobicy snapshot, then rebuild
  python3 scripts/build_remote_jobs_ops_pack.py --check     # fail when the committed CSV or ZIP is stale
"""
from __future__ import annotations

import argparse
import ast
import csv
import hashlib
import io
import json
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "remote-jobs-ops-pack"
ZIP_PATH = PACK / "files" / "remote-jobs-ops-pack.zip"
SAMPLE_CSV = PACK / "remote-jobs-ops-pack_sample_500.csv"
WORKFLOW = PACK / "remote-jobs-ops-pack_workflow.json"
CALCULATOR = PACK / "remote-jobs-ops-pack_calculator.csv"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"

ROW_TARGET = 500
AS_OF = "2026-12-15"
ZIP_STAMP = (2026, 12, 15, 0, 0, 0)
PRICE_USD = 99
GUARANTEE_DAYS = 60
SUPPORT_EMAIL = "benthepythondev0@gmail.com"
LISTING_URL = "https://benthepythondev.gumroad.com/l/wbpri"
GUIDE_URL = "https://listingrail.com/packs/remote-jobs-ops-pack/"
JOBICY_API = "https://jobicy.com/api/v2/remote-jobs"
COLUMNS = [
    "job_id", "title", "company", "category", "job_type", "experience_level",
    "location", "published_at", "expires_at", "url", "source", "tags", "fetched_at",
]
PACK_FILES = {
    NOTION: "NOTION_TEMPLATE.md",
    PLAYBOOK: "PLAYBOOK.md",
    WORKFLOW: "remote-jobs-ops-pack_workflow.json",
    CALCULATOR: "remote-jobs-ops-pack_calculator.csv",
    SAMPLE_CSV: "remote-jobs-ops-pack_sample_500.csv",
}


def _list(value) -> list[str]:
    if isinstance(value, list):
        out: list[str] = []
        for item in value:
            out.extend(_list(item))
        return out
    if not isinstance(value, str) or not value.strip():
        return []
    text = value.strip()
    if text.startswith("["):
        try:
            parsed = ast.literal_eval(text)
            if isinstance(parsed, list):
                return _list(parsed)
        except (ValueError, SyntaxError):
            pass
    return [text]


def _join(*values) -> str:
    out: list[str] = []
    for value in values:
        out.extend(_list(value))
    return "; ".join(dict.fromkeys(x for x in out if x))


def fetch_jobicy(target: int = ROW_TARGET, as_of: str = AS_OF) -> list[dict]:
    rows: list[dict] = []
    seen: set[str] = set()
    cursor = None
    page = 0
    while len(rows) < target:
        page += 1
        query = {"count": "100"}
        if cursor:
            query["cursor"] = cursor
        url = f"{JOBICY_API}?{urllib.parse.urlencode(query)}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; remote-jobs-ops-pack/1.0)"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.load(resp)
        jobs = data.get("jobs") or []
        if not jobs:
            break
        for job in jobs:
            jid = str(job.get("id") or "").strip()
            if not jid or jid in seen:
                continue
            seen.add(jid)
            rows.append({
                "job_id": jid,
                "title": str(job.get("jobTitle") or "").strip(),
                "company": str(job.get("companyName") or "").strip(),
                "category": _join(job.get("jobIndustry")),
                "job_type": _join(job.get("jobType")),
                "experience_level": str(job.get("jobLevel") or "").strip(),
                "location": str(job.get("jobGeo") or "Worldwide").strip(),
                "published_at": str(job.get("pubDate") or "").strip(),
                "expires_at": str(job.get("expiryDate") or "").strip(),
                "url": str(job.get("url") or "").strip(),
                "source": "jobicy",
                "tags": _join(job.get("jobIndustry"), job.get("jobType"), job.get("jobLevel")),
                "fetched_at": as_of,
            })
            if len(rows) >= target:
                break
        cursor = data.get("nextCursor")
        if not cursor or page >= 12:
            break
    rows.sort(key=lambda r: (r["published_at"], int(r["job_id"]) if r["job_id"].isdigit() else 0), reverse=True)
    return rows[:target]


def sample_csv_text(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows({c: r.get(c, "") for c in COLUMNS} for r in rows)
    return buf.getvalue()


def validate_rows(rows: list[dict]) -> list[str]:
    bad: list[str] = []
    if len(rows) != ROW_TARGET:
        bad.append(f"sample holds {len(rows)} rows, expected {ROW_TARGET}")
    if rows and list(rows[0].keys()) != COLUMNS:
        bad.append(f"sample columns are {list(rows[0].keys())}, expected {COLUMNS}")
    ids = [r.get("job_id", "") for r in rows]
    if len(set(ids)) != len(ids):
        bad.append("sample repeats a job_id")
    if len({r.get("url", "") for r in rows}) != len(rows):
        bad.append("sample repeats a job url")
    for row in rows:
        jid = row.get("job_id", "")
        if not jid.isdigit():
            bad.append(f"row {jid!r} has a non-numeric Jobicy job id")
            break
        if not row.get("url", "").startswith("https://jobicy.com/jobs/"):
            bad.append(f"row {jid} has no Jobicy listing url")
            break
        if not row.get("title") or not row.get("company") or not row.get("published_at"):
            bad.append(f"row {jid} is missing title, company or published_at")
            break
        if row.get("source") != "jobicy":
            bad.append(f"row {jid} has source {row.get('source')!r}, expected jobicy")
            break
        if row.get("fetched_at") != AS_OF:
            bad.append(f"row {jid} has fetched_at {row.get('fetched_at')!r}, expected {AS_OF}")
            break
        if "record " in row.get("title", "").lower() or "placeholder" in row.get("company", "").lower():
            bad.append(f"row {jid} looks like placeholder data")
            break
    return bad


def build(write: bool = True) -> dict:
    missing = [str(p.relative_to(ROOT)) for p in PACK_FILES if not p.is_file()]
    if missing:
        raise SystemExit(f"missing pack source files: {missing}")
    files = {name: path.read_bytes() for path, name in PACK_FILES.items()}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=ZIP_STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, files[name])
    zip_bytes = buf.getvalue()
    if write:
        ZIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        ZIP_PATH.write_bytes(zip_bytes)
    with SAMPLE_CSV.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {
        "zip": hashlib.sha256(zip_bytes).hexdigest(),
        "zipBytes": len(zip_bytes),
        "rows": len(rows),
        "columns": len(COLUMNS),
        "files": sorted(files),
    }


def check() -> list[str]:
    bad: list[str] = []
    if not SAMPLE_CSV.is_file():
        return [f"missing {SAMPLE_CSV.relative_to(ROOT)}"]
    with SAMPLE_CSV.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    bad += validate_rows(rows)
    try:
        manifest = build(write=False)
    except SystemExit as exc:
        return bad + [str(exc)]
    if not ZIP_PATH.is_file():
        bad.append(f"missing {ZIP_PATH.relative_to(ROOT)}")
    else:
        with zipfile.ZipFile(io.BytesIO(ZIP_PATH.read_bytes())) as zf:
            names = set(zf.namelist())
            if names != set(PACK_FILES.values()):
                bad.append("ZIP contents differ from the promised five files")
            else:
                for path, name in PACK_FILES.items():
                    if path.is_file() and zf.read(name) != path.read_bytes():
                        bad.append(f"ZIP member {name} is stale")
        if ZIP_PATH.stat().st_size != manifest["zipBytes"]:
            bad.append("ZIP size differs from a clean rebuild")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", action="store_true", help="refetch the 500-row Jobicy snapshot before rebuilding")
    ap.add_argument("--check", action="store_true", help="fail when committed CSV or ZIP is stale")
    args = ap.parse_args(argv)
    if args.fetch:
        rows = fetch_jobicy()
        bad = validate_rows(rows)
        if bad:
            print("FETCH FAILED")
            for item in bad:
                print(f"  - {item}")
            return 1
        SAMPLE_CSV.write_text(sample_csv_text(rows), encoding="utf-8")
    if args.check:
        bad = check()
        if bad:
            print("FAIL")
            for item in bad:
                print(f"  - {item}")
            return 1
        print("PASS committed pack is current")
        return 0
    print(json.dumps(build(write=True), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
