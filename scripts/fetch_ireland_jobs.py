#!/usr/bin/env python3
"""Fetch live public ATS JSON boards for DETE-verified Irish employers and build jobs-in-ireland/data/sample-jobs.json.

Public government statistics (enterprise.gov.ie) and public ATS JSON endpoints only.
No login, no scraping behind walls, no fabricated counts.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.ireland_jobs_lib import (  # noqa: E402
    ATS_PARSERS,
    DETE_EMPLOYERS_PATH,
    MAX_POSTING_AGE_DAYS,
    SAMPLE_JOBS_PATH,
    THRESHOLDS_PATH,
    normalize_and_enrich_job,
)

USER_AGENT = "Mozilla/5.0 (compatible; IrelandPermitJobsBot/1.0; +https://benthepythondev00.github.io/jobs-in-ireland/)"


def ats_endpoint_url(ats: str, board: str) -> str:
    if ats == "greenhouse":
        return f"https://boards-api.greenhouse.io/v1/boards/{board}/jobs?content=true"
    if ats == "lever":
        return f"https://api.lever.co/v0/postings/{board}?mode=json"
    if ats == "ashby":
        return f"https://api.ashbyhq.com/posting-api/job-board/{board}?includeCompensation=true"
    if ats == "smartrecruiters":
        return f"https://api.smartrecruiters.com/v1/companies/{board}/postings?country=ie&limit=100"
    if ats == "recruitee":
        return f"https://{board}.recruitee.com/api/offers/"
    if ats == "workable":
        return f"https://apply.workable.com/api/v3/accounts/{board}/jobs"
    raise ValueError(f"Unsupported ATS endpoint builder: {ats}")


def fetch_json(url: str, timeout: int = 20) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_live_jobs(reference_date: date, max_jobs: int = 120) -> dict[str, Any]:
    thresholds = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    dete_cfg = json.loads(DETE_EMPLOYERS_PATH.read_text(encoding="utf-8"))
    employers = dete_cfg["employers"]

    scanned_employers: list[str] = []
    failed_employers: list[dict[str, str]] = []
    total_ireland_raw = 0
    dropped_over_120d = 0
    enriched_jobs: list[dict[str, Any]] = []

    for emp in employers:
        ats = emp["ats"]
        board = emp["board"]
        try:
            url = ats_endpoint_url(ats, board)
            payload = fetch_json(url)
            parser = ATS_PARSERS[ats]
            raw_jobs = parser(payload)
            scanned_employers.append(emp["name"])
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
            failed_employers.append({"employer": emp["name"], "ats": ats, "error": str(exc)[:120]})
            continue

        for raw in raw_jobs:
            # Track raw Ireland hits before 120-day cutoff for transparent audit reporting
            loc_str = (raw.get("location_raw") or "").lower()
            if any(k in loc_str for k in ("ireland", "dublin", "cork", "galway", "limerick", ", ie")):
                if not any(us in loc_str for us in ("dublin, oh", "dublin, ca", "northern ireland", "belfast")):
                    total_ireland_raw += 1

            enriched = normalize_and_enrich_job(raw, emp, thresholds, reference_date, max_age_days=MAX_POSTING_AGE_DAYS)
            if enriched is not None:
                enriched_jobs.append(enriched)
            else:
                posted = raw.get("posted_date")
                if posted is not None and (reference_date - posted).days > MAX_POSTING_AGE_DAYS:
                    if any(k in loc_str for k in ("ireland", "dublin", "cork", "galway", "limerick")):
                        dropped_over_120d += 1

    # Deduplicate by apply_url
    seen_urls: set[str] = set()
    deduped: list[dict[str, Any]] = []
    for job in enriched_jobs:
        if job["apply_url"] in seen_urls:
            continue
        seen_urls.add(job["apply_url"])
        deduped.append(job)

    # Sort: stated salary first, then DETE 2025-2026 permit count desc, then newest posted_date desc
    deduped.sort(
        key=lambda j: (
            0 if j["annual_min_eur"] is not None else 1,
            -j["dete_permits_2025_2026"],
            j["age_days"],
            j["title"].lower(),
        )
    )

    jobs_with_salary = sum(1 for j in deduped if j["annual_min_eur"] is not None)
    salary_coverage_pct = round((jobs_with_salary / len(deduped) * 100.0), 1) if deduped else 0.0
    county_counts = Counter(j["county"] for j in deduped)
    ats_counts = Counter(j["ats"] for j in deduped)

    selected = deduped[:max_jobs]

    return {
        "measured_at": reference_date.isoformat(),
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "max_posting_age_days": MAX_POSTING_AGE_DAYS,
        "dete_summary": {
            "period_2026": dete_cfg["dete_2026_period"],
            "total_permits_2026": dete_cfg["dete_2026_total_permits"],
            "unique_employers_2026": dete_cfg["dete_2026_unique_employers"],
            "period_2025": dete_cfg["dete_2025_period"],
            "total_permits_2025": dete_cfg["dete_2025_total_permits"],
            "unique_employers_2025": dete_cfg["dete_2025_unique_employers"],
            "source_url": dete_cfg["source_urls"]["statistics_2026"],
        },
        "audit": {
            "employers_attempted": len(employers),
            "employers_scanned": len(scanned_employers),
            "employer_names": sorted(scanned_employers),
            "employers_failed": failed_employers,
            "total_ireland_postings_raw": total_ireland_raw,
            "dropped_older_than_120_days": dropped_over_120d,
            "active_ireland_english_postings": len(deduped),
            "selected_sample_count": len(selected),
            "postings_with_eur_salary": jobs_with_salary,
            "salary_coverage_pct": salary_coverage_pct,
            "by_county": dict(sorted(county_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "by_ats": dict(sorted(ats_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
            "note": "Public ATS JSON endpoints only. Every posting is <=120 days old, English-language, matched to a DETE 2025-2026 permit-issuing employer, and linked directly to the live ATS apply URL.",
        },
        "disclaimer": thresholds["disclaimer"],
        "jobs": selected,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch live Ireland permit-ready jobs from public ATS JSON APIs.")
    parser.add_argument("--out", type=Path, default=SAMPLE_JOBS_PATH, help="Output JSON path")
    parser.add_argument("--max-jobs", type=int, default=120, help="Maximum jobs to store in sample-jobs.json")
    args = parser.parse_args()

    today = datetime.now(timezone.utc).date()
    dataset = collect_live_jobs(reference_date=today, max_jobs=args.max_jobs)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(dataset, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    audit = dataset["audit"]
    print(
        f"Wrote {audit['selected_sample_count']} of {audit['active_ireland_english_postings']} active Ireland jobs "
        f"from {audit['employers_scanned']}/{audit['employers_attempted']} DETE employers "
        f"(EUR salary stated: {audit['postings_with_eur_salary']} = {audit['salary_coverage_pct']}%) -> {args.out}"
    )
    print(f"By county: {audit['by_county']}")
    print(f"By ATS: {audit['by_ats']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
