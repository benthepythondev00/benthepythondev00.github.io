#!/usr/bin/env python3
"""Deploy Listingrail /packs/ hub to Contabo (/opt/listingrail/app/site/) with dry-run & live GET/HEAD verification.

Usage:
  python3 scripts/deploy_packs_to_listingrail.py --dry-run
  python3 scripts/deploy_packs_to_listingrail.py --apply
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

if __package__:
    from .build_packs_hub import stage_listingrail
    from .pack_examples import GUIDES, OFFERS, RELEASED
else:
    from build_packs_hub import stage_listingrail
    from pack_examples import GUIDES, OFFERS, RELEASED

REMOTE_HOST = "contabo-jump"
REMOTE_SITE = "/opt/listingrail/app/site"
SITE_ORIGIN = "https://listingrail.com"
TODAY = "2026-12-15"

MD_TWIN_SLUGS = [
    "agency-client-kpi-alerting",
    "b2b-data-ops-enrichment",
    "b2b-recruiting-sourcing-ats",
    "cars-com-ops",
    "casa-it-ops",
    "construction-takeoff-bid-tracking",
    "creator-ugc-sponsorship-rate-card",
    "ecommerce-competitor-pricing-sku-audit",
    "federal-sled-grant-pipeline",
    "fmcsa-freight-broker-intake-pack",
    "remote-jobs-ops-pack",
    "best-best-buy-price-change-monitor-ops-n8n-workflow-template",
    "paid-search-negative-keyword-cro-pack",
    "real-estate-wholesaler-deal-ops-pack",
    "ecom-catalog-pricing-pack",
    "yahoo-finance-ops-pack",
    "snapchat-stories-ops-pack",
]

PACK_SLUGS = [
    "agency-client-kpi-alerting",
    "b2b-data-ops-enrichment",
    "b2b-recruiting-sourcing-ats",
    "cars-com-ops",
    "casa-it-ops",
    "construction-takeoff-bid-tracking",
    "creator-ugc-sponsorship-rate-card",
    "ecommerce-competitor-pricing-sku-audit",
    "federal-sled-grant-pipeline",
    "fmcsa-freight-broker-intake-pack",
    "remote-jobs-ops-pack",
    "best-best-buy-price-change-monitor-ops-n8n-workflow-template",
    "best-arbeitsagentur-jobs-ops-n8n-workflow-template",
    "best-federal-sled-grant-pipeline-ops-n8n-workflow-template",
    "best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa",
    "paid-search-negative-keyword-cro-pack",
    "best-sec-form-d-outbound-deal-flow-spreadsheet-template",
    "best-shopify-plus-margin-sku-audit-workflow-template",
    "best-multi-portal-rental-comps-yield-spreadsheet-template",
    "best-instagram-highlights-ops-n8n-workflow-template",
    "real-estate-wholesaler-deal-ops-pack",
    "ecom-catalog-pricing-pack",
    "yahoo-finance-ops-pack",
    "snapchat-stories-ops-pack",
]


LLMS_SECTION_START = "## B2B ops workflow packs"
LLMS_BLOCK = """## B2B ops workflow packs

Owned-domain buyer guides and free sample previews for 13 one-time B2B workflow kits (n8n JSON, sample CSV schema, Notion blueprint, ROI calculator) sold via Gumroad Merchant of Record, plus an Apify actor guide for Arbeitsagentur jobs in n8n, an n8n workflow guide for the Federal & SLED Grant Pipeline Ops Pack, and a buyer guide for the SEC Form D Outbound Deal-Flow Kit. Hub: [B2B Ops Packs](https://listingrail.com/packs/). Full packs index: [packs/llms.txt](https://listingrail.com/packs/llms.txt).

- [Agency Automated Client KPI & Alerting Pack](https://listingrail.com/packs/agency-client-kpi-alerting/): $49 one-time, 300-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/vqblwh)
- [B2B Data Ops & Enrichment Automation Pack](https://listingrail.com/packs/b2b-data-ops-enrichment/): $129 one-time, 1,000-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/rdpjif)
- [B2B Recruiting Sourcing & ATS Ops Pack](https://listingrail.com/packs/b2b-recruiting-sourcing-ats/): $79 one-time, 600-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/ncfbzg)
- [Cars.com Ops Pack](https://listingrail.com/packs/cars-com-ops/): $59 one-time, 400-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/bcqxup)
- [Casa.it Ops Pack](https://listingrail.com/packs/casa-it-ops/): $99 one-time, 600-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/eueaqv)
- [Construction Takeoff & Bid Tracking Ops Pack](https://listingrail.com/packs/construction-takeoff-bid-tracking/): $139 one-time, 550-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/noheb)
- [Creator UGC Sponsorship & Rate-Card Ops Pack](https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/): $59 one-time, 350-row CSV, 3-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/scekld)
- [E-Commerce Competitor Pricing & SKU Audit Pack](https://listingrail.com/packs/ecommerce-competitor-pricing-sku-audit/): $59 one-time, 750-row 16-col CSV, 5-node Shopify n8n workflow, Notion tracker (Gumroad: https://benthepythondev.gumroad.com/l/oncwp)
- [Federal & SLED Grant Pipeline Ops Pack](https://listingrail.com/packs/federal-sled-grant-pipeline/): $89 one-time, 500-row CSV, n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/cjbfx)
- [FMCSA Freight Broker Intake & Carrier Ops Pack](https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/): $99 one-time, 600-row 17-col carrier vetting CSV, 7-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/wycmc)
- [Remote Jobs Ops Pack](https://listingrail.com/packs/remote-jobs-ops-pack/): $99 one-time, 500-row 13-col Jobicy remote jobs CSV, 4-node n8n workflow, Notion blueprint (Gumroad: https://benthepythondev.gumroad.com/l/wbpri)
- [Best Buy & Price Change Monitor Ops Pack](https://listingrail.com/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/): $79 one-time, 500-row sample CSV, 3-node n8n workflow template, Notion blueprint, live Apify Best Buy actor link (Gumroad: https://benthepythondev.gumroad.com/l/opwcmp)
- [Paid Search Negative-Keyword & CRO Pack](https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/): $69 one-time, 700-row sample CSV, 3-node n8n workflow template, Notion blueprint, ROI calculator (Gumroad: https://benthepythondev.gumroad.com/l/bdogoth)
- [Best Arbeitsagentur Jobs Ops n8n Workflow Template](https://listingrail.com/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/): Apify actor buyer guide and n8n sample preview for benthepythondev/arbeitsagentur-jobs-scraper (188 total users, 52 monthly active users, from $0.90/1,000 results, built-in onlyChanges + monitorId deduplication; live store: https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper)
- [Best Federal & SLED Grant Pipeline Ops n8n Workflow Template](https://listingrail.com/packs/best-federal-sled-grant-pipeline-ops-n8n-workflow-template/): buyer guide and n8n sample preview for the Federal & SLED Grant Pipeline Ops Pack Gumroad listing (/l/cjbfx, HTTP 200), with sourced n8n templates #21571 (daily 07:00 SpecStream federal grant digest to Google Sheets and Slack) and #24611 (weekday 08:30 UTC Apify tenders and grants, Google Sheets upsert, top-10 Slack digest); live store: https://benthepythondev.gumroad.com/l/cjbfx
- [Best FMCSA Freight Broker Intake Carrier Ops n8n Workflow Template](https://listingrail.com/packs/best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa/): buyer guide and sample preview for the FMCSA Freight Broker Intake & Carrier Ops Pack Gumroad listing (/l/wycmc), compared with n8n #22715 (daily Apify FMCSA carrier pull into Google Sheets, phone number required in default filter), n8n #20910 (carrier scoring to Sheets and Slack) and AlphaLoops for n8n (13 verified node operations across carriers, contacts, fleet, crashes and inspections); live store: https://benthepythondev.gumroad.com/l/wycmc
- [Best SEC Form D Outbound Deal-Flow Spreadsheet Template](https://listingrail.com/packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/): buyer guide to the live SEC Form D Outbound Deal-Flow Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/nzumh), with sourced notes on n8n workflow #12851 (EDGAR Form D to Google Sheets) and the Apify Startup Funding Tracker actor (excludes fund filings by default, sorts by raise size, 10-year backfill; https://apify.com/resonating_quoll/sec-form-d-leads)
- [Best Shopify Plus Margin & SKU Audit Workflow Template](https://listingrail.com/packs/best-shopify-plus-margin-sku-audit-workflow-template/): buyer guide to the live Shopify Plus Margin & SKU Audit Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/rshzfi), with sourced notes on n8n workflow #24637 (multi-SKU Shopify order audit for carrier surcharges and DIM weight, margin holds, approval routing, CFO digest), the read-only shopify-admin-cogs-completeness-audit skill (scans variants whose inventoryItem.unitCost is missing or zero), and Mixtable's gross profit, gross margin and COGS definitions
- [Best Multi-Portal Rental Comps & Yield Spreadsheet Template](https://listingrail.com/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/): buyer guide to the live Multi-Portal Rental Comps & Yield Kit on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/yphvuz), with sourced notes on Yieldzo's free rental comp worksheet, 10xbnb's free rental arbitrage analyzer, and MonsterOne's multi-portal rental management template
- [Real Estate Wholesaler Deal Pipeline Ops Pack](https://listingrail.com/packs/real-estate-wholesaler-deal-ops-pack/): $89 one-time, 3-node n8n workflow JSON, 500-row sample CSV, Notion Master Dashboard blueprint, ROI calculator, and Pinterest Product Rich Pin 2:3 visual catalog (Gumroad: https://benthepythondev.gumroad.com/l/jlyufu)
- [E-Commerce Competitor Pricing & SKU Audit Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/ecom-catalog-pricing-pack/): $59 one-time, 750-row 16-col SKU audit CSV, 5-node Shopify n8n workflow JSON, Notion 3-view blueprint, ROI calculator, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/oncwp)
- [Yahoo Finance Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/yahoo-finance-ops-pack/): $129 one-time, 800-row 5-col sample CSV, 3-node n8n daily sync JSON, Notion 3-view Master Dashboard blueprint, ROI calculator, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/fdgec)
- [Snapchat Stories Ops Pack (Pinterest Rich Pins & Visual Catalog)](https://listingrail.com/packs/snapchat-stories-ops-pack/): $59 one-time, 400-row 5-col synthetic CSV, 3-node offline n8n change-review JSON, Notion 3-view Master Dashboard blueprint, formula-enabled ROI CSV, Product & Article Rich Pins, and 2:3 visual search catalog feeds (Gumroad: https://benthepythondev.gumroad.com/l/plwkgl)
- [Best Instagram Highlights Ops n8n Workflow Template](https://listingrail.com/packs/best-instagram-highlights-ops-n8n-workflow-template/): buyer-answer guide to the live Instagram Highlights Ops Pack on Gumroad (HTTP 200; https://benthepythondev.gumroad.com/l/jlufkn), $59 one-time 6.0 KB ZIP with a 3-node importable n8n workflow, 400-row synthetic CSV dataset, Notion workspace blueprint, ROI calculator CSV and PLAYBOOK.md; listing states the workflow runs offline on synthetic data with "No live data or vendor integration is included.", calls it "a manual change-review kit for Agency SEO Ops teams", and does not mention Instagram Highlights-specific operations or compare it with free n8n community templates
"""

SITEMAP_ENTRY = f"  <sitemap><loc>{SITE_ORIGIN}/sitemap-packs.xml</loc><lastmod>{TODAY}</lastmod></sitemap>"


def merge_llms_txt(current: str, selected=RELEASED) -> str:
    block = LLMS_BLOCK
    for guide in GUIDES:
        if guide.slug in selected:
            offers = ", ".join(f"{OFFERS[k].name} (${OFFERS[k].price})" for k in guide.uses)
            block += f"- [{guide.title}]({SITE_ORIGIN}/packs/{guide.slug}/): {offers}\n"

    if LLMS_SECTION_START in current:
        before, rest = current.split(LLMS_SECTION_START, 1)
        idx = rest.find("\n## ")
        after = rest[idx + 1 :] if idx != -1 else ""
        return before.rstrip() + "\n\n" + block.strip() + ("\n\n" + after.lstrip() if after else "\n")
    marker = "\n## Optional\n"
    if marker in current:
        before, after = current.split(marker, 1)
        return before.rstrip() + "\n\n" + block.strip() + "\n" + marker + after
    return current.rstrip() + "\n\n" + block.strip() + "\n"


def merge_sitemap_index(current: str) -> str:
    if f"{SITE_ORIGIN}/sitemap-packs.xml" in current:
        return current
    close = "</sitemapindex>"
    if close not in current:
        raise ValueError("Remote sitemap.xml is not a valid <sitemapindex>")
    return current.replace(close, f"{SITEMAP_ENTRY}\n{close}")


def expected_live_urls(selected=RELEASED) -> list[str]:
    urls = [
        f"{SITE_ORIGIN}/packs/",
        f"{SITE_ORIGIN}/packs/index.md",
        f"{SITE_ORIGIN}/packs/llms.txt",
        f"{SITE_ORIGIN}/sitemap-packs.xml",
        f"{SITE_ORIGIN}/llms.txt",
        f"{SITE_ORIGIN}/sitemap.xml",
    ]
    for slug in PACK_SLUGS:
        urls.append(f"{SITE_ORIGIN}/packs/{slug}/")
    for slug in MD_TWIN_SLUGS:
        urls.append(f"{SITE_ORIGIN}/packs/{slug}.md")
    for slug in sorted(selected):
        base = f"{SITE_ORIGIN}/packs/{slug}"
        urls.extend([base + "/", base + ".md", base + "/worksheet.csv"])
    return urls


def verify_live() -> None:
    failures: list[str] = []
    for url in expected_live_urls():
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "ListingrailVerify/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    if resp.status != 200 or resp.geturl() != url:
                        failures.append(f"{method} {url} -> HTTP {resp.status} at {resp.geturl()}")
                    else:
                        print(f"OK {method:4s} {resp.status} {url}")
            except Exception as exc:
                failures.append(f"{method} {url} -> {exc}")
    if failures:
        for f in failures:
            print(f"FAIL {f}", file=sys.stderr)
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Validate local build and preview remote diff without writing")
    parser.add_argument("--apply", action="store_true", help="Rsync packs/ to Contabo and update llms.txt + sitemap.xml")
    parser.add_argument("--verify-only", action="store_true", help="Only run live GET and HEAD HTTP 200 checks")
    args = parser.parse_args()

    if args.verify_only:
        verify_live()
        return

    if not args.dry_run and not args.apply:
        parser.error("Pass --dry-run, --apply, or --verify-only")

    # Never sync the GitHub mirror or a caller-supplied preview directory.
    with tempfile.TemporaryDirectory() as site:
        publish(stage_listingrail(Path(site), RELEASED), dry_run=args.dry_run)


def publish(packs_dir: Path, *, dry_run: bool) -> None:
    required_local = [
        packs_dir / "index.html",
        packs_dir / "index.md",
        packs_dir / "packs.css",
        packs_dir / "packs.js",
        packs_dir / "llms.txt",
        packs_dir / "sitemap-packs.xml",
    ] + [packs_dir / s / "index.html" for s in PACK_SLUGS] + [packs_dir / f"{s}.md" for s in MD_TWIN_SLUGS]
    for slug in RELEASED:
        required_local.extend([packs_dir / slug / "index.html", packs_dir / f"{slug}.md",
                               packs_dir / slug / "worksheet.csv"])
    missing = [str(p) for p in required_local if not p.is_file()]
    if missing:
        print(f"Missing built files: {missing}", file=sys.stderr)
        sys.exit(1)

    remote_llms = subprocess.check_output(
        ["ssh", REMOTE_HOST, f"cat {REMOTE_SITE}/llms.txt"], text=True
    )
    remote_sitemap = subprocess.check_output(
        ["ssh", REMOTE_HOST, f"cat {REMOTE_SITE}/sitemap.xml"], text=True
    )
    new_llms = merge_llms_txt(remote_llms)
    new_sitemap = merge_sitemap_index(remote_sitemap)

    if dry_run:
        print(f"[DRY-RUN] Verified {len(required_local)} local artifacts under {packs_dir}")
        print(f"[DRY-RUN] Worksheet routes: {sorted(RELEASED)}")
        subprocess.run(["rsync", "-nric", f"{packs_dir}/", f"{REMOTE_HOST}:{REMOTE_SITE}/packs/"], check=True)
        print(f"[DRY-RUN] Would copy {packs_dir}/sitemap-packs.xml -> {REMOTE_HOST}:{REMOTE_SITE}/sitemap-packs.xml")
        print(f"[DRY-RUN] llms.txt bytes: {len(remote_llms)} -> {len(new_llms)} (+{len(new_llms) - len(remote_llms)})")
        print(f"[DRY-RUN] sitemap.xml bytes: {len(remote_sitemap)} -> {len(new_sitemap)} (+{len(new_sitemap) - len(remote_sitemap)})")
        print(f"[DRY-RUN] Live URLs to verify after apply: {len(expected_live_urls())} (GET + HEAD)")
        return

    # Apply mode
    subprocess.run(
        ["ssh", REMOTE_HOST, f"mkdir -p {REMOTE_SITE}/packs"],
        check=True,
    )
    subprocess.run(
        ["rsync", "-az", "--delay-updates", f"{packs_dir}/", f"{REMOTE_HOST}:{REMOTE_SITE}/packs/"],
        check=True,
    )
    subprocess.run(
        ["scp", str(packs_dir / "sitemap-packs.xml"), f"{REMOTE_HOST}:{REMOTE_SITE}/sitemap-packs.xml"],
        check=True,
    )
    subprocess.run(
        ["ssh", REMOTE_HOST, f"cat > {REMOTE_SITE}/llms.txt"],
        input=new_llms,
        text=True,
        check=True,
    )
    subprocess.run(
        ["ssh", REMOTE_HOST, f"cat > {REMOTE_SITE}/sitemap.xml"],
        input=new_sitemap,
        text=True,
        check=True,
    )
    print("Deployed /packs/, /sitemap-packs.xml, updated /llms.txt and /sitemap.xml on Contabo.")
    verify_live()


if __name__ == "__main__":
    main()
