#!/usr/bin/env python3
"""Generate the English and localized (de, es, fr, pt-BR, ja, ko) starter docs pages,
localized llms.txt references, and a hreflang XML sitemap
for the Arbeitsagentur Jobs Ops Pack.

Usage:
  python3 scripts/build_arbeitsagentur_jobs_i18n.py --dry-run
  python3 scripts/build_arbeitsagentur_jobs_i18n.py --write
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STARTER = ROOT / "oss" / "arbeitsagentur-jobs-ops-pack"
LOCALES_PATH = STARTER / "i18n" / "locales.json"
STORE_DIR = STARTER / "i18n" / "store-listings"

BASE_URL = "https://benthepythondev00.github.io/oss/arbeitsagentur-jobs-ops-pack/"
PACK_URL = "https://benthepythondev.gumroad.com/l/zepsx"
GUIDE_URL = "https://listingrail.com/packs/best-arbeitsagentur-jobs-ops-n8n-workflow-template/"
REPO_URL = "https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/arbeitsagentur-jobs-ops-pack"
STANDALONE_REPO_URL = "https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack"
GTM_ID = "GTM-PQG7BMFT"
DATE_PUBLISHED = "2026-12-15"
DATE_MODIFIED = "2026-12-20"

LOCALE_ORDER = ("en", "de", "es", "fr", "pt-BR", "ja", "ko")

WARNING_ROWS = (
    ("invalid_remote", "2"),
    ("invalid_salary", "2"),
    ("invalid_currency", "1"),
    ("invalid_date", "1"),
    ("invalid_timestamp", "1"),
    ("invalid_url", "1"),
    ("missing_job_id", "1"),
    ("negative_salary", "1"),
)

REPO_FILES = (
    "job_ops.py",
    "README.md",
    "SKILL.md",
    "llms.txt",
    "openapi-3.1.json",
    "postman_collection.json",
    "apis.json",
    "context7.json",
    "sitemap-i18n.xml",
    "examples/sample_jobs.csv",
    "examples/sample_jobs.json",
    "examples/sample_run.json",
    "examples/pack_schema_sample.csv",
    "attrib.js",
    "sample.js",
    "quickstart.js",
    "LICENSE",
)


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def locale_url(loc: dict) -> str:
    return BASE_URL if not loc["dir"] else f"{BASE_URL}{loc['dir']}/"


def relative_locale_href(current: dict, target: dict) -> str:
    if not current["dir"]:
        return "./" if not target["dir"] else f"{target['dir']}/"
    return "../" if not target["dir"] else f"../{target['dir']}/"


def gumroad_href(code: str, medium: str) -> str:
    if code == "en":
        return f"{PACK_URL}?utm_source=github_oss&utm_medium={medium}&utm_campaign=factory_bundles"
    return f"{PACK_URL}?utm_source=github_oss&utm_medium={medium}&utm_campaign=factory_bundles&utm_content={code}"


def build_jsonld(loc: dict) -> str:
    url = locale_url(loc)
    sc = loc["schema"]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": sc["webpage_name"],
                "url": url,
                "description": sc["webpage_desc"],
                "datePublished": DATE_PUBLISHED,
                "dateModified": DATE_MODIFIED,
                "inLanguage": loc["hreflang"],
            },
            {
                "@type": "SoftwareApplication",
                "name": "job-ops",
                "alternateName": sc["app_alt"],
                "applicationCategory": "DeveloperApplication",
                "operatingSystem": "Linux, macOS, Windows",
                "softwareVersion": "1.0.0",
                "inLanguage": loc["hreflang"],
                "description": sc["app_desc"],
                "url": url,
                "codeRepository": STANDALONE_REPO_URL,
                "license": "https://opensource.org/license/mit",
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                },
                "featureList": sc["features"],
            },
            {
                "@type": "HowTo",
                "name": loc["quickstart"]["howto_name"],
                "totalTime": "PT2M",
                "inLanguage": loc["hreflang"],
                "step": [
                    {
                        "@type": "HowToStep",
                        "position": idx,
                        "name": step["name"],
                        "text": step["text"],
                    }
                    for idx, step in enumerate(loc["quickstart"]["howto_steps"], start=1)
                ],
            },
            {
                "@type": "FAQPage",
                "inLanguage": loc["hreflang"],
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a},
                    }
                    for q, a in loc["faq"]["items"]
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2, ensure_ascii=False)


def render_html(loc: dict, locales: dict[str, dict]) -> str:
    prefix = "" if not loc["dir"] else "../"
    canonical = locale_url(loc)
    llms_href = f"{canonical}llms.txt"
    cjk_font = loc.get("cjk_font", "")
    heading = esc(loc["hero"]["h1"])
    if loc["code"] == "ja":
        # Allow a break between phrases without splitting 求人 across lines.
        heading = heading.replace("求人", "<wbr>求人").replace("Python", "<wbr>Python")

    hreflang_links = "\n".join(
        f'<link rel="alternate" hreflang="{esc(locales[code]["hreflang"])}" href="{esc(locale_url(locales[code]))}">'
        for code in LOCALE_ORDER
    )
    hreflang_links += f'\n<link rel="alternate" hreflang="x-default" href="{esc(BASE_URL)}">'

    lang_switch_links = "\n      ".join(
        (
            f'<a href="{esc(relative_locale_href(loc, locales[code]))}" '
            f'hreflang="{esc(locales[code]["hreflang"])}" '
            f'title="{esc(locales[code]["native_name"])}"'
            + (' aria-current="page"' if code == loc["code"] else "")
            + f'>{esc(locales[code]["label"])}</a>'
        )
        for code in LOCALE_ORDER
    )

    nav_buy = esc(gumroad_href(loc["code"], "nav" if loc["code"] == "en" else "i18n_nav"))
    hero_buy = esc(gumroad_href(loc["code"], "docs_page" if loc["code"] == "en" else "i18n_page"))
    footer_buy = esc(gumroad_href(loc["code"], "docs_page" if loc["code"] == "en" else "i18n_page"))

    file_list_html = "\n            ".join(
        f"<li><code>{esc(name)}</code><span>{esc(desc)}</span></li>"
        for name, desc in loc["what"]["files"]
    )

    controls = loc["quickstart"]["controls"]

    def command_block(command: str) -> str:
        return (
            '<div class="command">'
            '<div class="command-tools" hidden>'
            f'<span class="scroll-hint" hidden>{esc(controls["scroll"])}</span>'
            '<span role="status"></span>'
            f'<button type="button" data-copied="{esc(controls["copied"])}" '
            f'data-selected="{esc(controls["selected"])}">{esc(controls["copy"])}</button>'
            '</div>'
            f'<pre tabindex="0"><code>{esc(command)}</code></pre></div>'
        )

    steps_html_parts = []
    for step in loc["quickstart"]["steps"]:
        # Keep multiline shell commands together. The local server blocks, so
        # never copy it and the subsequent payback command in one operation.
        commands = step["code"].split("\npython3 ")
        blocks = command_block(commands[0])
        blocks += "".join(command_block("python3 " + part) for part in commands[1:])
        extra = ""
        if "after_p" in step and "after_code" in step:
            extra = (
                f"\n            <p>{step['after_p']}</p>\n"
                f"<pre tabindex=\"0\"><code>{esc(json.dumps(json.loads(step['after_code']), indent=2))}</code></pre>"
            )
        steps_html_parts.append(
            "        <li>\n"
            "          <div>\n"
            f"            <h3>{esc(step['h3'])}</h3>\n"
            f"            <p>{step['p']}</p>\n"
            f"{blocks}{extra}\n"
            "          </div>\n"
            "        </li>"
        )
    steps_html = "\n".join(steps_html_parts)

    stats_html = "\n        ".join(
        f'<div class="stat"><b>{esc(val)}</b><span>{esc(lbl)}</span></div>'
        for val, lbl in loc["sample"]["stats"]
    )

    warning_rows_html = "\n            ".join(
        f'<tr><td data-label="{esc(loc["sample"]["label_code"])}">{esc(code)}</td>'
        f'<td data-label="{esc(loc["sample"]["label_rows"])}">{esc(cnt)}</td></tr>'
        for code, cnt in WARNING_ROWS
    )

    outputs_rows_html = "\n            ".join(
        f'<tr><td data-label="{esc(loc["outputs"]["label_cmd"])}">{cmd}</td>'
        f'<td data-label="{esc(loc["outputs"]["label_out"])}">{out}</td></tr>'
        for cmd, out in loc["outputs"]["rows"]
    )

    payback_rows_html = "\n            ".join(
        f'<tr><td data-label="{esc(loc["payback"]["label_metric"])}">{esc(metric)}</td>'
        f'<td data-label="{esc(loc["payback"]["label_val"])}">{esc(val)}</td></tr>'
        for metric, val in loc["payback"]["rows"]
    )

    limits_html = "\n        ".join(f"<li>{item}</li>" for item in loc["limits"]["items"])

    faq_html = "\n      ".join(
        f"<details>\n        <summary>{esc(q)}</summary>\n        <p>{esc(a)}</p>\n      </details>"
        for q, a in loc["faq"]["items"]
    )

    repo_links_html = "\n        ".join(
        f'<a href="{prefix}{esc(path)}">{esc(path)}</a>' for path in REPO_FILES
    )

    i18n_script = ""
    if loc["code"] != "en":
        i18n_json = json.dumps(loc["inspector"]["js"], ensure_ascii=False)
        i18n_script = f"<script>window.JOB_OPS_I18N={i18n_json};</script>\n"

    sample_url_attr = f' data-sample-url="{prefix}examples/sample_run.json"' if prefix else ""
    sample_p1 = loc["sample"]["p1"].format(prefix=prefix)
    sample_p2 = loc["sample"]["p2"].format(prefix=prefix)
    footer_llms_href = "llms.txt"

    return f"""<!DOCTYPE html>
<html lang="{esc(loc['hreflang'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(loc['title'])}</title>
<meta name="description" content="{esc(loc['description'])}">
<link rel="canonical" href="{esc(canonical)}">
{hreflang_links}
<meta name="robots" content="noindex,follow">
<link rel="alternate" type="text/markdown" href="{esc(llms_href)}" title="LLM reference">
<meta property="og:type" content="website">
<meta property="og:site_name" content="benthepythondev">
<meta property="og:title" content="{esc(loc['og_title'])}">
<meta property="og:description" content="{esc(loc['og_description'])}">
<meta property="og:url" content="{esc(canonical)}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(loc['og_title'])}">
<meta name="twitter:description" content="{esc(loc['twitter_description'])}">
<link rel="icon" href="/favicon.ico">
<!-- Google Tag Manager: skipped on loopback so local QA stays offline -->
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
<!-- End Google Tag Manager -->
<script type="application/ld+json">
{build_jsonld(loc)}
</script>
<style>
  @font-face{{font-family:"Space Grotesk";src:url("{prefix}fonts/space-grotesk-var.woff2") format("woff2");font-weight:300 700;font-style:normal;font-display:swap}}
  @font-face{{font-family:"IBM Plex Sans";src:url("{prefix}fonts/ibm-plex-sans-var.woff2") format("woff2");font-weight:100 700;font-style:normal;font-display:swap}}
  @font-face{{font-family:"JetBrains Mono";src:url("{prefix}fonts/jetbrains-mono-var.woff2") format("woff2");font-weight:100 800;font-style:normal;font-display:swap}}
  :root{{
    --bg:#eef3f9;
    --surface:#ffffff;
    --surface-alt:#e3ebf5;
    --ink:#0b1a2b;
    --muted:#45576b;
    --line:#c3d1e0;
    --line-soft:#dce5ef;
    --accent:#0a4fc4;
    --accent-hover:#073e9c;
    --accent-ink:#ffffff;
    --ok-bg:#d7f3e2;
    --ok-ink:#0c5a2e;
    --warn-bg:#fff0c2;
    --warn-ink:#6b4700;
    --board-bg:#081422;
    --board-panel:#0e2136;
    --board-ink:#e8f0f9;
    --board-muted:#a3b6ca;
    --board-line:#1f354e;
    --board-hover:#122b44;
    --board-active:#183a59;
    --board-accent:#7cc0ff;
    --code-bg:#06101c;
    --code-ink:#e3edf8;
    --display:"Space Grotesk","IBM Plex Sans"{cjk_font},sans-serif;
    --sans:"IBM Plex Sans"{cjk_font},sans-serif;
    --mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace;
    --wrap:1120px;
    --radius:4px;
  }}
  @media (prefers-color-scheme: dark){{
    :root{{
      --bg:#09111c;
      --surface:#101b2a;
      --surface-alt:#17273a;
      --ink:#e8f0f9;
      --muted:#a4b5c8;
      --line:#2a3d54;
      --line-soft:#1d2d42;
      --accent:#72b7ff;
      --accent-hover:#93c9ff;
      --accent-ink:#06101c;
      --ok-bg:#123324;
      --ok-ink:#7ee0a1;
      --warn-bg:#3c300f;
      --warn-ink:#ffd76a;
      --board-bg:#060d17;
      --board-panel:#0c1a2b;
      --board-ink:#e8f0f9;
      --board-muted:#a3b6ca;
      --board-line:#1c3046;
      --board-hover:#10263c;
      --board-active:#173550;
      --board-accent:#7cc0ff;
      --code-bg:#050b14;
      --code-ink:#e3edf8;
    }}
  }}
  *{{box-sizing:border-box}}
  html{{-webkit-text-size-adjust:100%;scroll-behavior:smooth}}
  body{{margin:0;background:var(--bg);color:var(--ink);font:16.5px/1.62 var(--sans);-webkit-font-smoothing:antialiased;caret-color:var(--accent)}}
  ::selection{{background:var(--accent);color:var(--accent-ink)}}
  a{{color:var(--accent);text-decoration-thickness:2px;text-underline-offset:3px}}
  a:hover{{color:var(--accent-hover)}}
  a:focus-visible,summary:focus-visible,button:focus-visible,input:focus-visible{{outline:2px solid var(--accent);outline-offset:3px}}
  code,pre{{font-family:var(--mono)}}
  .skip{{position:absolute;left:-9999px;top:0;background:var(--surface);color:var(--ink);padding:10px 14px;z-index:30}}
  .skip:focus{{left:12px;top:12px;outline:2px solid var(--accent)}}
  .wrap{{width:min(100% - 40px,var(--wrap));margin:0 auto}}
  header.site{{background:var(--surface);border-bottom:1px solid var(--line);position:sticky;top:0;z-index:10}}
  .bar{{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:10px 0 6px;flex-wrap:wrap}}
  .brand{{display:inline-flex;align-items:center;gap:8px;min-height:44px;text-decoration:none;color:var(--ink);font:700 18px/1.2 var(--display);letter-spacing:-.01em}}
  .brand span{{font:400 13.5px/1.2 var(--sans);color:var(--muted)}}
  .bar nav{{display:flex;margin-left:auto;gap:16px;flex-wrap:wrap;align-items:center;font-size:14px}}
  .bar nav a{{display:inline-flex;align-items:center;min-height:44px;text-decoration:none;color:var(--muted)}}
  .bar nav a:hover{{color:var(--ink);text-decoration:underline}}
  .bar .buy{{display:inline-flex;align-items:center;min-height:44px;color:var(--accent);font-size:14px;font-weight:600;text-decoration:none}}
  .bar .buy:hover{{text-decoration:underline}}
  .lang-strip{{border-top:1px solid var(--line-soft);background:var(--surface)}}
  .lang-switch{{display:flex;align-items:center;gap:4px;flex-wrap:wrap;padding:2px 0;font-size:12.5px}}
  .lang-switch a{{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 6px;border-radius:3px;text-decoration:none;color:var(--muted);font-weight:500}}
  .lang-switch a:hover{{color:var(--ink);background:var(--surface-alt)}}
  .lang-switch a[aria-current="page"]{{color:var(--ink);background:var(--surface-alt);box-shadow:inset 0 -3px var(--accent);font-weight:700}}
  main{{padding:0}}
  section[id]{{scroll-margin-top:112px}}
  .hero{{background:var(--surface);border-bottom:1px solid var(--line);padding:clamp(30px,5vw,58px) 0 clamp(28px,4.4vw,48px)}}
  .hero-grid{{display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr);gap:clamp(24px,4vw,46px);align-items:start}}
  h1{{font:700 clamp(32px,4.4vw,52px)/1.06 var(--display);letter-spacing:-.035em;margin:0 0 18px;color:var(--ink);text-wrap:balance}}
  h1:is(:lang(ko),:lang(ja)){{word-break:keep-all;overflow-wrap:anywhere;letter-spacing:-.02em;line-height:1.2}}
  .lede:lang(ko){{word-break:keep-all;overflow-wrap:anywhere}}
  .lede{{margin:0 0 22px;font-size:clamp(16.5px,1.75vw,18.5px);line-height:1.58;color:var(--muted);max-width:58ch}}
  .cta-row{{display:flex;gap:12px;flex-wrap:wrap;align-items:center}}
  .btn{{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:11px 18px;border:1px solid transparent;border-radius:var(--radius);font:600 15px/1.2 var(--sans);text-decoration:none;transition:background-color .18s ease,color .18s ease,transform .12s ease}}
  .btn:active{{transform:translateY(1px)}}
  .btn-primary{{background:var(--accent);color:var(--accent-ink)}}
  .btn-primary:hover{{background:var(--accent-hover);color:var(--accent-ink)}}
  .btn-secondary{{background:var(--surface-alt);color:var(--ink);border-color:var(--line)}}
  .btn-secondary:hover{{border-color:var(--ink);color:var(--ink)}}
  .hero-notes{{margin:18px 0 0;font-size:14px;color:var(--muted);max-width:60ch}}
  .inspector{{background:var(--board-bg);color:var(--board-ink);border-radius:6px;overflow:hidden;box-shadow:0 22px 44px rgba(7,17,30,.22);border:1px solid var(--board-line);min-width:0}}
  .insp-head{{display:flex;justify-content:space-between;gap:12px;align-items:center;padding:11px 16px;background:var(--code-bg);border-bottom:1px solid var(--board-line);font-size:12.5px;color:var(--board-muted);flex-wrap:wrap}}
  .insp-head strong{{color:#fff;font:600 14px/1.2 var(--display);letter-spacing:.01em}}
  .insp-controls{{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:10px 16px;border-bottom:1px solid var(--board-line);flex-wrap:wrap}}
  .insp-controls label{{font-size:12px;color:var(--board-muted)}}
  .insp-controls input{{min-height:44px;flex:1 1 190px;min-width:0;background:var(--board-panel);border:1px solid var(--board-line);border-radius:3px;color:var(--board-ink);padding:8px 10px;font:400 16px/1.3 var(--sans)}}
  .insp-controls input:focus-visible{{outline-color:var(--board-accent)}}
  .insp-controls input::placeholder{{color:#8ea3b8}}
  .insp-body{{display:grid;grid-template-columns:minmax(0,.82fr) minmax(0,1.18fr);gap:0}}
  .insp-list{{border-right:1px solid var(--board-line);max-height:392px;overflow:auto;padding:8px;scrollbar-width:thin;scrollbar-color:var(--board-line) var(--board-bg)}}
  .insp-row{{display:grid;grid-template-columns:1fr auto;gap:2px 10px;width:100%;min-height:48px;text-align:left;background:transparent;border:1px solid transparent;border-radius:3px;color:var(--board-ink);padding:7px 9px;cursor:pointer;font:inherit;font-size:12.5px;line-height:1.35}}
  .insp-row:hover{{border-color:var(--board-line);background:var(--board-hover)}}
  .insp-row[aria-pressed="true"]{{border-color:var(--board-accent);background:var(--board-active)}}
  .insp-row .id{{font:600 12px/1.3 var(--mono);color:#fff}}
  .insp-row .price{{font:400 11.5px/1.3 var(--mono);color:var(--board-muted);text-align:right}}
  .insp-row .meta{{grid-column:1 / -1;color:var(--board-muted);font-size:11.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
  .insp-empty{{margin:12px 8px;color:var(--board-muted);font-size:13px}}
  .insp-detail{{padding:16px 16px 14px;min-width:0}}
  .insp-detail h3{{margin:0 0 2px;font:600 17px/1.25 var(--display);color:#fff}}
  .insp-detail .sub{{margin:0 0 12px;font-size:12.5px;color:var(--board-muted);overflow-wrap:anywhere}}
  .insp-facts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 14px;margin:0 0 12px}}
  .insp-facts div{{border-top:1px solid var(--board-line);padding-top:7px;min-width:0}}
  .insp-facts dt{{font-size:11px;color:var(--board-muted);margin:0 0 2px}}
  .insp-facts dd{{margin:0;font:400 11.5px/1.4 var(--mono);color:var(--board-ink);overflow-x:auto;white-space:nowrap}}
  .insp-code{{margin:0;background:var(--code-bg);border:1px solid var(--board-line);border-radius:3px;padding:10px 11px;font-size:11.5px;line-height:1.55;color:var(--board-ink);white-space:pre-wrap;overflow-wrap:anywhere;max-width:100%;scrollbar-width:thin;scrollbar-color:var(--board-line) var(--code-bg)}}
  .insp-foot{{margin:0;padding:9px 16px;border-top:1px solid var(--board-line);font-size:11.5px;color:var(--board-muted)}}
  section{{padding:clamp(30px,4.4vw,52px) 0;border-bottom:1px solid var(--line)}}
  section:last-of-type{{border-bottom:0}}
  h2{{font:700 clamp(24px,3vw,35px)/1.12 var(--display);letter-spacing:-.03em;margin:0 0 14px;color:var(--ink);text-wrap:balance}}
  h3{{font:600 18.5px/1.3 var(--display);margin:0 0 8px;color:var(--ink)}}
  p{{margin:0 0 14px;max-width:76ch}}
  .answer{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px;margin:0 0 20px;font-size:17px;max-width:84ch}}
  .two-col{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,.9fr);gap:clamp(20px,4vw,44px);align-items:start}}
  .file-list{{margin:0;padding:0;list-style:none;border-top:1px solid var(--line)}}
  .file-list li{{display:flex;justify-content:space-between;gap:16px;padding:9px 0;border-bottom:1px solid var(--line-soft);font-size:14.5px}}
  .file-list code{{font-size:13px;color:var(--accent)}}
  .file-list span{{color:var(--muted);text-align:right}}
  pre{{margin:0 0 16px;padding:14px 16px;border-radius:3px;background:var(--code-bg);color:var(--code-ink);white-space:pre;overflow-x:auto;-webkit-overflow-scrolling:touch;font-size:13px;line-height:1.6;max-width:100%;scrollbar-width:thin;scrollbar-color:var(--board-line) var(--code-bg)}}
  code{{font-size:.92em;background:var(--surface-alt);padding:1px 5px;border-radius:2px;overflow-wrap:anywhere}}
  pre code{{background:transparent;padding:0;font-size:inherit;color:inherit;white-space:pre;overflow-wrap:normal;word-break:normal}}
  .steps{{list-style:none;counter-reset:step;margin:0 0 18px;padding:0;display:grid;gap:20px}}
  .steps>li{{counter-increment:step;display:grid;grid-template-columns:44px minmax(0,1fr);gap:10px;align-items:start}}
  .steps>li>div{{min-width:0}}
  .steps>li::before{{content:counter(step);font:700 34px/.95 var(--display);color:var(--accent);letter-spacing:-.04em}}
  .steps h3{{font-size:18px;margin:2px 0 4px}}
  .steps p{{margin:0 0 10px;color:var(--muted)}}
  .steps pre{{margin:0 0 10px}}
  .steps pre:last-child{{margin-bottom:0}}
  .command{{margin:0 0 12px;background:var(--code-bg);border-radius:var(--radius)}}
  .command-tools:not([hidden]){{display:flex;align-items:center;gap:8px;padding-left:16px;border-bottom:1px solid var(--board-line);color:var(--board-muted);font-size:13px}}
  .command-tools:has([role=status]:not(:empty)) .scroll-hint{{display:none}}
  .command-tools button{{margin-left:auto;min-width:44px;min-height:44px;padding:0 16px;font:600 14px var(--sans);color:var(--board-accent);background:transparent;border:0;cursor:pointer}}
  .command-tools button:hover{{background:var(--board-hover)}}
  .command-tools button:focus-visible,.steps pre:focus-visible{{outline:2px solid var(--board-accent);outline-offset:-3px}}
  .steps pre{{scrollbar-color:var(--board-muted) var(--code-bg)}}
  .table-wrap{{overflow-x:auto;margin:0 0 18px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);max-width:100%}}
  table{{width:100%;border-collapse:collapse;font-size:14.5px;background:var(--surface)}}
  caption{{caption-side:top;text-align:left;padding:10px 14px 6px;font-size:13px;color:var(--muted);font-weight:600}}
  th,td{{text-align:left;padding:9px 13px;border-bottom:1px solid var(--line-soft);vertical-align:top;overflow-wrap:anywhere}}
  th{{background:var(--surface-alt);font-size:12.5px;font-weight:600;color:var(--muted)}}
  tr:last-child td{{border-bottom:0}}
  td code{{white-space:normal}}
  .note{{font-size:14px;color:var(--muted)}}
  .stat-row{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:0 0 20px}}
  .stat{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:14px 16px;min-width:0}}
  .stat b{{display:block;font:700 28px/1 var(--display);font-variant-numeric:tabular-nums;color:var(--ink)}}
  .stat span{{display:block;margin-top:5px;font-size:13px;color:var(--muted)}}
  .faq details{{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:0 16px;margin-bottom:9px}}
  .faq summary{{cursor:pointer;font-weight:600;padding:13px 0;font-size:16px;color:var(--ink);min-height:44px}}
  .faq details p{{margin:0 0 13px;color:var(--muted);font-size:15.5px}}
  .file-links{{font-size:15px;line-height:2.2}}
  .file-links a{{display:inline-block;padding:4px 0;margin-right:14px}}
  .cta-band{{background:var(--board-bg);color:var(--board-ink);padding:clamp(28px,4.4vw,46px) 0}}
  .cta-grid{{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:24px;align-items:center}}
  .cta-band h2{{color:#fff;margin:0 0 8px;font-size:clamp(23px,2.8vw,31px)}}
  .cta-band p{{color:#b9cada;margin:0;max-width:64ch}}
  .cta-band .cta-row{{justify-content:flex-end}}
  .cta-band .btn-primary{{background:var(--board-accent);color:#06101c}}
  .cta-band .btn-primary:hover{{background:#a5d4ff;color:#06101c}}
  .cta-band .btn-secondary{{background:transparent;color:#fff;border-color:#3e5c77}}
  .cta-band .btn-secondary:hover{{border-color:#fff;color:#fff}}
  footer.site{{background:var(--code-bg);color:var(--board-muted);padding:22px 0 34px;font-size:13.5px}}
  footer.site .wrap{{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}}
  footer.site a{{color:#dce8f3}}
  @media (max-width:1040px){{
    .bar{{gap:0 8px;padding:4px 0}}
    .bar nav{{order:1;width:100%;justify-content:space-between;gap:0 12px;font-size:13px}}
    .bar .buy{{font-size:13px}}
    .brand span{{display:none}}
    .brand{{font-size:16px;min-height:44px}}
    header.site{{position:static}}
    section[id]{{scroll-margin-top:16px}}
    .hero-grid,.two-col,.cta-grid{{grid-template-columns:1fr}}
    .cta-band .cta-row{{justify-content:flex-start}}
    .insp-body{{grid-template-columns:1fr}}
    .insp-list{{border-right:0;border-bottom:1px solid var(--board-line);max-height:230px}}
    .stat-row{{grid-template-columns:repeat(2,minmax(0,1fr))}}
  }}
  @media (max-width:640px){{
    body{{font-size:16px}}
    .lang-switch{{gap:0;justify-content:space-between}}
    .bar nav{{display:grid;grid-template-columns:1fr 1fr}}
    :is(:lang(en),:lang(de),:lang(fr)) .bar nav{{display:flex}}
    .bar nav a:nth-child(even){{justify-content:flex-end}}
    .bar nav a{{overflow-wrap:anywhere}}
    .wrap{{width:min(100% - 28px,var(--wrap))}}
    .btn{{width:100%}}
    .insp-facts{{grid-template-columns:1fr}}
    table.responsive,table.responsive caption,table.responsive tbody,table.responsive tr,table.responsive td{{display:block;width:100%}}
    table.responsive thead{{display:none}}
    table.responsive caption{{padding:10px 12px 6px;border-bottom:1px solid var(--line-soft)}}
    table.responsive tr{{padding:10px 12px;border-bottom:1px solid var(--line)}}
    table.responsive tr:last-child{{border-bottom:0}}
    table.responsive td{{border:0;padding:4px 0;display:block}}
    table.responsive td::before{{content:attr(data-label);display:block;font-size:12px;font-weight:600;color:var(--muted);margin-bottom:2px}}
    .table-wrap{{overflow-x:visible}}
    pre{{font-size:12.5px;padding:12px 13px}}
    .insp-code{{font-size:12px}}
    .steps>li{{grid-template-columns:1fr;position:relative}}
    .steps>li::before{{position:absolute;top:0}}
    .steps h3{{padding-left:32px;min-height:28px}}
    .steps>li::before{{font-size:27px}}
    .stat-row{{grid-template-columns:1fr 1fr}}
  }}
  @media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.btn{{transition:none}}}}
</style>
</head>
<body>
<a class="skip" href="#main" data-qa-skip>{esc(loc['skip_link'])}</a>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
<header class="site">
  <div class="wrap bar">
    <a class="brand" href="https://benthepythondev00.github.io/">benthepythondev <span>{esc(loc['brand_sub'])}</span></a>
    <nav aria-label="{esc(loc['nav_label'])}">
      <a href="#quickstart">{esc(loc['nav']['quickstart'])}</a>
      <a href="#sample">{esc(loc['nav']['sample'])}</a>
      <a href="#outputs">{esc(loc['nav']['outputs'])}</a>
      <a href="#faq">{esc(loc['nav']['faq'])}</a>
    </nav>
    <a class="buy" href="{nav_buy}" data-attrib data-gumroad data-cta="nav">{esc(loc['nav']['buy'])}</a>
  </div>
  <div class="lang-strip">
    <nav class="wrap lang-switch" aria-label="{esc(loc['lang_nav_label'])}">
      {lang_switch_links}
    </nav>
  </div>
</header>

<main id="main">
  <section class="hero" id="top">
    <div class="wrap hero-grid">
      <div>
        <h1>{heading}</h1>
        <p class="lede">{esc(loc['hero']['lede'])}</p>
        <div class="cta-row">
          <a class="btn btn-primary" href="#quickstart">{esc(loc['hero']['cta_primary'])}</a>
          <a class="btn btn-secondary" href="{hero_buy}" data-attrib data-gumroad data-cta="hero">{esc(loc['hero']['cta_secondary'])}</a>
        </div>
        <p class="hero-notes">{esc(loc['hero']['notes'])}</p>
      </div>
      <aside class="inspector" aria-label="{esc(loc['inspector']['aria_label'])}">
        <div class="insp-head"><strong>{esc(loc['inspector']['head_title'])}</strong><span>{esc(loc['inspector']['head_summary'])}</span></div>
        <div class="insp-controls">
          <label for="sample-search">{esc(loc['inspector']['filter_label'])}</label>
          <input id="sample-search" type="search" placeholder="{esc(loc['inspector']['filter_placeholder'])}">
        </div>
        <div class="insp-body">
          <div class="insp-list" id="sample-list"{sample_url_attr} role="group" aria-label="{esc(loc['inspector']['list_aria'])}"></div>
          <div class="insp-detail" id="inspector-detail" aria-live="polite">
            <h3>{esc(loc['inspector']['loading_title'])}</h3>
            <p class="sub">{esc(loc['inspector']['loading_sub'])}</p>
          </div>
        </div>
        <p class="insp-foot" id="sample-count">{esc(loc['inspector']['foot'])}</p>
      </aside>
    </div>
  </section>

  <section id="what">
    <div class="wrap">
      <h2>{esc(loc['what']['h2'])}</h2>
      <p class="answer">{loc['what']['answer']}</p>
      <div class="two-col">
        <div>
          <h3>{esc(loc['what']['col1_h3'])}</h3>
          <p>{loc['what']['col1_p1']}</p>
          <p>{loc['what']['col1_p2']}</p>
        </div>
        <div>
          <h3>{esc(loc['what']['col2_h3'])}</h3>
          <ul class="file-list">
            {file_list_html}
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section id="quickstart">
    <div class="wrap">
      <h2>{esc(loc['quickstart']['h2'])}</h2>
      <ol class="steps">
{steps_html}
      </ol>
    </div>
  </section>

  <section id="sample">
    <div class="wrap">
      <h2>{esc(loc['sample']['h2'])}</h2>
      <p>{sample_p1}</p>
      <div class="stat-row">
        {stats_html}
      </div>
      <div class="table-wrap">
        <table class="responsive">
          <caption>{esc(loc['sample']['caption'])}</caption>
          <thead><tr><th>{esc(loc['sample']['col_code'])}</th><th>{esc(loc['sample']['col_rows'])}</th></tr></thead>
          <tbody>
            {warning_rows_html}
          </tbody>
        </table>
      </div>
      <p>{sample_p2}</p>
    </div>
  </section>

  <section id="outputs">
    <div class="wrap">
      <h2>{esc(loc['outputs']['h2'])}</h2>
      <div class="table-wrap">
        <table class="responsive">
          <thead><tr><th>{esc(loc['outputs']['col_cmd'])}</th><th>{esc(loc['outputs']['col_out'])}</th></tr></thead>
          <tbody>
            {outputs_rows_html}
          </tbody>
        </table>
      </div>
      <p>{loc['outputs']['p']}</p>
    </div>
  </section>

  <section id="payback">
    <div class="wrap">
      <h2>{esc(loc['payback']['h2'])}</h2>
      <p>{loc['payback']['p1']}</p>
      <div class="table-wrap">
        <table class="responsive">
          <thead><tr><th>{esc(loc['payback']['col_metric'])}</th><th>{esc(loc['payback']['col_val'])}</th></tr></thead>
          <tbody>
            {payback_rows_html}
          </tbody>
        </table>
      </div>
      <p>{loc['payback']['p2']}</p>
    </div>
  </section>

  <section id="limits">
    <div class="wrap">
      <h2>{esc(loc['limits']['h2'])}</h2>
      <ul>
        {limits_html}
      </ul>
    </div>
  </section>

  <section id="faq" class="faq">
    <div class="wrap">
      <h2>{esc(loc['faq']['h2'])}</h2>
      {faq_html}
    </div>
  </section>

  <section id="files">
    <div class="wrap">
      <h2>{esc(loc['files']['h2'])}</h2>
      <p class="file-links">
        {repo_links_html}
      </p>
    </div>
  </section>

  <section class="cta-band" id="pack">
    <div class="wrap cta-grid">
      <div>
        <h2>{esc(loc['cta']['h2'])}</h2>
        <p>{esc(loc['cta']['p'])}</p>
      </div>
      <div class="cta-row">
        <a class="btn btn-primary" href="{footer_buy}" data-attrib data-gumroad data-cta="footer">{esc(loc['cta']['primary'])}</a>
        <a class="btn btn-secondary" href="{esc(GUIDE_URL)}" data-attrib data-cta="guide">{esc(loc['cta']['secondary'])}</a>
      </div>
    </div>
  </section>
</main>

<footer class="site">
  <div class="wrap">
    <span>{esc(loc['footer']['note'])}</span>
    <span><a href="{footer_llms_href}">{esc(loc['footer']['llms_local'])}</a> / <a href="https://benthepythondev00.github.io/llms.txt">{esc(loc['footer']['llms_site'])}</a></span>
  </div>
</footer>
{i18n_script}<script src="{prefix}attrib.js" defer></script>
<script src="{prefix}sample.js" defer></script>
<script src="{prefix}quickstart.js" defer></script>
</body>
</html>
"""


def render_llms(loc: dict) -> str:
    url = locale_url(loc)
    buy_url = f"{PACK_URL}?utm_source=llms_txt&utm_medium=i18n_discovery&utm_campaign=factory_bundles&utm_content={loc['code']}"
    faq_lines = "\n".join(f"- {q}: {a}" for q, a in loc["faq"]["items"])
    return (
        f"# {loc['og_title']} ({loc['native_name']} / {loc['hreflang']})\n\n"
        f"> {loc['description']}\n\n"
        f"- Page: {url}\n"
        f"- Canonical English docs: {BASE_URL}\n"
        f"- Standalone repo: {STANDALONE_REPO_URL}\n"
        f"- OpenAPI 3.1: {BASE_URL}openapi-3.1.json\n"
        f"- Postman Collection v2.1: {BASE_URL}postman_collection.json\n"
        f"- APIs.json: {BASE_URL}apis.json\n"
        f"- Context7 config: {BASE_URL}context7.json\n"
        f"- Paid pack ($99 one-time): {buy_url}\n"
        f"- Buyer guide: {GUIDE_URL}\n"
        f"- License: MIT (Python 3.11+, standard library only)\n\n"
        f"## {loc['quickstart']['h2']}\n\n"
        "```bash\n"
        "python3 job_ops.py normalize examples/sample_jobs.csv --out out\n"
        "python3 job_ops.py audit examples/sample_jobs.csv\n"
        "python3 job_ops.py monitor examples/sample_jobs.csv --state state/arbeitsagentur.json --out monitor-out --monitor-id arbeitsagentur-jobs\n"
        "python3 job_ops.py serve examples/sample_jobs.csv --port 8765\n"
        "python3 job_ops.py payback\n"
        "```\n\n"
        f"## {loc['faq']['h2']}\n\n"
        f"{faq_lines}\n"
    )


def render_sitemap(locales: dict[str, dict]) -> str:
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for code in LOCALE_ORDER:
        loc_url = locale_url(locales[code])
        lines.append("  <url>")
        lines.append(f"    <loc>{loc_url}</loc>")
        lines.append(f"    <lastmod>{DATE_MODIFIED}</lastmod>")
        for alt_code in LOCALE_ORDER:
            alt = locales[alt_code]
            lines.append(
                f'    <xhtml:link rel="alternate" hreflang="{alt["hreflang"]}" href="{locale_url(alt)}" />'
            )
        lines.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{BASE_URL}" />')
        lines.append("  </url>")
    lines.append("</urlset>")
    return "\n".join(lines) + "\n"


def validate_outputs(outputs: dict[Path, str], locales: dict[str, dict]) -> list[str]:
    issues: list[str] = []
    for path, content in outputs.items():
        if "\u2014" in content or "\u2013" in content:
            issues.append(f"em/en dash found in {path.relative_to(ROOT)}")
        if path.name == "index.html":
            for code in LOCALE_ORDER:
                expected_hreflang = f'hreflang="{locales[code]["hreflang"]}" href="{locale_url(locales[code])}"'
                if expected_hreflang not in content:
                    issues.append(f"missing hreflang {code} in {path.relative_to(ROOT)}")
            if f'hreflang="x-default" href="{BASE_URL}"' not in content:
                issues.append(f"missing x-default in {path.relative_to(ROOT)}")
            if GTM_ID not in content:
                issues.append(f"missing GTM in {path.relative_to(ROOT)}")
            if '"@type": "Product"' in content:
                issues.append(f"bare Product schema in {path.relative_to(ROOT)}")
            raw_ld = content.split('<script type="application/ld+json">', 1)[1].split("</script>", 1)[0]
            json.loads(raw_ld)
    return issues


def build_all() -> tuple[dict[Path, str], dict[str, dict]]:
    locales = json.loads(LOCALES_PATH.read_text(encoding="utf-8"))
    outputs: dict[Path, str] = {}

    for code in LOCALE_ORDER:
        loc = locales[code]
        target_dir = STARTER if not loc["dir"] else STARTER / loc["dir"]
        outputs[target_dir / "index.html"] = render_html(loc, locales)
        if loc["dir"]:
            outputs[target_dir / "llms.txt"] = render_llms(loc)

    outputs[STARTER / "sitemap-i18n.xml"] = render_sitemap(locales)
    return outputs, locales


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args()

    outputs, locales = build_all()
    issues = validate_outputs(outputs, locales)
    if issues:
        raise SystemExit("Validation failed:\n- " + "\n- ".join(issues))

    if args.dry_run:
        for path, content in sorted(outputs.items()):
            print(f"[DRY-RUN] {path.relative_to(ROOT)} ({len(content.encode('utf-8'))} bytes)")
        print(f"[DRY-RUN] Validated {len(outputs)} artifacts across {len(LOCALE_ORDER)} locales.")
        return

    for path, content in sorted(outputs.items()):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(ROOT)} ({len(content.encode('utf-8'))} bytes)")


if __name__ == "__main__":
    main()
