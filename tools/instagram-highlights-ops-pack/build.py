"""Build privately and optionally check Gumroad's non-writing page preview."""
import argparse
import base64
import html
import json
import os
from pathlib import Path
import re
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[1] / "oss/relocate-me-jobs-ops-pack/fonts"
STORE = "https://benthepythondev.gumroad.com"
OFFER = STORE + "/l/jlufkn"
SLUG = "instagram-highlights-audit"
TITLE = "Free Instagram Highlights Audit and Review Checklist"
DESCRIPTION = ("Check Instagram Highlights for broken links, expired offers and overdue reviews. "
               "Copy a prioritized fix list for your team. No account connection needed.")


def build():
    schema = {"@context": "https://schema.org", "@type": "WebApplication",
              "name": "Instagram Highlights audit", "url": STORE + "/" + SLUG,
              "description": DESCRIPTION, "applicationCategory": "BusinessApplication",
              "operatingSystem": "Any", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    def font(name):
        return base64.b64encode((FONTS / (name + "-var.woff2")).read_bytes()).decode()

    values = {"offer": OFFER, "display": font("space-grotesk"), "body": font("ibm-plex-sans"),
              "schema": json.dumps(schema), "styles": (HERE / "style.css").read_text(),
              "logic": (HERE / "review.js").read_text(), "app": (HERE / "app.js").read_text()}
    source = (HERE / "page.html.in").read_text()
    fragment = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]], source)
    licenses = "\n".join(p.read_text() for p in sorted(HERE.glob("OFL-*.txt")))
    fragment = fragment.replace("<style>", "<style>\n/*! " + licenses + " */", 1)
    return dict(title="Instagram Highlights audit", slug=SLUG, seo_title=TITLE,
                seo_description=DESCRIPTION, custom_html=fragment)


def document(fragment, integration=False):
    # The host owns the outer document. Do not send unsupported scripts to the sanitizer.
    scripts = (HERE / "host.js").read_text() if integration else ""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title><meta name="description" content="{html.escape(DESCRIPTION)}">
<link rel="canonical" href="{STORE}/{SLUG}"></head>
<body>{fragment}<script>{scripts}</script></body></html>"""


def request(path, token=None, data=None):
    if data is not None and path != "/user/preview_custom_html":
        raise ValueError("Only non-writing previews are allowed")
    headers = {"X-IE-Probe": "1"}
    if token:
        headers["Authorization"] = "Bearer " + token
    url = "https://api.gumroad.com/v2" + path if token else STORE + path
    req = urllib.request.Request(url, headers=headers, data=data)
    with urllib.request.urlopen(req, timeout=40) as response:
        if not token:
            return response.status, response.headers.get("X-Robots-Tag", ""), response.read().decode()
        result = json.load(response)
        if not result.get("success"):
            raise RuntimeError(str(result.get("message", "Gumroad rejected preview"))[:240])
        return result


def dry_run(payload, dest):
    token = os.environ.get("GUMROAD_TOKEN") or (Path.home()/".secrets/gumroad-token.txt").read_text().strip()
    pages = request("/pages?metadata_only=true", token)["pages"]
    if any(p["slug"] == SLUG or "highlights" in p["title"].lower() for p in pages):
        raise RuntimeError("Potential duplicate page, review before continuing")
    path = "/products"
    matches = []
    seen = set()
    while path:
        if path in seen:
            raise RuntimeError("Repeated product pagination cursor")
        seen.add(path)
        data = request(path, token)
        matches.extend(p for p in data["products"] if p["short_url"] == OFFER or
                       "instagram highlights" in p["name"].lower())
        key = data.get("next_page_key")
        path = "/products?" + urllib.parse.urlencode({"page_key": key}) if key else ""
    if len(matches) != 1 or matches[0]["short_url"] != OFFER or not matches[0]["published"]:
        raise RuntimeError("Missing or ambiguous live offer")
    product = matches[0]
    status, _, page = request("/l/jlufkn")
    if status != 200 or product["name"] not in page:
        raise RuntimeError("Offer readback failed")
    _, robots, _ = request("/")
    encoded = urllib.parse.urlencode({"custom_html":payload["custom_html"]}).encode()
    preview = request("/user/preview_custom_html", token, encoded)
    fragment = preview["custom_html"]
    (dest/"sanitized.html").write_text(document(fragment))
    report = {"product":product["name"], "checkout":OFFER, "offer_status":status,
              "sales_count":product["sales_count"], "price_cents":product["price"],
              "currency":product["currency"], "page_count":len(pages), "target":STORE+"/"+SLUG,
              "store_x_robots_tag":robots, "sanitization":preview["sanitization_report"],
              "status":"staged", "published":False}
    print(json.dumps(report,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true", help="Check store and preview, never publish")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    payload = build()
    if len(payload["custom_html"]) > 500000 or len(urllib.parse.urlencode(payload)) > 4*1024**2:
        parser.error("Page exceeds Gumroad limits")
    (args.out/"page.json").write_text(json.dumps(payload))
    (args.out/"index.html").write_text(document(payload["custom_html"], integration=True))
    if args.dry_run:
        dry_run(payload, args.out)
