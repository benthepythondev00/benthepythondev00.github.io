#!/usr/bin/env python3
"""stack-ops: detect a website's tech stack from captured signals and review what changed.

Reads a local JSON snapshot of site signals (response headers, HTML, script URLs,
cookies, meta tags and DNS MX/TXT records), matches them against a built-in
signature catalog and compares two snapshots into a change-review worklist.

Commands:
  scan    match one snapshot and write detections.jsonl, detections.csv, report.json
  review  compare a baseline and a current snapshot and write changes, review.json, summary.md
  catalog print the signature catalog as JSON
  payback model monthly value, payback days and first-year net for the $99 pack
  serve   expose the detections and change review from a local read-only JSON API

Standard library only. Python 3.9+.

Paid sibling pack (n8n workflow, 600-row sample, Notion blueprint, ROI sheet):
https://benthepythondev.gumroad.com/l/ntqopa?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import threading
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

VERSION = "1.0.0"
PACK_PRICE_USD = Decimal("99")
PACK_URL = (
    "https://benthepythondev.gumroad.com/l/ntqopa"
    "?utm_source=github_oss&utm_medium=cli&utm_campaign=factory_bundles"
)
PACK_DEFAULTS = {
    "hours_saved_weekly": Decimal("1.5"),
    "hourly_rate_usd": Decimal("70"),
    "replaced_saas_monthly_usd": Decimal("49"),
}

DETECTION_HEADERS = (
    "site_url",
    "domain",
    "technology",
    "category",
    "confidence",
    "version",
    "detected_by",
    "evidence",
)
CHANGE_HEADERS = (
    "site_url",
    "domain",
    "technology",
    "category",
    "change",
    "flag",
    "baseline_version",
    "current_version",
    "confidence",
    "detected_by",
    "evidence",
)
SIGNAL_KINDS = ("header", "cookie", "html", "script", "meta", "dns")
CONFIDENCE_RANK = {"high": 2, "medium": 1}

# Each signature is one technology with one or more rules. A rule names the
# signal kind, a case-insensitive pattern, a confidence and an optional version
# pattern whose first group is written to the version column.
def _rule(signal, pattern, confidence="high", version=None):
    return {
        "signal": signal,
        "pattern": pattern,
        "confidence": confidence,
        "version": version,
    }


def _sig(name, category, *rules):
    return {"name": name, "category": category, "rules": list(rules)}


SIGNATURES = [
    # CMS
    _sig("WordPress", "CMS",
         _rule("meta", r"wordpress", "high", r"wordpress\s+([0-9][\w.\-]*)"),
         _rule("html", r"/wp-content/", "high"),
         _rule("html", r"/wp-json/", "high"),
         _rule("script", r"wp-includes", "high"),
         _rule("cookie", r"wp-settings|wordpress_logged_in|wordpress_sec", "high")),
    _sig("Shopify", "CMS",
         _rule("script", r"cdn\.shopify\.com", "high"),
         _rule("header", r"x-shopify-stage:|shopify", "high"),
         _rule("html", r"shopify\.theme", "medium"),
         _rule("cookie", r"_shopify_s|_shopify_y", "medium")),
    _sig("Drupal", "CMS",
         _rule("meta", r"drupal", "high", r"drupal\s+([0-9][\w.\-]*)"),
         _rule("header", r"x-generator:\s*drupal", "high", r"drupal\s+([0-9][\w.\-]*)"),
         _rule("html", r"sites/default/files", "medium"),
         _rule("cookie", r"SESS[0-9a-f]{8,}=", "medium")),
    _sig("Joomla", "CMS",
         _rule("meta", r"joomla", "high", r"joomla!?\s*([0-9][\w.\-]*)"),
         _rule("html", r"/media/system/js/", "medium")),
    _sig("Webflow", "CMS",
         _rule("html", r"data-wf-page|data-wf-site|webflow\.js", "high"),
         _rule("script", r"webflow", "medium")),
    _sig("Wix", "CMS",
         _rule("html", r"wixstatic\.com|wix\.com/", "high"),
         _rule("header", r"x-wix-", "high")),
    _sig("Squarespace", "CMS",
         _rule("html", r"squarespace", "high"),
         _rule("script", r"static1\.squarespace\.com", "high")),
    _sig("Ghost", "CMS",
         _rule("meta", r"ghost", "high", r"ghost\s*([0-9][\w.\-]*)"),
         _rule("script", r"ghost", "medium")),
    # Frontend Framework
    _sig("Next.js", "Frontend Framework",
         _rule("script", r"/_next/static/", "high"),
         _rule("header", r"x-nextjs-", "high"),
         _rule("meta", r"next\.js", "high")),
    _sig("React", "Frontend Framework",
         _rule("script", r"react(-dom)?[.@\-/]", "high"),
         _rule("html", r"data-reactroot|__REACT_DEVTOOLS", "medium")),
    _sig("Vue.js", "Frontend Framework",
         _rule("script", r"vue(?:\.runtime)?[.@\-/]", "medium"),
         _rule("html", r"__VUE__|data-v-[0-9a-f]{6,}", "medium")),
    _sig("Nuxt", "Frontend Framework",
         _rule("html", r"__NUXT__", "high"),
         _rule("script", r"/_nuxt/", "high")),
    _sig("Angular", "Frontend Framework",
         _rule("html", r"ng-version=", "high", r"ng-version=\"([0-9][\w.\-]*)\""),
         _rule("script", r"angular", "medium")),
    _sig("Svelte", "Frontend Framework",
         _rule("html", r"data-svelte|svelte-[0-9a-z]{4,}", "medium"),
         _rule("script", r"svelte", "medium")),
    _sig("Gatsby", "Frontend Framework",
         _rule("meta", r"gatsby", "high", r"gatsby\s*([0-9][\w.\-]*)"),
         _rule("html", r"___gatsby", "high")),
    _sig("jQuery", "Frontend Framework",
         _rule("script", r"jquery[.\-]?([0-9]+\.[0-9]+(?:\.[0-9]+)?)?", "high", r"jquery[.\-]?([0-9]+\.[0-9]+(?:\.[0-9]+)?)"),
         _rule("html", r"jquery[.\-]?([0-9]+\.[0-9]+(?:\.[0-9]+)?)?", "high", r"jquery[.\-]?([0-9]+\.[0-9]+(?:\.[0-9]+)?)")),
    _sig("Bootstrap", "Frontend Framework",
         _rule("html", r"bootstrap(?:\.min)?\.css", "high", r"bootstrap[.\-]?([0-9]+\.[0-9]+(?:\.[0-9]+)?)"),
         _rule("script", r"bootstrap(?:\.bundle)?(?:\.min)?\.js", "high")),
    _sig("Alpine.js", "Frontend Framework",
         _rule("script", r"alpinejs", "high"),
         _rule("html", r"\bx-data=", "medium")),
    _sig("htmx", "Frontend Framework",
         _rule("script", r"htmx", "high"),
         _rule("html", r"\bhx-get=", "high")),
    _sig("Tailwind CSS", "Frontend Framework",
         _rule("html", r"tailwindcss|tailwind\.min\.css", "medium")),
    # Analytics
    _sig("Google Tag Manager", "Analytics",
         _rule("script", r"googletagmanager\.com/gtm\.js", "high"),
         _rule("html", r"GTM-[A-Z0-9]{4,}", "high")),
    _sig("Google Analytics 4", "Analytics",
         _rule("script", r"googletagmanager\.com/gtag/js\?id=G-", "high"),
         _rule("html", r"\bG-[A-Z0-9]{6,}\b", "medium")),
    _sig("Segment", "Analytics",
         _rule("script", r"cdn\.segment\.com", "high"),
         _rule("html", r"analytics\.load\(", "medium")),
    _sig("Mixpanel", "Analytics",
         _rule("script", r"cdn\.mxpnl\.com|mixpanel", "high"),
         _rule("html", r"mixpanel\.init\(", "medium")),
    _sig("Hotjar", "Analytics",
         _rule("script", r"static\.hotjar\.com", "high"),
         _rule("html", r"\bhj\(", "medium")),
    _sig("Plausible", "Analytics",
         _rule("script", r"plausible\.io/js", "high")),
    _sig("PostHog", "Analytics",
         _rule("script", r"posthog", "high"),
         _rule("html", r"posthog\.init\(", "high")),
    _sig("Matomo", "Analytics",
         _rule("script", r"matomo\.js|piwik\.js", "high"),
         _rule("html", r"_paq\.push\(", "medium")),
    # Payment
    _sig("Stripe", "Payment",
         _rule("script", r"js\.stripe\.com", "high"),
         _rule("html", r"Stripe\(", "medium")),
    _sig("PayPal", "Payment",
         _rule("script", r"paypal\.com/sdk|paypalobjects\.com", "high"),
         _rule("html", r"paypal", "medium")),
    _sig("Klarna", "Payment",
         _rule("script", r"klarna", "high")),
    _sig("Square", "Payment",
         _rule("script", r"squareup\.com|js\.squarecdn\.com", "high")),
    _sig("Braintree", "Payment",
         _rule("script", r"braintreegateway\.com|js\.braintreegateway", "high")),
    # Customer Support
    _sig("Intercom", "Customer Support",
         _rule("script", r"widget\.intercom\.io|js\.intercom\.io", "high"),
         _rule("html", r"Intercom\(", "medium")),
    _sig("Zendesk", "Customer Support",
         _rule("script", r"static\.zdassets\.com|zendesk", "high"),
         _rule("html", r"\bzE\(", "medium")),
    _sig("HubSpot", "Customer Support",
         _rule("script", r"js\.hs-scripts\.com|js\.hsforms\.net", "high"),
         _rule("html", r"\bhbspt\.", "medium")),
    _sig("Crisp", "Customer Support",
         _rule("script", r"client\.crisp\.chat", "high")),
    _sig("Drift", "Customer Support",
         _rule("script", r"js\.driftt\.com", "high")),
    _sig("Tawk.to", "Customer Support",
         _rule("script", r"embed\.tawk\.to", "high")),
    _sig("Freshdesk", "Customer Support",
         _rule("script", r"freshchat|freshdesk", "medium")),
    # CDN and Hosting
    _sig("Cloudflare", "CDN",
         _rule("header", r"cf-ray:|server:\s*cloudflare", "high"),
         _rule("cookie", r"__cf_bm|__cfduid", "high")),
    _sig("Fastly", "CDN",
         _rule("header", r"x-fastly-|via:.*fastly", "high")),
    _sig("Amazon CloudFront", "CDN",
         _rule("header", r"x-amz-cf-id|via:.*cloudfront", "high")),
    _sig("Vercel", "CDN",
         _rule("header", r"x-vercel-id|server:\s*vercel", "high")),
    _sig("Netlify", "CDN",
         _rule("header", r"server:\s*netlify|x-nf-request-id", "high")),
    _sig("Akamai", "CDN",
         _rule("header", r"server:.*akamai|x-akamai-", "high")),
    _sig("GitHub Pages", "CDN",
         _rule("header", r"server:\s*github\.com|x-github-request-id", "high")),
    # Server and Platform
    _sig("nginx", "Server",
         _rule("header", r"server:\s*nginx", "high", r"nginx/([0-9]+(?:\.[0-9]+)*)")),
    _sig("Apache", "Server",
         _rule("header", r"server:\s*apache", "high", r"apache/([0-9]+(?:\.[0-9]+)*)")),
    _sig("Express", "Server",
         _rule("header", r"x-powered-by:\s*express", "high")),
    _sig("PHP", "Server",
         _rule("header", r"x-powered-by:\s*php", "high", r"php/([0-9]+(?:\.[0-9]+)*)")),
    _sig("ASP.NET", "Server",
         _rule("header", r"x-powered-by:\s*asp\.net|x-aspnet-version", "high")),
    _sig("Ruby on Rails", "Server",
         _rule("header", r"x-powered-by:\s*rails", "high"),
         _rule("cookie", r"_rails_session", "medium")),
    # Email Provider and senders from DNS
    _sig("Google Workspace", "Email Provider",
         _rule("dns", r"mx:.*(aspmx\.l\.google\.com|googlemail\.com|google\.com)", "high"),
         _rule("dns", r"txt:.*include:_spf\.google\.com", "high")),
    _sig("Microsoft 365", "Email Provider",
         _rule("dns", r"mx:.*(mail\.protection\.outlook\.com|outlook\.com)", "high"),
         _rule("dns", r"txt:.*include:spf\.protection\.outlook\.com", "high")),
    _sig("Zoho Mail", "Email Provider",
         _rule("dns", r"mx:.*(zoho\.com|zohomail\.com)", "high"),
         _rule("dns", r"txt:.*include:zoho", "medium")),
    _sig("Fastmail", "Email Provider",
         _rule("dns", r"mx:.*messagingengine\.com", "high")),
    _sig("SendGrid", "Email Provider",
         _rule("dns", r"txt:.*include:sendgrid\.net", "high"),
         _rule("dns", r"mx:.*sendgrid\.net", "high")),
    _sig("Mailgun", "Email Provider",
         _rule("dns", r"txt:.*include:mailgun\.org", "high"),
         _rule("dns", r"mx:.*mailgun\.org", "high")),
    _sig("Amazon SES", "Email Provider",
         _rule("dns", r"txt:.*include:amazonses\.com", "high")),
    _sig("Postmark", "Email Provider",
         _rule("dns", r"txt:.*include:spf\.mtasv\.net", "high")),
    # SaaS tools verified by DNS TXT tokens
    _sig("Atlassian", "Verified SaaS",
         _rule("dns", r"txt:.*atlassian-domain-verification=", "high")),
    _sig("Slack", "Verified SaaS",
         _rule("dns", r"txt:.*slack-domain-verification=", "high")),
    _sig("Zoom", "Verified SaaS",
         _rule("dns", r"txt:.*zoom-verification=", "high")),
    _sig("OpenAI", "Verified SaaS",
         _rule("dns", r"txt:.*openai-domain-verification=", "high")),
    _sig("DocuSign", "Verified SaaS",
         _rule("dns", r"txt:.*docusign=", "high")),
    _sig("Canva", "Verified SaaS",
         _rule("dns", r"txt:.*canva-site-verification=", "high")),
    _sig("Notion", "Verified SaaS",
         _rule("dns", r"txt:.*notion-domain-verification=", "high")),
    _sig("Figma", "Verified SaaS",
         _rule("dns", r"txt:.*figma-domain-verification=", "high")),
    _sig("GitHub", "Verified SaaS",
         _rule("dns", r"txt:.*github-verification=", "high")),
    _sig("Dropbox", "Verified SaaS",
         _rule("dns", r"txt:.*dropbox-domain-verification=", "high")),
    _sig("Adobe", "Verified SaaS",
         _rule("dns", r"txt:.*adobe-idp-site-verification=", "high")),
    _sig("Salesforce", "Verified SaaS",
         _rule("dns", r"txt:.*salesforce-verification=", "high")),
]

COMPILED = []
for _signature in SIGNATURES:
    _rules = []
    for _r in _signature["rules"]:
        _rules.append({
            **_r,
            "compiled": re.compile(_r["pattern"], re.I),
            "version_compiled": re.compile(_r["version"], re.I) if _r["version"] else None,
        })
    COMPILED.append({**_signature, "rules": _rules})


def _now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _clean_text(value, limit=160):
    text = " ".join(str(value).split())
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _domain_from_url(url):
    parsed = urlparse(url)
    host = (parsed.hostname or "").strip().lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def load_snapshot(path):
    """Load a snapshot JSON file (or stdin with '-') into a list of site entries."""
    if path == "-":
        text = sys.stdin.read()
    else:
        text = Path(path).read_text(encoding="utf-8")
    data = json.loads(text)
    if isinstance(data, dict):
        for key in ("sites", "items", "data"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
        else:
            raise ValueError("JSON snapshot must be a list of sites or an object with a sites, items or data array")
    if not isinstance(data, list):
        raise ValueError("JSON snapshot must be a list of sites or an object with a sites, items or data array")
    return data


def _snapshot_meta(path):
    if path == "-":
        return {}
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if isinstance(data, dict):
        meta = {}
        for key in ("captured_at", "source", "monitor_id"):
            if isinstance(data.get(key), str) and data[key].strip():
                meta[key] = data[key].strip()
        return meta
    return {}


def _as_dict(value, field, site_label, warnings, warn_code):
    if value is None:
        return {}
    if isinstance(value, dict):
        return value
    warnings.append({"site": site_label, "code": warn_code, "field": field})
    return {}


def _as_list(value, field, site_label, warnings, warn_code):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    warnings.append({"site": site_label, "code": warn_code, "field": field})
    return []


def _site_channels(site, warnings, site_label):
    """Turn one raw site entry into (kind, text, label) channels for matching."""
    channels = []
    headers = _as_dict(site.get("headers"), "headers", site_label, warnings, "invalid_headers")
    for name, value in headers.items():
        if not isinstance(name, str) or value is None:
            continue
        text = f"{name}: {value}"
        channels.append(("header", text, name.lower()))
    html = site.get("html")
    if isinstance(html, str) and html.strip():
        channels.append(("html", html, "html"))
    scripts = _as_list(site.get("scripts"), "scripts", site_label, warnings, "invalid_scripts")
    for item in scripts:
        if isinstance(item, str) and item.strip():
            channels.append(("script", item, "script"))
    meta = _as_dict(site.get("meta"), "meta", site_label, warnings, "invalid_meta")
    for name, value in meta.items():
        if not isinstance(name, str) or value is None:
            continue
        text = f"{name}={value}"
        channels.append(("meta", text, name.lower()))
    cookies = _as_list(site.get("cookies"), "cookies", site_label, warnings, "invalid_cookies")
    for item in cookies:
        if isinstance(item, str) and item.strip():
            label = item.split("=", 1)[0].strip()
            channels.append(("cookie", item, label))
    dns = _as_dict(site.get("dns"), "dns", site_label, warnings, "invalid_dns")
    mx_values = _as_list(dns.get("mx"), "dns.mx", site_label, warnings, "invalid_dns_mx")
    for item in mx_values:
        if isinstance(item, str) and item.strip():
            channels.append(("dns", f"mx: {item}", "dns"))
    txt_values = _as_list(dns.get("txt"), "dns.txt", site_label, warnings, "invalid_dns_txt")
    for item in txt_values:
        if isinstance(item, str) and item.strip():
            channels.append(("dns", f"txt: {item}", "dns"))
    return channels


def scan_sites(raw_sites, now=None):
    """Validate raw site entries and return (detections, report)."""
    warnings = []
    sites = []
    seen_domains = set()
    sites_read = 0
    for entry in raw_sites:
        sites_read += 1
        if not isinstance(entry, dict):
            warnings.append({"site": f"row {sites_read}", "code": "invalid_site", "field": "site"})
            continue
        raw_url = entry.get("url")
        if not isinstance(raw_url, str) or not raw_url.strip():
            warnings.append({"site": f"row {sites_read}", "code": "missing_url", "field": "url"})
            continue
        url = raw_url.strip()
        if not re.match(r"^https?://", url, re.I):
            url = "https://" + url
        domain = _domain_from_url(url)
        if not domain or "." not in domain:
            warnings.append({"site": _clean_text(raw_url, 80), "code": "invalid_url", "field": "url"})
            continue
        if domain in seen_domains:
            warnings.append({"site": url, "code": "duplicate_url", "field": "url"})
            continue
        status = entry.get("status_code")
        if status is not None and (not isinstance(status, int) or isinstance(status, bool) or not 100 <= status <= 599):
            warnings.append({"site": url, "code": "invalid_status_code", "field": "status_code"})
            status = None
        channels = _site_channels(entry, warnings, url)
        detections = []
        for signature in COMPILED:
            best = None
            for rule in signature["rules"]:
                for kind, text, label in channels:
                    if kind != rule["signal"]:
                        continue
                    match = rule["compiled"].search(text)
                    if not match:
                        continue
                    candidate = {
                        "site_url": url,
                        "domain": domain,
                        "technology": signature["name"],
                        "category": signature["category"],
                        "confidence": rule["confidence"],
                        "version": None,
                        "detected_by": rule["signal"],
                        "evidence": _clean_text(match.group(0)),
                    }
                    if rule["version_compiled"]:
                        version_match = rule["version_compiled"].search(text)
                        if version_match and version_match.group(1):
                            candidate["version"] = version_match.group(1)
                    if best is None or CONFIDENCE_RANK.get(candidate["confidence"], 0) > CONFIDENCE_RANK.get(best["confidence"], 0):
                        best = candidate
                    if best is not None and best["confidence"] == "high":
                        break
                if best is not None and best["confidence"] == "high":
                    break
            if best is not None:
                detections.append(best)
        detections.sort(key=lambda row: (row["category"].lower(), row["technology"].lower()))
        seen_domains.add(domain)
        sites.append({
            "url": url,
            "domain": domain,
            "status_code": status,
            "technology_count": len(detections),
            "technologies": [row["technology"] for row in detections],
            "detections": detections,
        })

    all_detections = []
    for site in sites:
        all_detections.extend(site["detections"])
    all_detections.sort(key=lambda row: (row["domain"], row["category"].lower(), row["technology"].lower()))

    category_counts = {}
    technology_counts = {}
    confidence_counts = {"high": 0, "medium": 0}
    detected_by_counts = {}
    for row in all_detections:
        category_counts[row["category"]] = category_counts.get(row["category"], 0) + 1
        technology_counts[row["technology"]] = technology_counts.get(row["technology"], 0) + 1
        confidence_counts[row["confidence"]] = confidence_counts.get(row["confidence"], 0) + 1
        detected_by_counts[row["detected_by"]] = detected_by_counts.get(row["detected_by"], 0) + 1
    warning_counts = {}
    for warning in warnings:
        warning_counts[warning["code"]] = warning_counts.get(warning["code"], 0) + 1
    report = {
        "tool": "stack-ops",
        "version": VERSION,
        "scanned_at": now or _now_iso(),
        "sites_read": sites_read,
        "sites_scanned": len(sites),
        "sites_skipped": sites_read - len(sites),
        "detections_count": len(all_detections),
        "unique_technologies": len(technology_counts),
        "category_counts": dict(sorted(category_counts.items())),
        "technology_counts": dict(sorted(technology_counts.items())),
        "confidence_counts": dict(sorted(confidence_counts.items())),
        "detected_by_counts": dict(sorted(detected_by_counts.items())),
        "warnings_count": len(warnings),
        "warning_counts": dict(sorted(warning_counts.items())),
        "warnings": warnings,
        "sites": [
            {k: site[k] for k in ("url", "domain", "status_code", "technology_count", "technologies")}
            for site in sites
        ],
        "attribution": {
            "tool": "stack-ops",
            "version": VERSION,
            "license": "MIT",
            "pack_url": PACK_URL,
            "pack_price_usd": str(PACK_PRICE_USD),
        },
    }
    return all_detections, report, sites


def _write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_csv(path, headers, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(headers), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: ("" if row.get(key) is None else row.get(key)) for key in headers})


def write_scan(out, detections, report):
    out.mkdir(parents=True, exist_ok=True)
    with (out / "detections.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for row in detections:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    _write_csv(out / "detections.csv", DETECTION_HEADERS, detections)
    _write_json(out / "report.json", report)


def review_snapshots(baseline_raw, current_raw, now=None, include_unchanged=False):
    """Scan two snapshots and return (changes, review_summary)."""
    baseline_detections, baseline_report, _ = scan_sites(baseline_raw, now)
    current_detections, current_report, _ = scan_sites(current_raw, now)
    baseline_map = {(row["domain"], row["technology"]): row for row in baseline_detections}
    current_map = {(row["domain"], row["technology"]): row for row in current_detections}
    keys = sorted(set(baseline_map) | set(current_map))
    changes = []
    unchanged_count = 0
    changed_domains = set()
    for key in keys:
        before = baseline_map.get(key)
        after = current_map.get(key)
        domain, technology = key
        if before is None:
            row = dict(after)
            row.update({
                "change": "added",
                "flag": "new_tool",
                "baseline_version": None,
                "current_version": after.get("version"),
            })
            changed_domains.add(domain)
        elif after is None:
            row = dict(before)
            row.update({
                "change": "removed",
                "flag": "removed_tool",
                "baseline_version": before.get("version"),
                "current_version": None,
            })
            changed_domains.add(domain)
        elif (before.get("version") or "") != (after.get("version") or ""):
            row = dict(after)
            row.update({
                "change": "version_changed",
                "flag": "version_change",
                "baseline_version": before.get("version"),
                "current_version": after.get("version"),
            })
            changed_domains.add(domain)
        else:
            unchanged_count += 1
            if not include_unchanged:
                continue
            row = dict(after)
            row.update({
                "change": "unchanged",
                "flag": "",
                "baseline_version": before.get("version"),
                "current_version": after.get("version"),
            })
        changes.append({
            "site_url": row.get("site_url", ""),
            "domain": domain,
            "technology": technology,
            "category": row.get("category", ""),
            "change": row["change"],
            "flag": row["flag"],
            "baseline_version": row.get("baseline_version"),
            "current_version": row.get("current_version"),
            "confidence": row.get("confidence", ""),
            "detected_by": row.get("detected_by", ""),
            "evidence": row.get("evidence", ""),
        })
    counts = {"added": 0, "removed": 0, "version_changed": 0, "unchanged": unchanged_count}
    by_category = {}
    for row in changes:
        if row["change"] != "unchanged":
            counts[row["change"]] += 1
            by_category[row["category"]] = by_category.get(row["category"], 0) + 1
    warnings = []
    for warning in baseline_report["warnings"]:
        warnings.append({"source": "baseline", **warning})
    for warning in current_report["warnings"]:
        warnings.append({"source": "current", **warning})
    summary = {
        "tool": "stack-ops",
        "version": VERSION,
        "reviewed_at": now or _now_iso(),
        "baseline_scanned_at": baseline_report["scanned_at"],
        "current_scanned_at": current_report["scanned_at"],
        "domains_compared": len({row["domain"] for row in baseline_detections} | {row["domain"] for row in current_detections}),
        "baseline_detections": len(baseline_detections),
        "current_detections": len(current_detections),
        "changes_count": counts["added"] + counts["removed"] + counts["version_changed"],
        "added": counts["added"],
        "removed": counts["removed"],
        "version_changed": counts["version_changed"],
        "unchanged": counts["unchanged"],
        "changes_by_category": dict(sorted(by_category.items())),
        "domains_changed": sorted(changed_domains),
        "warnings_count": len(warnings),
        "warnings": warnings,
        "attribution": {
            "tool": "stack-ops",
            "version": VERSION,
            "license": "MIT",
            "pack_url": PACK_URL,
            "pack_price_usd": str(PACK_PRICE_USD),
        },
    }
    return changes, summary


def _markdown_summary(changes, summary):
    lines = [
        "# Tech Stack Change Review",
        "",
        "- Reviewed at: " + summary["reviewed_at"],
        "- Domains compared: " + str(summary["domains_compared"]),
        "- Baseline detections: " + str(summary["baseline_detections"]),
        "- Current detections: " + str(summary["current_detections"]),
        "- Changes: " + str(summary["changes_count"])
        + " (added " + str(summary["added"])
        + ", removed " + str(summary["removed"])
        + ", version changed " + str(summary["version_changed"]) + ")",
        "- Warnings: " + str(summary["warnings_count"]),
        "",
    ]
    visible = [row for row in changes if row["change"] != "unchanged"]
    if not visible:
        lines.append("No technology changes between the two snapshots.")
        lines.append("")
        return "\n".join(lines)
    lines.extend([
        "## Changes",
        "",
        "| Domain | Technology | Category | Change | Baseline | Current |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for row in visible:
        lines.append(
            "| " + row["domain"] + " | " + row["technology"] + " | " + row["category"]
            + " | " + row["change"] + " | " + (row["baseline_version"] or "-")
            + " | " + (row["current_version"] or "-") + " |"
        )
    lines.append("")
    return "\n".join(lines)


def write_review(out, changes, summary):
    out.mkdir(parents=True, exist_ok=True)
    with (out / "changes.jsonl").open("w", encoding="utf-8", newline="\n") as handle:
        for row in changes:
            handle.write(json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n")
    _write_csv(out / "changes.csv", CHANGE_HEADERS, changes)
    _write_json(out / "review.json", summary)
    (out / "summary.md").write_text(_markdown_summary(changes, summary), encoding="utf-8")


def compute_payback(hours_saved_weekly, hourly_rate_usd, replaced_saas_monthly_usd, pack_price_usd):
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


def catalog_data():
    return {
        "tool": "stack-ops",
        "version": VERSION,
        "signature_count": len(COMPILED),
        "categories": sorted({item["category"] for item in COMPILED}),
        "technologies": [
            {
                "name": item["name"],
                "category": item["category"],
                "signals": sorted({rule["signal"] for rule in item["rules"]}),
            }
            for item in sorted(COMPILED, key=lambda item: (item["category"], item["name"]))
        ],
    }


def schema_data():
    return {
        "snapshot": {
            "description": "A JSON list of sites, or an object with a sites, items or data array. Each site needs a url. headers, html, scripts, cookies, meta and dns are optional signals.",
            "site_fields": {
                "url": "http(s) URL, scheme optional",
                "status_code": "optional integer HTTP status code",
                "headers": "object of response header name to value",
                "html": "raw HTML string",
                "scripts": "array of script URLs",
                "cookies": "array of cookie strings",
                "meta": "object of meta tag name to content",
                "dns": "object with mx and txt arrays",
            },
        },
        "detection_fields": list(DETECTION_HEADERS),
        "change_fields": list(CHANGE_HEADERS),
        "change_types": ["added", "removed", "version_changed", "unchanged"],
        "flags": ["new_tool", "removed_tool", "version_change"],
        "categories": sorted({item["category"] for item in COMPILED}),
        "signature_count": len(COMPILED),
    }


def build_api_state(snapshot_path, baseline_path=None, now=None):
    raw_sites = load_snapshot(snapshot_path)
    detections, report, sites = scan_sites(raw_sites, now)
    changes = []
    review = {
        "changes_count": 0,
        "changes": [],
        "note": "Start the server with --baseline to compute changes.",
    }
    if baseline_path:
        baseline_raw = load_snapshot(baseline_path)
        changes, summary = review_snapshots(baseline_raw, raw_sites, now)
        review = {**summary, "changes": changes}
    return {
        "detections": detections,
        "report": report,
        "sites": [
            {key: site[key] for key in ("url", "domain", "status_code", "technology_count", "technologies")}
            for site in sites
        ],
        "changes": changes,
        "review": review,
    }


def route_response(state, raw_path):
    path = raw_path.split("?", 1)[0].rstrip("/") or "/"
    if path == "/health":
        return 200, {"status": "ok", "tool": "stack-ops", "version": VERSION}
    if path == "/schema":
        return 200, schema_data()
    if path == "/summary":
        return 200, state["report"]
    if path == "/technologies":
        return 200, {"count": len(state["detections"]), "detections": state["detections"]}
    if path == "/sites":
        return 200, {"count": len(state["sites"]), "sites": state["sites"]}
    if path.startswith("/sites/"):
        domain = unquote(path[len("/sites/"):]).lower()
        for site in state["sites"]:
            if site["domain"] == domain:
                return 200, site
        return 404, {"error": "site_not_found", "domain": domain}
    if path == "/changes":
        return 200, state["review"]
    return 404, {"error": "not_found", "path": path}


def make_server(snapshot_path, port=8765, host="127.0.0.1", baseline_path=None, now=None):
    state = build_api_state(snapshot_path, baseline_path, now)

    class Handler(BaseHTTPRequestHandler):
        def _send(self, code, payload):
            body = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            code, payload = route_response(state, self.path)
            self._send(code, payload)

        def log_message(self, format, *args):
            return

    server = ThreadingHTTPServer((host, port), Handler)
    return server


def start_server_in_thread(snapshot_path, port=0, host="127.0.0.1", baseline_path=None, now=None):
    server = make_server(snapshot_path, port, host, baseline_path, now)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread


def _print_json(obj):
    print(json.dumps(obj, sort_keys=True, ensure_ascii=False))


def cmd_scan(args):
    raw_sites = load_snapshot(args.input)
    meta = _snapshot_meta(args.input)
    detections, report, _ = scan_sites(raw_sites, args.now)
    if meta:
        report["snapshot"] = meta
    out = Path(args.out)
    write_scan(out, detections, report)
    summary = {
        "detections_count": report["detections_count"],
        "out": str(out),
        "sites_read": report["sites_read"],
        "sites_scanned": report["sites_scanned"],
        "unique_technologies": report["unique_technologies"],
        "warnings_count": report["warnings_count"],
    }
    if args.strict and report["warnings_count"]:
        summary["strict_failed"] = True
        _print_json(summary)
        return 1
    _print_json(summary)
    return 0


def cmd_review(args):
    baseline_raw = load_snapshot(args.baseline)
    current_raw = load_snapshot(args.current)
    changes, summary = review_snapshots(baseline_raw, current_raw, args.now, args.include_unchanged)
    summary["baseline_snapshot"] = _snapshot_meta(args.baseline)
    summary["current_snapshot"] = _snapshot_meta(args.current)
    out = Path(args.out)
    write_review(out, changes, summary)
    printed = {
        "added": summary["added"],
        "changes_count": summary["changes_count"],
        "domains_changed": len(summary["domains_changed"]),
        "domains_compared": summary["domains_compared"],
        "out": str(out),
        "removed": summary["removed"],
        "unchanged": summary["unchanged"],
        "version_changed": summary["version_changed"],
        "warnings_count": summary["warnings_count"],
    }
    if args.strict and (summary["changes_count"] or summary["warnings_count"]):
        printed["strict_failed"] = True
        _print_json(printed)
        return 1
    _print_json(printed)
    return 0


def cmd_catalog(args):
    _print_json(catalog_data())
    return 0


def cmd_payback(args):
    try:
        result = compute_payback(
            Decimal(str(args.hours_saved_weekly)),
            Decimal(str(args.hourly_rate)),
            Decimal(str(args.saas_monthly)),
            Decimal(str(args.pack_price)),
        )
    except InvalidOperation as exc:
        raise ValueError("payback inputs must be numbers") from exc
    _print_json(result)
    return 0


def cmd_serve(args):
    server = make_server(args.snapshot, args.port, args.host, args.baseline, args.now)
    host, port = server.server_address[:2]
    print("stack-ops API listening on http://" + str(host) + ":" + str(port), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="stack-ops",
        description="Detect website technologies from captured signals and review tech stack changes.",
    )
    parser.add_argument("--version", action="version", version="stack-ops " + VERSION)
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Match one snapshot and write detections and a report.")
    p_scan.add_argument("input", help="Snapshot JSON file, or - for stdin")
    p_scan.add_argument("--out", required=True, help="Output directory")
    p_scan.add_argument("--now", help="Override the scan timestamp (ISO 8601)")
    p_scan.add_argument("--strict", action="store_true", help="Exit 1 when warnings or skipped sites exist")
    p_scan.set_defaults(func=cmd_scan)

    p_review = sub.add_parser("review", help="Compare a baseline and a current snapshot.")
    p_review.add_argument("baseline", help="Baseline snapshot JSON")
    p_review.add_argument("current", help="Current snapshot JSON")
    p_review.add_argument("--out", required=True, help="Output directory")
    p_review.add_argument("--now", help="Override the review timestamp (ISO 8601)")
    p_review.add_argument("--include-unchanged", action="store_true", help="Write unchanged rows too")
    p_review.add_argument("--strict", action="store_true", help="Exit 1 when changes or warnings exist")
    p_review.set_defaults(func=cmd_review)

    p_cat = sub.add_parser("catalog", help="Print the signature catalog as JSON.")
    p_cat.set_defaults(func=cmd_catalog)

    p_pay = sub.add_parser("payback", help="Model monthly value, payback days and first-year net.")
    p_pay.add_argument("--hours-saved-weekly", default=str(PACK_DEFAULTS["hours_saved_weekly"]))
    p_pay.add_argument("--hourly-rate", default=str(PACK_DEFAULTS["hourly_rate_usd"]))
    p_pay.add_argument("--saas-monthly", default=str(PACK_DEFAULTS["replaced_saas_monthly_usd"]))
    p_pay.add_argument("--pack-price", default=str(PACK_PRICE_USD))
    p_pay.set_defaults(func=cmd_payback)

    p_serve = sub.add_parser("serve", help="Serve detections and changes from a local read-only JSON API.")
    p_serve.add_argument("snapshot", help="Snapshot JSON to serve")
    p_serve.add_argument("--baseline", help="Optional baseline snapshot used by /changes")
    p_serve.add_argument("--port", type=int, default=8765, help="Port (default 8765)")
    p_serve.add_argument("--host", default="127.0.0.1", help="Bind host (default 127.0.0.1)")
    p_serve.add_argument("--now", help="Override timestamps for reproducible responses")
    p_serve.set_defaults(func=cmd_serve)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("stack-ops: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
