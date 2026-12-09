#!/usr/bin/env python3
"""Build the Agency Automated Client KPI & Alerting Pack from one deterministic data model.

The pack a buyer downloads has to work. The live ZIP this job audited held a 300-row CSV of
"Dev Data Record 1" rows with no client or metric in it, a three-node n8n workflow whose every
parameter was `{}`, a three-bullet Notion file, a calculator of pasted numbers and a playbook that
told the buyer to import the workflow. Every claim is now produced here from one model, so the
sample data, the alert rules, the workflow's Code node, the calculator, the report and the ZIP
cannot drift apart:

  python3 scripts/build_agency_client_reporting_pack.py            # rebuild the pack in place
  python3 scripts/build_agency_client_reporting_pack.py --out DIR  # build into DIR (tests)
  python3 scripts/build_agency_client_reporting_pack.py --check    # exit 1 when the committed pack differs

The report's numbers are finished here, never in the browser: report/index.html carries the figures
and report/app.js only swaps text and bar heights between views, so a screen cannot show a number
the pipeline did not compute.
"""
from __future__ import annotations

import argparse
import csv
import json
from html import escape
import shutil
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "products" / "agency-client-reporting-pack"
SAMPLE = "agency-client-reporting-pack_sample_300.csv"
WORKFLOW = "agency-client-reporting-pack_workflow.json"
CALC = "agency-client-reporting-pack_calculator.csv"
ALERTS = "agency-client-reporting-pack_alerts.json"
REPORT = "report"
ZIP_NAME = "agency-client-reporting-pack.zip"
SAMPLE_URL = f"https://benthepythondev00.github.io/products/agency-client-reporting-pack/{SAMPLE}"
MONTH = "2026-11"
DAYS = 30
PACK_FILES = ["NOTION_TEMPLATE.md", "PLAYBOOK.md", SAMPLE, WORKFLOW, CALC, ALERTS,
              f"{REPORT}/index.html", f"{REPORT}/app.css", f"{REPORT}/app.js"]
SAMPLE_COLUMNS = ["date", "client", "channel", "impressions", "clicks", "cost_usd", "conversions", "revenue_usd"]

# One row per client and channel per day: five clients x two channels x 30 days = 300 rows.
CLIENTS = [
    {"name": "Northwind Dental", "budget": 6200.0, "target_cpl": 55.0, "aov": 640.0,
     "channels": {"Google Ads": {"impr": 2100, "ctr": 0.041, "cpc": 2.10, "cvr": 0.062},
                  "Meta Ads": {"impr": 1500, "ctr": 0.019, "cpc": 1.35, "cvr": 0.028}}},
    {"name": "Halcyon Fitness", "budget": 5600.0, "target_cpl": 28.0, "aov": 210.0,
     "channels": {"Google Ads": {"impr": 1800, "ctr": 0.038, "cpc": 1.90, "cvr": 0.060},
                  "Meta Ads": {"impr": 2600, "ctr": 0.016, "cpc": 1.15, "cvr": 0.022}}},
    {"name": "Marlow & Finch", "budget": 6700.0, "target_cpl": 95.0, "aov": 1500.0,
     "channels": {"Google Ads": {"impr": 1200, "ctr": 0.034, "cpc": 3.60, "cvr": 0.045},
                  "Meta Ads": {"impr": 2400, "ctr": 0.013, "cpc": 2.30, "cvr": 0.038}}},
    {"name": "Verde Landscaping", "budget": 4000.0, "target_cpl": 40.0, "aov": 380.0,
     "channels": {"Google Ads": {"impr": 900, "ctr": 0.044, "cpc": 1.50, "cvr": 0.090},
                  "Meta Ads": {"impr": 700, "ctr": 0.022, "cpc": 0.95, "cvr": 0.050}}},
    {"name": "Bluebird Bakery", "budget": 2600.0, "target_cpl": 12.0, "aov": 46.0,
     "channels": {"Google Ads": {"impr": 1400, "ctr": 0.046, "cpc": 0.85, "cvr": 0.100},
                  "Meta Ads": {"impr": 1900, "ctr": 0.028, "cpc": 0.62, "cvr": 0.070}}},
]

RULES = [
    {"id": "cpl_over_target", "severity": "high", "metric": "cpl", "op": "above",
     "threshold_field": "target_cpl", "margin": 0.15, "label": "Cost per lead over target"},
    {"id": "budget_over", "severity": "high", "metric": "budget_used_pct", "op": "above",
     "threshold": 105.0, "label": "Spend over budget"},
    {"id": "budget_under", "severity": "medium", "metric": "budget_used_pct", "op": "below",
     "threshold": 60.0, "label": "Budget unspent"},
    {"id": "ctr_below_floor", "severity": "medium", "metric": "ctr_pct", "op": "below",
     "threshold_by_channel": {"Google Ads": 2.0, "Meta Ads": 1.5}, "label": "Click-through rate below floor"},
    {"id": "zero_lead_days", "severity": "high", "metric": "leadless_days", "op": "at_least",
     "threshold": 2, "min_spend_per_day": 100.0, "label": "Days with spend and no leads"},
    {"id": "cpl_week_spike", "severity": "medium", "metric": "cpl_change_pct", "op": "above",
     "threshold": 25.0, "label": "Cost per lead jumped this week"},
]


# --------------------------------------------------------------------------------------------------
# data
# --------------------------------------------------------------------------------------------------
def _jitter(seed: str, index: int) -> float:
    """A deterministic 0.90-1.10 factor: no random module, so every rebuild writes the same bytes."""
    h = 2166136261
    for ch in f"{seed}:{index}":
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return 0.90 + (h % 201) / 1000.0


def days() -> list[str]:
    return [f"{MONTH}-{d:02d}" for d in range(1, DAYS + 1)]


def build_sample_rows() -> list[dict[str, object]]:
    """300 channel-days carrying the two defects a real account has: a tracking gap and a rising cost per lead."""
    rows: list[dict[str, object]] = []
    for client in CLIENTS:
        for channel, spec in client["channels"].items():
            for index, day in enumerate(days()):
                weekday = (index + 6) % 7  # 2026-11-01 is a Sunday
                weekend = 0.79 if weekday in (5, 6) else 1.0
                impressions = int(round(float(spec["impr"]) * weekend * _jitter(f"{client['name']}|{channel}", index)))
                ctr = float(spec["ctr"]) * _jitter(f"ctr|{client['name']}|{channel}", index)
                clicks = max(1, int(round(impressions * ctr)))
                # Halcyon Fitness' Meta auction tightens in the last week: same clicks, more expensive ones.
                auction = 2.2 if client["name"] == "Halcyon Fitness" and channel == "Meta Ads" and index >= 23 else 1.0
                cost = round(clicks * float(spec["cpc"]) * _jitter(f"cpc|{client['name']}|{channel}", index) * auction, 2)
                conversions = int(round(clicks * float(spec["cvr"]) * _jitter(f"cvr|{client['name']}|{channel}", index)))
                # Northwind Dental's pixel stops recording on 18-19 November: spend on every channel, no leads at all.
                if client["name"] == "Northwind Dental" and day in (f"{MONTH}-18", f"{MONTH}-19"):
                    conversions = 0
                conversions = max(0, conversions)
                rows.append({"date": day, "client": client["name"], "channel": channel,
                             "impressions": impressions, "clicks": clicks, "cost_usd": cost,
                             "conversions": conversions,
                             "revenue_usd": round(conversions * float(client["aov"]), 2)})
    return rows


def _sum(rows: list[dict[str, object]], field: str) -> float:
    return round(sum(float(r[field]) for r in rows), 2)


def metrics(rows: list[dict[str, object]], budget: float) -> dict[str, object]:
    spend, leads = _sum(rows, "cost_usd"), int(_sum(rows, "conversions"))
    clicks, impressions = int(_sum(rows, "clicks")), int(_sum(rows, "impressions"))
    revenue = _sum(rows, "revenue_usd")
    return {"spend": spend, "leads": leads, "clicks": clicks, "impressions": impressions, "revenue": revenue,
            "budget": round(budget, 2),
            "cpl": round(spend / leads, 2) if leads else None,
            "roas": round(revenue / spend, 2) if spend else None,
            "ctr_pct": round(100.0 * clicks / impressions, 2) if impressions else None,
            "budget_used_pct": round(100.0 * spend / budget, 1) if budget else None}


def window(rows: list[dict[str, object]], start: int, end: int) -> list[dict[str, object]]:
    keep = set(days()[start:end])
    return [r for r in rows if r["date"] in keep]


def leadless_run(rows: list[dict[str, object]], min_spend: float) -> dict[str, object]:
    """The longest run of consecutive days where an account spends but records no conversions at all.

    Account level on purpose: a tracking break silences every channel at once, while a quiet day on one
    small channel is noise, not a reason to call the client. Returns the run's length, its dates and the
    spend that produced nothing, so the alert can name all three.
    """
    best: dict[str, object] = {"days": 0, "dates": [], "spend": 0.0}
    run: list[str] = []
    run_spend = 0.0
    for day in days():
        cell = [r for r in rows if r["date"] == day]
        if not cell:
            continue
        spend = round(sum(float(r["cost_usd"]) for r in cell), 2)
        leads = sum(float(r["conversions"]) for r in cell)
        if spend >= min_spend and leads == 0:
            run.append(day)
            run_spend = round(run_spend + spend, 2)
            if len(run) > int(best["days"]):
                best = {"days": len(run), "dates": list(run), "spend": run_spend}
        else:
            run = []
            run_spend = 0.0
    return best


def date_phrase(dates: list[str]) -> str:
    """18 and 19 November, from ISO dates."""
    months = ["January", "February", "March", "April", "May", "June", "July", "August",
              "September", "October", "November", "December"]
    month = months[int(str(dates[0])[5:7]) - 1]
    parts = [str(d)[8:].lstrip("0") for d in dates]
    if len(parts) == 1:
        return f"{parts[0]} {month}"
    return ", ".join(parts[:-1]) + f" and {parts[-1]} {month}"


def money(value: float | None) -> str:
    return "no data" if value is None else f"${value:,.2f}"


def axis_money(value: float) -> str:
    """Axis ticks carry no cents: $40, $37.50."""
    return f"${value:,.0f}" if float(value).is_integer() else f"${value:,.2f}"


def window_metrics(rows: list[dict[str, object]], budget: float) -> tuple[dict[str, object], dict[str, object], float | None]:
    last = metrics(window(rows, DAYS - 7, DAYS), budget)
    prev = metrics(window(rows, DAYS - 14, DAYS - 7), budget)
    change = (round(100.0 * (float(last["cpl"]) - float(prev["cpl"])) / float(prev["cpl"]), 1)
              if last["cpl"] is not None and prev["cpl"] else None)
    return last, prev, change


# --------------------------------------------------------------------------------------------------
# alerts
# --------------------------------------------------------------------------------------------------
def evaluate_alerts(rows: list[dict[str, object]], config: dict[str, object]) -> list[dict[str, object]]:
    """Every rule in config["rules"], evaluated against the month and the last seven days.

    Each alert carries its numbers already formatted; the report page and the n8n email show those
    strings, so a screen cannot disagree with the rule that fired. Copy carries no rounded
    percentages: the two implementations (Python here, JS in the workflow) must agree byte for byte.
    """
    alerts: list[dict[str, object]] = []
    for spec in config["clients"]:
        name = str(spec["name"])
        mine = [r for r in rows if r["client"] == name]
        m = metrics(mine, float(spec["budget"]))
        target = float(spec["target_cpl"])
        last, prev, change = window_metrics(mine, float(spec["budget"]))
        for rule in config["rules"]:
            rid, fired = rule["id"], None
            if rid == "cpl_over_target":
                if m["cpl"] is not None and float(m["cpl"]) > target * (1 + float(rule["margin"])):
                    fired = {"headline": f"Cost per lead {money(float(m['cpl']))} against a {money(target)} target",
                             "detail": f"{money(float(m['spend']))} spend returned {m['leads']} leads; "
                                       f"the target allows {money(target)} each.",
                             "value": m["cpl"], "threshold": target, "unit": "usd"}
            elif rid == "budget_over":
                if m["budget_used_pct"] is not None and float(m["budget_used_pct"]) > float(rule["threshold"]):
                    fired = {"headline": f"{money(float(m['spend']))} spent of a {money(float(m['budget']))} budget",
                             "detail": f"{float(m['budget_used_pct']):.1f}% of the budget with the month closed.",
                             "value": m["budget_used_pct"], "threshold": rule["threshold"], "unit": "pct"}
            elif rid == "budget_under":
                if m["budget_used_pct"] is not None and float(m["budget_used_pct"]) < float(rule["threshold"]):
                    fired = {"headline": f"{money(float(m['budget']) - float(m['spend']))} of budget unspent",
                             "detail": f"{float(m['budget_used_pct']):.1f}% of {money(float(m['budget']))} delivered "
                                       f"({money(float(m['spend']))}); ask whether the client cut the flight.",
                             "value": m["budget_used_pct"], "threshold": rule["threshold"], "unit": "pct"}
            elif rid == "ctr_below_floor":
                for channel, floor in (rule.get("threshold_by_channel") or {}).items():
                    ch_rows = [r for r in mine if r["channel"] == channel]
                    if not ch_rows:
                        continue
                    ch = metrics(ch_rows, float(spec["budget"]))
                    if ch["ctr_pct"] is not None and float(ch["ctr_pct"]) < float(floor):
                        fired = {"headline": f"{channel} click-through {float(ch['ctr_pct']):.2f}% against a {float(floor):.1f}% floor",
                                 "detail": f"{int(ch['clicks']):,} clicks from {int(ch['impressions']):,} impressions; "
                                           f"rewrite the ad copy before the next flight.",
                                 "value": ch["ctr_pct"], "threshold": floor, "unit": "pct", "channel": channel}
                        break
            elif rid == "zero_lead_days":
                run = leadless_run(mine, float(rule["min_spend_per_day"]))
                if int(run["days"]) >= int(rule["threshold"]):
                    fired = {"headline": f"{run['days']} days with spend and no leads",
                             "detail": f"{money(float(run['spend']))} of spend on {date_phrase(list(run['dates']))} "
                                       f"recorded no conversions at all; check the pixel and the form before paying "
                                       f"for more clicks.",
                             "value": run["days"], "threshold": rule["threshold"], "unit": "days"}
            elif rid == "cpl_week_spike":
                if change is not None and float(change) > float(rule["threshold"]):
                    fired = {"headline": f"Cost per lead {money(last['cpl'])} this week against {money(prev['cpl'])} the week before",
                             "detail": "Last 7 days of the month against the 7 days before them.",
                             "value": change, "threshold": rule["threshold"], "unit": "pct"}
            if fired:
                alerts.append({"id": f"{name.lower().replace(' ', '-')}-{rid}", "client": name, "rule": rid,
                               "severity": rule["severity"], "label": rule["label"], **fired})
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(alerts, key=lambda a: (order.get(str(a["severity"]), 9), str(a["client"])))


# --------------------------------------------------------------------------------------------------
# report payload: every string the screen shows is finished here
# --------------------------------------------------------------------------------------------------
def rule_condition(rule: dict[str, object]) -> str:
    rid = rule["id"]
    if rid == "cpl_over_target":
        return f"cost per lead more than {float(rule['margin']) * 100:.0f}% over the client's target"
    if rid == "budget_over":
        return f"more than {float(rule['threshold']):.0f}% of the monthly budget spent"
    if rid == "budget_under":
        return f"less than {float(rule['threshold']):.0f}% of the monthly budget spent"
    if rid == "ctr_below_floor":
        return " or ".join(f"{ch} click-through under {float(v):.1f}%"
                           for ch, v in (rule.get("threshold_by_channel") or {}).items())
    if rid == "zero_lead_days":
        return (f"{int(rule['threshold'])}+ days in a row with spend over "
                f"{money(float(rule['min_spend_per_day']))} and no leads")
    if rid == "cpl_week_spike":
        return f"cost per lead more than {float(rule['threshold']):.0f}% above the 7 days before"
    return str(rule["label"])


def _blended_target(rows: list[dict[str, object]]) -> float:
    """The cost per lead the whole book has to average to hit every client's own target."""
    leads = sum(int(_sum([r for r in rows if r["client"] == c["name"]], "conversions")) for c in CLIENTS)
    needed = sum(float(c["target_cpl"]) * int(_sum([r for r in rows if r["client"] == c["name"]], "conversions"))
                 for c in CLIENTS)
    return round(needed / leads, 2) if leads else 0.0


def build_payload(rows: list[dict[str, object]], config: dict[str, object]) -> dict[str, object]:
    alerts = evaluate_alerts(rows, config)
    total_budget = round(sum(float(c["budget"]) for c in CLIENTS), 2)
    entries = [{"name": "all", "label": "All clients", "spec": None, "budget": total_budget}]
    entries += [{"name": c["name"], "label": c["name"], "spec": c, "budget": float(c["budget"])} for c in CLIENTS]

    views: dict[str, object] = {}
    for entry in entries:
        sub = rows if entry["spec"] is None else [r for r in rows if r["client"] == entry["name"]]
        m = metrics(sub, entry["budget"])
        last, prev, change = window_metrics(sub, entry["budget"])
        target = float(entry["spec"]["target_cpl"]) if entry["spec"] else None
        if target:
            gap = float(m["cpl"]) - target
            cpl_note = (f"{money(target)} target, {money(gap)} over" if gap > 0
                        else f"{money(target)} target, {money(-gap)} under")
        else:
            cpl_note = (f"up {change:.0f}% on the 7 days before" if change and change > 0
                        else f"down {abs(change):.0f}% on the 7 days before" if change
                        else "no prior week to compare")
        daily = []
        for index, day in enumerate(days()):
            cell = [r for r in sub if r["date"] == day]
            leads, spend = int(_sum(cell, "conversions")), _sum(cell, "cost_usd")
            daily.append({"date": day, "leads": leads, "spend": spend,
                          "cpl": round(spend / leads, 2) if leads else None,
                          "current": index >= DAYS - 7})
        target_ref = target if target else _blended_target(rows)
        ref_label = ("target " + money(target_ref)) if target else ("blended target " + money(target_ref))
        peak = max([float(d["cpl"]) for d in daily if d["cpl"] is not None] + [float(target_ref)] or [0.0])
        axis_top = int(max(10.0, (peak // 10 + 1) * 10))
        for day in daily:
            day["cpl_label"] = money(day["cpl"])
            day["height_pct"] = round(100.0 * float(day["cpl"]) / axis_top, 1) if day["cpl"] is not None else 0.0
        channels = []
        for channel in ("Google Ads", "Meta Ads"):
            ch = metrics([r for r in sub if r["channel"] == channel], entry["budget"])
            channels.append({"channel": channel, "spend_label": money(float(ch["spend"])),
                             "leads": f"{int(ch['leads']):,}", "cpl_label": money(ch["cpl"]),
                             "ctr_label": f"{float(ch['ctr_pct']):.2f}%" if ch["ctr_pct"] is not None else "no data"})
        mine = [a for a in alerts if entry["spec"] is None or a["client"] == entry["name"]]
        if entry["spec"] is None:
            top = next((a for a in mine if a["severity"] == "high"), mine[0] if mine else None)
            finding = (f"{len(mine)} alerts across {len({a['client'] for a in mine})} of the 5 clients. "
                       f"Start with {top['client']}: {top['headline'][0].lower() + top['headline'][1:]}."
                       if top else "Every client finished November inside its cost-per-lead target.")
        elif mine:
            finding = (f"{entry['label']} raised {len(mine)} alert{'' if len(mine) == 1 else 's'}. "
                       f"{mine[0]['headline']}. {mine[0]['detail']}")
        else:
            finding = f"{entry['label']} kept every measure inside its thresholds in November."
        views[entry["name"]] = {
            "label": entry["label"],
            "finding": finding,
            "note": ("Five clients, two channels, 300 channel-days. Cost per lead against the target set "
                     "for each client." if entry["spec"] is None else
                     f"{entry['label']} · two channels · 30 days of November 2026"),
            "kpis": [
                {"label": "Spend", "value": money(float(m["spend"])),
                 "note": f"{float(m['budget_used_pct']):.1f}% of the {money(float(m['budget']))} budget"},
                {"label": "Leads", "value": f"{int(m['leads']):,}",
                 "note": f"{int(m['clicks']):,} clicks from {int(m['impressions']):,} impressions"},
                {"label": "Cost per lead", "value": money(m["cpl"]), "note": cpl_note,
                 "tone": ("bad" if target and float(m["cpl"]) > target
                          else "good" if target and float(m["cpl"]) < target
                          else "bad" if change and change > 0 else "good" if change and change < 0 else "")},
                {"label": "Revenue from leads", "value": money(float(m["revenue"])),
                 "note": f"{float(m['roas']):.2f} returned per dollar spent" if m["roas"] else "no spend recorded"},
            ],
            "totals": m, "last7": last, "prev7": prev, "cpl_change_pct": change,
            "daily": daily, "channels": channels,
            "axis_top": axis_top, "axis_top_label": axis_money(float(axis_top)),
            "axis_mid_label": axis_money(float(axis_top) / 2),
            "ref_pct": round(100.0 * float(target_ref) / axis_top, 1),
            "ref_label": ref_label,
            "chart_caption": f"dashed line: {ref_label} · last 7 days in blue",
            "alerts": [a["id"] for a in alerts if entry["spec"] is None or a["client"] == entry["name"]],
            "alert_counts": {
                "all": len([a for a in alerts if entry["spec"] is None or a["client"] == entry["name"]]),
                "high": len([a for a in alerts if a["severity"] == "high"
                             and (entry["spec"] is None or a["client"] == entry["name"])]),
            },
        }

    finding = views["all"]["finding"]

    clients_rows = []
    for c in CLIENTS:
        cm = metrics([r for r in rows if r["client"] == c["name"]], float(c["budget"]))
        variance = round(float(cm["cpl"]) - float(c["target_cpl"]), 2) if cm["cpl"] is not None else None
        clients_rows.append({
            "name": c["name"], "spend": money(float(cm["spend"])), "leads": f"{int(cm['leads']):,}",
            "cpl": money(cm["cpl"]), "target": money(float(c["target_cpl"])),
            "variance": (("+" if variance > 0 else "-") + money(abs(variance))) if variance else "on target",
            "over": bool(variance and variance > 0),
            "alerts": len([a for a in alerts if a["client"] == c["name"]]),
        })

    return {
        "meta": {"month": MONTH, "month_label": "November 2026", "rows": len(rows),
                 "clients": len(CLIENTS), "channels": ["Google Ads", "Meta Ads"],
                 "source": SAMPLE,
                 "pack": "Agency Automated Client KPI & Alerting Pack"},
        "finding": finding, "views": views, "clients": clients_rows,
        "alerts": [{"id": a["id"], "client": a["client"], "rule": a["rule"], "severity": a["severity"],
                    "label": a["label"], "headline": a["headline"], "detail": a["detail"]} for a in alerts],
        "rules": [{"id": r["id"], "label": r["label"], "severity": r["severity"],
                   "condition": rule_condition(r)} for r in config["rules"]],
        "definitions": [
            {"name": "Cost per lead (CPL)", "formula": "spend ÷ leads",
             "note": "Channel spend including tax, divided by the conversions your tracking recorded."},
            {"name": "Click-through rate (CTR)", "formula": "clicks ÷ impressions × 100",
             "note": "Per channel. The alert floors are per channel, not per client."},
            {"name": "Budget used", "formula": "spend ÷ monthly budget × 100",
             "note": "The budget comes from the client list in the alerts file, not from the ad platform."},
            {"name": "Cost per lead change", "formula": "last 7 days against the 7 days before",
             "note": "A like-for-like week comparison, so a quiet weekend does not read as a trend."},
            {"name": "Return on ad spend (ROAS)", "formula": "revenue from leads ÷ spend",
             "note": "Only closed work counts; the sample uses each client's average order value."},
        ],
    }


# --------------------------------------------------------------------------------------------------
# generated files
# --------------------------------------------------------------------------------------------------
def alerts_config() -> dict[str, object]:
    return {
        "version": 1,
        "month": MONTH,
        "note": "Edit the client budgets and targets here, then re-import the workflow; the rules are the same list.",
        "clients": [{"name": c["name"], "budget": c["budget"], "target_cpl": c["target_cpl"]} for c in CLIENTS],
        "rules": RULES,
    }


def write_sample(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=SAMPLE_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def write_calculator(path: Path) -> None:
    """The model a buyer changes: column C holds the number, or the formula that produces it."""
    rows = [
        ["section", "parameter", "value_or_formula", "notes"],
        ["Inputs", "clients_on_retainer", "6", "How many client accounts the agency reports on"],
        ["Inputs", "reports_per_client_per_month", "1", "One monthly client report per account"],
        ["Inputs", "hours_per_report_before", "3.5", "Pulling exports, stitching sheets, building the deck"],
        ["Inputs", "blended_hourly_rate_usd", "65", "Loaded cost of the person doing the reporting"],
        ["Inputs", "minutes_per_report_after", "25", "Run the workflow, read the alerts, send the report"],
        ["Model", "reports_per_month", "=C2*C3", "Clients times reports per client"],
        ["Model", "hours_before_per_month", "=C7*C4", "Reports times the old hours each"],
        ["Model", "hours_after_per_month", "=C7*C6/60", "Reports times the new minutes each, in hours"],
        ["Model", "hours_saved_per_month", "=C8-C9", "The difference the pack has to beat"],
        ["Model", "value_saved_per_month_usd", "=C10*C5", "Hours saved at the blended rate"],
        ["Model", "value_saved_per_year_usd", "=C11*12", "Twelve months of the same"],
        ["Inputs", "pack_price_usd", "49", "One-time price of this pack"],
        ["Summary", "payback_months", "=C13/C11", "Months of saved time to earn the price back"],
        ["Summary", "payback_days", "=C14*30", "The same in days"],
        ["Summary", "value_per_dollar_year_one", "=C12/C13", "Dollars returned per dollar of the price"],
    ]
    with path.open("w", encoding="utf-8", newline="") as fh:
        csv.writer(fh).writerows(rows)


def kpi_code() -> str:
    return r'''
// <core>
// The same arithmetic the pack's Python build runs. tests/test_agency_client_reporting_pack_workflow.py
// feeds this block the sample CSV and compares what it returns with the report's finished figures.
function summarise(rows, config) {
  const round = (v, d) => Math.round(v * 10 ** d) / 10 ** d;
  const days = [...new Set(rows.map((r) => String(r.date)))].sort();
  const fmt = (v) => "$" + Number(v).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const money = (v) => (v === null || v === undefined || Number.isNaN(v) ? "no data" : fmt(v));
  const total = (list, key) => round(list.reduce((sum, r) => sum + Number(r[key] || 0), 0), 2);
  const metrics = (list, budget) => {
    const spend = total(list, "cost_usd"), leads = Math.round(total(list, "conversions"));
    const clicks = Math.round(total(list, "clicks")), impressions = Math.round(total(list, "impressions"));
    const revenue = total(list, "revenue_usd");
    return {
      spend, leads, clicks, impressions, revenue, budget: round(budget, 2),
      cpl: leads ? round(spend / leads, 2) : null,
      roas: spend ? round(revenue / spend, 2) : null,
      ctr_pct: impressions ? round((100 * clicks) / impressions, 2) : null,
      budget_used_pct: budget ? round((100 * spend) / budget, 1) : null,
    };
  };
  const windowRows = (list, from, to) => {
    const keep = new Set(days.slice(from, to));
    return list.filter((r) => keep.has(String(r.date)));
  };
  const leadless = (list, minSpend) => {
    const months = ["January", "February", "March", "April", "May", "June", "July", "August",
      "September", "October", "November", "December"];
    let best = { days: 0, dates: [], spend: 0 };
    let run = [];
    let runSpend = 0;
    for (const day of days) {
      const cell = list.filter((r) => String(r.date) === day);
      if (!cell.length) continue;
      const spend = round(cell.reduce((s, r) => s + Number(r.cost_usd || 0), 0), 2);
      const leads = cell.reduce((s, r) => s + Number(r.conversions || 0), 0);
      if (spend >= minSpend && leads === 0) {
        run.push(day);
        runSpend = round(runSpend + spend, 2);
        if (run.length > best.days) best = { days: run.length, dates: [...run], spend: runSpend };
      } else { run = []; runSpend = 0; }
    }
    best.phrase = (() => {
      if (!best.dates.length) return "";
      const month = months[Number(String(best.dates[0]).slice(5, 7)) - 1];
      const parts = best.dates.map((d) => String(Number(String(d).slice(8))));
      return parts.length === 1 ? `${parts[0]} ${month}` : `${parts.slice(0, -1).join(", ")} and ${parts[parts.length - 1]} ${month}`;
    })();
    return best;
  };
  const out = [];
  for (const client of config.clients) {
    const mine = rows.filter((r) => String(r.client) === client.name);
    if (!mine.length) continue;
    const m = metrics(mine, client.budget);
    const last = metrics(windowRows(mine, days.length - 7, days.length), client.budget);
    const prev = metrics(windowRows(mine, days.length - 14, days.length - 7), client.budget);
    const change = last.cpl !== null && prev.cpl ? round((100 * (last.cpl - prev.cpl)) / prev.cpl, 1) : null;
    const target = client.target_cpl;
    const alerts = [];
    for (const rule of config.rules) {
      if (rule.id === "cpl_over_target") {
        if (m.cpl !== null && m.cpl > target * (1 + rule.margin)) {
          alerts.push({ rule: rule.id, severity: rule.severity, value: m.cpl, threshold: target, unit: "usd",
            headline: `Cost per lead ${money(m.cpl)} against a ${money(target)} target`,
            detail: `${money(m.spend)} spend returned ${m.leads} leads; the target allows ${money(target)} each.` });
        }
      } else if (rule.id === "budget_over") {
        if (m.budget_used_pct !== null && m.budget_used_pct > rule.threshold) {
          alerts.push({ rule: rule.id, severity: rule.severity, value: m.budget_used_pct, threshold: rule.threshold, unit: "pct",
            headline: `${money(m.spend)} spent of a ${money(m.budget)} budget`,
            detail: `${m.budget_used_pct.toFixed(1)}% of the budget with the month closed.` });
        }
      } else if (rule.id === "budget_under") {
        if (m.budget_used_pct !== null && m.budget_used_pct < rule.threshold) {
          alerts.push({ rule: rule.id, severity: rule.severity, value: m.budget_used_pct, threshold: rule.threshold, unit: "pct",
            headline: `${money(m.budget - m.spend)} of budget unspent`,
            detail: `${m.budget_used_pct.toFixed(1)}% of ${money(m.budget)} delivered (${money(m.spend)}); ask whether the client cut the flight.` });
        }
      } else if (rule.id === "ctr_below_floor") {
        for (const [channel, floor] of Object.entries(rule.threshold_by_channel || {})) {
          const cell = mine.filter((r) => String(r.channel) === channel);
          if (!cell.length) continue;
          const ch = metrics(cell, client.budget);
          if (ch.ctr_pct !== null && ch.ctr_pct < floor) {
            alerts.push({ rule: rule.id, severity: rule.severity, channel, value: ch.ctr_pct, threshold: floor, unit: "pct",
              headline: `${channel} click-through ${ch.ctr_pct.toFixed(2)}% against a ${Number(floor).toFixed(1)}% floor`,
              detail: `${ch.clicks.toLocaleString("en-US")} clicks from ${ch.impressions.toLocaleString("en-US")} impressions; rewrite the ad copy before the next flight.` });
            break;
          }
        }
      } else if (rule.id === "zero_lead_days") {
        const run = leadless(mine, rule.min_spend_per_day);
        if (run.days >= rule.threshold) {
          alerts.push({ rule: rule.id, severity: rule.severity, value: run.days, threshold: rule.threshold, unit: "days",
            headline: `${run.days} days with spend and no leads`,
            detail: `${money(run.spend)} of spend on ${run.phrase} recorded no conversions at all; check the pixel and the form before paying for more clicks.` });
        }
      } else if (rule.id === "cpl_week_spike") {
        if (change !== null && change > rule.threshold) {
          alerts.push({ rule: rule.id, severity: rule.severity, value: change, threshold: rule.threshold, unit: "pct",
            headline: `Cost per lead ${money(last.cpl)} this week against ${money(prev.cpl)} the week before`,
            detail: "Last 7 days of the month against the 7 days before them." });
        }
      }
    }
    out.push({ json: { client: client.name, kpis: m, cpl_change_pct: change, alerts } });
  }
  return out;
}
// </core>

const config = $('Targets and thresholds').first().json;
const rows = $input.all().map((item) => item.json);
return summarise(rows, config);
'''.strip()


def parse_code() -> str:
    return r'''// The CSV arrives as one text body; split it into one item per channel-day with typed numbers.
const first = $input.all()[0].json;
const text = first.data ?? first.body ?? first;
const lines = String(text).trim().split(/\r?\n/);
const header = lines[0].split(",").map((h) => h.trim());
const numeric = ["impressions", "clicks", "cost_usd", "conversions", "revenue_usd"];
return lines.slice(1).filter((line) => line.trim()).map((line) => {
  const cells = line.split(",");
  const row = {};
  header.forEach((name, i) => { row[name] = numeric.includes(name) ? Number(cells[i]) : String(cells[i]).trim(); });
  return { json: row };
});'''.strip()


def targets_code(config: dict[str, object]) -> str:
    return ("// The budgets, targets and alert rules the workflow and the report both read.\n"
            "// Keep this list equal to agency-client-reporting-pack_alerts.json.\n"
            f"return [{{ json: {json.dumps(config, separators=(',', ':'), sort_keys=True)} }}];")


def workflow_object(config: dict[str, object]) -> dict[str, object]:
    return {
        "name": "Client KPI & alert digest",
        "active": False,
        "nodes": [
            {"id": "n1", "name": "Monthly schedule", "type": "n8n-nodes-base.scheduleTrigger", "typeVersion": 1.2,
             "position": [200, 320],
             "parameters": {"rule": {"interval": [{"field": "cronExpression", "expression": "0 7 1 * *"}]}}},
            {"id": "n2", "name": "Fetch KPI rows", "type": "n8n-nodes-base.httpRequest", "typeVersion": 4.2,
             "position": [420, 320],
             "parameters": {"url": SAMPLE_URL, "options": {"response": {"response": {"responseFormat": "text"}}},
                            "sendHeaders": False, "method": "GET"}},
            {"id": "n3", "name": "Parse KPI CSV", "type": "n8n-nodes-base.code", "typeVersion": 2,
             "position": [640, 320], "parameters": {"mode": "runOnceForAllItems", "jsCode": parse_code()}},
            {"id": "n4", "name": "Targets and thresholds", "type": "n8n-nodes-base.code", "typeVersion": 2,
             "position": [640, 120], "parameters": {"mode": "runOnceForAllItems", "jsCode": targets_code(config)}},
            {"id": "n5", "name": "Compute KPIs and alerts", "type": "n8n-nodes-base.code", "typeVersion": 2,
             "position": [880, 320], "parameters": {"mode": "runOnceForAllItems", "jsCode": kpi_code()}},
            {"id": "n6", "name": "Any alerts?", "type": "n8n-nodes-base.if", "typeVersion": 2.2,
             "position": [1120, 320],
             "parameters": {"conditions": {"options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose"},
                                           "combinator": "and",
                                           "conditions": [{"id": "has-alerts", "leftValue": "={{ $json.alerts.length }}",
                                                           "rightValue": 0, "operator": {"type": "number", "operation": "gt"}}]}}},
            {"id": "n7", "name": "Email the digest", "type": "n8n-nodes-base.emailSend", "typeVersion": 2.1,
             "position": [1360, 220], "disabled": True,
             "parameters": {"fromEmail": "reports@your-agency.example", "toEmail": "you@your-agency.example",
                            "subject": "=Client KPI digest: {{ $json.client }} has {{ $json.alerts.length }} alert(s)",
                            "emailFormat": "html",
                            "html": "=<h2>{{ $json.client }}</h2><p>Spend {{ $json.kpis.spend }}, leads {{ $json.kpis.leads }}, "
                                    "cost per lead {{ $json.kpis.cpl }}</p><ul>{{ $json.alerts.map(a => '<li><b>' + a.headline + "
                                    "'</b> ' + a.detail + '</li>').join('') }}</ul>",
                            "options": {}}},
            {"id": "n8", "name": "Append alert log", "type": "n8n-nodes-base.googleSheets", "typeVersion": 4.5,
             "position": [1600, 220], "disabled": True,
             "parameters": {"operation": "append",
                            "documentId": {"__rl": True, "value": "REPLACE_WITH_SHEET_ID", "mode": "id"},
                            "sheetName": {"__rl": True, "value": "alert_log", "mode": "name"},
                            "columns": {"mappingMode": "defineBelow",
                                        "value": {"client": "={{ $json.client }}",
                                                  "rule": "={{ $json.alerts.map(a => a.rule).join(',') }}",
                                                  "headline": "={{ $json.alerts.map(a => a.headline).join(' | ') }}",
                                                  "severity": "={{ $json.alerts.map(a => a.severity).join(',') }}"}},
                            "options": {}}},
            {"id": "n9", "name": "Read me first", "type": "n8n-nodes-base.stickyNote", "typeVersion": 1,
             "position": [200, 20],
             "parameters": {"content": "Import, then press Execute workflow: Fetch KPI rows reads this pack's public sample CSV, "
                                       "so the KPIs and alerts compute without a credential.\n\n"
                                       "To run on your own numbers, point Fetch KPI rows at your export (or swap it for a "
                                       "Google Sheets read) and keep the same column names.\n\n"
                                       "Email the digest and Append alert log start disabled: set the addresses and the "
                                       "sheet id, add the credentials, then enable them.\n\n"
                                       "The budgets, targets and rules live in Targets and thresholds and in "
                                       "agency-client-reporting-pack_alerts.json. Keep the two lists equal.",
                          "height": 300, "width": 460}},
        ],
        "connections": {
            "Monthly schedule": {"main": [[{"node": "Targets and thresholds", "type": "main", "index": 0}]]},
            "Targets and thresholds": {"main": [[{"node": "Fetch KPI rows", "type": "main", "index": 0}]]},
            "Fetch KPI rows": {"main": [[{"node": "Parse KPI CSV", "type": "main", "index": 0}]]},
            "Parse KPI CSV": {"main": [[{"node": "Compute KPIs and alerts", "type": "main", "index": 0}]]},
            "Compute KPIs and alerts": {"main": [[{"node": "Any alerts?", "type": "main", "index": 0}]]},
            "Any alerts?": {"main": [[{"node": "Email the digest", "type": "main", "index": 0}], []]},
            "Email the digest": {"main": [[{"node": "Append alert log", "type": "main", "index": 0}]]},
        },
        "settings": {"executionOrder": "v1"},
        "meta": {"instanceId": "agency-client-reporting-pack"},
    }


# --------------------------------------------------------------------------------------------------
# entry
# --------------------------------------------------------------------------------------------------
def inject_data(html_path: Path, payload: dict[str, object]) -> None:
    """Write the payload as pure JSON inside the data script, between two HTML comment markers."""
    text = html_path.read_text(encoding="utf-8")
    element = ('<script type="application/json" id="kpi-data">'
               + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "</script>")
    html_path.write_text(inject_region(text, "KPI_JSON", element), encoding="utf-8")



# --------------------------------------------------------------------------------------------------
# page regions
# --------------------------------------------------------------------------------------------------
def inject_region(html: str, name: str, fragment: str) -> str:
    start, end = f"<!--{name}:START-->", f"<!--{name}:END-->"
    if start not in html or end not in html:
        raise SystemExit(f"report template has no {start} / {end} pair")
    head, rest = html.split(start, 1)
    _, tail = rest.split(end, 1)
    return head + start + fragment + end + tail


def render_page(path: Path, payload: dict[str, object]) -> None:
    """Render report/template.html into report/index.html with the default (all clients) view inside.

    The page carries its figures as finished text, so it reads correctly with scripting off and a
    reader can print it; report/app.js only swaps to another prepared view afterwards.
    """
    html = (path.parent / "template.html").read_text(encoding="utf-8")
    views = payload["views"]
    view = views["all"]
    stats = "".join(
        f'<div class="stat"><span class="stat-label">{escape(k["label"])}</span>'
        f'<span class="stat-value" data-k="kpi{i}v">{escape(k["value"])}</span>'
        f'<span class="stat-note{" " + k["tone"] if k.get("tone") else ""}" data-k="kpi{i}n">{escape(k["note"])}</span></div>'
        for i, k in enumerate(view["kpis"]))
    bars = "".join(
        f'<div class="bar{" is-current" if d["current"] else ""}{" is-nodata" if d["cpl"] is None else ""}" '
        f'data-date="{d["date"]}" style="height:{max(float(d["height_pct"]), 0.8):.1f}%" '
        f'title="{d["date"]}: {"no leads recorded" if d["cpl"] is None else "cost per lead " + d["cpl_label"]}, '
        f'{d["leads"]} leads, spend {d["spend"]:.2f}"></div>'
        for d in view["daily"])
    channels = "".join(
        f'<tr><td>{escape(c["channel"])}</td>'
        f'<td class="num" data-k="ch{i}.spend">{escape(c["spend_label"])}</td>'
        f'<td class="num" data-k="ch{i}.leads">{escape(c["leads"])}</td>'
        f'<td class="num" data-k="ch{i}.cpl">{escape(c["cpl_label"])}</td>'
        f'<td class="num" data-k="ch{i}.ctr">{escape(c["ctr_label"])}</td></tr>'
        for i, c in enumerate(view["channels"]))
    alerts = "".join(
        f'<li class="alert" data-client="{escape(a["client"])}" data-severity="{escape(a["severity"])}">'
        f'<span class="pill {escape(a["severity"])}">{escape(a["severity"].capitalize())}</span>'
        f'<div class="alert-main"><b>{escape(a["headline"])}</b>'
        f'<span class="alert-client">{escape(a["client"])}</span>'
        f'<span class="alert-detail">{escape(a["detail"])}</span></div>'
        f'<span class="alert-rule">{escape(a["label"])}</span></li>'
        for a in payload["alerts"])
    rows = "".join(
        f'<li class="row" data-client="{escape(c["name"])}">'
        f'<button class="client-btn" type="button" data-client="{escape(c["name"])}">{escape(c["name"])}</button>'
        f'<span class="num" data-label="Spend">{escape(c["spend"])}</span>'
        f'<span class="num" data-label="Leads">{escape(c["leads"])}</span>'
        f'<span class="num" data-label="Cost per lead">{escape(c["cpl"])}</span>'
        f'<span class="num" data-label="Target">{escape(c["target"])}</span>'
        f'<span class="num{" over" if c["over"] else ""}" data-label="vs target">{escape(c["variance"])}</span>'
        f'<span class="num count{" has" if c["alerts"] else ""}" data-label="Alerts">{c["alerts"]}</span>'
        f'</li>'
        for c in payload["clients"])
    options = '<option value="all">All clients</option>' + "".join(
        f'<option value="{escape(c["name"])}">{escape(c["name"])}</option>' for c in payload["clients"])
    definitions = "".join(
        f'<tr><td>{escape(d["name"])}</td><td>{escape(d["formula"])}</td><td>{escape(d["note"])}</td></tr>'
        for d in payload["definitions"])
    rulelist = "".join(
        f'<li><span class="rule-name">{escape(r["label"])}</span>'
        f'<span class="rule-when">{escape(r["condition"])}</span></li>'
        for r in payload["rules"])
    for name, fragment in (
        ("SUB", escape(view["note"])), ("FINDING", escape(view["finding"])),
        ("STATS", stats), ("BARS", bars), ("AXIS_TOP", escape(view["axis_top_label"])), ("AXIS_MID", escape(view["axis_mid_label"])),
        ("CHANNELS", channels), ("ALERTS", alerts), ("CLIENTS", rows), ("OPTIONS", options),
        ("DEFINITIONS", definitions), ("RULELIST", rulelist), ("CAP", escape(view["chart_caption"])),
        ("REF_CHIP", escape(view["ref_label"])),
        ("SEGALL", str(view["alert_counts"]["all"])), ("SEGHIGH", str(view["alert_counts"]["high"])),
    ):
        html = inject_region(html, name, fragment)
    path.write_text(html, encoding="utf-8")

def build(out_dir: Path = PACK) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / REPORT).mkdir(exist_ok=True)
    rows, config = build_sample_rows(), alerts_config()
    write_sample(out_dir / SAMPLE, rows)
    (out_dir / ALERTS).write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / WORKFLOW).write_text(json.dumps(workflow_object(config), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_calculator(out_dir / CALC)
    payload = build_payload(rows, config)
    render_page(out_dir / REPORT / "index.html", payload)
    inject_data(out_dir / REPORT / "index.html", payload)
    target = out_dir / "files" / ZIP_NAME
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in PACK_FILES:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))  # stable bytes across rebuilds
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, (out_dir / name).read_bytes())
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=PACK, help="write the pack here instead of products/")
    ap.add_argument("--check", action="store_true", help="fail when the committed pack differs from a fresh build")
    args = ap.parse_args(argv)
    if not args.check:
        payload = build(args.out)
        print(json.dumps({"pack": str(args.out), "rows": payload["meta"]["rows"],
                          "clients": payload["meta"]["clients"], "alerts": len(payload["alerts"]),
                          "alert_ids": [a["id"] for a in payload["alerts"]]}, indent=2))
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        fresh = Path(tmp)
        for name in ("README.md", "PLAYBOOK.md", "NOTION_TEMPLATE.md", f"{REPORT}/template.html",
                     f"{REPORT}/app.css", f"{REPORT}/app.js"):
            (fresh / name).parent.mkdir(parents=True, exist_ok=True)
            if (PACK / name).is_file():
                shutil.copy2(PACK / name, fresh / name)
        build(fresh)
        bad = [name for name in [*PACK_FILES, f"files/{ZIP_NAME}"]
               if not (PACK / name).is_file() or (PACK / name).read_bytes() != (fresh / name).read_bytes()]
    print("PASS" if not bad else "FAIL: " + ", ".join(bad))
    return 0 if not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
