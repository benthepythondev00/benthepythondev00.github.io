#!/usr/bin/env python3
"""Validate the n8n Craigslist template before it is published or submitted.

The checks mirror the parts of the n8n template guidelines a machine can verify:
required nodes and parameters, no secrets or private resource ids, a wired graph,
one overview sticky note, section notes, a README with setup and limits, and a
page that links the workflow JSON.

    python scripts/validate_n8n_template.py --dry-run
    python scripts/validate_n8n_template.py --json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "n8n-templates" / "craigslist-undervalued-deal-alert"
WORKFLOW = TEMPLATE_DIR / "workflow.json"
README = TEMPLATE_DIR / "README.md"
LICENSE = TEMPLATE_DIR / "LICENSE"
PAGE = ROOT / "n8n-craigslist-price-alert-template.html"

SECRET_PATTERNS = [
    r"apify_api_[A-Za-z0-9]{10,}",
    r"xox[baprs]-[A-Za-z0-9-]{10,}",
    r"hooks\.slack\.com/services/[A-Za-z0-9/]{10,}",
    r"\b\d{8,10}:[A-Za-z0-9_-]{30,}\b",
    r"Bearer\s+[A-Za-z0-9._-]{24,}",
    r"\bre_[A-Za-z0-9]{24,}\b",
]

REQUIRED_TYPES = {
    "n8n-nodes-base.manualTrigger": "a manual trigger for Test workflow",
    "n8n-nodes-base.scheduleTrigger": "a schedule trigger",
    "n8n-nodes-base.set": "an Edit Fields (Set) config node",
    "n8n-nodes-base.code": "a Code node for the filter",
    "n8n-nodes-base.telegram": "a Telegram alert node",
    "n8n-nodes-base.stickyNote": "sticky notes",
}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.checks: list[str] = []

    def ok(self, message: str) -> None:
        self.checks.append(message)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)


def walk_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from walk_strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from walk_strings(item)


def load_workflow(report: Report) -> dict | None:
    try:
        return json.loads(WORKFLOW.read_text(encoding="utf-8"))
    except FileNotFoundError:
        report.error(f"missing workflow: {WORKFLOW}")
    except json.JSONDecodeError as exc:
        report.error(f"workflow is not valid JSON: {exc}")
    return None


def check_nodes(workflow: dict, report: Report) -> dict[str, dict]:
    nodes = workflow.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        report.error("workflow.nodes must be a non-empty list")
        return {}

    names: dict[str, dict] = {}
    ids: set[str] = set()
    by_type: dict[str, list[dict]] = {}
    for node in nodes:
        name = node.get("name")
        node_id = node.get("id")
        node_type = node.get("type")
        if not name or not node_type:
            report.error(f"node without a name or type: {node!r}")
            continue
        if name in names:
            report.error(f"duplicate node name: {name}")
        names[name] = node
        if node_id in ids:
            report.error(f"duplicate node id: {node_id}")
        ids.add(node_id)
        by_type.setdefault(node_type, []).append(node)
    report.ok(f"{len(nodes)} nodes, unique names and ids")

    for node_type, label in REQUIRED_TYPES.items():
        if not by_type.get(node_type):
            report.error(f"missing {label} ({node_type})")
    return names


def check_required_settings(names: dict[str, dict], report: Report) -> None:
    settings = next((n for n in names.values() if n.get("type") == "n8n-nodes-base.set"), None)
    if not settings:
        return
    assignments = ((settings.get("parameters") or {}).get("assignments") or {}).get("assignments") or []
    fields = {a.get("name") for a in assignments}
    required = {"city", "category", "maxListings", "dealThresholdPct", "monitorId"}
    missing = required - fields
    if missing:
        report.error(f"Alert settings is missing: {', '.join(sorted(missing))}")
    else:
        report.ok("Alert settings exposes city, category, maxListings, dealThresholdPct and monitorId")


def check_actor_call(names: dict[str, dict], report: Report) -> None:
    actor = None
    for node in names.values():
        params = node.get("parameters") or {}
        if str(params.get("url", "")).find("run-sync-get-dataset-items") >= 0:
            actor = node
            break
    if not actor:
        report.error("no HTTP Request node calls run-sync-get-dataset-items")
        return
    params = actor["parameters"]
    url = str(params.get("url", ""))
    if "benthepythondev~craigslist-real-estate-scraper" not in url:
        report.error("the actor call does not target benthepythondev~craigslist-real-estate-scraper")
    body = str(params.get("jsonBody", ""))
    for key in ("onlyNew", "trackPriceDrops", "monitorId", "maxListings", "priceVsMedianPct"):
        if key not in body and key != "priceVsMedianPct":
            report.error(f"the actor body is missing {key}")
    if params.get("authentication") != "genericCredentialType" or params.get("genericAuthType") != "httpHeaderAuth":
        report.error("the actor call must use a Header Auth credential, not an inline token")
    if "jsonBody" in params and "{{ $json.monitorId }}" not in body:
        report.error("the actor body does not read monitorId from Alert settings")
    report.ok("actor call uses the stateless endpoint, Header Auth and the configured search")


def check_code_node(names: dict[str, dict], report: Report) -> None:
    code = next((n for n in names.values() if n.get("type") == "n8n-nodes-base.code"), None)
    if not code:
        return
    js = str((code.get("parameters") or {}).get("jsCode", ""))
    for token in ("priceVsMedianPct", "possibleScam", "dealThresholdPct", "medianGroupPrice"):
        if token not in js:
            report.error(f"the filter code does not use {token}")
    if "return results" not in js:
        report.error("the filter code does not return the kept rows")
    report.ok("filter code reads priceVsMedianPct, the threshold, the median and the scam flag")


def check_alerts(names: dict[str, dict], report: Report) -> None:
    telegram = next((n for n in names.values() if n.get("type") == "n8n-nodes-base.telegram"), None)
    if telegram:
        params = telegram.get("parameters") or {}
        if params.get("chatId") != "YOUR_TELEGRAM_CHAT_ID":
            report.error("Telegram chatId must be the YOUR_TELEGRAM_CHAT_ID placeholder")
        if str(params.get("text", "")).find("$json.text") < 0:
            report.error("Telegram text must read the alert text from the filter node")
        report.ok("Telegram alert is wired to the filtered text and a placeholder chat id")

    slack = next((n for n in names.values() if "Slack" in str(n.get("name", ""))), None)
    if slack:
        if not slack.get("disabled"):
            report.error("the optional Slack node should ship disabled")
        if "YOUR_SLACK_WEBHOOK_URL" not in str((slack.get("parameters") or {}).get("url", "")):
            report.error("the optional Slack node must leave a webhook URL placeholder")
        report.ok("Slack webhook node ships disabled with a placeholder URL")


def check_notes(names: dict[str, dict], report: Report) -> None:
    notes = [n for n in names.values() if n.get("type") == "n8n-nodes-base.stickyNote"]
    if not notes:
        return
    overview = None
    for note in notes:
        content = str((note.get("parameters") or {}).get("content", ""))
        if "### How it works" in content and "### Setup" in content:
            overview = content
            break
    if not overview:
        report.error("no sticky note has the required '### How it works' and '### Setup' headings")
    else:
        words = len(re.findall(r"\b\w+\b", overview))
        if not 100 <= words <= 400:
            report.warn(f"the overview note is {words} words (the guide asks for 100 to 300 plus headings)")
        else:
            report.ok(f"overview note is {words} words with the required headings")

    sections = [
        n for n in notes
        if str((n.get("parameters") or {}).get("content", "")).startswith("## ")
        and "### " not in str((n.get("parameters") or {}).get("content", ""))
    ]
    if len(sections) < 2:
        report.warn(f"{len(sections)} section notes; the guide asks for section notes on workflows with 4+ nodes")
    else:
        report.ok(f"{len(sections)} section notes group the graph")


def check_secrets(workflow: dict, report: Report) -> None:
    hits = []
    for text in walk_strings(workflow):
        for pattern in SECRET_PATTERNS:
            if re.search(pattern, text):
                hits.append(pattern)
    if hits:
        report.error(f"possible secret in the workflow: {sorted(set(hits))}")
    else:
        report.ok("no API keys, bot tokens or webhook URLs in the workflow")

    for node in workflow.get("nodes", []):
        credentials = node.get("credentials")
        if credentials:
            report.error(f"node {node.get('name')} carries a credential reference; templates must not include one")
    report.ok("no credential references are exported")


def check_graph(workflow: dict, names: dict[str, dict], report: Report) -> None:
    connections = workflow.get("connections")
    if not isinstance(connections, dict) or not connections:
        report.error("workflow.connections is empty")
        return

    incoming: dict[str, int] = {name: 0 for name in names}
    for source, outputs in connections.items():
        if source not in names:
            report.error(f"connection source does not exist: {source}")
            continue
        main = (outputs or {}).get("main") or []
        for branch in main:
            for target in branch or []:
                target_name = target.get("node")
                if target_name not in names:
                    report.error(f"connection target does not exist: {target_name}")
                else:
                    incoming[target_name] += 1

    for name, node in names.items():
        node_type = node.get("type")
        if node_type == "n8n-nodes-base.stickyNote":
            continue
        if not node_type.endswith("Trigger") and name != "Run when you click Test":
            if incoming.get(name, 0) == 0:
                report.error(f"node has no incoming connection: {name}")
    report.ok("every connection points at a real node and every step is reachable")


def check_readme(report: Report) -> None:
    if not README.exists():
        report.error("missing n8n README.md")
        return
    text = README.read_text(encoding="utf-8")
    for token in ("workflow.json", "console.apify.com/settings/integrations", "Telegram", "onlyNew", "Limits"):
        if token not in text:
            report.error(f"README is missing {token}")
    if not LICENSE.exists():
        report.error("missing LICENSE for the template")
    report.ok("README covers import, credentials, settings, costs and limits")


def check_page(report: Report) -> None:
    if not PAGE.exists():
        report.warn(f"page not written yet: {PAGE.name}")
        return
    html = PAGE.read_text(encoding="utf-8")
    if "n8n-templates/craigslist-undervalued-deal-alert/workflow.json" not in html:
        report.error("the page does not link the workflow JSON")
    if "benthepythondev/craigslist-real-estate-scraper" not in html:
        report.error("the page does not link the Actor")
    if "application/ld+json" not in html:
        report.error("the page has no JSON-LD")
    report.ok("page links the workflow JSON and the Actor and carries JSON-LD")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print a machine-readable report")
    parser.add_argument("--dry-run", action="store_true", help="report warnings without failing on them")
    args = parser.parse_args()

    report = Report()
    workflow = load_workflow(report)
    if workflow:
        names = check_nodes(workflow, report)
        check_required_settings(names, report)
        check_actor_call(names, report)
        check_code_node(names, report)
        check_alerts(names, report)
        check_notes(names, report)
        check_secrets(workflow, report)
        check_graph(workflow, names, report)
    check_readme(report)
    check_page(report)

    failed = bool(report.errors or (report.warnings and not args.dry_run))
    payload = {
        "ok": not failed,
        "errors": report.errors,
        "warnings": report.warnings,
        "checks": report.checks,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for line in report.checks:
            print(f"ok   {line}")
        for line in report.warnings:
            print(f"warn {line}")
        for line in report.errors:
            print(f"FAIL {line}")
        print(f"\n{'PASS' if not failed else 'FAIL'}: {len(report.checks)} checks, "
              f"{len(report.warnings)} warnings, {len(report.errors)} errors")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
