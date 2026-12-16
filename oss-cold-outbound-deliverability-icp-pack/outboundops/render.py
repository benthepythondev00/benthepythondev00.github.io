"""Markdown, table, JSON and CSV rendering for outboundops output."""

from __future__ import annotations

import csv
import io
import json
from typing import Dict, Iterable, List, Sequence

ICP_COLUMNS = [
    "lead_id",
    "company_name",
    "email",
    "company_domain",
    "industry",
    "employees",
    "title",
    "revenue_band",
    "tech_stack",
    "icp_score",
    "icp_tier",
    "signals",
]
DOMAIN_COLUMNS = [
    "domain",
    "sent_30d",
    "bounced_30d",
    "complained_30d",
    "bounce_rate_pct",
    "complaint_rate_pct",
    "spf",
    "dkim",
    "dmarc",
    "failed_auth",
    "warmup_days",
    "health_score",
    "action",
    "daily_cap",
    "next_step",
]
CLEAN_COLUMNS = [
    "lead_id",
    "company_name",
    "email",
    "canonical_email",
    "company_domain",
    "industry",
    "employees",
    "title",
    "revenue_band",
    "tech_stack",
]
SUPPRESSED_COLUMNS = [
    "lead_id",
    "company_name",
    "email",
    "company_domain",
    "industry",
    "employees",
    "title",
    "revenue_band",
    "tech_stack",
    "reasons",
]
PLAN_QUEUE_COLUMNS = [
    "lead_id",
    "email",
    "company_domain",
    "icp_score",
    "icp_tier",
    "assigned_domain",
    "day",
]
REASON_LABELS = {
    "invalid_email": "Invalid syntax",
    "suppressed": "On suppression list",
    "duplicate": "Duplicate contact",
    "role_based": "Role mailbox",
    "free_provider": "Free mail provider",
    "disposable_domain": "Disposable domain",
    "domain_mismatch": "Domain does not match company",
}


def pct(value: float) -> str:
    return f"{float(value):.2f}%"


def signals_text(signals: Sequence[Dict[str, object]]) -> str:
    if not signals:
        return "no signals"
    parts = []
    for signal in signals:
        detail = f" ({signal['detail']})" if signal.get("detail") else ""
        parts.append(f"{signal['reason']}{detail} +{signal['points']:g}")
    return "; ".join(parts)


def auth_text(row: Dict[str, object]) -> str:
    failed = row.get("failed_auth") or []
    if not failed:
        return "SPF+DKIM+DMARC pass"
    return "fail: " + ", ".join(str(name).upper() for name in failed)


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def unicode_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    widths = [len(str(header)) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))

    def line(values: Sequence[object]) -> str:
        return "  ".join(str(value).ljust(widths[index]) for index, value in enumerate(values)).rstrip()

    out = [line(headers), "  ".join("-" * width for width in widths)]
    out.extend(line(row) for row in rows)
    return "\n".join(out)


def json_text(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def rows_csv(rows: Sequence[Dict[str, object]], columns: Sequence[str]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        flat = dict(row)
        if isinstance(flat.get("signals"), list):
            flat["signals"] = signals_text(flat["signals"])
        if isinstance(flat.get("failed_auth"), list):
            flat["failed_auth"] = "; ".join(str(name) for name in flat["failed_auth"])
        if isinstance(flat.get("reasons"), list):
            flat["reasons"] = "; ".join(str(name) for name in flat["reasons"])
        writer.writerow(flat)
    return out.getvalue()


def icp_markdown(report: Dict[str, object]) -> str:
    summary = report["summary"]
    tiers = summary["tier_counts"]
    lines = [
        "# ICP fit ranking",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Total leads", summary["total_leads"]],
                ["Clean leads scored", summary["clean_leads"]],
                ["Suppressed by hygiene", summary["hygiene_suppressed"]],
                ["Tier A", tiers["A"]],
                ["Tier B", tiers["B"]],
                ["Tier C", tiers["C"]],
                ["Tier D", tiers["D"]],
            ],
        ),
        "",
        "## Ranked leads",
        "",
    ]
    leads = report.get("leads", [])
    if leads:
        lines.append(
            markdown_table(
                ["Lead", "Company", "Industry", "Employees", "Title", "Score", "Tier", "Signals"],
                [
                    [
                        row["lead_id"],
                        row["company_name"] or row["company_domain"],
                        row["industry"],
                        row["employees"],
                        row["title"],
                        row["icp_score"],
                        row["icp_tier"],
                        signals_text(row["signals"]),
                    ]
                    for row in leads
                ],
            )
        )
    else:
        lines.append("No clean leads to score.")
    lines.extend(
        [
            "",
            "## How the score works",
            "",
            "- Each rule in `icp-config.json` adds points for industry, employee band, revenue band, senior or influencer title and matched tech stack.",
            "- The total caps at 100. Tiers are A at 75 or more, B at 50, C at 25 and D below 25 by default.",
            "- Hygiene runs first: invalid emails, suppression-list hits, duplicates, role mailboxes, free providers, disposable domains and company-domain mismatches are excluded.",
            "- This report is generated locally from the CSV you supply. No data leaves the machine.",
        ]
    )
    return "\n".join(lines) + "\n"


def icp_table(report: Dict[str, object]) -> str:
    leads = report.get("leads", [])
    if not leads:
        return "No clean leads to score.\n"
    return (
        unicode_table(
            ["Lead", "Company", "Industry", "Employees", "Title", "Score", "Tier", "Signals"],
            [
                [
                    row["lead_id"],
                    row["company_name"] or row["company_domain"],
                    row["industry"],
                    row["employees"],
                    row["title"],
                    row["icp_score"],
                    row["icp_tier"],
                    signals_text(row["signals"]),
                ]
                for row in leads
            ],
        )
        + "\n"
    )


def deliverability_markdown(report: Dict[str, object]) -> str:
    summary = report["summary"]
    actions = summary["actions"]
    lines = [
        "# Sending domain deliverability report",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Sending domains", summary["domains"]],
                ["Active domains", summary["active_domains"]],
                ["Blocked domains", summary["blocked_domains"]],
                ["Safe daily capacity", summary["daily_capacity"]],
                ["Sent in last 30 days", summary["total_sent_30d"]],
                [
                    "Actions",
                    f"scale {actions['scale']}, ramp {actions['ramp']}, warmup {actions['warmup']}, fix_auth {actions['fix_auth']}, pause {actions['pause']}",
                ],
            ],
        ),
        "",
        "## Domain health",
        "",
    ]
    rows = report.get("domains", [])
    if rows:
        lines.append(
            markdown_table(
                ["Domain", "Score", "Action", "Daily cap", "Bounce", "Complaint", "Auth", "Warmup", "Next step"],
                [
                    [
                        row["domain"],
                        row["health_score"],
                        row["action"],
                        row["daily_cap"],
                        pct(row["bounce_rate_pct"]),
                        pct(row["complaint_rate_pct"]),
                        auth_text(row),
                        f"{row['warmup_days']}d",
                        row["next_step"],
                    ]
                    for row in rows
                ],
            )
        )
    else:
        lines.append("No sending domains found.")
    lines.extend(
        [
            "",
            "## Rules used",
            "",
            "- Health starts at 100. Each missing SPF, DKIM or DMARC record subtracts 15.",
            "- Bounce rate in the last 30 days subtracts 10 at 1%, 25 at 2% and 40 at 5%.",
            "- Complaint rate in the last 30 days subtracts 10 at 0.1%, 25 at 0.3% and 35 at 0.5%.",
            "- Warmup under 7 days subtracts 20, under 14 days 10 and under 21 days 5.",
            "- Missing authentication gives `fix_auth` with a cap of 0. Bounce at 5% or more, or complaints at 0.3% or more, gives `pause` with a cap of 0.",
            "- Warmup under 14 days caps at 10 per day; warmup under 21 days or a health score below 70 caps at 20 per day; otherwise the domain sends at its configured cap (default 40).",
            "- This report is generated locally from the CSV you supply. No data leaves the machine.",
        ]
    )
    return "\n".join(lines) + "\n"


def deliverability_table(report: Dict[str, object]) -> str:
    rows = report.get("domains", [])
    if not rows:
        return "No sending domains found.\n"
    return (
        unicode_table(
            ["Domain", "Score", "Action", "Cap", "Bounce", "Complaint", "Auth", "Warmup", "Next step"],
            [
                [
                    row["domain"],
                    row["health_score"],
                    row["action"],
                    row["daily_cap"],
                    pct(row["bounce_rate_pct"]),
                    pct(row["complaint_rate_pct"]),
                    auth_text(row),
                    f"{row['warmup_days']}d",
                    row["next_step"],
                ]
                for row in rows
            ],
        )
        + "\n"
    )


def hygiene_markdown(report: Dict[str, object]) -> str:
    summary = report["summary"]
    by_reason = report["by_reason"]
    lines = [
        "# Lead hygiene report",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Total rows", summary["total"]],
                ["Clean leads", summary["clean"]],
                ["Suppressed rows", summary["suppressed"]],
            ],
        ),
        "",
        "## Reasons",
        "",
        markdown_table(
            ["Reason", "Rows"],
            [[f"{reason} ({REASON_LABELS[reason]})", count] for reason, count in by_reason.items()],
        ),
        "",
        "## Suppressed rows",
        "",
    ]
    suppressed = report.get("suppressed", [])
    if suppressed:
        lines.append(
            markdown_table(
                ["Lead", "Email", "Reasons"],
                [
                    [row["lead_id"], row["email"], ", ".join(row["reasons"])]
                    for row in suppressed
                ],
            )
        )
    else:
        lines.append("No rows were suppressed.")
    lines.extend(
        [
            "",
            "A row can have more than one reason, so reason counts can be higher than the suppressed row count.",
            "Use `--out-clean clean.csv` and `--out-suppressed suppressed.csv` to write both lists.",
        ]
    )
    return "\n".join(lines) + "\n"


def hygiene_table(report: Dict[str, object]) -> str:
    summary = report["summary"]
    counts = "\n".join(
        f"  {reason}: {count}" for reason, count in report["by_reason"].items()
    )
    lines = [
        f"Total rows: {summary['total']}",
        f"Clean leads: {summary['clean']}",
        f"Suppressed rows: {summary['suppressed']}",
        "Reasons:",
        counts,
    ]
    suppressed = report.get("suppressed", [])
    if suppressed:
        lines.append("")
        lines.append("Suppressed:")
        lines.append(
            unicode_table(
                ["Lead", "Email", "Reasons"],
                [[row["lead_id"], row["email"], ",".join(row["reasons"])] for row in suppressed],
            )
        )
    return "\n".join(lines) + "\n"


def plan_markdown(plan: Dict[str, object]) -> str:
    summary = plan["summary"]
    tiers = summary["tier_counts"]
    lines = [
        f"# Cold outbound send plan ({plan['as_of']})",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Total leads", summary["total_leads"]],
                ["Clean leads", summary["clean_leads"]],
                ["Suppressed by hygiene", summary["hygiene_suppressed"]],
                ["Below ICP floor", summary["below_icp_floor"]],
                ["Eligible leads", summary["eligible_leads"]],
                ["Queued leads", summary["queued_leads"]],
                ["Unassigned for capacity", summary["unassigned_capacity"]],
                ["Daily capacity", summary["daily_capacity"]],
                ["Total capacity over days", summary["total_capacity"]],
                ["Tier A / B / C / D", f"{tiers['A']} / {tiers['B']} / {tiers['C']} / {tiers['D']}"],
                ["Planning window", f"{plan['days']} days, minimum tier {plan['min_tier']}"],
            ],
        ),
        "",
        "## Sending domains",
        "",
        markdown_table(
            ["Domain", "Score", "Action", "Daily cap"],
            [[row["domain"], row["health_score"], row["action"], row["daily_cap"]] for row in plan["domains"]],
        ),
        "",
        "## Queue",
        "",
    ]
    queue = plan.get("queue", [])
    if queue:
        lines.append(
            markdown_table(
                ["Day", "Lead", "Email", "Score", "Tier", "Sending domain"],
                [
                    [
                        row["day"],
                        row["lead_id"],
                        row["email"],
                        row["icp_score"],
                        row["icp_tier"],
                        row["assigned_domain"],
                    ]
                    for row in queue
                ],
            )
        )
    else:
        lines.append("No leads were queued.")
    skipped = plan.get("skipped", {})
    hygiene_skipped = skipped.get("hygiene", [])
    if hygiene_skipped:
        lines.extend(
            [
                "",
                "## Skipped by hygiene",
                "",
                markdown_table(
                    ["Lead", "Email", "Reasons"],
                    [[row["lead_id"], row["email"], ", ".join(row["reasons"])] for row in hygiene_skipped],
                ),
            ]
        )
    below = skipped.get("below_icp_floor", [])
    if below:
        lines.extend(
            [
                "",
                "## Below ICP floor",
                "",
                markdown_table(
                    ["Lead", "Email", "Score", "Tier"],
                    [[row["lead_id"], row["email"], row["icp_score"], row["icp_tier"]] for row in below],
                ),
            ]
        )
    unassigned = skipped.get("unassigned_capacity", [])
    if unassigned:
        lines.extend(
            [
                "",
                "## Unassigned for capacity",
                "",
                markdown_table(
                    ["Lead", "Email", "Score", "Tier"],
                    [[row["lead_id"], row["email"], row["icp_score"], row["icp_tier"]] for row in unassigned],
                ),
            ]
        )
    lines.extend(
        [
            "",
            "## How the queue is built",
            "",
            "- Leads are cleaned first, then scored against `icp-config.json` and sorted by score, then lead id.",
            "- Leads below `--min-tier` are skipped. Domains with a 0 cap are not used.",
            "- Each day assigns leads round-robin across sending domains sorted by health score, within each domain's daily cap.",
            "- This plan is generated locally from the CSV files you supply. No data leaves the machine.",
        ]
    )
    return "\n".join(lines) + "\n"


def plan_table(plan: Dict[str, object]) -> str:
    queue = plan.get("queue", [])
    if not queue:
        return "No leads were queued.\n"
    return (
        unicode_table(
            ["Day", "Lead", "Email", "Score", "Tier", "Sending domain"],
            [
                [
                    row["day"],
                    row["lead_id"],
                    row["email"],
                    row["icp_score"],
                    row["icp_tier"],
                    row["assigned_domain"],
                ]
                for row in queue
            ],
        )
        + "\n"
    )
