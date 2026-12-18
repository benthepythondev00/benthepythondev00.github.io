"""Build, preview or create the APEC standalone Gumroad page. Never update existing pages."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONFIG = json.loads((ROOT / "config/apec-jobs-ops-pack.json").read_text())
STORE = "https://benthepythondev.gumroad.com"
OFFER = STORE + "/l/schtlh"
SLUG = "tool-apec-jobs-ops-pack"
URL = STORE + "/" + SLUG
TITLE = "Recruiter capacity calculator for job posting reviews"
DESCRIPTION = ("Estimate how many job posting changes your team can review each week. "
               "See when the backlog clears and copy a six week plan to a spreadsheet.")


def build():
    def read(name):
        return (HERE / name).read_text(encoding="utf-8")

    font = ROOT / "oss/arbeitsagentur-jobs-ops-pack/fonts/ibm-plex-sans-var.woff2"
    css = read("style.css").replace("{{FONT}}", base64.b64encode(font.read_bytes()).decode())
    schema = {"@context": "https://schema.org", "@type": "WebApplication",
              "name": TITLE, "description": DESCRIPTION, "url": URL,
              "applicationCategory": "BusinessApplication", "operatingSystem": "Any",
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}}
    html = read("page.html.in")
    for key, value in {"CSS": css + "/*" + read("OFL.txt") + "*/", "OFFER": OFFER,
                       "SCHEMA": json.dumps(schema), "MODEL": read("forecast.js"), "APP": read("app.js")}.items():
        html = html.replace("{{" + key + "}}", value)
    if "{{" in html or len(html) > 500000 or CONFIG["checkoutUrl"] != OFFER:
        raise ValueError("Check the page template, size or product URL")
    return dict(title="Recruiter capacity calculator", slug=SLUG, custom_html=html,
                seo_title=TITLE, seo_description=DESCRIPTION)


def request(url, data=None):
    headers = {"X-IE-Probe": "1"}
    if url.startswith("https://api.gumroad.com/v2/"):
        headers["Authorization"] = "Bearer " + (Path.home() / ".secrets/gumroad-token.txt").read_text().strip()
        headers["Content-Type"] = "application/json"
    return urlopen(Request(url, headers=headers, data=data), timeout=30)


def api(path, data=None):
    with request("https://api.gumroad.com/v2/" + path,
                 json.dumps(data).encode() if data is not None else None) as response:
        result = json.load(response)
    if not result.get("success"):
        raise ValueError("Gumroad rejected " + path)
    return result


def dry_run(payload):
    product = api("products/" + CONFIG["gumroadProductId"])["product"]
    if (product["name"], product["published"], product["short_url"], product["currency"], product["price"]) != (
            "APEC Jobs Ops Pack", True, OFFER, "usd", 7900):
        raise ValueError("Offer changed. Recheck the plan.")
    if api("user/custom_html")["profile_url"].rstrip("/") != STORE:
        raise ValueError("Wrong seller")
    pages = api("pages?metadata_only=true")["pages"]
    if any(p["slug"] == SLUG or p["title"] == payload["title"] for p in pages):
        raise ValueError("Existing page. Do not duplicate.")
    with request(OFFER) as response:
        if response.status != 200 or response.url != OFFER or b"APEC Jobs Ops Pack" not in response.read():
            raise ValueError("Public offer mismatch")
    with request(STORE + "/") as response:
        robots = ",".join(response.headers.get_all("X-Robots-Tag", []))
    try:
        with request(URL):
            raise ValueError("URL in use. Do not overwrite.")
    except HTTPError as exc:
        if exc.code != 404:
            raise
    preview = api("user/preview_custom_html", {"custom_html": payload["custom_html"]})
    html = preview["custom_html"]
    removed = preview["sanitization_report"]["total_removed"]
    missing = [s for s in ("GTM-PQG7BMFT", "/api/public/capture/widget.js", OFFER, "application/ld+json")
               if s not in html]
    report = dict(status="staged", preview_sha256=hashlib.sha256(html.encode()).hexdigest(), product=product["name"], published=True, price_usd=79,
                  checkout=OFFER, checkout_status=200, sales=product["sales_count"], existing_pages=len(pages),
                  target=URL, target_status=404, storefront_robots=robots, removed=removed, missing=missing,
                  release_checks=["Confirm indexable wrapper and frame", "Verify consent and persistent attribution",
                                  "Verify first use and checkout handoff under the live host policy"])
    return html, report


def create_page(payload, preview, report, reviewed_sha256):
    # The reviewed preview must also have passed browser and consent checks.
    if ("noindex" in report["storefront_robots"].lower() or report["removed"] or report["missing"]
            or reviewed_sha256 != report["preview_sha256"]):
        raise ValueError("Release held. No page created.")
    page = api("pages", payload)["page"]
    if page["slug"] != SLUG or page["url"] != URL:
        raise ValueError("Unexpected page address. Stop and inspect the store.")
    actual = api("pages/" + SLUG + "?source_only=true")["page"]
    if any(actual[k] != v for k, v in {**payload, "custom_html": preview}.items()):
        raise ValueError("Page created but readback differs. Do not retry.")
    return URL


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="Run the seller API checks and preview sanitizer")
    mode.add_argument("--apply", metavar="REVIEWED_SHA256", help="Create once after ship approval and verified host QA")
    parser.add_argument("--output", type=Path, required=True, help="Local output outside the checkout")
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error("Use a scratch directory to avoid publishing a mirror")
    page = build()
    if args.dry_run or args.apply:
        markup, summary = dry_run(page)
        print(json.dumps(summary, indent=2))
    else:
        markup = page["custom_html"]
    args.output.write_text(markup, encoding="utf-8")
    if args.apply:
        print(create_page(page, markup, summary, args.apply))
