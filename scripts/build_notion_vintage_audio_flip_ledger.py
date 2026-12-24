#!/usr/bin/env python3
"""Build the free Notion template kit and public preview page for the
Vintage Audio Flip Ledger & Parts-Bin Cost Sheet (Gumroad /l/hhxapg, $9).

Outputs:
  products/vintage-audio-flip-ledger/notion/template/*
  products/vintage-audio-flip-ledger/notion/{listing.json,status.json,README.md,notion-template.zip}
  notion-templates/vintage-audio-flip-ledger/*

Usage:
  python3 scripts/build_notion_vintage_audio_flip_ledger.py --dry-run
  python3 scripts/build_notion_vintage_audio_flip_ledger.py --write
  python3 scripts/build_notion_vintage_audio_flip_ledger.py --check
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import html
import io
import json
import re
import zipfile
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "vintage-audio-flip-ledger"
PRODUCT_DIR = ROOT / "products" / SLUG
NOTION_DIR = PRODUCT_DIR / "notion"
PUBLIC_DIR = ROOT / "notion-templates" / SLUG
SOURCE_USPS = NOTION_DIR / "source" / "usps-2026-retail-rates.json"

ENGINE_PRODUCT_ID = "prd_f94af6e4bf774a09"
GUMROAD_URL = "https://benthepythondev.gumroad.com/l/hhxapg"
GUMROAD_PERMALINK = "hhxapg"
CANONICAL = f"https://benthepythondev00.github.io/notion-templates/{SLUG}/"
TODAY = "2026-12-24"
GTM_ID = "GTM-PQG7BMFT"
PACK_NAME = "Vintage Audio Flip Ledger & Parts-Bin Cost Sheet"
TEMPLATE_NAME = "Vintage Audio Flip Ledger & Parts-Bin Cost Sheet"
XLSX_BYTES = 20832
XLSX_SHA256 = "e2e00a04eb2a3f255f6bcec052a1448c03e74a5f1fb99fd9d6c28f7700e81bcd"
PACK_PRICE_USD = 9
SAMPLE_ROWS = 25

TITLE = "Free Notion Vintage Audio Flip Ledger & Parts-Bin Template"
META_DESC = (
    "Free Notion template for vintage audio flips: 25-row flip ledger, max-buy formulas, "
    "parts-bin cost sheet, inspection checklist and a read-only AI agent brief."
)

DIRECT_ANSWER = (
    "This is a free Notion workspace template for people who buy, repair and resell vintage "
    "receivers, integrated amps and tube guitar amps. It mirrors the $9 Vintage Audio Flip Ledger "
    "& Parts-Bin Cost Sheet on Gumroad. The kit contains a Flip Ledger database with 25 synthetic "
    "sample rows and five live formulas: Expected max buy, Worst-case max buy, Net profit, "
    "Effective $/hr and Verdict. Expected max buy subtracts fees, shipping and packing, parts, "
    "bench time at your bench rate, and target profit from resale plus shipping collected. "
    "Worst-case max buy also subtracts the hidden-fault reserve. The verdict is BUY at or below "
    "worst-case, NEGOTIATE at or below expected, WALK AWAY above expected, and DEAL-BREAKER when "
    "the structural flag is checked. It also ships a Parts-Bin Cost database, a 12-point "
    "inspection checklist, hidden-fault reserves, channel fees, USPS 2026 rate tables and a "
    "read-only Custom Agent brief. Sample rows are synthetic and figures are dated estimating presets."
)

EXPECTED_FORMULA = (
    'round(prop("Resale target") + prop("Shipping collected") - prop("Marketplace fees") - '
    'prop("Shipping + packing") - prop("Parts cost") - prop("Bench hours") * prop("Bench rate") - '
    'prop("Target profit"), 2)'
)
WORST_FORMULA = 'round(prop("Expected max buy") - prop("Hidden-fault reserve"), 2)'
NET_FORMULA = (
    'if(empty(prop("Actual sale price")), 0, round(prop("Actual sale price") + '
    'prop("Shipping collected") - prop("Actual paid") - prop("Marketplace fees") - '
    'prop("Shipping + packing") - prop("Parts cost"), 2))'
)
HOURLY_FORMULA = (
    'if(and(!empty(prop("Actual sale price")), prop("Bench hours") > 0), '
    'round(prop("Net profit") / prop("Bench hours"), 2), 0)'
)
VERDICT_FORMULA = (
    'if(prop("Deal-breaker?"), "DEAL-BREAKER", if(prop("Asking price") <= '
    'prop("Worst-case max buy"), "BUY", if(prop("Asking price") <= prop("Expected max buy"), '
    '"NEGOTIATE", "WALK AWAY")))'
)
STOCK_VALUE_FORMULA = 'round(prop("Parts-bin $") * prop("Qty on hand"), 2)'
APPLIED_RESERVE_FORMULA = 'if(prop("Use?"), prop("Your reserve $"), 0)'

TAGS = [
    "vintage audio",
    "flip ledger",
    "guitar amp",
    "amplifier repair",
    "parts inventory",
    "resale calculator",
    "Notion template",
]

FLIP_PROPERTIES = [
    ("Date", "Date", "Purchase or inspection date."),
    ("Unit / model", "Title", "Short unit description, for example 'Stereo receiver, 55 wpc, walnut case'."),
    ("Serial", "Text", "Serial or inventory tag. Leave blank until you inspect the unit."),
    ("Source", "Select", "Local listing, estate sale, auction lot, marketplace listing or trade-in."),
    ("Condition", "Text", "Observed condition before you pay."),
    ("Asking price", "Number", "Seller's asking price in USD."),
    ("Resale target", "Number", "Expected resale price before shipping and fees."),
    ("Shipping collected", "Number", "Shipping charged to the buyer."),
    ("Channel", "Select", "Reverb, eBay, eBay Guitars & Basses or Local cash."),
    ("Marketplace fees", "Number", "Selling and processing fees from Channel Fees."),
    ("Shipping + packing", "Number", "Postage, box, padding and insurance at your cost."),
    ("Parts cost", "Number", "Parts used or budgeted for this unit."),
    ("Bench hours", "Number", "Estimated or actual hours on the bench."),
    ("Bench rate", "Number", "Dollar value per bench hour used in max-buy math."),
    ("Hidden-fault reserve", "Number", "Extra planning reserve for faults found after purchase."),
    ("Target profit", "Number", "Minimum cash profit you want after fees, shipping and parts."),
    ("Expected max buy", "Formula", "Ceiling using expected parts and bench time."),
    ("Worst-case max buy", "Formula", "Expected max buy minus hidden-fault reserve."),
    ("Actual paid", "Number", "What you actually paid, once bought."),
    ("Actual sale price", "Number", "Item sale price once sold. Leave blank while unsold."),
    ("Net profit", "Formula", "Sale price plus shipping collected minus paid, fees, shipping and parts."),
    ("Effective $/hr", "Formula", "Net profit divided by bench hours once sold."),
    ("Verdict", "Formula", "BUY, NEGOTIATE, WALK AWAY or DEAL-BREAKER."),
    ("Deal-breaker?", "Checkbox", "Checked when any structural inspection deal-breaker is present."),
    ("Notes", "Text", "Test notes, offer ceiling or follow-up action."),
]

PARTS_PROPERTIES = [
    ("Parts preset", "Title", "Preset name, editable."),
    ("Retail $", "Number", "Retail price per item or kit."),
    ("Parts-bin $", "Number", "Your cost per item or kit."),
    ("Qty on hand", "Number", "Current stock count."),
    ("Stock value", "Formula", "Parts-bin $ multiplied by Qty on hand."),
    ("Note", "Text", "Dated source note for the retail example."),
]

INSPECTION_PROPERTIES = [
    ("60-second check", "Title", "Checklist item."),
    ("Severity", "Select", "DEAL-BREAKER, caution or info."),
    ("Pass / OK", "Checkbox", "Check when the unit passes this check."),
    ("Found problem", "Checkbox", "Check when you find the problem."),
    ("Notes / hint", "Text", "What to do or price."),
]

RESERVE_PROPERTIES = [
    ("Reserve item", "Title", "Hidden-fault planning item."),
    ("Default $", "Number", "Default planning reserve."),
    ("Use?", "Checkbox", "Uncheck to exclude from your applied reserve."),
    ("Your reserve $", "Number", "Editable reserve for your bench."),
    ("Applied reserve $", "Formula", "Your reserve $ when Use? is checked, otherwise 0."),
    ("Note", "Text", "Planning note, not a shop quote."),
]

VIEWS = [
    {
        "name": "Buy and Negotiate Queue",
        "filter": "Verdict is BUY or NEGOTIATE",
        "sort": "Expected max buy descending",
        "purpose": "Live calls and offers worth inspecting first.",
    },
    {
        "name": "Walk Aways",
        "filter": "Verdict is WALK AWAY",
        "sort": "Asking price descending",
        "purpose": "Asks above your expected ceiling; revisit only if the price drops.",
    },
    {
        "name": "Deal-Breakers",
        "filter": "Deal-breaker? is checked",
        "sort": "Date descending",
        "purpose": "Structural problems that override every price ceiling to zero.",
    },
    {
        "name": "Sold Flips",
        "filter": "Actual sale price is not empty",
        "sort": "Net profit descending",
        "purpose": "Realized profit and effective hourly return per flip.",
    },
    {
        "name": "Unsold Bench",
        "filter": "Actual sale price is empty",
        "sort": "Date descending",
        "purpose": "Units still on the bench or listed for sale.",
    },
]

SAMPLE_INPUTS = [
    dict(date="2026-12-23", unit="Working but unserviced 40-60 wpc receiver, listed at $250", serial="",
         source="Local listing", condition="Working, unserviced", channel="Reverb", asking=250,
         resale=550, shipping=95, shipping_packing=148.30, parts=162.95, hours=7, rate=75,
         reserve=640, target=150, paid=None, sale=None, breaker=False,
         notes="Worked example from the $9 spreadsheet; edit every cell for your unit"),
    dict(date="2026-12-22", unit="Integrated amp, 30 wpc, wood sleeve, scratchy volume control",
         serial="SYN-3102", source="Estate sale", condition="Powers on, one channel weak",
         channel="Reverb", asking=30, resale=460, shipping=80, shipping_packing=92.40, parts=12,
         hours=2, rate=75, reserve=90, target=120, paid=30, sale=455, breaker=False,
         notes="Delivered by hand; test both channels before paying."),
    dict(date="2026-12-21", unit="Stereo receiver, 25 wpc, both channels test clean", serial="SYN-2207",
         source="Marketplace listing", condition="Clean, both channels working", channel="eBay",
         asking=120, resale=420, shipping=60, shipping_packing=82, parts=15, hours=1.5, rate=60,
         reserve=80, target=100, paid=None, sale=None, breaker=False,
         notes="Ask for photos of the rear panel and speaker terminals."),
    dict(date="2026-12-20", unit="Tube guitar amp head, 50 wpc, new power tubes", serial="SYN-4415",
         source="Local listing", condition="New power tubes, noisy pots",
         channel="eBay Guitars & Basses", asking=45, resale=700, shipping=120,
         shipping_packing=135, parts=64, hours=3, rate=75, reserve=110, target=180, paid=45,
         sale=690, breaker=False,
         notes="Guitar amp head; confirm output transformer part number."),
    dict(date="2026-12-19", unit="Stereo receiver, 45 wpc, one dead channel, no wood case",
         serial="SYN-1188", source="Auction lot", condition="One dead channel, no wood case",
         channel="eBay", asking=260, resale=520, shipping=90, shipping_packing=145, parts=53.18,
         hours=6, rate=75, reserve=300, target=150, paid=None, sale=None, breaker=False,
         notes="Parts-only unless the output stage tests clean."),
    dict(date="2026-12-18", unit="Tube guitar combo, 15 wpc, oxidized chassis, working",
         serial="SYN-5031", source="Local listing", condition="Oxidized chassis, working",
         channel="Local cash", asking=40, resale=520, shipping=95, shipping_packing=118, parts=40,
         hours=2, rate=70, reserve=100, target=130, paid=None, sale=None, breaker=False,
         notes="Cash sale; clean controls and check the speaker before listing."),
    dict(date="2026-12-17", unit="Integrated amp, 50 wpc, recapped 2024, clean faceplate",
         serial="SYN-7740", source="Trade-in", condition="Recapped 2024, clean faceplate",
         channel="Reverb", asking=280, resale=780, shipping=110, shipping_packing=142, parts=20,
         hours=1.5, rate=80, reserve=90, target=200, paid=280, sale=760, breaker=False,
         notes="Service paperwork raises confidence; keep bench time under 2 hours."),
    dict(date="2026-12-16", unit="Stereo receiver, 60 wpc, burning smell from power transformer",
         serial="SYN-0924", source="Local listing", condition="Burning smell, do not power up",
         channel="eBay", asking=120, resale=600, shipping=100, shipping_packing=150, parts=100,
         hours=8, rate=75, reserve=310, target=160, paid=None, sale=None, breaker=True,
         notes="Deal-breaker: power transformer smell. Pass or price parts only."),
    dict(date="2026-12-15", unit="Stereo receiver, 35 wpc, tuner drift, lamp out", serial="SYN-6120",
         source="Estate sale", condition="Tuner drift, lamp out", channel="Reverb", asking=210,
         resale=440, shipping=75, shipping_packing=129, parts=30, hours=5, rate=75, reserve=240,
         target=120, paid=None, sale=None, breaker=False,
         notes="Alignment plus lamp set is the main risk."),
    dict(date="2026-12-14", unit="Tube guitar amp combo, 40 wpc, crackle when warm",
         serial="SYN-8309", source="Marketplace listing", condition="Crackles when warm",
         channel="eBay Guitars & Basses", asking=320, resale=640, shipping=120,
         shipping_packing=170, parts=95, hours=9, rate=80, reserve=310, target=180, paid=None,
         sale=None, breaker=False, notes="Plan for a full recap and socket retension."),
    dict(date="2026-12-13", unit="Integrated amp, 20 wpc, wood case, good cosmetics",
         serial="SYN-1450", source="Estate sale", condition="Wood case, good cosmetics",
         channel="eBay", asking=50, resale=390, shipping=65, shipping_packing=96, parts=0,
         hours=1, rate=75, reserve=70, target=100, paid=50, sale=385, breaker=False,
         notes="Quick cleanup flip; sold through the listing."),
    dict(date="2026-12-12", unit="Stereo receiver, 75 wpc, one owner, service manual included",
         serial="SYN-9047", source="Local listing", condition="One owner, service manual included",
         channel="Reverb", asking=25, resale=700, shipping=130, shipping_packing=165, parts=45,
         hours=3, rate=80, reserve=120, target=170, paid=None, sale=None, breaker=False,
         notes="Original manual and box add resale value."),
    dict(date="2026-12-11", unit="Tube guitar amp head, 100 wpc, scorched board near rectifier",
         serial="SYN-3388", source="Auction lot", condition="Scorched board near rectifier",
         channel="eBay Guitars & Basses", asking=180, resale=800, shipping=150,
         shipping_packing=180, parts=120, hours=10, rate=80, reserve=300, target=200, paid=None,
         sale=None, breaker=True, notes="Deal-breaker: scorched board. Parts value only."),
    dict(date="2026-12-10", unit="Stereo receiver, 30 wpc, hum at zero volume", serial="SYN-4712",
         source="Local listing", condition="Hum at zero volume", channel="eBay", asking=5,
         resale=330, shipping=55, shipping_packing=92, parts=12, hours=2, rate=60, reserve=90,
         target=90, paid=None, sale=None, breaker=False,
         notes="Recap likely fixes hum; keep reserve for filter cans."),
    dict(date="2026-12-09", unit="Integrated amp, 40 wpc, missing knobs, tested working",
         serial="SYN-7002", source="Marketplace listing", condition="Missing knobs, tested working",
         channel="Reverb", asking=240, resale=430, shipping=70, shipping_packing=118, parts=25,
         hours=4, rate=75, reserve=180, target=100, paid=None, sale=None, breaker=False,
         notes="Replacement knobs and shipping eat the spread."),
    dict(date="2026-12-08", unit="Stereo receiver, 50 wpc, repeated blown fuse with foil wrap",
         serial="SYN-2290", source="Local listing", condition="Repeated blown fuse, foil wrap",
         channel="eBay", asking=85, resale=500, shipping=80, shipping_packing=132, parts=30,
         hours=5, rate=75, reserve=220, target=130, paid=None, sale=None, breaker=True,
         notes="Deal-breaker: foil-wrapped fuse. Walk away."),
    dict(date="2026-12-07", unit="Tube guitar combo, 30 wpc, scratchy pots, original speaker",
         serial="SYN-5518", source="Estate sale", condition="Scratchy pots, original speaker",
         channel="eBay Guitars & Basses", asking=30, resale=650, shipping=110,
         shipping_packing=155, parts=35, hours=4, rate=75, reserve=140, target=160, paid=30,
         sale=640, breaker=False,
         notes="Clean pots and reflow joints; sold after a bench check."),
    dict(date="2026-12-06", unit="Integrated amp, 35 wpc, one channel intermittent",
         serial="SYN-8833", source="Marketplace listing", condition="One channel intermittent",
         channel="Reverb", asking=175, resale=400, shipping=70, shipping_packing=115, parts=20,
         hours=4, rate=75, reserve=150, target=110, paid=None, sale=None, breaker=False,
         notes="Channel fault could be a cold solder joint or output device."),
    dict(date="2026-12-05", unit="Stereo receiver, 40 wpc, bench tested, all lamps working",
         serial="SYN-1604", source="Local listing", condition="Bench tested, all lamps working",
         channel="Local cash", asking=60, resale=380, shipping=70, shipping_packing=102, parts=0,
         hours=1.5, rate=70, reserve=60, target=90, paid=60, sale=370, breaker=False,
         notes="Cash flip; documented test at pickup."),
    dict(date="2026-12-04", unit="Tube guitar amp head, 50 wpc, red-plating power tube",
         serial="SYN-6451", source="Local listing", condition="Red-plating power tube",
         channel="eBay Guitars & Basses", asking=140, resale=560, shipping=110,
         shipping_packing=150, parts=78, hours=5, rate=75, reserve=180, target=150, paid=None,
         sale=None, breaker=False, notes="Shut down and test the output stage before paying."),
    dict(date="2026-12-03", unit="Stereo receiver, 20 wpc, water stain on chassis",
         serial="SYN-3020", source="Auction lot", condition="Water stain on chassis",
         channel="Local cash", asking=110, resale=350, shipping=60, shipping_packing=95, parts=25,
         hours=4, rate=70, reserve=160, target=100, paid=None, sale=None, breaker=False,
         notes="Water damage means parts-only unless the evidence is clear."),
    dict(date="2026-12-02", unit="Tube guitar amp combo, 45 wpc, arcing at tube socket",
         serial="SYN-9982", source="Marketplace listing", condition="Arcing at tube socket",
         channel="eBay Guitars & Basses", asking=95, resale=500, shipping=95,
         shipping_packing=140, parts=70, hours=6, rate=75, reserve=240, target=130, paid=None,
         sale=None, breaker=True, notes="Deal-breaker: arcing. Stop and pass."),
    dict(date="2026-12-01", unit="Integrated amp, 25 wpc, faceplate scratched, no cover",
         serial="SYN-2765", source="Local listing", condition="Faceplate scratched, no cover",
         channel="Local cash", asking=115, resale=300, shipping=50, shipping_packing=88, parts=10,
         hours=3, rate=70, reserve=110, target=80, paid=None, sale=None, breaker=False,
         notes="Cosmetic discount; skip shipping by selling locally."),
    dict(date="2026-11-30", unit="Stereo receiver, 55 wpc, wood case, minor scratch on dial glass",
         serial="SYN-7108", source="Estate sale",
         condition="Minor scratch on dial glass, wood case", channel="Reverb", asking=20,
         resale=490, shipping=85, shipping_packing=132, parts=18, hours=2.5, rate=75, reserve=120,
         target=140, paid=None, sale=None, breaker=False,
         notes="Dial glass scratch is cosmetic; photograph clearly."),
    dict(date="2026-11-28", unit="Tube guitar amp head, 30 wpc, serviced 2025, extra set of tubes",
         serial="SYN-5240", source="Trade-in", condition="Serviced 2025, extra set of tubes",
         channel="eBay Guitars & Basses", asking=120, resale=580, shipping=120,
         shipping_packing=150, parts=25, hours=1.5, rate=80, reserve=90, target=140, paid=None,
         sale=None, breaker=False, notes="Extra tube set covers spare parts cost."),
]

PARTS_ROWS = [
    dict(name="Receiver recap kit (4 filter cans)", retail=132.95, bin=53.18, qty=2,
         note="Retail example: Fisher 400 four-can recap kit listed from $132.95 at Hayseed Hamfest (2026-12-22)."),
    dict(name="Dial and meter lamps set", retail=30.00, bin=12.00, qty=4,
         note="Lamps and misc budget $30-$50 from StereoWorth vintage stereo repair costs (2026-12-22)."),
    dict(name="Tube amp recap kit (can caps)", retail=128.50, bin=51.40, qty=1,
         note="Retail example: H.H. Scott 299 Re-Cap Kit listed from $128.50 at Hayseed Hamfest (2026-12-22)."),
    dict(name="12AX7 preamp tube (each)", retail=27.00, bin=10.80, qty=6,
         note="Retail example: Sovtek 12AX7WC $27.00 at Mojotone (2026-12-22)."),
    dict(name="6L6GC power tube pair", retail=64.00, bin=25.60, qty=2,
         note="Retail example: JJ 6L6GC $32.00 each at Mojotone (2026-12-22)."),
    dict(name="6V6S power tube pair", retail=64.00, bin=25.60, qty=0,
         note="Retail example: JJ 6V6S $32.00 each at Mojotone (2026-12-22)."),
    dict(name="EL34 power tube pair", retail=78.00, bin=31.20, qty=1,
         note="Retail example: Electro-Harmonix EL34EH $39.00 each at Mojotone (2026-12-22)."),
    dict(name="5AR4 rectifier tube", retail=36.05, bin=14.42, qty=2,
         note="Retail example: Sovtek 5AR4 $36.05 at Mojotone (2026-12-22)."),
    dict(name="5U4GB rectifier tube", retail=32.96, bin=13.18, qty=1,
         note="Retail example: JJ 5U4GB $32.96 at Mojotone (2026-12-22)."),
]

INSPECTION_ROWS = [
    ("Burning, varnish or hot-tar smell from the power transformer", "DEAL-BREAKER",
     "Power down and walk away; transformer replacement often exceeds the spread."),
    ("Blown fuse, wrong amperage, or foil-wrapped / bypassed fuse", "DEAL-BREAKER",
     "A repeated blown fuse points to a shorted supply or output stage."),
    ("Scorched board, burned wiring, or water / mouse damage", "DEAL-BREAKER",
     "Structural damage means parts-only unless you already have the parts."),
    ("Red-plating tube or arcing at a tube socket", "DEAL-BREAKER",
     "Shut it down: arcing can take out the transformer and output stage."),
    ("Model listed on a CPSC recall or safety notice", "DEAL-BREAKER",
     "Check cpsc.gov for the exact model before money changes hands."),
    ("One channel dead or intermittent on the headphone test", "caution",
     "Price the channel repair in the worst-case reserve."),
    ("Hum with the volume at zero", "caution",
     "Filter caps or grounding; included in the recap budget."),
    ("Scratchy or noisy controls", "caution",
     "Cleaning may fix it; replacement pots add cost."),
    ("Tuner drifts or the stereo indicator lamp is out", "caution",
     "Alignment or lamp replacement."),
    ("Broken speaker terminals or cracked binding posts", "caution",
     "Small part, but check for shorted outputs."),
    ("Cracked dial glass or damaged faceplate", "info",
     "Cosmetic discount; note it in the offer."),
    ("Serial or model plate missing, painted over or mismatched", "caution",
     "Verify the model and serial before paying."),
]

RESERVE_ROWS = [
    ("Uninspected dead channel repair", 150, True, 150,
     "Editable planning reserve for output/driver repair; not a shop quote."),
    ("Power transformer replacement", 220, True, 220,
     "Editable planning reserve for a replacement transformer and labor; not a shop quote."),
    ("Tuner alignment", 110, True, 110,
     "Editable planning reserve for alignment labor; not a shop quote."),
    ("Failed filter caps / power supply repair", 90, True, 90,
     "Editable planning reserve; not a shop quote."),
    ("Tube arc / socket repair", 70, True, 70,
     "Editable planning reserve; not a shop quote."),
]

CHANNEL_FEES = [
    ("Reverb",
     "5% selling fee on the total including shipping (minimum $0.50, capped at $500 for sales up to $10,000) plus 3.19% + $0.49 processing on the full order including shipping and tax. Optional +1% cross-border, +2.5% currency conversion, and VAT on seller fees (default 20%, editable).",
     "2026-12-23",
     "https://help.reverb.com/hc/en-us/articles/40917652290843-What-fees-will-I-pay-for-selling-on-Reverb"),
    ("eBay (most categories)",
     "13.6% final value fee on the total amount of the sale up to $7,500 per item (2.35% on the portion over $7,500), plus $0.40 per order over $10 ($0.30 at $10 or less). Total includes item price, shipping collected and sales tax.",
     "2026-12-23",
     "https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4364"),
    ("eBay Guitars & Basses",
     "6.7% final value fee on the total amount of the sale up to $7,500 per item (2.35% on the portion over $7,500), plus $0.40 per order over $10 ($0.30 at $10 or less) when listed in Musical Instruments & Gear > Guitars & Basses.",
     "2026-12-23",
     "https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4364"),
    ("Local cash", "No marketplace selling or payment processing fee.", "2026-12-23", ""),
]

DOWNLOADS = {
    "Start Here.md": "start-here.md",
    "Custom Agent - Bench Watch.md": "custom-agent-bench-watch.md",
    "Fee Shipping Reference.md": "fee-shipping-reference.md",
    "Flip Ledger.csv": "flip-ledger-sample.csv",
    "Parts-Bin Cost.csv": "parts-bin-cost-presets.csv",
    "Inspection Log.csv": "inspection-log-checklist.csv",
    "Hidden-Fault Reserves.csv": "hidden-fault-reserves.csv",
    "Channel Fees.csv": "channel-fees.csv",
    "USPS 2026 Retail Rates.csv": "usps-2026-retail-rates.csv",
}


def d(value) -> Decimal:
    return Decimal(str(value))


def q(value) -> Decimal:
    return d(value).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def fmt_num(value) -> str:
    if isinstance(value, Decimal):
        if value == 0:
            return "0"
        text = f"{value.normalize():f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text
    if isinstance(value, int):
        return str(value)
    return str(value)


def fmt_money(value) -> str:
    return f"{q(value):.2f}"


def fmt_dollars(value) -> str:
    v = q(value)
    return ("-$" if v < 0 else "$") + f"{abs(v):.2f}"


def fmt_short_money(value) -> str:
    value = q(value)
    if value == 0:
        return "0"
    return f"{value:.2f}".rstrip("0").rstrip(".")


def to_bool(value) -> bool:
    if value is True:
        return True
    return str(value or "").strip().lower() in {"true", "1", "yes"}


def channel_fee(channel: str, resale, shipping) -> Decimal:
    total = d(resale) + d(shipping)
    if channel == "Reverb":
        selling = max(d("0.50"), min(d("500"), total * d("0.05")))
        return q(selling + total * d("0.0319") + d("0.49"))
    if channel == "eBay":
        return q(total * d("0.136") + (d("0.40") if total > 10 else d("0.30")))
    if channel == "eBay Guitars & Basses":
        return q(total * d("0.067") + (d("0.40") if total > 10 else d("0.30")))
    if channel == "Local cash":
        return q(0)
    raise ValueError("Unsupported channel")


def evaluate(row: dict) -> dict:
    unit = str(row.get("unit") or "").strip()
    if not unit:
        raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target")
    nums = {}
    for key in ("asking", "resale", "shipping", "shipping_packing", "parts", "hours", "rate",
                "reserve", "target"):
        try:
            raw = row.get(key)
            val = d(0 if raw in (None, "") else raw)
        except Exception as exc:  # noqa: BLE001
            raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target") from exc
        if not val.is_finite() or val < 0:
            raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target")
        nums[key] = val
    if nums["resale"] <= 0:
        raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target")
    paid_raw = row.get("paid")
    sale_raw = row.get("sale")
    paid = d(0 if paid_raw in (None, "") else paid_raw)
    sale = d(0 if sale_raw in (None, "") else sale_raw)
    if paid < 0 or sale < 0:
        raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target")
    channel = str(row.get("channel") or "Local cash").strip()
    fees_raw = row.get("fees")
    if fees_raw not in (None, ""):
        try:
            fees = q(fees_raw)
        except Exception as exc:  # noqa: BLE001
            raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target") from exc
        if fees < 0:
            raise ValueError("Require a unit name and non-negative cost inputs with a positive resale target")
    else:
        fees = channel_fee(channel, nums["resale"], nums["shipping"])
    bench_cost = q(nums["hours"] * nums["rate"])
    expected = q(nums["resale"] + nums["shipping"] - fees - nums["shipping_packing"] -
                 nums["parts"] - bench_cost - nums["target"])
    worst = q(expected - nums["reserve"])
    breaker = to_bool(row.get("breaker"))
    if breaker:
        verdict = "DEAL-BREAKER"
    elif nums["asking"] <= worst:
        verdict = "BUY"
    elif nums["asking"] <= expected:
        verdict = "NEGOTIATE"
    else:
        verdict = "WALK AWAY"
    if sale > 0:
        net = q(sale + nums["shipping"] - paid - fees - nums["shipping_packing"] - nums["parts"])
    else:
        net = q(0)
    hourly = q(net / nums["hours"]) if sale > 0 and nums["hours"] > 0 else q(0)
    return {
        **row,
        "fees": fees,
        "bench_cost": bench_cost,
        "expected": expected,
        "worst": worst,
        "net": net,
        "hourly": hourly,
        "verdict": verdict,
        "paid": paid,
        "sale": sale,
        "breaker": breaker,
    }


def sample_rows() -> list[dict]:
    return [evaluate({k: v for k, v in row.items()}) for row in SAMPLE_INPUTS]


def parts_rows() -> list[dict]:
    out = []
    for row in PARTS_ROWS:
        out.append({**row, "stock_value": q(d(row["bin"]) * d(row["qty"]))})
    return out


def reserve_rows() -> list[dict]:
    out = []
    for name, default, use, yours, note in RESERVE_ROWS:
        out.append({
            "name": name, "default": q(default), "use": use, "yours": q(yours),
            "applied": q(yours) if use else q(0), "note": note,
        })
    return out


def load_usps() -> dict:
    return json.loads(SOURCE_USPS.read_text(encoding="utf-8"))


def render_flip_csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow([
        "Date", "Unit / model", "Serial", "Source", "Condition", "Asking price", "Resale target",
        "Shipping collected", "Channel", "Marketplace fees", "Shipping + packing", "Parts cost",
        "Bench hours", "Bench rate", "Hidden-fault reserve", "Target profit", "Expected max buy",
        "Worst-case max buy", "Actual paid", "Actual sale price", "Net profit", "Effective $/hr",
        "Verdict", "Deal-breaker?", "Notes",
    ])
    for r in rows:
        writer.writerow([
            r["date"], r["unit"], r["serial"], r["source"], r["condition"], fmt_num(r["asking"]),
            fmt_num(r["resale"]), fmt_num(r["shipping"]), r["channel"], fmt_money(r["fees"]),
            fmt_money(r["shipping_packing"]), fmt_money(r["parts"]), fmt_num(r["hours"]),
            fmt_num(r["rate"]), fmt_money(r["reserve"]), fmt_money(r["target"]),
            fmt_money(r["expected"]), fmt_money(r["worst"]),
            fmt_money(r["paid"]) if r["paid"] > 0 else "",
            fmt_money(r["sale"]) if r["sale"] > 0 else "",
            fmt_money(r["net"]), fmt_money(r["hourly"]), r["verdict"],
            "true" if r["breaker"] else "false", r["notes"],
        ])
    return buf.getvalue()


def render_parts_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Parts preset", "Retail $", "Parts-bin $", "Qty on hand", "Stock value", "Note"])
    for r in parts_rows():
        writer.writerow([r["name"], fmt_money(r["retail"]), fmt_money(r["bin"]), r["qty"],
                         fmt_money(r["stock_value"]), r["note"]])
    return buf.getvalue()


def render_inspection_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["60-second check", "Severity", "Pass / OK", "Found problem", "Notes / hint"])
    for name, severity, note in INSPECTION_ROWS:
        writer.writerow([name, severity, "false", "false", note])
    return buf.getvalue()


def render_reserves_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Reserve item", "Default $", "Use?", "Your reserve $", "Applied reserve $", "Note"])
    for r in reserve_rows():
        writer.writerow([r["name"], fmt_money(r["default"]), "true" if r["use"] else "false",
                         fmt_money(r["yours"]), fmt_money(r["applied"]), r["note"]])
    return buf.getvalue()


def render_channel_fees_csv() -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Channel", "Fee rule", "Verified", "Source"])
    for channel, rule, verified, source in CHANNEL_FEES:
        writer.writerow([channel, rule, verified, source])
    return buf.getvalue()


def render_usps_csv() -> str:
    data = load_usps()
    zones = data["zones"]
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["Service", "Weight lb"] + zones)
    for service, key in (("Priority Mail", "priority_mail"), ("Ground Advantage", "ground_advantage")):
        for row in data[key]:
            writer.writerow([service, row[0]] + [f"{d(v):.2f}" for v in row[1:]])
    return buf.getvalue()


def deterministic_zip(files: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 24, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[name])
    return buf.getvalue()


def table_md(headers: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(str(cell).replace("|", "\\|") for cell in row) + " |")
    return "\n".join(lines)


def render_start_here(rows: list[dict]) -> str:
    counts = Counter(r["verdict"] for r in rows)
    views_md = table_md(
        ["View", "Filter", "Sort", "Purpose"],
        [[v["name"], v["filter"], v["sort"], v["purpose"]] for v in VIEWS],
    )
    flip_props_md = table_md(["Property", "Type", "Notes"], [[a, b, c] for a, b, c in FLIP_PROPERTIES])
    parts_props_md = table_md(["Property", "Type", "Notes"], [[a, b, c] for a, b, c in PARTS_PROPERTIES])
    inspection_props_md = table_md(["Property", "Type", "Notes"], [[a, b, c] for a, b, c in INSPECTION_PROPERTIES])
    reserve_props_md = table_md(["Property", "Type", "Notes"], [[a, b, c] for a, b, c in RESERVE_PROPERTIES])
    work = rows[0]
    sold = [r for r in rows if r["sale"] > 0]
    return f"""# {TEMPLATE_NAME}

> Free Notion workspace template for vintage audio flips. Companion to the $9 Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on Gumroad ({GUMROAD_URL}).

## What this template includes
- **Flip Ledger** database with {len(rows)} synthetic sample rows: {counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY and {counts['DEAL-BREAKER']} DEAL-BREAKER. {len(sold)} rows are marked sold so you can see Net profit and Effective $/hr work.
- **Parts-Bin Cost** database with 9 dated parts presets and a Stock value formula. Sample stock value total: ${fmt_money(sum(r['stock_value'] for r in parts_rows()))}.
- **Inspection Log** database with 12 checks (5 structural deal-breakers, 6 cautions, 1 info).
- **Hidden-Fault Reserves** database with 5 editable planning reserves. Default applied total: ${fmt_money(sum(r['default'] for r in reserve_rows()))}.
- **Channel Fees** database with Reverb, eBay, eBay Guitars & Basses and Local cash notes verified 2026-12-23.
- **USPS 2026 Retail Rates** database with 70 weight rows each for Priority Mail and Ground Advantage (Zones 1-9, effective 2026-09-14).
- **Fee Shipping Reference** page with fee notes, nonstandard fee lines, lookup examples and source links.
- **Custom Agent - Bench Watch** page with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import `notion-template.zip`. Notion creates pages from the Markdown files and a database from each CSV.
2. Open **Start Here** and drag the six databases into this page in this order: Flip Ledger, Parts-Bin Cost, Inspection Log, Hidden-Fault Reserves, Channel Fees, USPS 2026 Retail Rates.
3. Set the property types from the tables below. The imported CSV files already contain computed values for the formula columns so the views work immediately.
4. Replace each computed column with a live Formula property and paste the exact expressions from the Formulas section. Do the same for `Applied reserve $` in Hidden-Fault Reserves.
5. Add the five Flip Ledger views from the Views table. Add one Parts-Bin view: filter `Qty on hand` is less than or equal to 1, sort `Qty on hand` ascending.
6. Optional: open **Custom Agent - Bench Watch** and paste its instructions into a Notion Custom Agent connected to this page and the Flip Ledger database.

## Flip Ledger properties
{flip_props_md}

## Formulas
Paste these expressions into Notion Formula properties. Property names must match exactly, including spaces, punctuation and the hyphen in `Hidden-fault reserve` and `Worst-case max buy`.

```
Expected max buy = {EXPECTED_FORMULA}
Worst-case max buy = {WORST_FORMULA}
Net profit = {NET_FORMULA}
Effective $/hr = {HOURLY_FORMULA}
Verdict = {VERDICT_FORMULA}
```

Other formula properties:

```
Stock value (Parts-Bin Cost) = {STOCK_VALUE_FORMULA}
Applied reserve $ (Hidden-Fault Reserves) = {APPLIED_RESERVE_FORMULA}
```

## How the rule works
1. `Marketplace fees` is filled from the Channel Fees table or computed in the companion spreadsheet. The worked example uses the Reverb rule: 5% selling fee on the total including shipping plus 3.19% + $0.49 processing.
2. `Expected max buy = Resale target + Shipping collected - Marketplace fees - Shipping + packing - Parts cost - (Bench hours * Bench rate) - Target profit`.
3. `Worst-case max buy = Expected max buy - Hidden-fault reserve`. A negative ceiling means the unit only makes sense at parts value or free.
4. `Net profit = Actual sale price + Shipping collected - Actual paid - Marketplace fees - Shipping + packing - Parts cost` once a sale price is entered.
5. `Effective $/hr = Net profit / Bench hours` once sold and hours are greater than zero.
6. `Verdict`: if `Deal-breaker?` is checked, `DEAL-BREAKER`. Otherwise `BUY` when `Asking price` is less than or equal to `Worst-case max buy`, `NEGOTIATE` when it is less than or equal to `Expected max buy`, and `WALK AWAY` above that. Any structural inspection deal-breaker overrides every price ceiling to zero.

## Worked example (row 1 in the sample)
Resale target {fmt_dollars(work['resale'])} + shipping collected {fmt_dollars(work['shipping'])} - fees {fmt_dollars(work['fees'])} - shipping and packing {fmt_dollars(work['shipping_packing'])} - parts {fmt_dollars(work['parts'])} - bench {fmt_num(work['hours'])} h at {fmt_dollars(work['rate'])}/h - target profit {fmt_dollars(work['target'])} = expected max buy {fmt_dollars(work['expected'])}.
Worst-case max buy = {fmt_dollars(work['expected'])} - hidden-fault reserve {fmt_dollars(work['reserve'])} = {fmt_dollars(work['worst'])}.
Asking price {fmt_dollars(work['asking'])} is above the expected ceiling, so the verdict is {work['verdict']}.

## Views
{views_md}

## Parts-Bin Cost properties
{parts_props_md}

## Inspection Log properties
{inspection_props_md}

## Hidden-Fault Reserves properties
{reserve_props_md}

## Channel Fees properties
Use Title = Channel, Text = Fee rule, Date = Verified, URL = Source. Replace fee notes when your marketplace or account terms change.

## USPS 2026 Retail Rates properties
Use Select = Service (Priority Mail or Ground Advantage), Number = Weight lb and Number = Zone 1 through Zone 9. Rates are dated presets effective 2026-09-14 from the USPS 2026 retail rate files; confirm current USPS prices before you buy or list.

## Use your own numbers
Copy row 1 or any sample row, replace the inputs with your own observations, and clear `Actual paid`, `Actual sale price`, `Net profit` and `Effective $/hr` until you buy or sell. The sample rows are synthetic and fictional. Marketplace fees and USPS rates change; edit the Channel Fees and USPS 2026 Retail Rates databases when they do.

## Limits and disclosure
- Estimating aid only. Not an appraisal, valuation, safety certification, or a guarantee of sale price or profit. Repair figures are editable planning reserves, not shop quotes.
- No live scraping, marketplace API, repricer, account connection or automated listing is included. Prices and fees stay in your local Notion workspace.
- No affiliation with or endorsement by Notion, Reverb, eBay, USPS, Hayseed Hamfest, Mojotone, StereoWorth, CPSC or any price guide.
- The sample row set and formulas were verified in code on {TODAY}. Notion Marketplace listing details live in `listing.json` and `status.json`.

## Attribution and full spreadsheet
The companion $9 one-time spreadsheet includes the workbook version with 5 sheets: Start Here, Flip Ledger (25 rows), Parts-Bin Cost, Inspection Log and Fee & Shipping Ref: [Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on Gumroad]({GUMROAD_URL})

Template version 1.0, checked {TODAY}.
"""


def render_fee_reference() -> str:
    fee_md = table_md(
        ["Channel", "Fee rule", "Verified", "Source"],
        [[c, r, v, s] for c, r, v, s in CHANNEL_FEES],
    )
    data = load_usps()
    nonstandard = data["nonstandard_fees"]
    prio_ns = table_md(["Priority Mail nonstandard fee", "Price"], [[a, f"${fmt_money(b)}"] for a, b in nonstandard["priority_mail"]])
    ground_ns = table_md(["Ground Advantage nonstandard fee", "Price"], [[a, f"${fmt_money(b)}"] for a, b in nonstandard["ground_advantage"]])
    prio = data["priority_mail"]
    ground = data["ground_advantage"]
    return f"""# Fee Shipping Reference

Verified {TODAY}. Fee rules and USPS tables are dated presets from the delivered $9 spreadsheet (presets verified 2026-12-23). Rates and terms change; confirm current Reverb, eBay, USPS and carrier terms before you buy or list.

## Channel fee notes
{fee_md}

Use the same fee rule for comparable listings. For the Reverb rule, a $550 resale plus $95 shipping collected gives a total of $645, a selling fee of $32.25 and processing of $20.57 plus $0.49, so the fee is $53.32.

## USPS 2026 retail rates
The `USPS 2026 Retail Rates.csv` database contains the full retail tables: {len(prio)} weight rows for Priority Mail and {len(ground)} weight rows for Ground Advantage, weights 1 through 70 lb, Zones 1 through 9, effective {data['effective']}. Import it as a database and filter by Service, Weight lb and Zone.

Lookup examples:
- 5 lb Priority Mail, Zone 5: ${fmt_money(prio[4][5])}.
- 5 lb Ground Advantage, Zone 5: ${fmt_money(ground[4][5])}.
- 70 lb Priority Mail, Zone 9: ${fmt_money(prio[-1][9])}.
- 70 lb Ground Advantage, Zone 9: ${fmt_money(ground[-1][9])}.

## Priority Mail nonstandard fees
{prio_ns}

## Ground Advantage nonstandard fees
{ground_ns}

## Sources
- Reverb selling fees: https://help.reverb.com/hc/en-us/articles/40917652290843-What-fees-will-I-pay-for-selling-on-Reverb
- Reverb payment processing fee: https://help.reverb.com/hc/en-us/articles/41988540155931-What-is-a-payment-processing-fee
- eBay selling fees: https://www.ebay.com/help/selling/fees-credits-invoices/selling-fees?id=4364
- USPS Priority Mail retail 2026 rate table: https://www.usps.com/business/prices/2026/s-pm-retail.csv
- USPS Ground Advantage retail 2026 rate table: https://www.usps.com/business/prices/2026/s-ground-advantage-retail.csv
- USPS 2026 prices: https://www.usps.com/business/prices.htm

## Limits
Estimating aid only. Not an appraisal, valuation, safety certification, or a guarantee of sale price or profit. No affiliation with or endorsement by Reverb, eBay, USPS or any carrier.
"""


def render_agent_page(rows: list[dict]) -> str:
    r1, r2, r3 = rows[0], rows[1], rows[7]
    return f"""# Custom Agent - Bench Watch

Read-only Notion Custom Agent brief for the Flip Ledger and Inspection Log databases. Connect the agent to this page, the Flip Ledger database and the Inspection Log database. Paste the instructions below into the Custom Agent setup.

## Instructions
You are Bench Watch, a read-only triage assistant for a vintage audio repair and resale bench. You review the Flip Ledger and Inspection Log databases and return a short bench brief. You never edit, create or delete pages or properties. You never send messages, browse the web, contact buyers or invent values. If an input is blank, write "missing" instead of guessing.

On each run:
1. Read Flip Ledger rows sorted by Date descending.
2. Report rows with Verdict BUY or NEGOTIATE first as "Calls to make", with Unit / model, Asking price, Expected max buy, Worst-case max buy and Verdict.
3. Report rows with Deal-breaker? checked or Verdict DEAL-BREAKER as "Stop", with the matching Inspection Log deal-breaker when one is checked as Found problem.
4. Report rows with Verdict WALK AWAY where Asking price is above Expected max buy as "Walk away", at most five rows.
5. Report sold rows where Net profit is below Target profit as "Sold check", showing Net profit, Target profit and Effective $/hr.
6. List rows missing Marketplace fees, Shipping + packing or Bench hours under "Data gaps".
7. Keep the brief under 120 words. Quote exact property values from the databases. Do not recalculate Expected max buy, Worst-case max buy, Net profit, Effective $/hr or Verdict differently from the formulas. Do not give legal, tax or safety advice.

## Output format
- Calls to make: one line per row with unit, ask, expected max buy, worst-case max buy and verdict.
- Stop: one line per deal-breaker row with the inspection finding.
- Walk away: one line per row with ask above expected max buy.
- Sold check: one line per under-target sale.
- Data gaps: one line per row with missing inputs.

## Tested example
These three rows come from the committed sample and match the formulas in the template:
- {r2['unit']}: Verdict {r2['verdict']}; ask {fmt_dollars(r2['asking'])}, worst-case max buy {fmt_dollars(r2['worst'])}, expected max buy {fmt_dollars(r2['expected'])}.
- {r1['unit']}: Verdict {r1['verdict']}; ask {fmt_dollars(r1['asking'])}, expected max buy {fmt_dollars(r1['expected'])}.
- {r3['unit']}: Verdict {r3['verdict']}; Inspection Log deal-breaker is the burning transformer smell, so stop.

Expected first line of the brief: "Calls to make: {r2['unit']} verdict {r2['verdict']} at {fmt_dollars(r2['asking'])} against worst-case {fmt_dollars(r2['worst'])}."

## Guardrails
- Read-only. No edits, sends, outreach or web browsing.
- Synthetic sample data only in the template; your own rows stay in your Notion workspace.
- Estimated planning figures only. Not an appraisal, repair quote, safety certification or legal advice.
- Check cpsc.gov for recalls before money changes hands.

Template version 1.0, checked {TODAY}.
"""


def render_readme(rows: list[dict]) -> str:
    counts = Counter(r["verdict"] for r in rows)
    return f"""# Notion Marketplace package: {PACK_NAME}

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel (product `{ENGINE_PRODUCT_ID}`, target asset `{SLUG}`, live checkout {GUMROAD_URL}).

## Why this package exists
The live $9 Gumroad listing ships one 20,832-byte XLSX workbook (`{XLSX_SHA256}`) with five sheets: Start Here, Flip Ledger, Parts-Bin Cost, Inspection Log and Fee & Shipping Ref. No importable Notion template, public Notion page or Notion Custom Agent brief existed. This package turns the workbook into a free Notion kit with six databases, tested formulas, synthetic sample rows and a public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone page with setup steps, property types, formulas, views, worked example, limits and one clean attribution link.
- `template/Flip Ledger.csv`: {len(rows)} synthetic sample rows ({counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY, {counts['DEAL-BREAKER']} DEAL-BREAKER) with 25 columns.
- `template/Parts-Bin Cost.csv`: 9 dated parts presets and stock value formula. Sample stock total ${fmt_money(sum(r['stock_value'] for r in parts_rows()))}.
- `template/Inspection Log.csv`: 12 checks including 5 structural deal-breakers.
- `template/Hidden-Fault Reserves.csv`: 5 editable planning reserves totaling ${fmt_money(sum(r['default'] for r in reserve_rows()))}.
- `template/Channel Fees.csv`: 4 channel fee notes verified 2026-12-23.
- `template/USPS 2026 Retail Rates.csv`: 140 weight rows across Priority Mail and Ground Advantage, Zones 1-9, effective 2026-09-14.
- `template/Fee Shipping Reference.md`: fee notes, nonstandard fees, lookup examples and sources.
- `template/Custom Agent - Bench Watch.md`: read-only Custom Agent instructions and tested example.
- `notion-template.zip`: deterministic ZIP of the nine import files.
- `listing.json`: every field needed for the Notion creator dashboard submission.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page: {CANONICAL} (GitHub Pages after merge).

## Verified facts
- Live Gumroad listing read through the seller API on {TODAY}: {PACK_NAME}, $9 one-time (900 cents), published, 0 sales, one XLSX file (`Vintage-Audio-Flip-Ledger-Parts-Bin-Cost-Sheet.xlsx`, {XLSX_BYTES} bytes, SHA-256 `{XLSX_SHA256}`).
- Delivered workbook inspected on {TODAY}. The Flip Ledger formulas in the workbook are circular as delivered (expected max buy references worst-case max buy; worst-case references expected and Actual paid; Net profit references itself), and the worked row multiplies bench rate by the hidden-fault reserve. The Notion kit ships clean non-circular formulas that follow the Start Here rules and documents the discrepancy in `listing.json` evidence.
- The free calculator URL in the Gumroad description (`https://maxbuy.heldandtold.com/`) was checked on {TODAY}: the certificate does not match the host name and the page returns an unrelated app titled "autopost", so this package does not link it.
- Formula parity: Python and browser evaluators match all {len(rows)} sample rows; worked example expects -$394.57 / -$1,034.57 and WALK AWAY; 6 sold rows compute Net profit and Effective $/hr.
- Notion formulas use documented `prop`, `round`, `if`, `empty`, `and` and comparison syntax checked on the live Notion formula syntax help page on {TODAY}.

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `{TEMPLATE_NAME}`, import the nine files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, arrange the databases, paste the formulas and add the views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, English, category closest to Work / Operations, tags from `listing.json`, screenshots captured from the published page).
5. Read the public `https://www.notion.com/templates/<slug>` URL back, confirm it returns HTTP 200 and shows the attribution link, then call the engine `record_route` callback with that URL and checkout {GUMROAD_URL}.

## Setup and attribution
- Setup steps live in `template/Start Here.md` and on the public page.
- Attribution: one clean link to {GUMROAD_URL} ($9 one-time) inside the Start Here page and visible on the public page. No other checkout or promotional links.
- Notion Marketplace listing standards checked on {TODAY}: original content, standalone page, clear instructions, accurate descriptions and screenshots, spam-free, free listing allowed, third-party payment links supported. See `docs/notion-templates/{SLUG}/listing-research.md`.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one needs_ben secret step; no Notion credential or saved browser session exists in `~/.secrets`).
- Verified public Notion listing: false, publicBuyerUrl null.
- Referral: 0. First use (Notion template duplications / direct kit downloads): 0 measured before the listing is live. Paid conversion: 0 (Gumroad listing remains live at $9 with 0 sales).
"""


def render_listing(rows: list[dict]) -> dict:
    counts = Counter(r["verdict"] for r in rows)
    return {
        "destination": "Notion Marketplace (Templates and Community AI Agents)",
        "creatorProfile": "https://app.notion.com/profile",
        "creatorDashboard": "https://app.notion.com/profile/templates",
        "updatedAt": TODAY,
        "product": {
            "source": "books",
            "slug": SLUG,
            "engineProductId": ENGINE_PRODUCT_ID,
            "name": PACK_NAME,
            "priceUsd": PACK_PRICE_USD,
            "checkoutUrl": GUMROAD_URL,
            "gumroadPermalink": GUMROAD_PERMALINK,
            "liveAsset": GUMROAD_URL,
        },
        "submission": {
            "status": "staged",
            "type": "free",
            "templateName": TEMPLATE_NAME,
            "templateSiteUrl": None,
            "marketplaceUrl": None,
            "category": "Work",
            "categoryCandidate": "Operations",
            "language": "en-US",
            "priceUsd": 0,
            "sellWith": None,
            "thirdPartyPaymentSupported": True,
            "accessLocking": "Open",
            "emailRequirement": "None",
            "shortDescription": (
                "Free Notion flip ledger for vintage receivers, amps and guitar amps. 25 synthetic sample rows, "
                "max-buy formulas, parts-bin cost sheet, inspection checklist and a read-only agent brief."
            ),
            "fullDescription": (
                "A free Notion workspace template for buying, repairing and reselling vintage receivers, integrated "
                "amps and tube guitar amps. It pairs with the $9 Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on "
                "Gumroad. The kit contains a Flip Ledger database seeded with 25 synthetic sample rows and five "
                "formulas (Expected max buy, Worst-case max buy, Net profit, Effective $/hr and Verdict), a Parts-Bin "
                "Cost database with 9 dated presets and a Stock value formula, a 12-point inspection checklist with "
                "five structural deal-breakers, five editable hidden-fault reserves, Reverb and eBay fee notes, and "
                "USPS 2026 Priority Mail and Ground Advantage retail rate tables for Zones 1-9. It also includes a "
                "read-only Custom Agent instruction page for a Bench Watch daily triage brief. All sample rows are "
                "synthetic and the fee, parts and shipping figures are dated estimating presets only. No live "
                "scraping, marketplace integration or automated listing is included. The companion spreadsheet link "
                f"is {GUMROAD_URL}."
            ),
            "tags": TAGS,
            "screenshots": [],
            "screenshotPlan": [
                "Published template home with the Start Here callout and attribution block (desktop 1920x1200 and mobile 1125x2436).",
                "Flip Ledger table view with Expected max buy, Worst-case max buy and Verdict columns visible.",
                "Buy and Negotiate Queue view sorted by Expected max buy descending.",
                "Parts-Bin Cost table view with Stock value formula visible.",
                "Inspection Log and Custom Agent - Bench Watch pages.",
            ],
            "attributionUrl": GUMROAD_URL,
            "attributionPlacement": (
                "One clean link in the Start Here attribution section and one visible link on the public preview page."
            ),
        },
        "template": {
            "name": TEMPLATE_NAME,
            "pageType": "standalone page",
            "databases": [
                {
                    "name": "Flip Ledger",
                    "file": "Flip Ledger.csv",
                    "sampleRows": len(rows),
                    "columns": [a for a, _b, _c in FLIP_PROPERTIES],
                },
                {
                    "name": "Parts-Bin Cost",
                    "file": "Parts-Bin Cost.csv",
                    "sampleRows": len(parts_rows()),
                    "columns": [a for a, _b, _c in PARTS_PROPERTIES],
                },
                {
                    "name": "Inspection Log",
                    "file": "Inspection Log.csv",
                    "sampleRows": len(INSPECTION_ROWS),
                    "columns": [a for a, _b, _c in INSPECTION_PROPERTIES],
                },
                {
                    "name": "Hidden-Fault Reserves",
                    "file": "Hidden-Fault Reserves.csv",
                    "sampleRows": len(RESERVE_ROWS),
                    "columns": [a for a, _b, _c in RESERVE_PROPERTIES],
                },
                {
                    "name": "Channel Fees",
                    "file": "Channel Fees.csv",
                    "sampleRows": len(CHANNEL_FEES),
                    "columns": ["Channel", "Fee rule", "Verified", "Source"],
                },
                {
                    "name": "USPS 2026 Retail Rates",
                    "file": "USPS 2026 Retail Rates.csv",
                    "sampleRows": 140,
                    "columns": ["Service", "Weight lb"] + load_usps()["zones"],
                },
            ],
            "formulas": {
                "Expected max buy": EXPECTED_FORMULA,
                "Worst-case max buy": WORST_FORMULA,
                "Net profit": NET_FORMULA,
                "Effective $/hr": HOURLY_FORMULA,
                "Verdict": VERDICT_FORMULA,
                "Stock value": STOCK_VALUE_FORMULA,
                "Applied reserve $": APPLIED_RESERVE_FORMULA,
            },
            "views": VIEWS,
            "sampleVerdictCounts": dict(counts),
            "customAgent": {
                "name": "Custom Agent - Bench Watch",
                "file": "Custom Agent - Bench Watch.md",
                "mode": "read-only",
                "guardrails": [
                    "Read-only; never edits, creates or deletes pages or properties.",
                    "No messages, outreach, web browsing or buyer contact.",
                    "Quotes exact property values and writes missing for blank inputs.",
                    "No invented prices, fees, serial numbers or repair quotes.",
                ],
            },
        },
        "evidence": {
            "liveGumroad": {
                "url": GUMROAD_URL,
                "priceUsd": PACK_PRICE_USD,
                "fileName": "Vintage-Audio-Flip-Ledger-Parts-Bin-Cost-Sheet.xlsx",
                "fileBytes": XLSX_BYTES,
                "fileSha256": XLSX_SHA256,
                "checkedOn": TODAY,
                "salesCount": 0,
            },
            "deliveredWorkbook": {
                "sheets": ["Start Here", "Flip Ledger", "Parts-Bin Cost", "Inspection Log", "Fee & Shipping Ref"],
                "note": (
                    "Flip Ledger formulas in the delivered workbook are circular (Q references R; R references Q and S; "
                    "U references U) and the worked row multiplies bench rate by hidden-fault reserve. The Notion kit "
                    "implements clean non-circular formulas following the Start Here rules."
                ),
            },
            "freeCalculatorCheck": {
                "url": "https://maxbuy.heldandtold.com/",
                "status": "not linked",
                "finding": (
                    "Checked 2026-12-24: certificate is for income.146-59-68-85.nip.io and the page served an unrelated "
                    "app titled autopost. The Notion kit contains the arithmetic offline and links only the live Gumroad offer."
                ),
            },
            "duplicateCheck": {
                "checkedOn": TODAY,
                "queries": {
                    "vintage audio flip ledger": {"templates": 0, "agents": 0, "skills": 0},
                    "vintage audio": {"templates": 1, "agents": 0, "skills": 0, "match": "Dark Academia Study OS, unrelated"},
                    "guitar amp": {"templates": 0, "agents": 0, "skills": 0},
                    "benthepythondev": {"templates": 0, "agents": 0, "skills": 0},
                },
            },
        },
    }


def render_status(rows: list[dict]) -> dict:
    counts = Counter(r["verdict"] for r in rows)
    sold = [r for r in rows if r["sale"] > 0]
    return {
        "product": SLUG,
        "source": "books",
        "engineProductId": ENGINE_PRODUCT_ID,
        "destination": "Notion Marketplace Templates & Community AI Agents",
        "updatedAt": TODAY,
        "lifecycle": {
            "staged": {
                "status": True,
                "path": f"products/{SLUG}/notion/",
                "publicPreview": CANONICAL,
                "verifiedBy": "tests/test_notion_vintage_audio_flip_ledger.py",
            },
            "submitted": {
                "status": False,
                "submittedAt": None,
                "destinationTemplateId": None,
                "note": "No upload, post, signup or outreach was performed. Submission needs a signed-in Notion account in the engine live browser (session web_notion_com).",
            },
            "verified_public": {
                "status": False,
                "verifiedAt": None,
                "publicBuyerUrl": None,
                "note": "Only a public https://www.notion.com/templates/<slug> page for this exact template counts as live. The GitHub Pages preview is not a Notion Marketplace listing.",
            },
        },
        "outcomes": {
            "referral": {"count": 0, "sourceParam": "utm_source=notion_template_kit"},
            "first_use": {
                "count": 0,
                "definition": "Notion template duplications (public marketplaceListing.installation_count) plus direct kit downloads; record separately once live.",
            },
            "paid": {"count": 0, "currency": "USD", "grossRevenue": 0},
        },
        "eligibility": {
            "fit": True,
            "fitReason": (
                "The $9 spreadsheet covers vintage receivers, integrated amps and tube guitar amps with a 25-row flip "
                "ledger, parts-bin presets, inspection checklist and fee/shipping reference. The free Notion template "
                "delivers the same workflow as an importable workspace with formulas, sample data and a read-only agent "
                "brief. Free listing is eligible with passive native search discovery and no Stripe onboarding."
            ),
            "platformLimits": (
                "Free listing, standalone page, clear instructions, no spam, third-party payment link supported via "
                "Sell with; paid direct checkout needs waitlist and Stripe onboarding, which this package avoids by "
                "listing free with one clean attribution link."
            ),
            "duplicateListing": (
                "No matching template, agent or skill on Notion Marketplace search on 2026-12-24; see listing.json evidence."
            ),
            "approvalsPauses": (
                "Listing review by Notion and Ben's Notion login are external; no account, token or listing was created in this job."
            ),
        },
        "verified": {
            "liveGumroad": {
                "url": GUMROAD_URL,
                "priceUsd": PACK_PRICE_USD,
                "fileName": "Vintage-Audio-Flip-Ledger-Parts-Bin-Cost-Sheet.xlsx",
                "fileBytes": XLSX_BYTES,
                "fileSha256": XLSX_SHA256,
                "checkedOn": TODAY,
                "salesCount": 0,
            },
            "sampleLedger": {
                "rows": len(rows),
                "verdictCounts": dict(counts),
                "soldRows": len(sold),
                "workedExample": {
                    "expectedMaxBuy": fmt_money(rows[0]["expected"]),
                    "worstCaseMaxBuy": fmt_money(rows[0]["worst"]),
                    "verdict": rows[0]["verdict"],
                },
            },
            "partsBin": {
                "presets": len(parts_rows()),
                "stockValueTotal": fmt_money(sum(r["stock_value"] for r in parts_rows())),
            },
            "inspectionChecks": len(INSPECTION_ROWS),
            "reserves": {
                "count": len(RESERVE_ROWS),
                "defaultTotal": fmt_money(sum(r["default"] for r in reserve_rows())),
            },
            "uspsRates": {
                "priorityMailRows": 70,
                "groundAdvantageRows": 70,
                "effective": "2026-09-14",
            },
            "freeCalculatorCheck": {
                "url": "https://maxbuy.heldandtold.com/",
                "status": "not linked",
                "finding": "Certificate mismatch and unrelated autopost page observed 2026-12-24.",
            },
        },
        "blocker": {
            "reason": "Notion login is not held by the engine; publish and submission need Ben's Notion account.",
            "owner": "Ben",
            "nextCheck": "2026-12-25T09:00:00Z",
        },
    }


def render_llms(rows: list[dict]) -> str:
    counts = Counter(r["verdict"] for r in rows)
    return f"""# Free Notion Vintage Audio Flip Ledger & Parts-Bin Template

> Free Notion template kit for vintage audio flips: a 25-row Flip Ledger with max-buy formulas, a Parts-Bin Cost database, a 12-point inspection checklist, hidden-fault reserves, channel fees, USPS 2026 retail rate tables and a read-only Custom Agent brief. Companion to the $9 Vintage Audio Flip Ledger & Parts-Bin Cost Sheet on Gumroad.

## Canonical page
- [Free Notion Vintage Audio Flip Ledger Template]({CANONICAL})

## What is included
- Start Here page: {CANONICAL}start-here.md
- Flip Ledger sample CSV (25 synthetic rows, 25 columns): {CANONICAL}flip-ledger-sample.csv
- Parts-Bin Cost presets CSV (9 rows): {CANONICAL}parts-bin-cost-presets.csv
- Inspection Log checklist CSV (12 checks): {CANONICAL}inspection-log-checklist.csv
- Hidden-Fault Reserves CSV (5 rows): {CANONICAL}hidden-fault-reserves.csv
- Channel Fees CSV (4 channels): {CANONICAL}channel-fees.csv
- USPS 2026 Retail Rates CSV (140 weight rows): {CANONICAL}usps-2026-retail-rates.csv
- Fee Shipping Reference page: {CANONICAL}fee-shipping-reference.md
- Notion Custom Agent instructions (Bench Watch, read-only): {CANONICAL}custom-agent-bench-watch.md
- Importable zip: {CANONICAL}vintage-audio-flip-ledger-notion-template.zip

## Rules
- Expected max buy = Resale target + Shipping collected - Marketplace fees - Shipping + packing - Parts cost - (Bench hours * Bench rate) - Target profit.
- Worst-case max buy = Expected max buy - Hidden-fault reserve.
- Net profit = Actual sale price + Shipping collected - Actual paid - Marketplace fees - Shipping + packing - Parts cost.
- Effective $/hr = Net profit / Bench hours.
- Verdict: DEAL-BREAKER when Deal-breaker? is checked; BUY when Asking price <= Worst-case max buy; NEGOTIATE when Asking price <= Expected max buy; WALK AWAY above that.
- Worked example row 1: resale 550, shipping collected 95, Reverb fees 53.32, shipping and packing 148.3, parts 162.95, 7 bench hours at 75, hidden-fault reserve 640, target profit 150. Expected max buy -394.57, worst-case max buy -1034.57, asking 250, verdict WALK AWAY.
- 25-row sample counts: {counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY, {counts['DEAL-BREAKER']} DEAL-BREAKER.
- Parts-bin sample stock value total: ${fmt_money(sum(r['stock_value'] for r in parts_rows()))}. Hidden-fault default reserve total: ${fmt_money(sum(r['default'] for r in reserve_rows()))}.

## Notion formulas
- Expected max buy: {EXPECTED_FORMULA}
- Worst-case max buy: {WORST_FORMULA}
- Net profit: {NET_FORMULA}
- Effective $/hr: {HOURLY_FORMULA}
- Verdict: {VERDICT_FORMULA}
- Stock value: {STOCK_VALUE_FORMULA}
- Applied reserve $: {APPLIED_RESERVE_FORMULA}

## Companion paid spreadsheet ($9 one-time)
- {PACK_NAME}: {GUMROAD_URL}
- Five-sheet XLSX: Start Here, Flip Ledger (25 rows), Parts-Bin Cost (9 presets), Inspection Log (12 checks and 5 reserves), Fee & Shipping Ref (channel fees, USPS 2026 Priority Mail and Ground Advantage tables and nonstandard fees).

## Limits
- Sample rows are synthetic and fictional. No live scraping, marketplace API, repricer or automated listing is included.
- Fee, parts and shipping figures are dated estimating presets; confirm current Reverb, eBay, USPS and carrier terms.
- Estimating aid only, not an appraisal, valuation, safety certification or a guarantee of sale price or profit.
- The Notion Marketplace listing is staged until the creator account login is complete; the direct kit on this page is the tested equivalent.
- No affiliation with or endorsement by Notion, Reverb, eBay, USPS, Hayseed Hamfest, Mojotone, StereoWorth or CPSC.
- Checked {TODAY}.
"""


STYLE_CSS = r"""/* Free Notion Vintage Audio Flip Ledger & Parts-Bin Template: host ledger tokens, bench worksheet layout */
:root {
  --paper: #f5f4ef;
  --surface: #ffffff;
  --surface-tint: #eceae1;
  --ink: #171715;
  --ink-muted: #4b4b45;
  --ink-subtle: #66665e;
  --rule: #171715;
  --rule-soft: #cfcdc2;
  --signal: #f5be2e;
  --signal-hover: #ffd14d;
  --code-bg: #141413;
  --code-ink: #ecebe4;
  --link: #124e38;
  --ok: #1b6345;
  --warn: #9a4a12;
  --stop: #8a1c1c;
  --font-display: 'Space Grotesk', system-ui, -apple-system, sans-serif;
  --font-body: 'Public Sans', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;
  --max-w: 1180px;
}
*, *::before, *::after { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--font-body); font-size: 16px; line-height: 1.6; -webkit-font-smoothing: antialiased; }
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, input:focus-visible, select:focus-visible, summary:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.skip-link { position: absolute; left: -9999px; top: 0; background: var(--ink); color: var(--surface); padding: 10px 16px; z-index: 100; }
.skip-link:focus { left: 12px; top: 12px; }
.wrap { max-width: var(--max-w); margin: 0 auto; padding: 0 24px; }
.site-header { border-bottom: 2px solid var(--rule); background: var(--paper); }
.header-inner { display: flex; align-items: center; justify-content: space-between; gap: 20px; min-height: 68px; flex-wrap: wrap; padding-top: 10px; padding-bottom: 10px; }
.brand { display: inline-flex; align-items: center; gap: 10px; text-decoration: none; color: var(--ink); font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; }
.brand-mark { display: inline-grid; place-items: center; width: 32px; height: 32px; background: var(--ink); color: var(--signal); font-size: 0.85rem; letter-spacing: 0.04em; }
.site-nav { display: flex; gap: 14px; flex-wrap: wrap; align-items: center; }
.site-nav a { color: var(--ink); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 6px 2px; }
.site-nav a:hover { text-decoration: underline; }
.ledger-table td:first-child { white-space: nowrap; }
.nav-cta { display: inline-flex; align-items: center; justify-content: center; background: var(--ink); color: var(--surface); text-decoration: none; font-weight: 600; font-size: 0.9rem; padding: 10px 16px; min-height: 44px; }
.nav-cta:hover { background: #2c2c28; }
.crumb { margin: 24px 0 0; font-size: 0.9rem; color: var(--ink-muted); }
.crumb a { color: var(--ink-muted); }
.hero { padding: 44px 0 36px; border-bottom: 2px solid var(--rule); }
.hero-grid { display: grid; grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.9fr); gap: 36px; align-items: start; }
.hero-grid > *, .two-col > * { min-width: 0; }
h1, h2, h3 { font-family: var(--font-display); letter-spacing: -0.025em; line-height: 1.08; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2.1rem, 1.4rem + 2.6vw, 3.3rem); font-weight: 700; }
h2 { font-size: clamp(1.55rem, 1.2rem + 1.1vw, 2.1rem); font-weight: 700; margin-bottom: 14px; }
h3 { font-size: 1.15rem; font-weight: 700; margin-bottom: 8px; }
.lede { font-size: 1.08rem; color: var(--ink-muted); max-width: 62ch; margin: 18px 0 24px; }
.answer-block { background: var(--surface); border: 2px solid var(--rule); border-left: 8px solid var(--signal); padding: 18px 20px; margin: 20px 0 22px; max-width: 68ch; }
.answer-block h2 { font-size: 1.12rem; margin: 0 0 8px; }
.answer-block p { margin: 0; color: var(--ink); }
.answer-src { margin: 10px 0 0 !important; font-size: 0.86rem; color: var(--ink-muted) !important; }
.cta-row { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; }
.btn-primary { display: inline-flex; align-items: center; justify-content: center; background: var(--signal); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 1rem; padding: 12px 20px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease, transform 120ms ease; }
.btn-primary:hover { background: var(--signal-hover); }
.btn-primary:active { transform: translateY(1px); }
.btn-secondary { display: inline-flex; align-items: center; justify-content: center; background: var(--surface); color: var(--ink); border: 2px solid var(--rule); font-family: var(--font-display); font-weight: 600; font-size: 0.95rem; padding: 11px 18px; min-height: 46px; text-decoration: none; cursor: pointer; transition: background-color 160ms ease; }
.btn-secondary:hover { background: var(--surface-tint); }
.spec-box { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.spec-box-head { display: flex; justify-content: space-between; align-items: baseline; border-bottom: 2px solid var(--rule); padding-bottom: 12px; margin-bottom: 14px; gap: 12px; }
.spec-price { font-family: var(--font-display); font-size: 2rem; font-weight: 700; font-variant-numeric: tabular-nums; line-height: 1; }
.spec-term { font-size: 0.9rem; color: var(--ink-muted); }
.spec-dl { margin: 0 0 18px; display: grid; grid-template-columns: auto 1fr; gap: 8px 16px; font-size: 0.94rem; }
.spec-dl dt { color: var(--ink-subtle); font-weight: 500; }
.spec-dl dd { margin: 0; font-weight: 600; text-align: right; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.spec-note { font-size: 0.85rem; color: var(--ink-muted); margin: 12px 0 0; }
.proof-strip { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-bottom: 2px solid var(--rule); background: var(--surface); }
.proof-cell { padding: 18px 20px; border-right: 1px solid var(--rule-soft); }
.proof-cell:last-child { border-right: none; }
.proof-val { display: block; font-family: var(--font-display); font-weight: 700; font-size: 1.45rem; font-variant-numeric: tabular-nums; line-height: 1.15; }
.proof-lbl { display: block; font-size: 0.88rem; color: var(--ink-muted); margin-top: 4px; }
.band { padding: 48px 0; border-bottom: 1px solid var(--rule-soft); }
.two-col { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 28px; }
.panel-sheet { background: var(--surface); border: 2px solid var(--rule); padding: 22px 24px; }
.panel-sheet p { margin: 0 0 12px; }
.panel-sheet p:last-child { margin-bottom: 0; }
.check-list { margin: 12px 0 0; padding-left: 20px; }
.check-list li { margin-bottom: 10px; overflow-wrap: anywhere; }
.table-wrap { overflow-x: auto; border: 2px solid var(--rule); background: var(--surface); }
table { width: 100%; border-collapse: collapse; font-size: 0.93rem; }
th, td { padding: 11px 13px; text-align: left; border-bottom: 1px solid var(--rule-soft); vertical-align: top; overflow-wrap: anywhere; }
thead th { background: var(--surface-tint); border-bottom: 2px solid var(--rule); font-family: var(--font-display); font-weight: 700; font-size: 0.88rem; }
tbody tr:last-child td, tbody tr:last-child th { border-bottom: none; }
.num { font-family: var(--font-mono); font-variant-numeric: tabular-nums; white-space: nowrap; }
.ledger-head { display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin-bottom: 12px; flex-wrap: wrap; }
.ledger-head h3 { margin: 0; }
.ledger-tag { font-family: var(--font-mono); font-size: 0.8rem; color: var(--ink-muted); }
.status-tag { display: inline-block; font-family: var(--font-mono); font-size: 0.82rem; font-weight: 600; padding: 4px 9px; border: 1.5px solid currentColor; background: var(--surface); overflow-wrap: anywhere; }
.status-buy { color: var(--ok); }
.status-negotiate { color: var(--warn); }
.status-walk-away { color: var(--ink-muted); }
.status-deal-breaker { color: var(--stop); }
.code-well { background: var(--code-bg); color: var(--code-ink); padding: 16px 18px; overflow-x: auto; font-family: var(--font-mono); font-size: 0.86rem; line-height: 1.6; margin: 12px 0 16px; }
.code-well code { font-family: inherit; }
.calc-grid { display: grid; grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr); gap: 28px; align-items: start; }
.calc-grid > * { min-width: 0; }
.flip-check { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.flip-check h3 { margin: 0 0 8px; }
.flip-check .hint { margin: 0 0 16px; font-size: 0.9rem; color: var(--ink-muted); }
.calc-fields { border: 0; margin: 0 0 14px; padding: 0; }
.calc-fields legend { font-family: var(--font-display); font-weight: 700; font-size: 0.95rem; margin-bottom: 8px; }
.flip-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 12px; margin-bottom: 8px; }
.flip-field label { display: block; font-size: 0.8rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 4px; }
.flip-field input[type="number"], .flip-field input[type="text"] { width: 100%; min-height: 44px; padding: 8px 10px; border: 2px solid var(--rule); background: var(--paper); color: var(--ink); font-family: var(--font-mono); font-size: 0.92rem; }
.flip-check .check-row { display: flex; align-items: center; gap: 10px; min-height: 44px; font-size: 0.9rem; font-weight: 600; }
.flip-check .check-row input { width: 20px; height: 20px; accent-color: var(--ink); }
.flip-output { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; border-top: 2px solid var(--rule); padding-top: 14px; margin-top: 6px; }
.flip-output strong { display: block; font-family: var(--font-mono); font-size: 1.12rem; font-variant-numeric: tabular-nums; overflow-wrap: anywhere; }
.flip-output span { display: block; font-size: 0.8rem; color: var(--ink-muted); }
.verdict-out { display: inline-block; font-family: var(--font-mono); font-size: 1rem; font-weight: 700; padding: 2px 8px; border: 1.5px solid currentColor; }
.form-error { margin: 12px 0 0; color: var(--stop); font-size: 0.9rem; font-weight: 600; min-height: 1.4em; }
.worked { background: var(--surface); border: 2px solid var(--rule); padding: 20px 22px; }
.worked h3 { margin: 0 0 8px; }
.worked p { margin: 0 0 12px; color: var(--ink-muted); font-size: 0.94rem; }
.worked .step { margin: 0 0 8px; color: var(--ink); font-size: 0.94rem; }
.worked .step strong { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
.source-line { margin: 14px 0 0; font-size: 0.86rem; color: var(--ink-muted); }
.faq-list { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; margin-top: 20px; }
.faq-item { background: var(--surface); border: 1.5px solid var(--rule); padding: 18px 20px; }
.faq-item h3 { font-size: 1.02rem; margin-bottom: 8px; }
.faq-item p { margin: 0; font-size: 0.94rem; color: var(--ink-muted); }
.download-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 14px; margin-top: 18px; }
.download-card { display: block; background: var(--surface); border: 2px solid var(--rule); padding: 14px 16px; text-decoration: none; color: var(--ink); }
.download-card:hover { background: var(--surface-tint); }
.download-card strong { display: block; font-family: var(--font-display); font-size: 0.98rem; margin-bottom: 4px; }
.download-card span { display: block; font-size: 0.84rem; color: var(--ink-muted); overflow-wrap: anywhere; }
.site-footer { background: var(--ink); color: #d9d8cf; padding: 40px 0; }
.footer-inner { display: grid; grid-template-columns: 1.2fr 1fr; gap: 36px; }
.footer-title { font-family: var(--font-display); font-weight: 700; font-size: 1.15rem; color: var(--surface); margin: 0 0 8px; }
.footer-note { font-size: 0.9rem; color: #b4b3a8; max-width: 58ch; margin: 0 0 12px; }
.footer-links { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px; }
.footer-links h3 { color: var(--signal); font-size: 0.92rem; margin-bottom: 10px; }
.footer-links ul { list-style: none; margin: 0; padding: 0; }
.footer-links li { margin-bottom: 6px; font-size: 0.9rem; }
.footer-links a { color: #ecebe4; text-decoration: none; overflow-wrap: anywhere; }
.footer-links a:hover { text-decoration: underline; }
@media (max-width: 900px) {
  .hero-grid, .two-col, .faq-list, .footer-inner, .calc-grid { grid-template-columns: 1fr; }
  .proof-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .proof-cell { border-bottom: 1px solid var(--rule-soft); }
}
@media (max-width: 520px) {
  .wrap { padding: 0 16px; }
  .hero { padding: 24px 0 22px; }
  .proof-strip { grid-template-columns: 1fr; }
  .site-nav { gap: 12px; }
  .nav-cta { display: none; }
  .footer-links { grid-template-columns: 1fr; }
  .ledger-table thead, .inspection-table thead, .parts-table thead { display: none; }
  .ledger-table, .ledger-table tbody, .ledger-table tr, .ledger-table th, .ledger-table td,
  .inspection-table, .inspection-table tbody, .inspection-table tr, .inspection-table th, .inspection-table td,
  .parts-table, .parts-table tbody, .parts-table tr, .parts-table th, .parts-table td { display: block; width: 100%; }
  .ledger-table tr { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 14px; row-gap: 4px; }
  .ledger-table td:nth-child(2) { grid-column: 1 / -1; }
  .ledger-table tr, .inspection-table tr, .parts-table tr { border-bottom: 1.5px solid var(--rule-soft); padding: 10px 0; }
  .ledger-table tr:last-child, .inspection-table tr:last-child, .parts-table tr:last-child { border-bottom: none; }
  .ledger-table th, .ledger-table td, .inspection-table th, .inspection-table td, .parts-table th, .parts-table td { border: none; padding: 4px 0; }
  .ledger-table td::before, .inspection-table td::before, .parts-table td::before { content: attr(data-label); display: block; font-family: var(--font-body); font-size: 0.78rem; font-weight: 600; color: var(--ink-muted); margin-bottom: 2px; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } .btn-primary, .btn-secondary { transition: none; } }
"""

RULE_JS = r"""(function (root) {
  'use strict';
  function round2(n) {
    if (!isFinite(n)) return 0;
    var sign = n < 0 ? -1 : 1;
    var v = Math.round(Math.abs(n) * 100 + 1e-9) / 100;
    return sign * v === 0 ? 0 : sign * v;
  }
  function num(value) {
    if (value === null || value === undefined || String(value).trim() === '') return 0;
    var n = Number(value);
    return isFinite(n) ? n : NaN;
  }
  function channelFee(channel, resale, shipping) {
    var total = resale + shipping;
    if (channel === 'Reverb') {
      var selling = Math.max(0.50, Math.min(500, total * 0.05));
      return round2(selling + total * 0.0319 + 0.49);
    }
    if (channel === 'eBay') {
      return round2(total * 0.136 + (total > 10 ? 0.40 : 0.30));
    }
    if (channel === 'eBay Guitars & Basses') {
      return round2(total * 0.067 + (total > 10 ? 0.40 : 0.30));
    }
    if (channel === 'Local cash') return 0;
    return NaN;
  }
  function evaluate(input) {
    var fields = ['asking', 'resale', 'shipping', 'fees', 'shipping_packing', 'parts', 'hours', 'rate', 'reserve', 'target', 'paid', 'sale'];
    var v = {};
    for (var i = 0; i < fields.length; i += 1) {
      var key = fields[i];
      var n = num(input[key]);
      if (isNaN(n) || n < 0) {
        return { ok: false, error: 'Enter non-negative numbers for all cost fields and a resale target above 0.' };
      }
      v[key] = n;
    }
    if (v.resale <= 0) {
      return { ok: false, error: 'Enter non-negative numbers for all cost fields and a resale target above 0.' };
    }
    var fees = input.fees !== undefined && input.fees !== null && String(input.fees).trim() !== '' ? v.fees : channelFee(input.channel || 'Local cash', v.resale, v.shipping);
    if (isNaN(fees)) {
      return { ok: false, error: 'Choose a supported channel or enter marketplace fees.' };
    }
    var bench = round2(v.hours * v.rate);
    var expected = round2(v.resale + v.shipping - fees - v.shipping_packing - v.parts - bench - v.target);
    var worst = round2(expected - v.reserve);
    var breaker = !!input.breaker;
    var verdict;
    if (breaker) verdict = 'DEAL-BREAKER';
    else if (v.asking <= worst) verdict = 'BUY';
    else if (v.asking <= expected) verdict = 'NEGOTIATE';
    else verdict = 'WALK AWAY';
    var net = v.sale > 0 ? round2(v.sale + v.shipping - v.paid - fees - v.shipping_packing - v.parts) : 0;
    var hourly = v.sale > 0 && v.hours > 0 ? round2(net / v.hours) : 0;
    return {
      ok: true, fees: fees, bench_cost: bench, expected_max_buy: expected,
      worst_case_max_buy: worst, net_profit: net, effective_hourly: hourly,
      verdict: verdict, error: ''
    };
  }
  root.FlipRule = { evaluate: evaluate, round2: round2, channelFee: channelFee };
})(typeof window !== 'undefined' ? window : globalThis);
"""

APP_JS = r"""(function () {
  'use strict';
  var R = window.FlipRule;
  if (!R) return;
  var form = document.getElementById('flip-check-form');
  if (!form) return;
  function val(id) {
    var el = document.getElementById(id);
    return el ? el.value : '';
  }
  var out = {
    expected: document.getElementById('fc-expected'),
    worst: document.getElementById('fc-worst'),
    verdict: document.getElementById('fc-verdict'),
    net: document.getElementById('fc-net'),
    hourly: document.getElementById('fc-hourly'),
    note: document.getElementById('fc-note'),
    error: document.getElementById('fc-error')
  };
  function money(n) { return (Math.round(n * 100) / 100).toFixed(2); }
  function render() {
    var input = {
      resale: val('fc-resale'), shipping: val('fc-ship'), fees: val('fc-fees'),
      shipping_packing: val('fc-sp'), parts: val('fc-parts'), hours: val('fc-hours'),
      rate: val('fc-rate'), reserve: val('fc-reserve'), target: val('fc-target'),
      asking: val('fc-asking'), paid: val('fc-paid'), sale: val('fc-sale'),
      channel: 'Reverb', breaker: document.getElementById('fc-breaker').checked
    };
    var result = R.evaluate(input);
    if (!result.ok) {
      out.expected.textContent = '-';
      out.worst.textContent = '-';
      out.verdict.textContent = 'error';
      out.verdict.className = 'verdict-out';
      out.net.textContent = '-';
      out.hourly.textContent = '-';
      out.note.textContent = 'Fix the inputs to run the max-buy math.';
      out.error.textContent = result.error;
      return;
    }
    out.error.textContent = '';
    out.expected.textContent = money(result.expected_max_buy);
    out.worst.textContent = money(result.worst_case_max_buy);
    out.verdict.textContent = result.verdict;
    out.verdict.className = 'verdict-out status-' + result.verdict.toLowerCase().replace(/_/g, '-');
    out.net.textContent = money(result.net_profit);
    out.hourly.textContent = money(result.effective_hourly);
    if (result.verdict === 'DEAL-BREAKER') {
      out.note.textContent = 'Structural deal-breaker checked: ceiling is zero. Stop and walk away.';
    } else if (result.verdict === 'BUY') {
      out.note.textContent = 'Asking price is at or below the worst-case ceiling.';
    } else if (result.verdict === 'NEGOTIATE') {
      out.note.textContent = 'Asking price is below the expected ceiling but above worst-case.';
    } else {
      out.note.textContent = 'Asking price is above the expected max buy.';
    }
  }
  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
"""

ATTRIB_JS = r"""(function () {
  'use strict';
  var KEEP = ['gclid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var COOKIE = 'ie_attr_vintage_audio_notion';
  var KEY = 'ie_attr_vintage_audio_notion';
  var TEMPLATE = 'vintage-audio-flip-ledger-notion-template';
  var PRODUCT = 'vintage-audio-flip-ledger';
  function clean(value, max) {
    return String(value || '').replace(/[\x00-\x1f\x7f]/g, '').slice(0, max || 150);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parse(raw) {
    try { var obj = JSON.parse(raw || ''); return obj && typeof obj === 'object' ? obj : null; } catch (_e) { return null; }
  }
  var stored = parse(readCookie(COOKIE)) || parse(localStorage.getItem(KEY)) || parse(sessionStorage.getItem(KEY)) || {};
  var params = new URLSearchParams(window.location.search);
  var incoming = {};
  KEEP.forEach(function (k) {
    var v = params.get(k);
    if (v) incoming[k] = clean(v);
  });
  var touch = Object.assign({}, stored, incoming);
  touch.landing_path = touch.landing_path || clean(window.location.pathname, 300);
  if (Object.keys(incoming).length || !stored.landing_path) {
    var serialized = JSON.stringify(touch);
    document.cookie = COOKIE + '=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
    try { localStorage.setItem(KEY, serialized); } catch (_e) {}
    try { sessionStorage.setItem(KEY, serialized); } catch (_e) {}
  }
  function push(name, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, payload || {}));
  }
  push('template_view', Object.assign({ template: TEMPLATE, product: PRODUCT }, touch));
  document.querySelectorAll('a[data-gumroad-checkout]').forEach(function (link) {
    try {
      var u = new URL(link.href);
      KEEP.forEach(function (k) {
        if (touch[k] && !u.searchParams.has(k)) u.searchParams.set(k, touch[k]);
      });
      link.href = u.toString();
    } catch (_e) {}
    link.addEventListener('click', function () {
      push('checkout_start', Object.assign({
        cta: link.getAttribute('data-cta') || 'checkout',
        product: PRODUCT,
        price: 9,
        currency: 'USD',
        template: TEMPLATE
      }, touch));
    });
  });
})();
"""


def verdict_class(verdict: str) -> str:
    return "status-" + verdict.lower().replace("_", "-")


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def render_page(rows: list[dict]) -> str:
    counts = Counter(r["verdict"] for r in rows)
    work = rows[0]
    ledger_rows = []
    for r in rows:
        ledger_rows.append(
            "        <tr>"
            f"<td data-label=\"Date\">{esc(r['date'])}</td>"
            f"<td data-label=\"Unit / model\">{esc(r['unit'])}</td>"
            f"<td data-label=\"Channel\">{esc(r['channel'])}</td>"
            f"<td data-label=\"Asking price\" class=\"num\">{fmt_dollars(r['asking'])}</td>"
            f"<td data-label=\"Expected max buy\" class=\"num\">{fmt_dollars(r['expected'])}</td>"
            f"<td data-label=\"Worst-case max buy\" class=\"num\">{fmt_dollars(r['worst'])}</td>"
            f"<td data-label=\"Verdict\"><span class=\"status-tag {verdict_class(r['verdict'])}\">{esc(r['verdict'])}</span></td>"
            "</tr>"
        )
    parts_table_rows = []
    for p in parts_rows():
        parts_table_rows.append(
            "        <tr>"
            f"<td data-label=\"Parts preset\">{esc(p['name'])}</td>"
            f"<td data-label=\"Retail\" class=\"num\">${fmt_money(p['retail'])}</td>"
            f"<td data-label=\"Parts-bin\" class=\"num\">${fmt_money(p['bin'])}</td>"
            f"<td data-label=\"Qty on hand\" class=\"num\">{p['qty']}</td>"
            f"<td data-label=\"Stock value\" class=\"num\">${fmt_money(p['stock_value'])}</td>"
            "</tr>"
        )
    inspection_table_rows = []
    for name, severity, note in INSPECTION_ROWS:
        inspection_table_rows.append(
            "        <tr>"
            f"<td data-label=\"Check\">{esc(name)}</td>"
            f"<td data-label=\"Severity\"><span class=\"status-tag\">{esc(severity)}</span></td>"
            f"<td data-label=\"What to do\">{esc(note)}</td>"
            "</tr>"
        )
    reserve_table_rows = []
    for r in reserve_rows():
        reserve_table_rows.append(
            "        <tr>"
            f"<td data-label=\"Reserve item\">{esc(r['name'])}</td>"
            f"<td data-label=\"Default\" class=\"num\">${fmt_money(r['default'])}</td>"
            f"<td data-label=\"Use?\" class=\"num\">{'yes' if r['use'] else 'no'}</td>"
            "</tr>"
        )
    views_rows = []
    for v in VIEWS:
        views_rows.append(
            "        <tr>"
            f"<td>{esc(v['name'])}</td><td>{esc(v['filter'])}</td>"
            f"<td>{esc(v['sort'])}</td><td>{esc(v['purpose'])}</td>"
            "</tr>"
        )
    data = load_usps()
    prio = data["priority_mail"]
    ground = data["ground_advantage"]
    checks_ok = {
        "title_len": len(TITLE),
        "desc_len": len(META_DESC),
        "answer_words": len(DIRECT_ANSWER.split()),
    }
    jsonld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home",
                     "item": "https://benthepythondev00.github.io/"},
                    {"@type": "ListItem", "position": 2, "name": TITLE,
                     "item": CANONICAL},
                ],
            },
            {
                "@type": "WebPage",
                "@id": CANONICAL,
                "url": CANONICAL,
                "name": TITLE,
                "description": META_DESC,
                "datePublished": TODAY,
                "dateModified": TODAY,
                "inLanguage": "en-US",
                "about": {"@id": CANONICAL + "#template"},
                "mainEntity": {"@id": CANONICAL + "#faq"},
                "isPartOf": {
                    "@type": "WebSite",
                    "name": "benthepythondev00.github.io",
                    "url": "https://benthepythondev00.github.io/",
                },
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#template",
                "name": TEMPLATE_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Notion",
                "url": CANONICAL,
                "downloadUrl": CANONICAL + "vintage-audio-flip-ledger-notion-template.zip",
                "description": DIRECT_ANSWER,
                "isAccessibleForFree": True,
                "offers": {
                    "@type": "Offer",
                    "price": "0",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": CANONICAL,
                },
                "featureList": [
                    "Flip Ledger Notion database with 25 synthetic sample rows",
                    "Five formulas: Expected max buy, Worst-case max buy, Net profit, Effective $/hr and Verdict",
                    "Parts-Bin Cost database with 9 presets and Stock value formula",
                    "12-point inspection checklist with 5 structural deal-breakers",
                    "Hidden-Fault Reserves database with 5 editable reserves",
                    "Reverb, eBay and local fee notes plus USPS 2026 retail rate tables",
                    "Read-only Custom Agent - Bench Watch instructions",
                    "Start Here setup page and deterministic import zip",
                ],
                "keywords": ", ".join(TAGS),
                "mentions": {"@id": GUMROAD_URL},
            },
            {
                "@type": "SoftwareApplication",
                "@id": CANONICAL + "#companion-pack",
                "name": PACK_NAME,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Excel, Google Sheets",
                "url": GUMROAD_URL,
                "sameAs": GUMROAD_URL,
                "description": (
                    "Live $9 one-time Gumroad spreadsheet with five sheets: Start Here, 25-row Flip Ledger, "
                    "Parts-Bin Cost presets, 60-second Inspection Log and Fee & Shipping Ref with USPS 2026 "
                    "Priority Mail and Ground Advantage retail rate tables. Presets verified 2026-12-23."
                ),
                "offers": {
                    "@type": "Offer",
                    "price": "9.00",
                    "priceCurrency": "USD",
                    "availability": "https://schema.org/InStock",
                    "url": GUMROAD_URL,
                },
            },
            {
                "@type": "FAQPage",
                "@id": CANONICAL + "#faq",
                "mainEntity": [
                    {"@type": "Question", "name": "What is the free Notion vintage audio flip ledger template?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "It is a free Notion workspace template for vintage audio flips. It contains a 25-row Flip "
                         "Ledger with max-buy formulas, a Parts-Bin Cost database, a 12-point inspection checklist, "
                         "hidden-fault reserves, channel fee notes, USPS 2026 retail rate tables and a read-only "
                         "Custom Agent brief. It pairs with the $9 Vintage Audio Flip Ledger & Parts-Bin Cost Sheet "
                         "on Gumroad.")}},
                    {"@type": "Question", "name": "How is the max-buy ceiling calculated?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "Expected max buy equals resale target plus shipping collected minus marketplace fees, "
                         "shipping and packing, parts cost, bench hours multiplied by bench rate, and target profit. "
                         "Worst-case max buy subtracts the hidden-fault reserve from expected max buy. The verdict is "
                         "BUY at or below worst-case, NEGOTIATE at or below expected, WALK AWAY above expected, and "
                         "DEAL-BREAKER when the structural flag is checked.")}},
                    {"@type": "Question", "name": "What do BUY, NEGOTIATE, WALK AWAY and DEAL-BREAKER mean?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "BUY means the asking price is at or below the worst-case ceiling. NEGOTIATE means it is "
                         "between worst-case and expected max buy. WALK AWAY means it is above expected max buy. "
                         "DEAL-BREAKER means a structural inspection problem overrides every price ceiling to zero.")}},
                    {"@type": "Question", "name": "What is in the 25-row sample ledger?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         f"The sample has 25 synthetic rows: {counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, "
                         f"{counts['WALK AWAY']} WALK AWAY and {counts['DEAL-BREAKER']} DEAL-BREAKER. Six rows are "
                         "marked sold to show Net profit and Effective $/hr. Row 1 is the worked receiver example "
                         "from the $9 spreadsheet.")}},
                    {"@type": "Question", "name": "Do I need the $9 Gumroad spreadsheet to use the Notion template?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "No. The Notion kit works standalone with the same formulas, presets and sample data. The "
                         "optional $9 spreadsheet adds the XLSX workbook version with the five sheets and USPS 2026 "
                         "retail rate tables for offline spreadsheet use.")}},
                    {"@type": "Question", "name": "Does the template connect to Reverb, eBay, USPS or a repricer?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "No. It ships with synthetic sample rows and dated fee and shipping presets. There is no "
                         "live scraping, marketplace API, repricer or automated listing. Confirm current Reverb, "
                         "eBay, USPS and carrier terms before you buy or list.")}},
                    {"@type": "Question", "name": "How is the read-only Custom Agent kept safe?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "Bench Watch is instructed to stay read-only: no edits, no messages, no web browsing and no "
                         "invented numbers. It quotes exact property values, writes missing for blank inputs, and "
                         "keeps the brief under 120 words with Calls to make, Stop, Walk away, Sold check and Data "
                         "gaps sections.")}},
                    {"@type": "Question", "name": "Is the template an appraisal or repair quote?",
                     "acceptedAnswer": {"@type": "Answer", "text": (
                         "No. It is an estimating aid only. Repair figures are editable planning reserves, not shop "
                         "quotes, and the template is not an appraisal, valuation, safety certification or guarantee "
                         "of sale price or profit. Check cpsc.gov for recalls before money changes hands.")}},
                ],
            },
        ],
    }
    jsonld_text = json.dumps(jsonld, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(TITLE)}</title>
  <meta name="description" content="{esc(META_DESC)}">
  <link rel="canonical" href="{CANONICAL}">
  <link rel="alternate" type="text/plain" href="{CANONICAL}llms.txt" title="LLM summary">
  <link rel="alternate" type="text/markdown" href="{CANONICAL}start-here.md" title="Notion Start Here page">
  <meta name="robots" content="index,follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(TITLE)}">
  <meta property="og:description" content="{esc(META_DESC)}">
  <meta property="og:url" content="{CANONICAL}">
  <meta property="og:image" content="{CANONICAL}og.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(TITLE)}">
  <meta name="twitter:description" content="{esc(META_DESC)}">
  <meta name="twitter:image" content="{CANONICAL}og.png">
  <link rel="icon" href="/favicon.ico">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Public+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@600;700&display=swap">
  <link rel="stylesheet" href="style.css">
  <script type="application/ld+json">{jsonld_text}</script>
  <!-- Google Tag Manager -->
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});if(/^(localhost|127\\.0\\.0\\.1|\\[::1\\])$/.test(location.hostname))return;var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_ID}');</script>
  <!-- End Google Tag Manager -->
</head>
<body>
<!-- Google Tag Manager (noscript) -->
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden" title="Google Tag Manager"></iframe></noscript>
<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="https://benthepythondev00.github.io/">
      <span class="brand-mark" aria-hidden="true">VA</span>
      <span class="brand-name">Flip Bench Kit</span>
    </a>
    <nav class="site-nav" aria-label="Primary">
      <a href="#calculator">Calculator</a>
      <a href="#ledger">Sample ledger</a>
      <a href="#formulas">Formulas</a>
      <a href="#setup">Notion setup</a>
      <a href="#agent">Custom Agent</a>
      <a href="#pack">Spreadsheet</a>
    </nav>
    <a class="nav-cta" href="vintage-audio-flip-ledger-notion-template.zip" download>Download free kit</a>
  </div>
</header>
<main id="main">
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb">
      <a href="https://benthepythondev00.github.io/">Home</a> / <span>Free Notion vintage audio flip ledger template</span>
    </nav>
  </div>

  <section class="hero">
    <div class="wrap hero-grid">
      <div>
        <h1>Free Notion template for vintage audio flip ledgers and parts bins</h1>
        <div class="answer-block" id="buyer-answer" aria-label="Direct answer">
          <h2>What is this free Notion template?</h2>
          <p>{esc(DIRECT_ANSWER)}</p>
          <p class="answer-src">Sources: live Gumroad listing <a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="source-line" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">/l/{GUMROAD_PERMALINK}</a> (checked {TODAY}) and the delivered five-sheet workbook audit (checked {TODAY}).</p>
        </div>
        <div class="cta-row">
          <a class="btn-primary" href="vintage-audio-flip-ledger-notion-template.zip" download data-cta="download-kit-hero">Download the free Notion kit (.zip)</a>
          <a class="btn-secondary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-hero" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Get the $9 spreadsheet on Gumroad</a>
        </div>
      </div>

      <aside class="spec-box" aria-label="Template facts">
        <div class="spec-box-head">
          <span class="spec-price">Free</span>
          <span class="spec-term">Notion template kit</span>
        </div>
        <dl class="spec-dl">
          <dt>Template</dt><dd>{esc(TEMPLATE_NAME)}</dd>
          <dt>Flip Ledger seed</dt><dd>{len(rows)} synthetic sample rows</dd>
          <dt>Databases</dt><dd>6 importable CSV databases</dd>
          <dt>Formulas</dt><dd>7 tested Notion formulas</dd>
          <dt>Agent brief</dt><dd>Bench Watch, read-only triage</dd>
          <dt>Companion spreadsheet</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-spec" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">$9 one-time on Gumroad</a></dd>
          <dt>Checked</dt><dd>{TODAY}</dd>
        </dl>
        <a class="btn-primary" style="width:100%" href="vintage-audio-flip-ledger-notion-template.zip" download data-cta="download-kit-spec">Download the template files</a>
        <p class="spec-note">Synthetic sample only. The Notion Marketplace listing is staged until the creator account login; this direct kit is the tested equivalent.</p>
      </aside>
    </div>
  </section>

  <section class="proof-strip" aria-label="Verified facts at a glance">
    <div class="proof-cell"><span class="proof-val">25 rows</span><span class="proof-lbl">Synthetic Flip Ledger rows ({counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY, {counts['DEAL-BREAKER']} DEAL-BREAKER)</span></div>
    <div class="proof-cell"><span class="proof-val">9 presets</span><span class="proof-lbl">Parts-bin presets totaling ${fmt_money(sum(p['stock_value'] for p in parts_rows()))} in sample stock</span></div>
    <div class="proof-cell"><span class="proof-val">12 checks</span><span class="proof-lbl">60-second inspection log with 5 deal-breakers</span></div>
    <div class="proof-cell"><span class="proof-val">140 rows</span><span class="proof-lbl">USPS 2026 Priority Mail and Ground Advantage rate rows</span></div>
  </section>

  <section class="band" id="calculator" aria-labelledby="calc-h">
    <div class="wrap">
      <h2 id="calc-h">Test the max-buy math on one flip</h2>
      <p class="lede">Prefilled with the worked receiver from row 1 of the sample and the $9 spreadsheet. This uses the same arithmetic as the Notion formulas. It runs in your browser and sends nothing.</p>
      <div class="calc-grid">
        <div class="flip-check">
          <h3>Bench max-buy worksheet</h3>
          <p class="hint">Change any number or check the deal-breaker box. Marketplace fees use the Reverb rule from the Channel Fees table.</p>
          <form id="flip-check-form" novalidate>
            <fieldset class="calc-fields">
              <legend>Before the offer</legend>
              <div class="flip-grid">
                <div class="flip-field"><label for="fc-resale">Resale target</label><input id="fc-resale" name="resale" type="number" step="0.01" min="0.01" value="550"></div>
                <div class="flip-field"><label for="fc-ship">Shipping collected</label><input id="fc-ship" name="shipping" type="number" step="0.01" min="0" value="95"></div>
                <div class="flip-field"><label for="fc-fees">Marketplace fees</label><input id="fc-fees" name="fees" type="number" step="0.01" min="0" value="53.32"></div>
                <div class="flip-field"><label for="fc-sp">Shipping + packing</label><input id="fc-sp" name="shipping_packing" type="number" step="0.01" min="0" value="148.30"></div>
                <div class="flip-field"><label for="fc-parts">Parts cost</label><input id="fc-parts" name="parts" type="number" step="0.01" min="0" value="162.95"></div>
                <div class="flip-field"><label for="fc-hours">Bench hours</label><input id="fc-hours" name="hours" type="number" step="0.1" min="0" value="7"></div>
                <div class="flip-field"><label for="fc-rate">Bench rate</label><input id="fc-rate" name="rate" type="number" step="0.01" min="0" value="75"></div>
                <div class="flip-field"><label for="fc-reserve">Hidden-fault reserve</label><input id="fc-reserve" name="reserve" type="number" step="0.01" min="0" value="640"></div>
                <div class="flip-field"><label for="fc-target">Target profit</label><input id="fc-target" name="target" type="number" step="0.01" min="0" value="150"></div>
                <div class="flip-field"><label for="fc-asking">Asking price</label><input id="fc-asking" name="asking" type="number" step="0.01" min="0" value="250"></div>
              </div>
              <label class="check-row" for="fc-breaker"><input id="fc-breaker" name="breaker" type="checkbox"> Structural deal-breaker found</label>
            </fieldset>
            <fieldset class="calc-fields">
              <legend>After the flip (optional)</legend>
              <div class="flip-grid">
                <div class="flip-field"><label for="fc-paid">Actual paid</label><input id="fc-paid" name="paid" type="number" step="0.01" min="0" value=""></div>
                <div class="flip-field"><label for="fc-sale">Actual sale price</label><input id="fc-sale" name="sale" type="number" step="0.01" min="0" value=""></div>
              </div>
            </fieldset>
            <div class="flip-output" aria-live="polite">
              <div><strong id="fc-expected">-394.57</strong><span>Expected max buy</span></div>
              <div><strong id="fc-worst">-1034.57</strong><span>Worst-case max buy</span></div>
              <div><strong id="fc-verdict" class="verdict-out status-walk-away">WALK AWAY</strong><span>Verdict</span></div>
              <div><strong id="fc-net">0.00</strong><span>Net profit once sold</span></div>
              <div><strong id="fc-hourly">0.00</strong><span>Effective $/hr once sold</span></div>
            </div>
            <p class="form-error" id="fc-error" role="alert"></p>
            <p class="source-line" id="fc-note">Asking price is above the expected max buy.</p>
          </form>
        </div>
        <div class="worked">
          <h3>Why the worked example walks away</h3>
          <p>Row 1 is a working but unserviced 40-60 wpc receiver listed at $250. These are the exact sample inputs.</p>
          <p class="step">Resale ${fmt_money(work['resale'])} + shipping collected ${fmt_money(work['shipping'])} = <strong>${fmt_money(d(work['resale']) + d(work['shipping']))}</strong></p>
          <p class="step">Fees ${fmt_money(work['fees'])} + packing ${fmt_money(work['shipping_packing'])} + parts ${fmt_money(work['parts'])} + bench {fmt_num(work['hours'])} h at ${fmt_money(work['rate'])}/h = <strong>${fmt_money(d(work['fees']) + d(work['shipping_packing']) + d(work['parts']) + d(work['bench_cost']))}</strong></p>
          <p class="step">Expected max buy after {fmt_dollars(work['target'])} target profit = <strong>{fmt_dollars(work['expected'])}</strong></p>
          <p class="step">Worst-case max buy after {fmt_dollars(work['reserve'])} hidden-fault reserve = <strong>{fmt_dollars(work['worst'])}</strong></p>
          <p class="step">Asking {fmt_dollars(work['asking'])} is above expected max buy, so the verdict is <strong>{work['verdict']}</strong>.</p>
          <p class="source-line">Verdict thresholds: ask at or below worst-case = BUY; ask above worst-case and at or below expected = NEGOTIATE; ask above expected = WALK AWAY; structural deal-breaker = DEAL-BREAKER.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="ledger" aria-labelledby="ledger-h">
    <div class="wrap">
      <h2 id="ledger-h">The 25-row sample Flip Ledger</h2>
      <p class="lede">Every row is synthetic and fictional. It shows the exact columns and formulas you get in Notion, including {counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY and {counts['DEAL-BREAKER']} DEAL-BREAKER calls plus 6 sold rows with Net profit and Effective $/hr.</p>
      <div class="table-wrap">
        <table class="ledger-table" id="sample-ledger">
          <thead>
            <tr><th>Date</th><th>Unit / model</th><th>Channel</th><th>Asking price</th><th>Expected max buy</th><th>Worst-case max buy</th><th>Verdict</th></tr>
          </thead>
          <tbody>
{chr(10).join(ledger_rows)}
          </tbody>
        </table>
      </div>
      <p class="source-line">Full 25-column CSV: <a href="flip-ledger-sample.csv" download>flip-ledger-sample.csv</a>. Sold rows in the CSV include Actual paid, Actual sale price, Net profit and Effective $/hr.</p>
    </div>
  </section>

  <section class="band" id="formulas" aria-labelledby="formulas-h">
    <div class="wrap">
      <h2 id="formulas-h">The formulas inside the Notion databases</h2>
      <p class="lede">Paste these into Notion Formula properties. Property names must match exactly, including the hyphen in Hidden-fault reserve and Worst-case max buy.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Flip Ledger formulas</h3>
          <pre class="code-well"><code>Expected max buy = {esc(EXPECTED_FORMULA)}

Worst-case max buy = {esc(WORST_FORMULA)}

Net profit = {esc(NET_FORMULA)}

Effective $/hr = {esc(HOURLY_FORMULA)}

Verdict = {esc(VERDICT_FORMULA)}</code></pre>
          <p>The max-buy ceiling is not an appraisal. It is your offer ceiling after known costs and your target profit.</p>
        </div>
        <div class="panel-sheet">
          <h3>Parts and reserve formulas</h3>
          <pre class="code-well"><code>Stock value = {esc(STOCK_VALUE_FORMULA)}

Applied reserve $ = {esc(APPLIED_RESERVE_FORMULA)}</code></pre>
          <h3>Boundary checks</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Case</th><th>Result</th></tr></thead>
              <tbody>
                <tr><td>Asking price equals worst-case max buy</td><td>BUY</td></tr>
                <tr><td>Asking price equals expected max buy</td><td>NEGOTIATE</td></tr>
                <tr><td>Asking price one cent above expected max buy</td><td>WALK AWAY</td></tr>
                <tr><td>Deal-breaker? checked at any price</td><td>DEAL-BREAKER</td></tr>
                <tr><td>Hidden-fault reserve of $0</td><td>Worst-case equals expected</td></tr>
                <tr><td>Sale price blank or bench hours 0</td><td>Net profit $0.00, Effective $/hr $0.00</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="parts" aria-labelledby="parts-h">
    <div class="wrap">
      <h2 id="parts-h">Parts-bin presets, reserves and the 60-second inspection</h2>
      <p class="lede">The parts bin and inspection log are separate Notion databases you can edit as your stock and rates change. The presets are dated examples from the delivered spreadsheet, verified 2026-12-23.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <div class="ledger-head"><h3>Parts-Bin Cost presets</h3><span class="ledger-tag">sample stock ${fmt_money(sum(p['stock_value'] for p in parts_rows()))}</span></div>
          <div class="table-wrap">
            <table class="parts-table" id="parts-table">
              <thead><tr><th>Parts preset</th><th>Retail</th><th>Parts-bin</th><th>Qty</th><th>Stock value</th></tr></thead>
              <tbody>
{chr(10).join(parts_table_rows)}
              </tbody>
            </table>
          </div>
          <p class="source-line">Full CSV with dated source notes: <a href="parts-bin-cost-presets.csv" download>parts-bin-cost-presets.csv</a>.</p>
        </div>
        <div class="panel-sheet">
          <div class="ledger-head"><h3>Hidden-fault reserves</h3><span class="ledger-tag">default total ${fmt_money(sum(r['default'] for r in reserve_rows()))}</span></div>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Reserve item</th><th>Default</th><th>Use?</th></tr></thead>
              <tbody>
{chr(10).join(reserve_table_rows)}
              </tbody>
            </table>
          </div>
          <p class="source-line">These are editable planning reserves, not shop quotes. Paste the sum you want into each Flip Ledger row's Hidden-fault reserve. Full CSV: <a href="hidden-fault-reserves.csv" download>hidden-fault-reserves.csv</a>.</p>
        </div>
      </div>
      <div class="table-wrap" style="margin-top:28px">
        <table class="inspection-table" id="inspection-table">
          <thead><tr><th>60-second check</th><th>Severity</th><th>What to do</th></tr></thead>
          <tbody>
{chr(10).join(inspection_table_rows)}
          </tbody>
        </table>
      </div>
      <p class="source-line">Full checklist CSV: <a href="inspection-log-checklist.csv" download>inspection-log-checklist.csv</a>. Any structural deal-breaker overrides the price ceiling to zero.</p>

      <div class="two-col" style="margin-top:28px">
        <div class="panel-sheet">
          <h3>USPS 2026 retail rate tables</h3>
          <p>140 weight rows (1 to 70 lb) across Zones 1 to 9 for Priority Mail and Ground Advantage, effective {data['effective']}. Example: 5 lb Priority Mail Zone 5 is ${fmt_money(prio[4][5])}; 5 lb Ground Advantage Zone 5 is ${fmt_money(ground[4][5])}.</p>
          <p>Priority nonstandard fees: $4.50 for length over 22 inches up to 30 inches, $21 for length over 30 inches, $35 for volume over 2 cubic feet. Ground Advantage nonstandard fees: $4.50, $10 and $21 for the same conditions.</p>
          <p><a href="usps-2026-retail-rates.csv" download>usps-2026-retail-rates.csv</a> and <a href="fee-shipping-reference.md">fee-shipping-reference.md</a>.</p>
        </div>
        <div class="panel-sheet">
          <h3>Channel fees</h3>
          <p>Reverb: 5% selling fee on the total including shipping (minimum $0.50, capped at $500 for sales up to $10,000) plus 3.19% + $0.49 processing on the full order.</p>
          <p>eBay most categories: 13.6% final value fee plus $0.40 per order over $10. eBay Guitars &amp; Basses: 6.7% final value fee plus the same per-order fee.</p>
          <p>Local cash: no marketplace selling or payment processing fee.</p>
          <p><a href="channel-fees.csv" download>channel-fees.csv</a> includes the dated source URLs.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="setup" aria-labelledby="setup-h">
    <div class="wrap">
      <h2 id="setup-h">Import the kit into Notion in about 5 minutes</h2>
      <p class="lede">The zip contains nine Markdown and CSV files. Notion creates the pages and databases from the import; then you paste the formulas and add the views.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>Setup steps</h3>
          <ol class="check-list">
            <li>In Notion, open <strong>Settings -> Import -> Markdown &amp; CSV</strong> and import <a href="vintage-audio-flip-ledger-notion-template.zip" download>vintage-audio-flip-ledger-notion-template.zip</a>.</li>
            <li>Open <strong>Start Here</strong> and drag the six databases into the page: Flip Ledger, Parts-Bin Cost, Inspection Log, Hidden-Fault Reserves, Channel Fees, USPS 2026 Retail Rates.</li>
            <li>Set property types from the tables in <a href="start-here.md">Start Here</a>. The CSV files already include computed values so the views work immediately.</li>
            <li>Replace each computed column with a live Formula property and paste the expressions from the Formulas section. Do the same for Applied reserve $ in Hidden-Fault Reserves.</li>
            <li>Add the five Flip Ledger views below. Add one Parts-Bin view where Qty on hand is at most 1, sorted ascending.</li>
            <li>Optional: paste <a href="custom-agent-bench-watch.md">Custom Agent - Bench Watch</a> into a Notion Custom Agent connected to this page and Flip Ledger.</li>
          </ol>
        </div>
        <div class="panel-sheet">
          <h3>Flip Ledger views</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>View</th><th>Filter</th><th>Sort</th><th>Purpose</th></tr></thead>
              <tbody>
{chr(10).join(views_rows)}
              </tbody>
            </table>
          </div>
        </div>
      </div>
      <h3 style="margin-top:28px">All template downloads</h3>
      <div class="download-grid">
        <a class="download-card" href="vintage-audio-flip-ledger-notion-template.zip" download><strong>Notion import zip</strong><span>vintage-audio-flip-ledger-notion-template.zip (9 files)</span></a>
        <a class="download-card" href="start-here.md"><strong>Start Here page</strong><span>start-here.md (setup, properties, formulas, limits)</span></a>
        <a class="download-card" href="custom-agent-bench-watch.md"><strong>Custom Agent brief</strong><span>custom-agent-bench-watch.md (read-only Bench Watch)</span></a>
        <a class="download-card" href="flip-ledger-sample.csv" download><strong>Flip Ledger sample</strong><span>flip-ledger-sample.csv (25 rows, 25 columns)</span></a>
        <a class="download-card" href="parts-bin-cost-presets.csv" download><strong>Parts-Bin Cost presets</strong><span>parts-bin-cost-presets.csv (9 presets)</span></a>
        <a class="download-card" href="inspection-log-checklist.csv" download><strong>Inspection Log</strong><span>inspection-log-checklist.csv (12 checks)</span></a>
        <a class="download-card" href="hidden-fault-reserves.csv" download><strong>Hidden-Fault Reserves</strong><span>hidden-fault-reserves.csv (5 reserves)</span></a>
        <a class="download-card" href="channel-fees.csv" download><strong>Channel Fees</strong><span>channel-fees.csv (Reverb, eBay, local)</span></a>
        <a class="download-card" href="usps-2026-retail-rates.csv" download><strong>USPS 2026 rates</strong><span>usps-2026-retail-rates.csv (140 weight rows)</span></a>
        <a class="download-card" href="fee-shipping-reference.md"><strong>Fee &amp; Shipping reference</strong><span>fee-shipping-reference.md (fees, nonstandard fees, sources)</span></a>
      </div>
    </div>
  </section>

  <section class="band" id="agent" aria-labelledby="agent-h">
    <div class="wrap">
      <h2 id="agent-h">Read-only Custom Agent: Bench Watch</h2>
      <p class="lede">The agent brief turns the ledger into a short triage list. It is instructed to stay read-only, quote exact property values and write missing for blank inputs.</p>
      <div class="two-col">
        <div class="panel-sheet">
          <h3>What Bench Watch reports</h3>
          <ul class="check-list">
            <li><strong>Calls to make</strong>: BUY and NEGOTIATE rows with asking price, expected max buy, worst-case max buy and verdict.</li>
            <li><strong>Stop</strong>: rows with Deal-breaker? checked or a DEAL-BREAKER verdict, with the matching inspection finding.</li>
            <li><strong>Walk away</strong>: rows above expected max buy, at most five lines.</li>
            <li><strong>Sold check</strong>: sold rows where Net profit is below Target profit.</li>
            <li><strong>Data gaps</strong>: rows missing Marketplace fees, Shipping + packing or Bench hours.</li>
          </ul>
          <p>Guardrails: no edits, no messages, no web browsing, no invented prices or repair quotes, and no legal, tax or safety advice. Full brief: <a href="custom-agent-bench-watch.md">custom-agent-bench-watch.md</a>.</p>
        </div>
        <div class="panel-sheet">
          <h3>Tested example from the sample</h3>
          <div class="table-wrap">
            <table>
              <thead><tr><th>Row</th><th>Verdict</th><th>Ask</th><th>Expected max buy</th><th>Worst-case max buy</th></tr></thead>
              <tbody>
                <tr><td>{esc(rows[1]['unit'])}</td><td><span class="status-tag {verdict_class(rows[1]['verdict'])}">{esc(rows[1]['verdict'])}</span></td><td class="num">{fmt_dollars(rows[1]['asking'])}</td><td class="num">{fmt_dollars(rows[1]['expected'])}</td><td class="num">{fmt_dollars(rows[1]['worst'])}</td></tr>
                <tr><td>{esc(rows[0]['unit'])}</td><td><span class="status-tag {verdict_class(rows[0]['verdict'])}">{esc(rows[0]['verdict'])}</span></td><td class="num">{fmt_dollars(rows[0]['asking'])}</td><td class="num">{fmt_dollars(rows[0]['expected'])}</td><td class="num">{fmt_dollars(rows[0]['worst'])}</td></tr>
                <tr><td>{esc(rows[7]['unit'])}</td><td><span class="status-tag {verdict_class(rows[7]['verdict'])}">{esc(rows[7]['verdict'])}</span></td><td class="num">{fmt_dollars(rows[7]['asking'])}</td><td class="num">{fmt_dollars(rows[7]['expected'])}</td><td class="num">{fmt_dollars(rows[7]['worst'])}</td></tr>
              </tbody>
            </table>
          </div>
          <p class="source-line">Expected first line of the brief: "Calls to make: {esc(rows[1]['unit'])} verdict {esc(rows[1]['verdict'])} at {fmt_dollars(rows[1]['asking'])} against worst-case {fmt_dollars(rows[1]['worst'])}."</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="pack" aria-labelledby="pack-h">
    <div class="wrap">
      <h2 id="pack-h">The $9 spreadsheet companion on Gumroad</h2>
      <div class="two-col">
        <div class="panel-sheet">
          <p>The live <strong>Vintage Audio Flip Ledger &amp; Parts-Bin Cost Sheet</strong> is a $9 one-time spreadsheet for your phone or laptop while you inspect a receiver, integrated amp or tube amp before making an offer.</p>
          <ul class="check-list">
            <li><strong>Start Here</strong>: how to use the ledger and the estimate-only disclaimer.</li>
            <li><strong>Flip Ledger</strong>: 25 rows with asking price, resale target, fees, shipping and packing, parts, bench time, hidden-fault reserve, target profit, max-buy formulas, net profit, effective $/hr and verdict.</li>
            <li><strong>Parts-Bin Cost</strong>: editable retail and parts-bin presets for recap kits, lamps, tubes and stock-value totals.</li>
            <li><strong>Inspection Log</strong>: 60-second checklist with five structural deal-breakers and editable hidden-fault reserves.</li>
            <li><strong>Fee &amp; Shipping Ref</strong>: dated fee notes plus the full USPS 2026 Priority Mail and Ground Advantage retail rate tables and nonstandard fee lines. Presets verified 2026-12-23.</li>
          </ul>
          <p><a class="btn-primary" href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-pack" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Get the $9 spreadsheet on Gumroad</a></p>
        </div>
        <div class="spec-box">
          <div class="spec-box-head">
            <span class="spec-price">$9</span>
            <span class="spec-term">one-time spreadsheet</span>
          </div>
          <dl class="spec-dl">
            <dt>Live offer</dt><dd><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-spec-2" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">benthepythondev.gumroad.com/l/{GUMROAD_PERMALINK}</a></dd>
            <dt>Format</dt><dd>XLSX workbook, 5 sheets</dd>
            <dt>Free Notion kit</dt><dd>Staged preview on this page</dd>
            <dt>Sample data</dt><dd>Synthetic only</dd>
          </dl>
          <p class="spec-note">The free Notion kit works standalone. The $9 spreadsheet adds the workbook format and full USPS 2026 tables. No live scraping, account connection or repricer is included.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="band" id="faq" aria-labelledby="faq-h">
    <div class="wrap">
      <h2 id="faq-h">Questions people ask before importing</h2>
      <div class="faq-list">
        <div class="faq-item"><h3>What is the free Notion vintage audio flip ledger template?</h3><p>It is a free Notion workspace template for vintage audio flips with a 25-row Flip Ledger, max-buy formulas, Parts-Bin Cost, inspection checklist, hidden-fault reserves, channel fee notes, USPS 2026 rate tables and a read-only Custom Agent brief.</p></div>
        <div class="faq-item"><h3>How is the max-buy ceiling calculated?</h3><p>Expected max buy is resale target plus shipping collected minus fees, shipping and packing, parts, bench hours times bench rate, and target profit. Worst-case max buy subtracts the hidden-fault reserve.</p></div>
        <div class="faq-item"><h3>What do BUY, NEGOTIATE, WALK AWAY and DEAL-BREAKER mean?</h3><p>BUY at or below worst-case. NEGOTIATE between worst-case and expected. WALK AWAY above expected. DEAL-BREAKER when a structural inspection problem overrides every price ceiling to zero.</p></div>
        <div class="faq-item"><h3>What is in the 25-row sample ledger?</h3><p>{counts['BUY']} BUY, {counts['NEGOTIATE']} NEGOTIATE, {counts['WALK AWAY']} WALK AWAY and {counts['DEAL-BREAKER']} DEAL-BREAKER rows, plus 6 sold rows showing Net profit and Effective $/hr. All rows are synthetic and fictional.</p></div>
        <div class="faq-item"><h3>Do I need the $9 Gumroad spreadsheet to use the Notion template?</h3><p>No. The Notion kit works standalone with the same formulas and sample data. The optional $9 spreadsheet adds the XLSX workbook and full USPS 2026 retail rate tables for offline use.</p></div>
        <div class="faq-item"><h3>Does the template connect to Reverb, eBay, USPS or a repricer?</h3><p>No. It ships with synthetic sample rows and dated fee and shipping presets. There is no live scraping, marketplace API, repricer or automated listing.</p></div>
        <div class="faq-item"><h3>How is the read-only Custom Agent kept safe?</h3><p>Bench Watch is instructed to stay read-only: no edits, no messages, no browsing and no invented numbers. It quotes exact property values, writes missing for blank inputs and keeps the brief under 120 words.</p></div>
        <div class="faq-item"><h3>Is the template an appraisal or repair quote?</h3><p>No. It is an estimating aid only. Repair figures are editable planning reserves, not shop quotes, and the template is not an appraisal, valuation, safety certification or guarantee of sale price or profit.</p></div>
      </div>
    </div>
  </section>
</main>

<footer class="site-footer">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-title">Vintage Audio Flip Ledger &amp; Parts-Bin Cost Sheet</p>
      <p class="footer-note">Free Notion template kit for vintage audio flips, paired with the $9 spreadsheet companion on Gumroad. Estimating aid only, not an appraisal, valuation, safety certification or guarantee of sale price or profit. No affiliation with or endorsement by Notion, Reverb, eBay, USPS, Hayseed Hamfest, Mojotone, StereoWorth or CPSC.</p>
      <p class="footer-note">Synthetic sample data only. Fee, parts and shipping figures are dated presets; confirm current Reverb, eBay, USPS and carrier terms before you buy or list. Checked {TODAY}.</p>
    </div>
    <div class="footer-links">
      <div>
        <h3>Template</h3>
        <ul>
          <li><a href="vintage-audio-flip-ledger-notion-template.zip" download>Download the free kit</a></li>
          <li><a href="start-here.md">Start Here page</a></li>
          <li><a href="custom-agent-bench-watch.md">Custom Agent - Bench Watch</a></li>
          <li><a href="flip-ledger-sample.csv" download>Flip Ledger sample CSV</a></li>
          <li><a href="fee-shipping-reference.md">Fee &amp; Shipping reference</a></li>
        </ul>
      </div>
      <div>
        <h3>More</h3>
        <ul>
          <li><a href="llms.txt">llms.txt</a></li>
          <li><a href="https://benthepythondev00.github.io/books/" rel="noopener">Books and digital suites catalog</a></li>
          <li><a href="{GUMROAD_URL}" data-gumroad-checkout data-cta="buy-footer-links" data-pack-slug="{SLUG}" data-pack-price="{PACK_PRICE_USD}" rel="noopener">Gumroad /l/{GUMROAD_PERMALINK}</a></li>
        </ul>
      </div>
    </div>
  </div>
</footer>
<script src="rule.js"></script>
<script src="app.js"></script>
<script src="attrib.js"></script>
</body>
</html>
"""


def build_outputs() -> dict[str, bytes]:
    rows = sample_rows()
    start_here = render_start_here(rows)
    agent_page = render_agent_page(rows)
    fee_ref = render_fee_reference()
    flip_csv = render_flip_csv(rows)
    parts_csv = render_parts_csv()
    inspection_csv = render_inspection_csv()
    reserves_csv = render_reserves_csv()
    fees_csv = render_channel_fees_csv()
    usps_csv = render_usps_csv()
    zip_files = {
        "Start Here.md": start_here.encode("utf-8"),
        "Custom Agent - Bench Watch.md": agent_page.encode("utf-8"),
        "Fee Shipping Reference.md": fee_ref.encode("utf-8"),
        "Flip Ledger.csv": flip_csv.encode("utf-8"),
        "Parts-Bin Cost.csv": parts_csv.encode("utf-8"),
        "Inspection Log.csv": inspection_csv.encode("utf-8"),
        "Hidden-Fault Reserves.csv": reserves_csv.encode("utf-8"),
        "Channel Fees.csv": fees_csv.encode("utf-8"),
        "USPS 2026 Retail Rates.csv": usps_csv.encode("utf-8"),
    }
    template_zip = deterministic_zip(zip_files)
    listing = render_listing(rows)
    status = render_status(rows)
    outputs: dict[str, bytes | None] = {
        f"products/{SLUG}/notion/template/Start Here.md": start_here.encode("utf-8"),
        f"products/{SLUG}/notion/template/Custom Agent - Bench Watch.md": agent_page.encode("utf-8"),
        f"products/{SLUG}/notion/template/Fee Shipping Reference.md": fee_ref.encode("utf-8"),
        f"products/{SLUG}/notion/template/Flip Ledger.csv": flip_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/Parts-Bin Cost.csv": parts_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/Inspection Log.csv": inspection_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/Hidden-Fault Reserves.csv": reserves_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/Channel Fees.csv": fees_csv.encode("utf-8"),
        f"products/{SLUG}/notion/template/USPS 2026 Retail Rates.csv": usps_csv.encode("utf-8"),
        f"products/{SLUG}/notion/notion-template.zip": template_zip,
        f"products/{SLUG}/notion/listing.json": (json.dumps(listing, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/status.json": (json.dumps(status, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        f"products/{SLUG}/notion/README.md": render_readme(rows).encode("utf-8"),
        f"notion-templates/{SLUG}/index.html": render_page(rows).encode("utf-8"),
        f"notion-templates/{SLUG}/style.css": STYLE_CSS.encode("utf-8"),
        f"notion-templates/{SLUG}/rule.js": RULE_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/app.js": APP_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/attrib.js": ATTRIB_JS.encode("utf-8"),
        f"notion-templates/{SLUG}/llms.txt": render_llms(rows).encode("utf-8"),
    }
    for zip_name, public_name in DOWNLOADS.items():
        outputs[f"notion-templates/{SLUG}/{public_name}"] = zip_files[zip_name]
    outputs[f"notion-templates/{SLUG}/vintage-audio-flip-ledger-notion-template.zip"] = template_zip
    return outputs  # type: ignore[return-value]


def check(outputs: dict[str, bytes]) -> list[str]:
    issues: list[str] = []
    page = outputs[f"notion-templates/{SLUG}/index.html"].decode("utf-8")
    if len(TITLE) > 60:
        issues.append(f"title too long: {len(TITLE)}")
    if not (120 <= len(META_DESC) <= 160):
        issues.append(f"meta description length out of range: {len(META_DESC)}")
    answer_words = len(DIRECT_ANSWER.split())
    if not (130 <= answer_words <= 170):
        issues.append(f"direct answer word count {answer_words} out of 130-170")
    for label, text in list(outputs.items()):
        try:
            decoded = text.decode("utf-8")
        except UnicodeDecodeError:
            continue
        if "\u2014" in decoded or "\u2013" in decoded:
            issues.append(f"em or en dash in {label}")
    for needle in (
        GTM_ID,
        GUMROAD_URL,
        CANONICAL,
        TEMPLATE_NAME,
        "Free Notion template for vintage audio flip ledgers and parts bins",
        "index,follow",
        "data-gumroad-checkout",
        "vintage-audio-flip-ledger-notion-template.zip",
        "flip-ledger-sample.csv",
        "start-here.md",
        "custom-agent-bench-watch.md",
        "llms.txt",
    ):
        if needle not in page:
            issues.append(f"page missing: {needle}")
    if 'href="https://benthepythondev.gumroad.com/l/hhxapg"' not in page:
        issues.append("exact checkout href missing")
    if "aggregateRating" in page or "ratingValue" in page:
        issues.append("review or rating schema found")
    if '"@type": "Product"' in page:
        issues.append("bare Product schema found")
    if "maxbuy.heldandtold.com" in page or "maxbuy.heldandtold.com" in outputs[f"notion-templates/{SLUG}/llms.txt"].decode("utf-8"):
        issues.append("broken calculator URL linked in public page")
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    if len(blocks) != 1:
        issues.append("expected one JSON-LD block")
    else:
        try:
            data = json.loads(blocks[0])
        except json.JSONDecodeError as exc:
            issues.append(f"invalid JSON-LD: {exc}")
            data = {}
        nodes = data.get("@graph", [])
        types = {n.get("@type") for n in nodes}
        for expected in ("BreadcrumbList", "WebPage", "SoftwareApplication", "FAQPage"):
            if expected not in types:
                issues.append(f"missing JSON-LD type: {expected}")
    rows = sample_rows()
    if len(rows) != SAMPLE_ROWS:
        issues.append("sample row count mismatch")
    counts = Counter(r["verdict"] for r in rows)
    if counts != {"BUY": 6, "NEGOTIATE": 6, "WALK AWAY": 9, "DEAL-BREAKER": 4}:
        issues.append(f"unexpected verdict counts: {dict(counts)}")
    if fmt_money(rows[0]["expected"]) != "-394.57" or fmt_money(rows[0]["worst"]) != "-1034.57":
        issues.append("worked example arithmetic mismatch")
    if len(parts_rows()) != 9 or len(INSPECTION_ROWS) != 12 or len(RESERVE_ROWS) != 5:
        issues.append("preset row count mismatch")
    if len(load_usps()["priority_mail"]) != 70 or len(load_usps()["ground_advantage"]) != 70:
        issues.append("USPS rate row count mismatch")
    listing = json.loads(outputs[f"products/{SLUG}/notion/listing.json"].decode("utf-8"))
    if listing["submission"]["status"] != "staged":
        issues.append("listing status is not staged")
    status = json.loads(outputs[f"products/{SLUG}/notion/status.json"].decode("utf-8"))
    if status["lifecycle"]["staged"]["status"] is not True:
        issues.append("staged lifecycle missing")
    if status["lifecycle"]["submitted"]["status"] is not False or status["lifecycle"]["verified_public"]["status"] is not False:
        issues.append("submitted or verified_public must remain false")
    public_zip = outputs[f"notion-templates/{SLUG}/vintage-audio-flip-ledger-notion-template.zip"]
    product_zip = outputs[f"products/{SLUG}/notion/notion-template.zip"]
    if public_zip != product_zip:
        issues.append("public zip differs from product zip")
    with zipfile.ZipFile(io.BytesIO(product_zip)) as archive:
        names = archive.namelist()
        if names != sorted(DOWNLOADS):
            issues.append(f"unexpected zip names: {names}")
    og = PUBLIC_DIR / "og.png"
    if not og.is_file():
        issues.append("missing public og.png")
    return issues


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dry-run", action="store_true", help="Render, validate and print a summary without writing")
    group.add_argument("--write", action="store_true", help="Write generated template files and public page")
    group.add_argument("--check", action="store_true", help="Verify committed files match the builder output")
    args = parser.parse_args(argv)

    outputs = build_outputs()
    issues = check(outputs)
    if issues:
        print("Validation failed: " + "; ".join(issues))
        return 1
    if args.dry_run:
        print(f"[DRY-RUN] {len(outputs)} files would be written")
        for rel in sorted(outputs):
            print(f"[DRY-RUN]   {rel} ({len(outputs[rel])} bytes)")
        print(
            f"[DRY-RUN] Checks passed: {SAMPLE_ROWS} sample rows, 7 formulas, "
            f"{len(INSPECTION_ROWS)} inspection checks, 140 USPS rate rows, JSON-LD valid, exact checkout link present"
        )
        return 0
    if args.check:
        bad = []
        for rel, content in sorted(outputs.items()):
            path = ROOT / rel
            if not path.is_file() or path.read_bytes() != content:
                bad.append(rel)
        if bad:
            print("Committed files out of date: " + ", ".join(bad))
            return 1
        print(f"[CHECK] {len(outputs)} generated files match the builder")
        return 0
    for rel, content in sorted(outputs.items()):
        path = ROOT / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    print(f"Wrote {len(outputs)} files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
