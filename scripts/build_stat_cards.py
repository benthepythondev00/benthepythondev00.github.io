"""Render /stat-card/ and one card page per creator from data/stat-card/channels.json.

Writes the hub, a page and a 1200x630 PNG per creator, plus cards.json for the picker.
Every number comes from the data snapshot; the copy here is fixed. A card page stays
noindex until its handle is listed in data/stat-card/shared.json, so an unshared card
never indexes as a thin page.

Usage:
    python scripts/build_stat_cards.py
    python scripts/build_stat_cards.py --dry-run
    python scripts/build_stat_cards.py --only youtube/mrbeast
"""
from __future__ import annotations

import argparse
import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "stat-card" / "channels.json"
SHARED = ROOT / "data" / "stat-card" / "shared.json"
OUT = ROOT / "stat-card"
FONTS = OUT / "fonts"

SITE = "https://benthepythondev00.github.io"
HUB_URL = f"{SITE}/stat-card/"
MCP_PAGE = f"{SITE}/socialblade-mcp.html"
LISTING = "https://mcpize.com/mcp/socialblade-creator-stats"
LISTING_CTA = LISTING + "?utm_source=stat-card&utm_medium=site&utm_campaign=stat-card"
ACTOR = "https://apify.com/benthepythondev/socialblade-scraper"
GTM = "GTM-PQG7BMFT"

PLATFORM = {
    "youtube": {"name": "YouTube", "unit": "subscribers", "tag": "subscriber count"},
    "tiktok": {"name": "TikTok", "unit": "followers", "tag": "follower count"},
    "instagram": {"name": "Instagram", "unit": "followers", "tag": "follower count"},
    "twitch": {"name": "Twitch", "unit": "followers", "tag": "follower count"},
}
CHANNEL_TYPE = {
    "tech": "Tech", "education": "Education", "entertainment": "Entertainment",
    "music": "Music", "games": "Gaming", "gaming": "Gaming", "howto": "How-to",
    "people": "People", "sports": "Sports", "comedy": "Comedy", "news": "News",
    "film": "Film", "nonprofit": "Nonprofit", "autos": "Autos", "animals": "Animals",
    "science": "Science", "travel": "Travel", "food": "Food",
}

# Card palette: ink ground, warm paper type, one amber accent.
INK = (15, 18, 20)
PAPER = (242, 239, 231)
MUTED = (152, 160, 164)
ACCENT = (242, 184, 52)
DIM = (96, 104, 108)
CARD_W, CARD_H = 1200, 630

CSS = """
:root{
  --ground:#eceee9; --ink:#101315; --muted:#5c6367; --soft:#dfe2db; --field:#14181a;
  --paper:#f3f0e8; --accent:#8f5700; --accent-ink:#fdf8ee; --focus:#0b57d0;
  --sans:"Public Sans",ui-sans-serif,system-ui,"Segoe UI",Roboto,Arial,sans-serif;
  --display:"Anton","Arial Narrow",Impact,sans-serif;
  --pad:clamp(18px,4.2vw,48px); --max:1180px;
}
@font-face{font-family:"Public Sans";src:url("/stat-card/fonts/PublicSans[wght].ttf") format("truetype");
  font-weight:100 900;font-style:normal;font-display:swap}
@font-face{font-family:"Anton";src:url("/stat-card/fonts/Anton-Regular.ttf") format("truetype");
  font-weight:400;font-style:normal;font-display:swap}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth}
body{margin:0;background:var(--ground);color:var(--ink);font:17px/1.55 var(--sans);
  font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased}
a{color:inherit;text-underline-offset:.2em;text-decoration-thickness:1px}
a:hover{color:var(--accent)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
img{max-width:100%;height:auto;display:block}
h1,h2,h3{font-family:var(--display);font-weight:400;letter-spacing:-.015em;line-height:.95;
  margin:0;text-wrap:balance}
h1{font-size:clamp(2.9rem,7.2vw,5.4rem);text-transform:none}
h2{font-size:clamp(1.7rem,3.4vw,2.5rem);line-height:1}
h3{font-size:1.22rem;line-height:1.15;letter-spacing:0}
p{margin:0 0 14px;max-width:64ch}
.wrap{max-width:var(--max);margin:0 auto;padding:0 var(--pad)}
.skip{position:absolute;top:0;left:0;width:1px;height:1px;overflow:hidden;white-space:nowrap}
.skip:focus{width:auto;height:auto;z-index:9;background:var(--ink);color:var(--paper);padding:9px 14px}
.top{display:flex;flex-wrap:wrap;gap:10px 24px;align-items:baseline;justify-content:space-between;
  padding-block:18px 6px;font-size:.92rem;color:var(--muted)}
.top a{text-decoration:none;color:var(--ink)}
.top a:hover{color:var(--accent)}
.top nav{display:flex;gap:18px;flex-wrap:wrap}
.hero{padding:26px 0 8px}
.hero p.lede{font-size:clamp(1.06rem,1.6vw,1.28rem);line-height:1.45;max-width:52ch;margin:16px 0 0}
.tool{display:grid;grid-template-columns:minmax(0,1fr) minmax(320px,360px);gap:clamp(20px,3vw,40px);
  align-items:start;padding:26px 0 8px}
@media (max-width:860px){.tool{grid-template-columns:1fr}}
.stage{min-width:0}
.stage img{width:100%;background:var(--field);border-radius:0}
.actions{display:flex;flex-wrap:wrap;gap:10px 12px;align-items:center;margin:16px 0 6px}
.btn{display:inline-block;font:600 .95rem/1 var(--sans);padding:13px 18px;border:0;border-radius:0;
  background:var(--ink);color:var(--paper);text-decoration:none;cursor:pointer;
  transition:transform .12s ease,background .12s ease}
.btn:hover{background:#23292b;color:var(--paper)}
.btn:active{transform:translateY(1px)}
.btn.ghost{background:transparent;color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.btn.ghost:hover{background:var(--soft);color:var(--ink)}
.hint{font-size:.86rem;color:var(--muted);margin:8px 0 0;max-width:46ch}
.hint a{color:var(--accent)}
.picker{min-width:0}
.filters{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.chip{font:500 .82rem/1 var(--sans);padding:8px 11px;background:transparent;color:var(--ink);
  box-shadow:inset 0 0 0 1px var(--soft);border:0;border-radius:0;cursor:pointer}
.chip[aria-pressed="true"]{background:var(--ink);color:var(--paper);box-shadow:none}
.chip:hover{box-shadow:inset 0 0 0 1px var(--ink)}
.search{width:100%;font:400 .95rem/1.2 var(--sans);padding:11px 12px;border:0;border-radius:0;
  background:#f7f8f4;color:var(--ink);box-shadow:inset 0 0 0 1px var(--soft)}
.search::placeholder{color:var(--muted)}
.roster{list-style:none;margin:12px 0 0;padding:0;max-height:392px;overflow:auto;overscroll-behavior:contain}
.roster li{margin:0}
.roster a{width:100%;display:flex;gap:10px;align-items:baseline;justify-content:space-between;
  text-align:left;font:400 .95rem/1.3 var(--sans);padding:9px 10px;border:0;border-radius:0;
  color:var(--ink);text-decoration:none}
.roster a:hover{background:var(--soft)}
.roster a[aria-current="true"]{background:var(--ink);color:var(--paper)}

.roster .who{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.roster .who small{color:var(--muted);font-size:.8rem;margin-left:6px}
.roster a[aria-current="true"] .who small{color:#b9c1c4}
.roster .num{font:600 .82rem/1 var(--sans);color:var(--muted);white-space:nowrap}
.roster a[aria-current="true"] .num{color:var(--paper)}
.blank{padding:10px;color:var(--muted);font-size:.92rem}
.visually-hidden{position:absolute!important;left:-9999px!important;width:1px;height:1px;overflow:hidden}
.index{list-style:none;margin:18px 0 0;padding:0;columns:2;column-gap:36px;font-size:.95rem}
.index li{margin:0 0 9px;break-inside:avoid}
.index a{text-decoration:none}
.index a:hover{text-decoration:underline;color:var(--accent)}
.index .n{color:var(--muted);font-size:.85rem;margin-left:6px}
@media (max-width:640px){.index{columns:1}}
section{padding:clamp(38px,6vw,74px) 0 0}
.prose p{max-width:66ch}
.prose h2{margin:0 0 16px}
.anatomy{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px 46px;margin:22px 0 0}
.anatomy div{max-width:46ch}
.anatomy dt{font-weight:600;font-size:1rem;margin:0 0 4px}
.anatomy dd{margin:0;font-size:.96rem;color:var(--ink)}
.steps{margin:18px 0 0;padding:0 0 0 1.2em;max-width:62ch}
.steps li{margin:0 0 10px}
.table{width:100%;border-collapse:collapse;font-size:.95rem;margin:6px 0 0}
.table th,.table td{text-align:left;padding:9px 12px 9px 0;vertical-align:top}
.table th{font-weight:600;color:var(--muted);font-size:.82rem}
.table td.num{white-space:nowrap;color:var(--ink)}
.faq details{padding:12px 0}
.faq summary{cursor:pointer;font-weight:600;font-size:1.02rem;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary::before{content:"+";display:inline-block;width:1.1em;color:var(--accent);font-weight:700}
.faq details[open] summary::before{content:"\\2212"}
.faq p{margin:8px 0 0 1.1em;color:var(--ink);max-width:64ch}
.cta{background:var(--ink);color:var(--paper);padding:clamp(26px,4vw,44px);margin-top:clamp(40px,6vw,72px)}
.cta h2{color:var(--paper);margin:0 0 10px}
.cta p{color:#c9d0d2;max-width:56ch;margin:0 0 18px}
.cta .btn{background:var(--paper);color:var(--ink)}
.cta .btn:hover{background:#fff;color:var(--ink)}
footer{padding:34px 0 60px;font-size:.88rem;color:var(--muted)}
footer p{max-width:74ch}
footer a{color:var(--muted)}
.crumbs{font-size:.86rem;color:var(--muted);padding:14px 0 0}
.crumbs a{color:var(--muted);text-decoration:none}
.crumbs a:hover{color:var(--ink)}
.crumbs span{margin:0 7px;color:#a9b0ad}
.card-page{padding:14px 0 0}
.card-page h1{font-size:clamp(2rem,4.6vw,3.4rem);margin:8px 0 14px;max-width:24ch}
.card-page .stage{max-width:920px}
.facts{margin:18px 0 0;font-size:.95rem;color:var(--muted)}
.facts strong{color:var(--ink)}
@media (max-width:640px){
  .tool{padding-top:18px}
  .roster{max-height:none}
  .table.three th:nth-child(2),.table.three td:nth-child(2){display:none}
  .actions .btn{width:100%;text-align:center}
  .actions .btn.ghost{width:auto}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""

ATTRIBUTION_JS = """
(function(){
  var KEY='ie_attr', keep={}, p=new URLSearchParams(location.search);
  ['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'].forEach(function(k){
    if(p.get(k)) keep[k]=p.get(k);
  });
  try{
    var old=JSON.parse(localStorage.getItem(KEY)||'{}');
    Object.keys(old).forEach(function(k){ if(!keep[k]) keep[k]=old[k]; });
    if(Object.keys(keep).length) localStorage.setItem(KEY,JSON.stringify(keep));
  }catch(e){}
  function tag(){
    var q=new URLSearchParams(), have={};
    try{have=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
    Object.keys(have).forEach(function(k){ q.set(k,have[k]); });
    document.querySelectorAll('a[data-listing]').forEach(function(a){
      if(a.dataset.tagged) return;
      a.dataset.tagged='1';
      var u=new URL(a.href);
      q.forEach(function(v,k){ if(!u.searchParams.has(k)) u.searchParams.set(k,v); });
      a.href=u.toString();
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',tag); else tag();
})();
"""

PICKER_JS = """
(function(){
  var list=document.getElementById('roster'), preview=document.getElementById('preview'),
      dl=document.getElementById('download'), page=document.getElementById('open-page'),
      live=document.getElementById('live'), copy=document.getElementById('copy'),
      search=document.getElementById('search'), bar=document.getElementById('status'),
      links=list?list.querySelectorAll('a'):[], cards={}, current=null, platform='all';

  function esc(v){return String(v).replace(/[&<>"]/g,function(m){return({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'})[m]})}
  function setCurrent(key,announce){
    if(!preview||!cards[key]) return;
    var c=cards[key]; current=c;
    preview.src=c.png; preview.alt=c.alt;
    if(dl){dl.href=c.png;dl.setAttribute('download',c.platform+'-'+c.handle+'-stat-card.png')}
    if(page){page.href=c.url}
    if(live){live.href=c.listing}
    Array.prototype.forEach.call(links,function(a){a.setAttribute('aria-current',a.getAttribute('data-key')===key?'true':'false')});
    if(announce&&bar){bar.textContent=c.name+', '+c.headline+' '+c.unit+'. Card ready.'}
    try{history.replaceState(null,'','?'+c.query)}catch(e){}
  }
  function filter(){
    var q=(search&&search.value||'').trim().toLowerCase(), shown=0;
    Array.prototype.forEach.call(links,function(a){
      var c=cards[a.getAttribute('data-key')]||{};
      var text=((c.name||'')+' '+(c.handle||'')+' '+(c.platform||'')).toLowerCase();
      var ok=(platform==='all'||a.getAttribute('data-platform')===platform)&&(!q||text.indexOf(q)>-1);
      a.parentNode.hidden=!ok; if(ok) shown++;
    });
    if(bar) bar.textContent=shown+' of '+links.length+' cards shown';
  }
  function load(){
    fetch('cards.json').then(function(r){return r.json()}).then(function(rows){
      rows.forEach(function(c){cards[c.key]=c});
      var want=new URLSearchParams(location.search).get('c');
      var pick=want&&cards[want]?want:(cards['youtube/mrbeast']?'youtube/mrbeast':rows[0]&&rows[0].key);
      if(pick) setCurrent(pick,false);
    }).catch(function(){ if(bar) bar.textContent='Pick a card from the list; each one has its own page.' });
  }
  Array.prototype.forEach.call(links,function(a){
    a.addEventListener('click',function(e){
      var c=cards[a.getAttribute('data-key')];
      if(!c||e.metaKey||e.ctrlKey||e.shiftKey||e.button!==0) return;
      e.preventDefault(); setCurrent(c.key,true);
      if(preview&&preview.scrollIntoView) preview.scrollIntoView({block:'nearest',behavior:'auto'});
    });
  });
  document.querySelectorAll('[data-platform]').forEach(function(btn){
    btn.addEventListener('click',function(){
      platform=btn.getAttribute('data-platform');
      document.querySelectorAll('[data-platform]').forEach(function(o){o.setAttribute('aria-pressed',o===btn?'true':'false')});
      filter();
    });
  });
  if(search) search.addEventListener('input',filter);
  if(copy) copy.addEventListener('click',function(){
    if(!current) return;
    var text=current.name+' ('+current.headline+' '+current.unit+'): '+(current.share||location.origin+current.url);
    copy.textContent='Copying link';
    function reset(){copy.textContent='Copy card link'}
    function fallback(){copy.textContent='Select and copy';window.prompt('Copy the card link',text);setTimeout(reset,1800)}
    if(navigator.clipboard&&navigator.clipboard.writeText){
      navigator.clipboard.writeText(text).then(function(){copy.textContent='Link copied';setTimeout(reset,1800)},fallback);
    }else{fallback()}
  });
  load();
})();
"""


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def compact(n: int) -> str:
    for unit, size in (("B", 1_000_000_000), ("M", 1_000_000), ("K", 1_000)):
        if abs(n) >= size:
            value = n / size
            text = f"{value:.1f}".rstrip("0").rstrip(".")
            return f"{text}{unit}"
    return f"{n:,}"


def signed(n: int) -> str:
    return f"+{n:,}" if n > 0 else f"{n:,}"


def day(iso: str) -> str:
    return iso[:10]


def nice_date(iso: str) -> str:
    try:
        return datetime.strptime(iso[:10], "%Y-%m-%d").strftime("%d %b %Y").lstrip("0")
    except ValueError:
        return iso[:10]


def point_list(channel: dict) -> list[dict]:
    return sorted(channel.get("history") or [], key=lambda r: r["date"])


def window_days(points: list[dict]) -> int:
    if len(points) < 2:
        return 0
    return (datetime.strptime(points[-1]["date"], "%Y-%m-%d")
            - datetime.strptime(points[0]["date"], "%Y-%m-%d")).days


def change_over(points: list[dict]) -> int | None:
    if len(points) < 2:
        return None
    return points[-1]["value"] - points[0]["value"]


def daily_deltas(points: list[dict]) -> list[int]:
    return [b["value"] - a["value"] for a, b in zip(points, points[1:])]


def trend_series(channel: dict) -> tuple[list[int], str]:
    """The daily readings the card charts: views on YouTube, the audience count elsewhere."""
    points = point_list(channel)
    key = "views" if channel["platform"] == "youtube" else "value"
    rows = [p[key] for p in points if p.get(key)]
    if len(rows) < 3 and channel["platform"] == "youtube":
        rows = [p["value"] for p in points if p.get("value")]
        return rows, PLATFORM[channel["platform"]]["unit"]
    return rows, ("views" if key == "views" else PLATFORM[channel["platform"]]["unit"])


def rank_text(channel: dict) -> tuple[str | None, str | None]:
    platform = channel["platform"]
    if platform == "youtube" and channel.get("category_rank"):
        kind = CHANNEL_TYPE.get((channel.get("channel_type") or "").lower(), (channel.get("channel_type") or "").capitalize())
        return f"#{channel['category_rank']}", f"in {kind}" if kind else "in its category"
    if channel.get("audience_rank"):
        return f"#{channel['audience_rank']}", f"on {PLATFORM[platform]['name']}"
    return None, None


def metrics(channel: dict) -> list[tuple[str, str]]:
    platform = channel["platform"]
    points = point_list(channel)
    out: list[tuple[str, str]] = []
    week = change_over(points)
    if platform == "youtube":
        if channel.get("views"):
            out.append((compact(channel["views"]), "total views"))
        if week is not None:
            out.append((signed(week), f"{PLATFORM[platform]['unit']} in {window_days(points)} days"))
        rank, label = rank_text(channel)
        if rank:
            out.append((rank, label))
    else:
        if week is not None:
            out.append((signed(week), f"{PLATFORM[platform]['unit']} in {window_days(points)} days"))
        rank, label = rank_text(channel)
        if rank:
            out.append((rank, label))
        if channel.get("grade"):
            out.append((channel["grade"], "SocialBlade grade"))
    return out[:3]


def card_alt(channel: dict) -> str:
    short = {"total views": "views", "SocialBlade grade": "grade"}
    numbers = [f"{channel['value']:,}", *[f"{value} {short.get(label) or re.sub(r'^(subscribers|followers) in ', 'in ', label)}"
                                          for value, label in metrics(channel)]]
    tail = (f"{numbers[0]} {PLATFORM[channel['platform']]['unit']}" if len(numbers) == 1
            else f"{numbers[0]} {PLATFORM[channel['platform']]['unit']}, " + ", ".join(numbers[1:]))
    for lead in (f"{channel['display_name']} (@{channel['handle']}) on {PLATFORM[channel['platform']]['name']}",
                 f"{channel['display_name']} on {PLATFORM[channel['platform']]['name']}"):
        alt = f"{lead}, {tail}"
        if len(alt) <= 125:
            return alt
    return alt


def font_display(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "Anton-Regular.ttf"), size)


def font_sans(size: int, weight: int = 500) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / "PublicSans[wght].ttf"), size)
    f.set_variation_by_axes([weight])
    return f


def fit(font_fn, text: str, width: int, size: int, floor: int = 18) -> tuple[ImageFont.FreeTypeFont, int]:
    while size > floor:
        f = font_fn(size)
        if f.getlength(text) <= width:
            return f, size
        size -= 2
    return font_fn(floor), floor


def render_card(channel: dict) -> Image.Image:
    img = Image.new("RGB", (CARD_W, CARD_H), INK)
    d = ImageDraw.Draw(img)
    pad, right = 56, CARD_W - 56
    platform = PLATFORM[channel["platform"]]

    def put(x, y, text, font, fill, anchor="lt"):
        d.text((x, y), text, font=font, fill=fill, anchor=anchor)
        box = d.textbbox((x, y), text, font=font, anchor=anchor)
        return box[3] - box[1]

    top = font_sans(23, 600)
    put(pad, 36, platform["name"], top, MUTED)
    small = font_sans(19, 500)
    put(right, 38, f"checked {nice_date(channel['fetched_at'])}", small, MUTED, "rt")

    name_font, _ = fit(font_display, channel["display_name"], right - pad, 64, 32)
    name_h = put(pad, 78, channel["display_name"], name_font, PAPER)
    put(pad, 78 + name_h + 5, "@" + channel["handle"], font_sans(25, 600), MUTED)

    big = f"{channel['value']:,}"
    big_font, _ = fit(font_display, big, right - pad, 156, 64)
    big_h = put(pad, 198, big, big_font, PAPER)
    put(pad, 198 + big_h - 2, platform["unit"], font_sans(26, 500), MUTED)

    row = metrics(channel)
    metrics_top = 402
    col = (right - pad) // max(len(row), 1)
    for i, (value, label) in enumerate(row):
        x = pad + i * col
        value_font, _ = fit(font_display, value, col - 16, 42, 24)
        put(x, metrics_top, value, value_font, PAPER)
        put(x, metrics_top + 44, label, font_sans(20, 500), MUTED)

    values, unit = trend_series(channel)
    if len(values) >= 2:
        left, right_x = pad, right
        top_y, bottom_y = 508, 584
        low, high = min(values), max(values)
        span = (high - low) or 1
        step = (right_x - left) / (len(values) - 1)

        def at(i: int) -> tuple[float, float]:
            x = left + i * step
            y = bottom_y - 4 - (values[i] - low) / span * (bottom_y - top_y - 8)
            return x, y

        area, line = [(left, bottom_y)], []
        for i in range(len(values)):
            x, y = at(i)
            if i:
                area.append((x, area[-1][1]))
            area.append((x, y))
            line.append((x, y))
        area.append((line[-1][0], bottom_y))
        d.polygon(area, fill=(30, 27, 20))
        for i in range(len(line) - 1):
            d.line([line[i], line[i + 1]], fill=ACCENT, width=3)
            if line[i + 1][1] != line[i][1]:
                d.line([(line[i + 1][0], line[i][1]), line[i + 1]], fill=ACCENT, width=3)
        ex, ey = line[-1]
        d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=PAPER)
        put(pad, 480, f"{unit}, {len(values)} daily readings", small, MUTED)
        put(right, 480, f"{signed(values[-1] - values[0]) if values[-1] - values[0] < 0 else '+' + compact(values[-1] - values[0])} in {len(values)} days", small, ACCENT, "rt")
    else:
        put(pad, 484, "SocialBlade publishes no daily history for Instagram profiles.", small, MUTED)
        put(pad, 508, "The card carries the numbers without a trend line.", small, MUTED)

    put(pad, 602, "source SocialBlade", font_sans(19, 500), DIM)
    put(right, 602, "socialblade-creator-stats.mcpize.run", font_sans(19, 600), MUTED, "rt")
    return img


def render_og() -> Image.Image:
    img = Image.new("RGB", (CARD_W, CARD_H), INK)
    d = ImageDraw.Draw(img)
    pad = 56

    def put(x, y, text, font, fill):
        d.text((x, y), text, font=font, fill=fill, anchor="lt")
        box = d.textbbox((x, y), text, font=font, anchor="lt")
        return box[3] - box[1]

    put(pad, 56, "SocialBlade creator stats", font_sans(24, 600), MUTED)
    y = 116
    y += put(pad, y, "Channel", font_display(150), PAPER) - 6
    y += put(pad, y, "stat cards", font_display(150), PAPER) + 26
    put(pad, y, "Subscribers, total views, the change across two weeks and rank.", font_sans(30, 500), PAPER)
    put(pad, y + 44, "Free, no login. Numbers read from the public SocialBlade profiles.", font_sans(24, 500), MUTED)
    put(pad, 578, "benthepythondev00.github.io/stat-card", font_sans(24, 600), ACCENT)
    return img


def head(title: str, description: str, canonical: str, schema: dict, og_image: str, robots: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta name="robots" content="{robots}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="benthepythondev">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:image" content="{esc(og_image)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{esc(og_image)}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preload" href="/stat-card/fonts/Anton-Regular.ttf" as="font" type="font/ttf" crossorigin>
<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
<script type="application/ld+json">
{json.dumps(schema, indent=1, ensure_ascii=False)}
</script>
<style>{CSS}</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
"""


def top_nav(up: str = "") -> str:
    return f"""<div class="wrap top">
  <a href="{up}index.html">benthepythondev</a>
  <nav>
    <a href="{up}socialblade-mcp.html">SocialBlade MCP</a>
    <a href="{LISTING_CTA}" target="_blank" rel="noopener" data-qa-skip data-listing>Store listing</a>
  </nav>
</div>
"""


def footer(snapshot: str, extra: str = "") -> str:
    return f"""<div class="wrap"><footer>
  <p>Numbers are read from the public SocialBlade profile pages through the open-source
  <a href="{ACTOR}" target="_blank" rel="noopener" data-qa-skip>socialblade-scraper Actor</a> and saved on
  {esc(nice_date(snapshot))}. SocialBlade can revise a figure after that; the card shows what the page said when it was read.
  This tool is not affiliated with SocialBlade, YouTube, TikTok, Twitch, Instagram or any creator named here.</p>
  <p>Typefaces: Anton and Public Sans, SIL Open Font License. Cards are free to post; keep the numbers as printed.</p>{extra}
</footer></div>
<script>{ATTRIBUTION_JS}</script>
</body>
</html>
"""


STAMP = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slug(channel: dict) -> str:
    return f"{channel['platform']}/{re.sub(r'[^a-z0-9.-]+', '-', channel['handle'].lower())}"


def channel_url(channel: dict) -> str:
    """Root-relative so the links work on the live host and on the local test server."""
    return f"/stat-card/{slug(channel)}/"


def channel_canonical(channel: dict) -> str:
    return f"{SITE}{channel_url(channel)}"


def card_record(channel: dict) -> dict:
    rank, rank_label = rank_text(channel)
    return {
        "key": f"{channel['platform']}/{channel['handle']}",
        "platform": channel["platform"],
        "handle": channel["handle"],
        "name": channel["display_name"],
        "headline": compact(channel["value"]),
        "unit": PLATFORM[channel["platform"]]["unit"],
        "rank": f"{rank} {rank_label}" if rank else "",
        "url": channel_url(channel),
        "share": channel_canonical(channel),
        "png": f"{slug(channel)}/card.png",
        "listing": LISTING_CTA,
        "query": f"c={channel['platform']}/{channel['handle'].lower()}",
        "alt": card_alt(channel),
    }


def hub_page(channels: list[dict]) -> str:
    records = [card_record(c) for c in channels]
    first = next((c for c in channels if c["platform"] == "youtube" and c["handle"] == "mrbeast"), channels[0])
    first_record = card_record(first)
    counts = {p: sum(1 for c in channels if c["platform"] == p) for p in PLATFORM}
    rows = "\n".join(
        f'<li><a href="{esc(c["url"])}" data-key="{esc(c["key"])}" data-platform="{c["platform"]}"'
        f'{"" if c["key"] != first_record["key"] else " aria-current=\"true\""}>'
        f'<span class="who">{esc(c["name"])}<small>{esc(c["handle"])}</small></span>'
        f'<span class="num">{esc(c["headline"])}</span></a></li>'
        for c in records)
    index_list = "\n".join(
        f'<li><a href="{esc(channel_url(c))}">{esc(c["display_name"])}, {c['value']:,} {PLATFORM[c["platform"]]["unit"]}</a>'
        f' <span class="n">{esc(PLATFORM[c["platform"]]["name"])}</span></li>'
        for c in channels)
    top = max(channels, key=lambda c: c["value"])
    fresh = max(c["fetched_at"] for c in channels)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebApplication",
                "name": "Channel Stat Cards",
                "url": HUB_URL,
                "description": ("A free generator that turns a creator's public SocialBlade numbers into a 1200x630 "
                                "PNG card with subscribers or followers, total views, this week's change and rank."),
                "applicationCategory": "MultimediaApplication",
                "operatingSystem": "Any",
                "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                "featureList": ["One card per creator", "PNG download", "No login", "Numbers refreshed weekly"],
                "dateModified": day(fresh),
                "creator": {"@type": "Person", "name": "benthepythondev", "url": f"{SITE}/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "benthepythondev", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": "Channel stat cards", "item": HUB_URL},
                ],
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {"@type": "Question", "name": "What is a channel stat card?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "A channel stat card is a 1200 by 630 pixel image that puts one creator's public numbers in a "
                         "single block: subscribers or followers, total views where SocialBlade publishes them, the "
                         "change across the 15-day history window and the creator's SocialBlade rank and grade. The cards on this "
                         "page are generated from a weekly snapshot of SocialBlade's public profile pages.")}},
                    {"@type": "Question", "name": "Is this SocialBlade?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "No. It reads the same public profile pages a logged-out visitor sees, through an Apify Actor, "
                         "and prints the numbers unchanged. It is not affiliated with SocialBlade and does not use the "
                         "Social Blade Business API.")}},
                    {"@type": "Question", "name": "Why does a card cover two weeks and not a month?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "SocialBlade shows about 15 days of daily history to a logged-out visitor, which is enough for a "
                         "fourteen-day change and a fourteen-step trend, not for a month. The SocialBlade MCP returns the 7, 30 "
                         "and 90-day gains where they exist, and the longer windows fill in as history is kept, for example "
                         "by running the Actor weekly with trackHistory on.")}},
                    {"@type": "Question", "name": "Can I use the card in a video, a newsletter or a post?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "Yes. The PNG is free to download and post. Leave the numbers and the source line as printed, and "
                         "do not imply that the creator or SocialBlade endorses anything.")}},
                    {"@type": "Question", "name": "Can I get a card for a channel that is not in the list?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "The index holds the 29 creators people look up most across YouTube, TikTok, Twitch and Instagram. "
                         "For any other channel, the SocialBlade MCP server returns the same fields inside Claude, Cursor or "
                         "ChatGPT on a free plan of 100 calls a month.")}},
                ],
            },
        ],
    }
    return head(
        "Channel stat cards: free subscriber count cards for creators",
        ("Pick a creator and download a 1200x630 card with their subscribers or followers, lifetime views, "
         "the change over two weeks and rank. Free PNG, no login."),
        HUB_URL, schema, f"{HUB_URL}og.png", "index,follow,max-image-preview:large",
    ) + top_nav("../") + f"""
<div class="wrap">
<main id="main">
<header class="hero">
  <h1>Channel stat cards</h1>
  <p class="lede">Pick a creator and take a 1200 by 630 card with their subscribers or followers, total views,
  the change across the last two weeks and their SocialBlade rank. Free, no login, and every card is a real
  PNG you can post.</p>
</header>

<div class="tool">
  <div class="stage">
    <img id="preview" src="{esc(first_record['png'])}" width="1200" height="630" fetchpriority="high" alt="{esc(first_record['alt'])}">
    <div class="actions">
      <a class="btn" id="download" href="{esc(first_record['png'])}" download="{esc(first_record['platform'] + '-' + first_record['handle'] + '-stat-card.png')}" data-qa-skip>Download PNG</a>
      <button class="btn ghost" id="copy" type="button">Copy card link</button>
      <a class="btn ghost" id="open-page" href="{esc(first_record['url'])}">Card page</a>
    </div>
    <p class="hint">1200 x 630, sRGB PNG, no watermark. The numbers come from SocialBlade's public profile pages,
    read {esc(nice_date(fresh))}. Every card links back to the
    <a id="live" href="{LISTING_CTA}" target="_blank" rel="noopener" data-qa-skip data-listing>SocialBlade MCP listing</a>,
    which returns the same fields live in Claude, Cursor or ChatGPT.</p>
    <p class="hint" id="status" role="status" aria-live="polite">29 cards in the index.</p>
  </div>

  <div class="picker">
    <div class="filters" role="group" aria-label="Filter by platform">
      <button class="chip" type="button" data-platform="all" aria-pressed="true">All {len(channels)}</button>
      <button class="chip" type="button" data-platform="youtube" aria-pressed="false">YouTube {counts['youtube']}</button>
      <button class="chip" type="button" data-platform="tiktok" aria-pressed="false">TikTok {counts['tiktok']}</button>
      <button class="chip" type="button" data-platform="twitch" aria-pressed="false">Twitch {counts['twitch']}</button>
      <button class="chip" type="button" data-platform="instagram" aria-pressed="false">Instagram {counts['instagram']}</button>
    </div>
    <label class="visually-hidden" for="search" style="position:absolute;left:-9999px">Search a creator</label>
    <input class="search" id="search" type="search" placeholder="Search a name or handle" autocomplete="off">
    <ul class="roster" id="roster">
{rows}
    </ul>
  </div>
</div>

<section class="prose">
  <h2>What is on a card</h2>
  <p>A card carries one audience number, the lifetime views where SocialBlade publishes them, the change across
  the history window, a rank and a grade. Nothing is estimated and nothing is modelled: every figure is copied
  from the creator's public SocialBlade profile on the day the snapshot was taken.</p>
  <dl class="anatomy">
    <div><dt>Audience</dt><dd>Subscribers on YouTube, followers on TikTok, Twitch and Instagram, printed in
    full with thousands separators.</dd></div>
    <div><dt>Lifetime views</dt><dd>The total view count SocialBlade publishes for YouTube channels. TikTok,
    Twitch and Instagram profiles do not show one, so those cards carry rank and grade instead.</dd></div>
    <div><dt>The change</dt><dd>The audience count on the last day of the window minus the count on the first
    day. It is a real difference between two published days, not a projection.</dd></div>
    <div><dt>Rank and grade</dt><dd>The channel's SocialBlade category rank on YouTube, its platform audience
    rank elsewhere, and the letter grade SocialBlade assigns.</dd></div>
    <div><dt>The trend line</dt><dd>Fifteen daily readings drawn as a step line: lifetime views for YouTube,
    the follower count for TikTok and Twitch. A flat fortnight looks flat, and a jump looks like a jump.</dd></div>
    <div><dt>Provenance</dt><dd>Each card prints the check date and the listing URL, so a screenshot always
    says where the numbers came from and where the live ones are.</dd></div>
  </dl>
</section>

<section class="prose">
  <h2>How to make a card</h2>
  <ol class="steps">
    <li>Pick a creator from the list, or filter by YouTube, TikTok, Twitch or Instagram.</li>
    <li>Check the card against the numbers printed on the card's own page.</li>
    <li>Download the PNG and post it. The card already carries the check date and the source line.</li>
  </ol>
</section>

<section class="prose">
  <h2>Where the numbers come from</h2>
  <p>The snapshot is read through the <a href="{ACTOR}" target="_blank" rel="noopener" data-qa-skip>SocialBlade
  scraper on Apify</a>, which opens the same profile page a logged-out visitor sees. It keeps the audience count,
  the lifetime views, the video count, the SocialBlade grade and ranks, and about fifteen days of daily rows.
  The build then renders the card and this page from that file, so the image, the table and the page copy always
  agree.</p>
  <table class="table three">
    <thead><tr><th>On the card</th><th>Field</th><th class="num">Example from this snapshot</th></tr></thead>
    <tbody>
      <tr><td>Audience</td><td>subscribers or followers</td><td class="num">{esc(f"{top['value']:,}")}</td></tr>
      <tr><td>Lifetime views</td><td>total views, YouTube only</td><td class="num">{esc(compact(next((c['views'] for c in channels if c.get('views')), 0)))}</td></tr>
      <tr><td>The change</td><td>last daily row minus the first daily row</td><td class="num">{esc(next((signed(change_over(point_list(c))) for c in channels if change_over(point_list(c))), "0"))}</td></tr>
      <tr><td>Rank</td><td>category rank (YouTube) or audience rank</td><td class="num">{esc(next((rank_text(c)[0] for c in channels if rank_text(c)[0]), "#1"))}</td></tr>
      <tr><td>Grade</td><td>SocialBlade letter grade</td><td class="num">{esc(next((c['grade'] for c in channels if c.get('grade')), "A"))}</td></tr>
    </tbody>
  </table>
</section>

<section class="prose">
  <h2>Why the card covers two weeks, not a month</h2>
  <p>SocialBlade shows roughly fifteen days of daily history to a visitor who is not logged in, and that is the
  source this tool reads. Fifteen daily readings give a fourteen-day change and a fourteen-step trend, and not
  enough for a month. A card that printed a 30-day number would have to invent it.</p>
  <p>If you need the longer windows, the <a href="../socialblade-mcp.html">SocialBlade creator stats MCP server</a> returns the
  7, 30 and 90-day gains where they exist, plus the daily rows, inside Claude, Cursor or ChatGPT. The longer
  windows fill in as history is kept, for example by running the Actor on a weekly schedule with trackHistory on.
  The free plan is 100 calls a month.</p>
</section>

<section class="faq prose">
  <h2>Questions</h2>
  <details><summary>What is a channel stat card?</summary>
  <p>A 1200 by 630 image with one creator's public numbers: subscribers or followers, lifetime views where
  SocialBlade publishes them, the change across the window, rank and grade. It is built to be posted as-is, so a
  screenshot needs no caption to make sense.</p></details>
  <details><summary>Is this SocialBlade?</summary>
  <p>No. This page reads the public profile pages SocialBlade serves to logged-out visitors and prints the
  numbers unchanged. It is not affiliated with SocialBlade and does not use the Social Blade Business API.</p></details>
  <details><summary>Do the cards update?</summary>
  <p>The snapshot is refreshed weekly, so the card you download shows the numbers as of the check date printed
  on it. A card downloaded today keeps today's numbers when the snapshot moves; download again for the new ones.</p></details>
  <details><summary>Can I use the card in a video, a newsletter or a post?</summary>
  <p>Yes, free. Keep the numbers and the source line as printed and do not suggest the creator or SocialBlade
  endorses anything. The typefaces are under the SIL Open Font License, so the image itself is fine to republish.</p></details>
  <details><summary>Can I get a card for a channel that is not in the list?</summary>
  <p>Not yet: the index holds the {len(channels)} creators people look up most, and a new one is a snapshot
  change, not a click. For any other channel, ask the <a href="../socialblade-mcp.html">SocialBlade MCP</a> for the same
  fields, then rebuild the card from those numbers.</p></details>
</section>

<section class="prose">
  <h2>All {len(channels)} cards</h2>
  <ul class="index">
{index_list}
  </ul>
</section>

<section class="cta">
  <h2>Want the numbers live, not a week old?</h2>
  <p>The SocialBlade MCP server answers subscriber counts, total views, grade, rank, daily history and 7, 30 and
  90-day gains for YouTube, TikTok, Instagram and Twitch. Free 100 calls a month, then $9 for 1,000. No SocialBlade
  login, no cookies.</p>
  <div class="actions">
    <a class="btn" href="{LISTING_CTA}" target="_blank" rel="noopener" data-qa-skip data-listing>Get the free key on MCPize</a>
    <a class="btn ghost" href="../socialblade-mcp.html">Read the tool contract</a>
  </div>
</section>
</main>
</div>
<script>{PICKER_JS}</script>
""" + footer(
        fresh,
        '\n  <p>Managing brand deals and rate cards? See the <a href="https://benthepythondev.gumroad.com/l/scekld" target="_blank" rel="noopener" data-qa-skip>Creator UGC Sponsorship &amp; Rate-Card Ops Pack</a> (n8n workflow template, 350-row dataset, Notion blueprint, and ROI calculator).</p>',
    )


def channel_page(channel: dict, shared: bool, channels: list[dict]) -> str:
    platform = PLATFORM[channel["platform"]]
    points = point_list(channel)
    week = change_over(points)
    rank, rank_label = rank_text(channel)
    url = channel_url(channel)
    canonical = channel_canonical(channel)
    png = f"{canonical}card.png"
    largest = max(channels, key=lambda c: c["value"])["value"]
    place = sorted(channels, key=lambda c: c["value"], reverse=True).index(channel) + 1
    facts = [
        ("Audience", f"{channel['value']:,} {platform['unit']}"),
        ("Total views", f"{channel['views']:,}" if channel.get("views") else "Not published for this platform"),
        ("Videos", f"{channel['videos']:,}" if channel.get("videos") else "Not published for this platform"),
        ("Change across the window", f"{signed(week)} in {window_days(points)} days" if week is not None else "No daily history for this platform"),
        ("Rank", f"{rank} {rank_label}" if rank else "Not published for this platform"),
        ("SocialBlade grade", channel.get("grade") or "Not published"),
        ("History window", f"{points[0]['date']} to {points[-1]['date']}" if points else "No daily history for this platform"),
        ("Checked", nice_date(channel["fetched_at"])),
    ]
    table = "\n".join(f'<tr><th scope="row">{esc(k)}</th><td class="num">{esc(v)}</td></tr>' for k, v in facts)
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "url": canonical, "name": f"{channel['display_name']} {platform['tag']}: {channel['value']:,}",
             "dateModified": day(channel["fetched_at"]), "isPartOf": {"@type": "WebSite", "url": f"{SITE}/"},
             "primaryImageOfPage": {"@type": "ImageObject", "url": png, "width": CARD_W, "height": CARD_H,
                                    "caption": card_alt(channel)}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "benthepythondev", "item": f"{SITE}/"},
                {"@type": "ListItem", "position": 2, "name": "Channel stat cards", "item": HUB_URL},
                {"@type": "ListItem", "position": 3, "name": channel["display_name"], "item": canonical}]},
        ],
    }
    robots = "index,follow,max-image-preview:large" if shared else "noindex,follow"
    up = "../../../"
    return head(
        f"{channel['display_name']} {platform['tag']}: {channel['value']:,}",
        (f"{channel['display_name']} ({channel['handle']}) has {channel['value']:,} {platform['unit']} on "
         f"{platform['name']}, checked {nice_date(channel['fetched_at'])}. Download the free 1200x630 stat card."),
        canonical, schema, png, robots,
    ) + top_nav(up) + f"""
<div class="wrap">
<p class="crumbs"><a href="{up}stat-card/">Channel stat cards</a><span>/</span>{esc(platform['name'])}<span>/</span>{esc(channel['handle'])}</p>
<main id="main" class="card-page">
  <h1>{esc(channel['display_name'])} {esc(platform['tag'])}: {channel['value']:,}</h1>
  <p class="lede">Checked {esc(nice_date(channel['fetched_at']))} on SocialBlade for @{esc(channel['handle'])}.
  This is one of {len(channels)} cards in the <a href="{up}stat-card/">free index</a>; number {place} by
  audience size.</p>
  <div class="stage">
    <img src="card.png" width="1200" height="630" alt="{esc(card_alt(channel))}">
  </div>
  <div class="actions">
    <a class="btn" href="card.png" download="{esc(channel['platform'] + '-' + channel['handle'] + '-stat-card.png')}" data-qa-skip>Download PNG</a>
    <a class="btn ghost" href="{up}stat-card/" >All cards</a>
    <a class="btn ghost" href="{LISTING_CTA}" target="_blank" rel="noopener" data-qa-skip data-listing>Live numbers in your AI assistant</a>
  </div>
  <p class="hint">Every card links back to the <a href="{LISTING_CTA}" target="_blank" rel="noopener" data-qa-skip data-listing>SocialBlade MCP listing</a>,
  which returns the same fields live, with 7, 30 and 90-day gains, inside Claude, Cursor or ChatGPT.</p>
  <table class="table">
    <tbody>
{table}
    </tbody>
  </table>
  <p class="hint">{esc(comparison(channel, channels, largest))}</p>
</main>
</div>
""" + footer(channel["fetched_at"])


def comparison(channel: dict, channels: list[dict], largest: int) -> str:
    share = channel["value"] / largest if largest else 0
    if share >= 0.999:
        return ("This is the largest audience in the index, so the card doubles as the ceiling for the other "
                f"{len(channels) - 1} creators here.")
    text = (f"That is {share * 100:.1f}% of the largest audience in the index "
            f"({largest:,} {PLATFORM[max(channels, key=lambda c: c['value'])['platform']]['unit']}).")
    points = point_list(channel)
    deltas = daily_deltas(points)
    if deltas and max(deltas) > 0:
        best = max(range(len(deltas)), key=lambda i: deltas[i])
        text += (f" Its biggest single day in the window was {points[best]['date']}, "
                 f"{signed(deltas[best])}.")
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="render in memory and report, write nothing")
    parser.add_argument("--only", help="rebuild one card, e.g. youtube/mrbeast")
    parser.add_argument("--no-png", action="store_true", help="skip image rendering")
    args = parser.parse_args()

    if not DATA.is_file():
        raise SystemExit(f"missing {DATA.relative_to(ROOT)}: run scripts/fetch_stat_card_channels.py first")
    payload = json.loads(DATA.read_text(encoding="utf-8"))
    channels = sorted(payload["channels"], key=lambda c: (-c["value"], c["platform"]))
    shared = set((json.loads(SHARED.read_text(encoding="utf-8")).get("shared") if SHARED.is_file() else []) or [])

    written = []
    if args.dry_run:
        for channel in channels:
            img = render_card(channel)
            written.append((f"{slug(channel)}/card.png", img.size, len(img.tobytes())))
        print(f"dry run: {len(channels)} cards, hub and {len(channels)} pages; nothing written")
        for name, size, raw in written[:3]:
            print(f"  {name}: {size[0]}x{size[1]}, {raw // 1024} KB raw")
        print(f"  largest audience: {max(c['value'] for c in channels):,}")
        print(f"  noindex pages: {sum(1 for c in channels if f'{c['platform']}/{c['handle']}' not in shared)}")
        return 0

    OUT.mkdir(exist_ok=True)
    (OUT / "og.png").parent.mkdir(parents=True, exist_ok=True)
    if not args.no_png:
        render_og().save(OUT / "og.png", optimize=True)
        for channel in channels:
            if args.only and args.only != f"{channel['platform']}/{channel['handle']}":
                continue
            folder = OUT / slug(channel)
            folder.mkdir(parents=True, exist_ok=True)
            render_card(channel).save(folder / "card.png", optimize=True)

    if args.only and args.only != "hub":
        target = next((c for c in channels if f"{c['platform']}/{c['handle']}" == args.only), None)
        if not target:
            raise SystemExit(f"no channel {args.only}")
        folder = OUT / slug(target)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(
            channel_page(target, f"{target['platform']}/{target['handle']}" in shared, channels), encoding="utf-8")
        print(f"wrote {folder.relative_to(ROOT)}/index.html")
        return 0

    (OUT / "index.html").write_text(hub_page(channels), encoding="utf-8")
    (OUT / "cards.json").write_text(json.dumps([card_record(c) for c in channels], indent=1) + "\n", encoding="utf-8")
    for channel in channels:
        folder = OUT / slug(channel)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "index.html").write_text(
            channel_page(channel, f"{channel['platform']}/{channel['handle']}" in shared, channels), encoding="utf-8")
    print(f"wrote stat-card/index.html, cards.json, {len(channels)} card pages and cards")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
