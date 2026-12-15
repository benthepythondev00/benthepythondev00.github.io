"""Markdown, table, JSON and CSV rendering for churnops output."""

from __future__ import annotations

import csv
import io
import json
from typing import Dict, Iterable, List, Sequence


def money(value: float) -> str:
    return f"${float(value):,.2f}"


def pct(value: float) -> str:
    return f"{float(value):.2f}%"


def pct_or_na(value) -> str:
    return "n/a" if value is None else pct(value)


def _signals_text(signals: Sequence[Dict[str, object]]) -> str:
    if not signals:
        return "no risk signals"
    return "; ".join(f"{s['reason']} (+{s['points']:g})" for s in signals)


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def unicode_table(headers: Sequence[str], rows: Sequence[Sequence[object]]) -> str:
    widths = [len(str(h)) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    def line(values: Sequence[object]) -> str:
        return "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(values)).rstrip()
    out = [line(headers), "  ".join("-" * w for w in widths)]
    out.extend(line(row) for row in rows)
    return "\n".join(out)


def analysis_markdown(result: Dict[str, object], top_limit: int = 10) -> str:
    m = result["metrics"]
    lines = [
        f"# SaaS churn and renewal report ({result['as_of']})",
        "",
        "## Summary",
        "",
        markdown_table(
            ["Metric", "Value"],
            [
                ["Active customers", m["active_customers"]],
                ["Active MRR", money(m["active_mrr"])],
                ["ARR", money(m["arr"])],
                ["Gross revenue churn (30d)", pct(m["gross_revenue_churn_rate_pct"])],
                ["Logo churn (30d)", pct(m["logo_churn_rate_pct"])],
                ["Net revenue retention (30d)", pct_or_na(m["nrr_pct"])],
                ["Gross revenue retention (30d)", pct_or_na(m["grr_pct"])],
                ["Churned MRR (30d)", money(m["churned_mrr_30d"])],
                ["Renewals due in 30d", f"{m['renewals_due_30d']['customers']} accounts / {money(m['renewals_due_30d']['mrr'])}"],
                ["Renewals due in 60d", f"{m['renewals_due_60d']['customers']} accounts / {money(m['renewals_due_60d']['mrr'])}"],
                ["Renewals due in 90d", f"{m['renewals_due_90d']['customers']} accounts / {money(m['renewals_due_90d']['mrr'])}"],
                ["High-risk accounts", f"{m['high_risk_customers']} accounts / {money(m['high_risk_mrr'])}"],
            ],
        ),
        "",
        "## Top renewal-risk accounts",
        "",
    ]
    risks = result.get("top_risk_accounts", [])[:top_limit]
    if risks:
        lines.append(
            markdown_table(
                ["Customer", "Plan", "MRR", "Renews", "Days", "Score", "Band", "Next step"],
                [
                    [
                        r["customer_id"],
                        r["plan"] or "-",
                        money(r["mrr"]),
                        r["renews_at"] or "-",
                        r["days_to_renewal"] if r["days_to_renewal"] is not None else "-",
                        r["risk_score"],
                        r["risk_band"],
                        r["next_step"],
                    ]
                    for r in risks
                ],
            )
        )
    else:
        lines.append("No active accounts found.")
    lines.extend(
        [
            "",
            "## How the numbers are calculated",
            "",
            "- Active MRR is the sum of `mrr` for rows with `status=active` and `started_at` on or before the as-of date.",
            "- Gross revenue churn uses accounts churned in the trailing 30 days divided by active MRR plus that churned MRR.",
            "- Logo churn uses churned accounts in the trailing 30 days divided by active accounts plus those churned accounts.",
            "- NRR and GRR use the cohort that started on or before the trailing 30-day window with `previous_mrr` as the starting value; new accounts started inside the window are excluded.",
            "- Renewal risk is a deterministic weighted score (0-100) from payment failures, usage, login recency, support tickets, contract length and account age. Adjust weights in `risk-config.json`.",
            "- This report is generated locally from the CSV you supply. No data leaves your machine.",
        ]
    )
    return "\n".join(lines) + "\n"


def risk_table(rows: Sequence[Dict[str, object]]) -> str:
    if not rows:
        return "No matching active accounts.\n"
    table_rows = [
        [
            r["customer_id"],
            r["plan"] or "-",
            money(r["mrr"]),
            r["renews_at"] or "-",
            r["days_to_renewal"] if r["days_to_renewal"] is not None else "-",
            r["risk_score"],
            r["risk_band"],
            r["next_step"],
            _signals_text(r["signals"]),
        ]
        for r in rows
    ]
    return unicode_table(
        ["Customer", "Plan", "MRR", "Renews", "Days", "Score", "Band", "Next step", "Signals"],
        table_rows,
    ) + "\n"


def renewals_table(rows: Sequence[Dict[str, object]]) -> str:
    if not rows:
        return "No renewals due in this window.\n"
    table_rows = [
        [
            r["renews_at"],
            r["customer_id"],
            r["plan"] or "-",
            money(r["mrr"]),
            r["days_to_renewal"],
            r["risk_score"],
            r["risk_band"],
            r["next_step"],
        ]
        for r in rows
    ]
    return unicode_table(
        ["Renews", "Customer", "Plan", "MRR", "Days", "Score", "Band", "Next step"],
        table_rows,
    ) + "\n"


def rows_csv(rows: Sequence[Dict[str, object]], columns: Sequence[str]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        flat = dict(row)
        if "signals" in flat and isinstance(flat["signals"], list):
            flat["signals"] = _signals_text(flat["signals"])
        writer.writerow(flat)
    return out.getvalue()


def json_text(value: object) -> str:
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"
