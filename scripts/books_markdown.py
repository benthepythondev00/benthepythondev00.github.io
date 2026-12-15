"""Markdown twins and per-product agent facts for the /books/ Gumroad catalog.

The maze series is consolidated into one series page so the six volumes do not
become six near-identical files. Every other product gets its own twin.
"""

from __future__ import annotations

ATTRIBUTION_QUERY = "utm_source=llms_txt&utm_medium=agent_discovery&utm_campaign=books"

TWIN_BY_ID = {
    "big-mazes-kids-4-8-vol-2": "big-mazes-kids-4-8.md",
    "big-mazes-kids-4-8-vol-3": "big-mazes-kids-4-8.md",
    "big-mazes-kids-4-8-vol-4": "big-mazes-kids-4-8.md",
    "big-mazes-kids-4-8-vol-5": "big-mazes-kids-4-8.md",
    "big-mazes-kids-4-8-vol-6": "big-mazes-kids-4-8.md",
    "big-mazes-kids-4-8-vol-7": "big-mazes-kids-4-8.md",
    "large-print-mazes-seniors-book-1": "large-print-mazes-seniors-book-1.md",
    "bold-easy-large-print-mandalas": "bold-easy-large-print-mandalas.md",
    "cellwork-complete-3-suite": "cellwork-complete-3-suite.md",
    "cellwork-debt-snowball-suite": "cellwork-debt-snowball-suite.md",
    "cellwork-trade-bookkeeping-suite": "cellwork-trade-bookkeeping-suite.md",
    "cellwork-wedding-suite": "cellwork-wedding-suite.md",
    "clearledger-2027": "clearledger-2027.md",
    "legacyvault-2027": "legacyvault-2027.md",
    "chrome-extension-mv3-starter-kit": "chrome-extension-mv3-starter-kit.md",
}

DETAILS: dict[str, dict] = {
    "big-mazes-kids-4-8-vol-2": {
        "overview": (
            "Big Mazes for Kids Ages 4-8 is a printable maze workbook series sold as six separate volumes, "
            "Volume 2 through Volume 7. Every volume contains 60 numbered mazes, one per page, drawn with "
            "thick black lines on white 8.5 x 11 inch pages. Each volume uses new pages that do not repeat "
            "layouts from the other volumes, so a child can keep going after finishing a book."
        ),
        "series": True,
        "inside": [
            "60 numbered mazes, one per page, in each volume",
            "START and FINISH arrows on every maze",
            "Solved path for every maze at the back, drawn in grey",
            "Grid sizes step up from 6x8 to 12x15, from easy warm-ups to harder challenges",
            "75 printed pages, black ink on white 8.5 x 11 inch paper",
            "One-time price of $9.99 per volume, instant download",
        ],
        "who_for": (
            "Parents, grandparents, teachers, and activity staff looking for screen-free pencil puzzles "
            "for children ages 4 to 8. Large open spaces and thick walls also suit early readers and kids "
            "practicing pencil control."
        ),
        "setup": [
            "Pick the volume you want on Gumroad and complete checkout. The price is $9.99, one time.",
            "Download the PDF from the confirmation page or the email Gumroad sends.",
            "Print single-sided on US Letter (8.5 x 11 in) paper at 100% scale. One maze fits on one page.",
            "Let the child work the mazes in order. Check the grey answer key at the back of the PDF when needed.",
            "Start the next volume after the current book is finished. Every volume has 60 new mazes.",
        ],
        "faq": [
            (
                "Do the volumes repeat mazes?",
                "No. Every page in a volume is new and does not repeat a page from the earlier volumes.",
            ),
            (
                "What ages are the mazes for?",
                "The series is designed for ages 4 to 8. Grid sizes step up from 6x8 to 12x15 across each book.",
            ),
            (
                "Are answer keys included?",
                "Yes. The solved path of every maze is at the back of the PDF, drawn in grey.",
            ),
            (
                "Which volume should I start with?",
                "Volumes 2 through 7 are sold as standalone 60-maze books, so you can start with any volume.",
            ),
            ("Is this a subscription?", "No. Each volume is a one-time $9.99 purchase."),
        ],
    },
    "large-print-mazes-seniors-book-1": {
        "overview": (
            "Book 1 (Easy) of the Large Print Mazes for Adults and Seniors series is a printable PDF with "
            "45 large-print mazes and a complete answer key. It has the same 106-page interior as the "
            "paperback and is formatted for US Letter paper. Every maze has a START arrow on the left and "
            "a FINISH arrow on the right."
        ),
        "inside": [
            "45 mazes, one per page, Easy tier",
            "Maze 1 is 6 cells wide and Maze 45 is 9 cells wide",
            "Wide paths with thick black walls: 0.92 inch on Maze 1 and 0.60 inch on Maze 45",
            "The first 15 mazes have very few dead ends, so it is hard to get stuck",
            "Answer key: 12 pages, four solutions per page",
            "One-page start guide in 16 point print, with a part for a carer or helper",
            "106-page PDF, US Letter (8.5 x 11 in), black and white, instant download",
        ],
        "who_for": (
            "Adults who want an easy, quiet puzzle in big print, and family members, carers, and activity "
            "staff who print a few mazes at a time. The mazes are plain black lines on white paper with an "
            "adult look throughout."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the PDF.",
            "Print at 100% scale on US Letter (8.5 x 11 in) paper.",
            "To skip the 45 blank back pages kept for paperback page numbering, leave even pages 6 to 94 out of the print dialog. That prints 61 pages.",
            "Every line is vector, so you can enlarge it before printing. On 11 x 17 in tabloid paper with Fit to page the print is 129% and Maze 1's path is 1.19 inches wide; A4 prints at 97%.",
            "Check the 12-page answer key at the back for solutions.",
            "Print copies for your own household or group. Do not resell or share the file.",
        ],
        "faq": [
            (
                "Can I print the mazes bigger?",
                "Yes. Every line is vector, so tabloid 11 x 17 in paper at Fit to page prints 129% and keeps walls sharp. A4 prints at 97%.",
            ),
            (
                "Why does the PDF have 106 pages for 45 mazes?",
                "The PDF keeps the blank back of every maze page so page numbers match the paperback. Skip even pages 6 to 94 in the print dialog to print 61 pages.",
            ),
            (
                "Are answer keys included?",
                "Yes. The answer key is 12 pages with four solutions per page.",
            ),
            (
                "Is this the easy level?",
                "Yes. Book 1 is the Easy tier: Maze 1 is 6 cells wide and Maze 45 is 9 cells wide, and the first 15 mazes have very few dead ends.",
            ),
        ],
    },
    "bold-easy-large-print-mandalas": {
        "overview": (
            "Bold & Easy Large-Print Vector Mandalas is a 50-page printable PDF of large-print mandala "
            "coloring pages drawn from deterministic vector geometry at 300 DPI. Each page uses thick "
            "4pt (1.4 mm) outlines and wide open spaces sized for alcohol markers, gel pens, and colored "
            "pencils. Lines stay sharp when printed on heavy cardstock."
        ),
        "inside": [
            "50 unique mandala coloring pages in one print-at-home PDF",
            "US Letter (8.5 x 11 inches), pure black vector lines, white backs to save printer ink",
            "Five symmetry orders: 6, 8, 10, 12, and 16-fold",
            "Five petal families: floral, lotus, architectural, organic, and geometric",
            "Thick 4pt (1.4 mm) outlines at 300 DPI",
            "Generous margins so every page fits standard home printers without clipping",
            "Personal use license included",
        ],
        "who_for": (
            "Adults, seniors, low-vision colorists, beginners, and activity coordinators who want clear "
            "thick-line relaxation pages they can print on their own paper right away."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the PDF.",
            "Open the PDF in any standard PDF viewer.",
            "Print on US Letter (8.5 x 11 in) paper at 100% scale. Use marker paper, watercolor paper, or heavy cardstock if you plan to color with wet media.",
            "Print favorite designs as many times as you like for personal use.",
            "The license covers personal use. It does not permit resale of the pages or the file.",
        ],
        "faq": [
            (
                "Are the mandalas all different?",
                "Yes. The 50 pages use five symmetry orders and five petal families with no repeated templates.",
            ),
            (
                "What paper works best?",
                "Standard US Letter printer paper works. Marker paper, watercolor paper, or heavy cardstock is a better fit for alcohol markers and wet media.",
            ),
            (
                "Why are the outlines thick?",
                "Every outline is 4pt (1.4 mm) so the pages stay clear for low-vision colorists and work well with broad markers and gel pens.",
            ),
            ("Can I resell the pages?", "No. The included license is for personal use only."),
        ],
    },
    "cellwork-debt-snowball-suite": {
        "overview": (
            "The Cellwork Debt Snowball & Annual Family Finance Suite is a debt-payoff and budget planning "
            "spreadsheet for Microsoft Excel, Google Sheets, and printable PDF. It runs on 12 linked tabs "
            "covering a debt inventory, a snowball payoff schedule for up to 25 debts with automatic "
            "monthly roll-over and interest saved, an avalanche comparison, a 12-month cash flow, sinking "
            "funds, net worth, and an emergency fund."
        ),
        "inside": [
            "12 linked spreadsheet tabs",
            "Debt inventory and a snowball payoff schedule for up to 25 debts",
            "Automatic monthly roll-over and interest saved",
            "Avalanche comparison, 12-month cash flow, sinking funds, net worth, and emergency fund tabs",
            "100-page printable household budget and payoff workbook PDF at A4 size",
            "Excel (.xlsx), Google Sheets import file, and PDF in English and German, delivered in one ZIP",
        ],
        "who_for": (
            "Households that want a one-time spreadsheet system to plan debt payoff and a yearly budget "
            "without a monthly subscription."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the ZIP file.",
            "Unzip the archive and choose the English or German folder.",
            "Open the .xlsx workbook in Microsoft Excel, or import the Google Sheets file into Google Sheets.",
            "Fill in the debt inventory tab first. The snowball schedule and comparison tabs use the balances and rates you enter.",
            "Print the A4 PDF workbook if you want a paper budget and payoff log.",
            "Try the free interactive browser calculator first if you want to compare snowball and avalanche before buying.",
        ],
        "faq": [
            (
                "Which formats are included?",
                "Microsoft Excel (.xlsx), a Google Sheets import file with the same tabs and formulas, and a 100-page printable A4 PDF, in English and German.",
            ),
            (
                "How many debts can the payoff engine model?",
                "The snowball payoff schedule handles up to 25 debts with automatic monthly roll-over and interest saved.",
            ),
            (
                "Is it a subscription?",
                "No. The suite is a one-time $29 purchase. The complete three-suite collection is $79 and saves $18 versus buying separately.",
            ),
            (
                "What if it does not work for me?",
                "Ask for a refund within 60 days of purchase and the listing promises your money back.",
            ),
        ],
    },
    "cellwork-trade-bookkeeping-suite": {
        "overview": (
            "The Cellwork Small Business & Trade Bookkeeping Suite is a job-costing and bookkeeping "
            "spreadsheet for Microsoft Excel, Google Sheets, and printable PDF. It runs on 11 linked tabs "
            "covering job costing, materials markup, labor burden, a VAT and tax reserve, income and "
            "expense ledgers, monthly P&L, invoices and receivables, a crew timesheet, and a per-job "
            "profit margin that allocates materials, crew hours, and overhead."
        ),
        "inside": [
            "11 linked spreadsheet tabs",
            "Job costing, materials markup, labor burden, and per-job profit margin",
            "VAT and tax reserve, income and expense ledgers, and monthly P&L",
            "Invoices, receivables, and a crew timesheet",
            "100-page printable job-site estimate and invoice logbook PDF",
            "Excel (.xlsx), Google Sheets import file, and PDF in English and German, delivered in one ZIP",
        ],
        "who_for": (
            "Contractors, trades, and solo shops that price jobs and track job-level profit without a "
            "monthly bookkeeping subscription."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the ZIP file.",
            "Unzip the archive and choose the English or German folder.",
            "Open the .xlsx workbook in Microsoft Excel, or import the Google Sheets file into Google Sheets.",
            "Enter each job on the job-costing tab, then record materials, crew hours, and overhead. The per-job profit margin tab allocates each cost.",
            "Use the monthly P&L and tax reserve tabs after each month closes.",
            "Print the A4 logbook PDF for job-site estimates and invoices if you work on paper.",
        ],
        "faq": [
            (
                "Which formats are included?",
                "Microsoft Excel (.xlsx), a Google Sheets import file with the same tabs and formulas, and a 100-page printable A4 PDF, in English and German.",
            ),
            (
                "Does it calculate profit per job?",
                "Yes. A per-job profit margin tab allocates materials, crew hours, and overhead.",
            ),
            (
                "Is it a subscription?",
                "No. The suite is a one-time $29 purchase. The complete three-suite collection is $79 and saves $18 versus buying separately.",
            ),
            (
                "What if it does not work for me?",
                "Ask for a refund within 60 days of purchase and the listing promises your money back.",
            ),
        ],
    },
    "cellwork-wedding-suite": {
        "overview": (
            "The Cellwork Wedding Budget & Planning Suite is a wedding budget and planning spreadsheet "
            "in Microsoft Excel, Google Sheets, and printable PDF. It runs on 14 linked tabs covering "
            "the guest list and RSVPs, the seating chart, vendor bids, the payment schedule, and a "
            "12-month timeline, with an automatic per-guest cost breakdown, a contingency reserve, and "
            "a payment due calendar."
        ),
        "inside": [
            "14 linked spreadsheet tabs",
            "Guest list and RSVPs with automatic per-guest cost breakdown",
            "Seating chart, vendor bids, payment schedule, and payment due calendar",
            "12-month timeline and contingency reserve",
            "100-page printable planning binder PDF for venue walk-throughs",
            "Excel (.xlsx), Google Sheets import file, and PDF in English and German, delivered in one ZIP",
        ],
        "who_for": (
            "Couples and planners who want to run the wedding budget, guest list, and vendor payment "
            "schedule in one workbook instead of separate spreadsheets."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the ZIP file.",
            "Unzip the archive and choose the English or German folder.",
            "Open the .xlsx workbook in Microsoft Excel, or import the Google Sheets file into Google Sheets.",
            "Start with the guest list and vendor bids, then fill in the payment schedule and timeline.",
            "Print the 100-page A4 planning binder PDF for venue walk-throughs.",
            "Try the free interactive browser wedding budget calculator first if you want a quick estimate.",
        ],
        "faq": [
            (
                "Which formats are included?",
                "Microsoft Excel (.xlsx), a Google Sheets import file with the same tabs and formulas, and a 100-page printable A4 PDF, in English and German.",
            ),
            (
                "Does it split the cost per guest?",
                "Yes. The guest list tab includes an automatic per-guest cost breakdown, and the workbook includes a contingency reserve.",
            ),
            (
                "Is it a subscription?",
                "No. The suite is a one-time $39 purchase. The complete three-suite collection is $79 and saves $18 versus buying separately.",
            ),
            (
                "What if it does not work for me?",
                "Ask for a refund within 60 days of purchase and the listing promises your money back.",
            ),
        ],
    },
    "cellwork-complete-3-suite": {
        "overview": (
            "The Complete Cellwork 3-Suite Collection combines the Wedding Budget & Planning Suite, the "
            "Small Business & Trade Bookkeeping Suite, and the Debt Snowball & Annual Family Finance "
            "Suite in one bundle. It holds 37 linked spreadsheet tabs (14 wedding, 11 trade bookkeeping, "
            "12 debt snowball) and three 100-page printable PDF workbooks at A4 size. Every suite is in "
            "English and German in one ZIP download."
        ),
        "inside": [
            "3 Excel workbooks (.xlsx), 3 Google Sheets import files with the same tabs and formulas, and 3 printable PDF workbooks",
            "37 linked spreadsheet tabs across the three suites",
            "300 A4 printable PDF pages in total (100 per suite)",
            "English and German editions",
            "One-time $79 price instead of $97 when the three suites are bought separately, saving $18",
            "60-day money-back guarantee",
        ],
        "who_for": (
            "Households, couples, and small business owners who want the wedding planner, trade "
            "bookkeeping suite, and debt snowball planner together and save $18."
        ),
        "setup": [
            "Complete checkout on Gumroad and download the single ZIP file.",
            "Unzip the archive and choose the English or German folder.",
            "Open the .xlsx workbooks in Microsoft Excel, or import the Google Sheets files into Google Sheets.",
            "Print the three A4 PDF workbooks at 100% scale if you want paper planning binders.",
            "If you only need one suite, each suite is also sold separately from $29.",
            "Ask for a refund within 60 days if the collection does not do what the listing says.",
        ],
        "faq": [
            (
                "What is in the collection?",
                "Three spreadsheet suites: Wedding Budget & Planning, Small Business & Trade Bookkeeping, and Debt Snowball & Annual Family Finance, plus three 100-page A4 PDF workbooks.",
            ),
            (
                "How much do I save?",
                "The collection is $79 one time. Bought on their own the three suites cost $97 ($39 for wedding, $29 for trade bookkeeping, $29 for debt snowball), so the bundle saves $18.",
            ),
            (
                "Are the files in English only?",
                "Every suite comes in English and German in the same ZIP file.",
            ),
            (
                "Is it a subscription?",
                "No. The collection is a one-time $79 purchase.",
            ),
            (
                "What if it does not work for me?",
                "Ask for a refund within 60 days of purchase and the listing promises your money back.",
            ),
        ],
    },
    "clearledger-2027": {
        "overview": (
            "ClearLedger 2027 is an automated personal finance and debt freedom spreadsheet for Microsoft "
            "Excel and Google Sheets. The listing positions it as a one-time replacement for $120/year "
            "budgeting subscriptions. It tracks monthly cash flow, models up to 25 debts side by side "
            "(Avalanche vs. Snowball), audits subscriptions, and tracks net worth with zero bank logins "
            "and zero macros."
        ),
        "inside": [
            "8-tab automated personal finance system: pre-filled demo and clean blank starter",
            "6,354 verified formulas in each workbook, locale-safe for US and EU",
            "25-debt Snowball vs. Avalanche payoff engine with exact debt-free month and interest saved",
            "15-minute Quick-Start and 1-click Google Sheets import guide (.pdf)",
            "Monthly Money Date Notion companion (.md)",
            "Optional Tier 2 upgrade: Couples Proportional Split Dashboard, Shared Expense Log, and Bi-Weekly Paycheck Cashflow Planner (136 verified formulas)",
        ],
        "who_for": (
            "Households that want to track cash flow, compare debt payoff methods, and audit "
            "subscriptions in a spreadsheet they own instead of paying a yearly budgeting subscription."
        ),
        "tiers": [
            ("Core Bundle", "$39 one-time", "8-tab system, 25-debt payoff engine, quick-start PDF, Notion companion"),
            ("Core + Couples & Paycheck Pack", "$58 one-time", "Adds Couples Proportional Split Dashboard, Shared Expense Log, and Bi-Weekly Paycheck Cashflow Planner (136 verified formulas)"),
        ],
        "setup": [
            "Complete checkout on Gumroad and download the files.",
            "Open the .xlsx in Microsoft Excel, or use the 1-click import guide to bring it into Google Sheets.",
            "Pick either the pre-filled demo or the clean blank starter. Both have 6,354 formulas.",
            "Fill in your income, recurring expenses, and debt balances. The payoff engine compares Snowball and Avalanche and shows the debt-free month and interest saved.",
            "Read the 15-minute quick-start PDF and optionally import the Markdown companion into Notion.",
            "Try the live interactive preview at https://ledger.heldandtold.com before buying.",
        ],
        "faq": [
            (
                "Does ClearLedger need bank logins or macros?",
                "No. The listing says zero bank logins and zero macros. You enter the numbers in the workbook.",
            ),
            (
                "How many debts can it model?",
                "Up to 25 debts, with Snowball and Avalanche compared side by side, including the exact debt-free month and interest saved.",
            ),
            (
                "What is the difference between Core and Tier 2?",
                "Core is $39. The $58 Tier 2 adds the Couples Proportional Split Dashboard, Shared Expense Log, and Bi-Weekly Paycheck Cashflow Planner (136 verified formulas).",
            ),
            (
                "Is this financial advice?",
                "No. The listing says it is an organizational spreadsheet template for personal household use only and does not constitute financial, tax, or investment advice.",
            ),
        ],
    },
    "legacyvault-2027": {
        "overview": (
            "LegacyVault 2027 is a fillable emergency and estate organizer kit for Microsoft Excel, Google "
            "Sheets, and PDF. It is designed to gather bank accounts, life insurance policies, legal "
            "document locations, recurring bills, and digital legacy pointers in one place. The kit works "
            "offline and can be updated as details change."
        ),
        "inside": [
            "10-section interactive fillable PDF binder with 350+ AcroForm fields and checkboxes",
            "Auto-calculating family asset ledger (.xlsx demo and blank starter) with 69 verified formulas",
            "Notion-ready Markdown vault for a 10-second import",
            "START HERE: 3-2-1 Safe Storage & Security Guide (.pdf)",
            "Optional Tier 2 upgrade: Digital & Crypto Kill-Switch Ledger (.xlsx) and fillable action guide PDF covering Apple Legacy Contact, Google Inactive Account Manager, a hardware wallet locator without raw seeds, and SaaS cancel scripts",
        ],
        "who_for": (
            "Adults and families who want a private, offline organizer for accounts, insurance, legal "
            "documents, and digital access notes so family members know where to look."
        ),
        "tiers": [
            ("Core Kit", "$27 one-time", "Fillable PDF binder, Excel/Google Sheets asset ledger, Notion-ready Markdown vault, 3-2-1 storage guide"),
            ("Core + Digital & Crypto Kill-Switch", "$41 one-time", "Adds the Digital & Crypto Kill-Switch Ledger (.xlsx) and fillable action guide PDF"),
        ],
        "setup": [
            "Complete checkout on Gumroad and download the kit files.",
            "Open the 10-section fillable PDF in Adobe Reader, Apple Preview, Chrome, or Edge and fill in the 350+ fields and checkboxes.",
            "Open the family asset ledger in Microsoft Excel or import it into Google Sheets. The 69 formulas calculate as you enter values.",
            "Import the Markdown vault into Notion if you want a digital copy.",
            "Read the START HERE 3-2-1 Safe Storage & Security Guide before deciding where to keep the files.",
            "Try the live interactive preview at https://vault.heldandtold.com before buying.",
        ],
        "faq": [
            (
                "Which PDF readers work with the fillable binder?",
                "The listing names Adobe Reader, Apple Preview, Chrome, and Edge for the 350+ AcroForm fields and checkboxes.",
            ),
            (
                "What does the Tier 2 upgrade add?",
                "For $41 total it adds the Digital & Crypto Kill-Switch Ledger (.xlsx) and a fillable action guide PDF with Apple Legacy Contact, Google Inactive Account Manager, a hardware wallet locator without raw seeds, and SaaS cancel scripts.",
            ),
            (
                "Is LegacyVault legal or financial advice?",
                "No. The listing says it is an organizational template for personal household use only and does not constitute legal, tax, or financial advice.",
            ),
            (
                "Does it need an internet connection?",
                "No. The kit is designed to work offline and be updated whenever details change.",
            ),
        ],
    },
    "chrome-extension-mv3-starter-kit": {
        "overview": (
            "The Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit is a TypeScript "
            "starter package for building and selling Manifest V3 Chrome extensions without a third-party "
            "licensing wrapper. It includes a MV3 extension, a self-hosted Stripe licensing server, a "
            "Chrome Web Store API v2 CLI and GitHub Actions workflow, plus unit and end-to-end tests."
        ),
        "inside": [
            "Manifest V3 extension in TypeScript with esbuild: popup Free/Pro states, Stripe Payment Link checkout, billing-email restore, options page in chrome.storage.sync, ephemeral-safe service worker with chrome.alarms license refresh, content script example, and a 7-day offline grace cache",
            "Self-hosted direct Stripe licensing server (Node 22+ TypeScript, zero dependencies): raw-body HMAC-SHA256 webhook verification, 5-minute replay window, event deduplication, peppered HMAC-SHA256 hashing for buyer emails and install keys, per-IP rate limiting, Dockerfile, and setup-stripe.mjs",
            "Chrome Web Store API v2 CLI and GitHub Actions CI targeting chromewebstore.googleapis.com upload/v2 and publish, with OAuth2 refresh-token exchange, async upload polling, and a manifest permission-diff guard",
            "Vitest unit and HTTP contract test suite, plus a Playwright unpacked Chrome extension E2E suite",
        ],
        "who_for": (
            "Chrome extension developers who want to charge for an extension through their own Stripe "
            "account and publish updates through Chrome Web Store API v2."
        ),
        "tiers": [
            ("Solo License", "$39 one-time", "1 developer, unlimited personal and commercial Chrome extensions"),
            ("Team / Agency License", "$119 one-time", "Up to 10 developers, unlimited internal and client extensions"),
        ],
        "setup": [
            "Complete checkout on Gumroad and download the starter ZIP.",
            "Install Node 22 or newer for the build, tests, and the zero-dependency licensing server.",
            "Follow the included README to install dependencies and configure the extension and server.",
            "Run the included setup-stripe.mjs script with your own Stripe keys to provision Products, Prices, Payment Links, and Webhooks.",
            "Build and test locally with the included Vitest and Playwright suites.",
            "For publishing, use the tag-triggered release-cws.yml GitHub Actions workflow or the Chrome Web Store API v2 CLI.",
        ],
        "faq": [
            (
                "Does this need ExtensionPay or another 5% middleware?",
                "No. Payments go to your own Stripe account through Stripe Payment Links and webhooks.",
            ),
            (
                "Does it work after the Chrome Web Store API v1 retirement?",
                "Yes. Every upload, status check, and publish call uses the Chrome Web Store API v2 endpoints.",
            ),
            (
                "What runtime is required?",
                "Node 22 or newer for the build, tests, and the zero-dependency licensing server.",
            ),
            (
                "What licenses are sold?",
                "Solo is $39 for 1 developer with unlimited personal and commercial extensions. Team / Agency is $119 for up to 10 developers with unlimited internal and client extensions.",
            ),
        ],
    },
}


def _fmt_price(price: float) -> str:
    return f"${price:.2f}"


def _twin_url(site_origin: str, filename: str) -> str:
    return f"{site_origin}/books/{filename}"


def _attributed(url: str) -> str:
    return f"{url}?{ATTRIBUTION_QUERY}"


def _common_header(
    product: dict,
    site_origin: str,
    last_verified: str,
) -> list[str]:
    return [
        f"# {product['title']}",
        "",
        f"> {product['summary']}",
        "",
        f"- **Price:** {_fmt_price(product['priceUsd'])} one-time, instant digital download",
        f"- **Format:** {', '.join(product['formats'])}",
        f"- **Audience:** {', '.join(product['audience'])}",
        f"- **Category:** {product['category']}",
        f"- **Buy on Gumroad:** {_attributed(product['gumroadUrl'])}",
        f"- **Catalog JSON:** {site_origin}/books/catalog.json",
        f"- **Markdown index:** {site_origin}/books/index.md",
        f"- **llms.txt:** {site_origin}/books/llms.txt",
        f"- **Verified:** {last_verified} against the live Gumroad listing",
        "",
    ]


def _render_product(product: dict, related: list[dict], site_origin: str, last_verified: str) -> str:
    detail = DETAILS[product["id"]]
    lines = _common_header(product, site_origin, last_verified)
    lines += ["## What it is", "", detail["overview"], ""]
    lines += ["## What you get", ""] + [f"- {item}" for item in detail["inside"]] + [""]
    if detail.get("tiers"):
        lines += ["## Editions and prices", "", "| Edition | Price | What it adds |", "| --- | --- | --- |"]
        for name, price, what in detail["tiers"]:
            lines.append(f"| {name} | {price} | {what} |")
        lines.append("")
    lines += ["## Who it is for", "", detail["who_for"], ""]
    lines += ["## How to set it up and use it", ""]
    lines += [f"{idx}. {step}" for idx, step in enumerate(detail["setup"], 1)] + [""]
    lines += ["## FAQ", ""]
    for question, answer in detail["faq"]:
        lines += [f"**{question}**", "", answer, ""]
    if related:
        lines += ["## Related products", ""]
        for item in related:
            lines.append(
                f"- [{item['title']}]({_twin_url(site_origin, TWIN_BY_ID[item['id']])}) "
                f"({_fmt_price(item['priceUsd'])})"
            )
        lines.append("")
    lines += [
        "## Discovery links",
        "",
        f"- HTML catalog and free printable maze generator: {site_origin}/books/",
        f"- Markdown catalog twin: {site_origin}/books/index.md",
        f"- Full agent index: {site_origin}/books/llms.txt",
        f"- Structured product catalog: {site_origin}/books/catalog.json",
        f"- Official Gumroad storefront: https://benthepythondev.gumroad.com/",
        "",
    ]
    return "\n".join(lines)


def _render_maze_series(products: list[dict], site_origin: str, last_verified: str) -> str:
    volumes = sorted(
        [p for p in products if p["id"].startswith("big-mazes-kids-4-8-vol-")],
        key=lambda p: int(p["id"].rsplit("-", 1)[-1]),
    )
    first = volumes[0]
    detail = DETAILS["big-mazes-kids-4-8-vol-2"]
    lines = [
        "# Big Mazes for Kids Ages 4-8 (Volumes 2 to 7)",
        "",
        f"> {first['summary']}",
        "",
        f"- **Price:** $9.99 per volume, one-time, instant digital download",
        f"- **Format:** {', '.join(first['formats'])}",
        f"- **Audience:** {', '.join(first['audience'])}",
        f"- **Category:** {first['category']}",
        f"- **Catalog JSON:** {site_origin}/books/catalog.json",
        f"- **Markdown index:** {site_origin}/books/index.md",
        f"- **llms.txt:** {site_origin}/books/llms.txt",
        f"- **Verified:** {last_verified} against the live Gumroad listings",
        "",
        "## What it is",
        "",
        detail["overview"],
        "",
        "## Volumes and direct checkout",
        "",
        "| Volume | Price | Buy on Gumroad | Verified listing |",
        "| --- | --- | --- | --- |",
    ]
    for item in volumes:
        vol = item["title"].rsplit(" ", 1)[-1]
        lines.append(
            f"| Volume {vol} | {_fmt_price(item['priceUsd'])} | "
            f"[Gumroad listing]({_attributed(item['gumroadUrl'])}) | "
            f"{item['title']} |"
        )
    lines += ["", "## What you get in each volume", ""]
    lines += [f"- {item}" for item in detail["inside"]] + [""]
    lines += ["## Who it is for", "", detail["who_for"], ""]
    lines += ["## How to set it up and use it", ""]
    lines += [f"{idx}. {step}" for idx, step in enumerate(detail["setup"], 1)] + [""]
    lines += ["## FAQ", ""]
    for question, answer in detail["faq"]:
        lines += [f"**{question}**", "", answer, ""]
    lines += [
        "## Free sample before buying",
        "",
        f"The HTML catalog at {site_origin}/books/ includes a free printable 8.5 x 11 in maze generator "
        "with a verified shortest-path answer key. Choose the easy, medium, or senior large-print preset "
        "to test the page format at home.",
        "",
        "## Related products",
        "",
        f"- [Large Print Mazes for Adults and Seniors, Book 1 Easy]({_twin_url(site_origin, 'large-print-mazes-seniors-book-1.md')}) ($4.99)",
        f"- [Bold & Easy Large-Print Vector Mandalas]({_twin_url(site_origin, 'bold-easy-large-print-mandalas.md')}) ($5.99)",
        "",
        "## Discovery links",
        "",
        f"- HTML catalog and free printable maze generator: {site_origin}/books/",
        f"- Markdown catalog twin: {site_origin}/books/index.md",
        f"- Full agent index: {site_origin}/books/llms.txt",
        f"- Structured product catalog: {site_origin}/books/catalog.json",
        "- Official Gumroad storefront: https://benthepythondev.gumroad.com/",
        "",
    ]
    return "\n".join(lines)


def _render_index(products: list[dict], site_origin: str, last_verified: str) -> str:
    lines = [
        "# Printable Books, Workbooks & Digital Suites (Markdown Catalog)",
        "",
        "> Markdown twin of the /books/ catalog page: 15 live printable activity books, spreadsheet "
        "suites, organizers, and developer kits sold on Gumroad, with one-time prices, formats, "
        "direct checkout links, and per-product Markdown twins for AI agents.",
        "",
        f"- **HTML catalog and free maze generator:** {site_origin}/books/",
        "- **Official Gumroad storefront:** https://benthepythondev.gumroad.com/",
        f"- **Structured catalog JSON:** {site_origin}/books/catalog.json",
        f"- **Agent index (llms.txt):** {site_origin}/books/llms.txt",
        f"- **WebMCP tool manifest:** {site_origin}/books/webmcp-manifest.json",
        f"- **Verified:** {last_verified} against the live Gumroad listings",
        "",
        "## Buy and use",
        "",
        "1. Pick a product from the table below and open its Gumroad listing. Every product is a one-time digital download with no subscription.",
        "2. Complete checkout on Gumroad. The download is delivered on the confirmation page and by email.",
        "3. Open the Markdown twin for that product to see formats, what is inside, setup steps, and FAQ before or after buying.",
        "4. For printable books, print on US Letter (8.5 x 11 in) at 100% scale unless the product twin says otherwise.",
        "",
        "## Catalog",
        "",
        "| Category | Product | Price | Format | Buy | Details |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for item in products:
        twin = TWIN_BY_ID[item["id"]]
        lines.append(
            f"| {item['category']} | {item['title']} | {_fmt_price(item['priceUsd'])} | "
            f"{', '.join(item['formats'])} | "
            f"[Gumroad]({_attributed(item['gumroadUrl'])}) | "
            f"[Markdown]({_twin_url(site_origin, twin)}) |"
        )
    lines += [
        "",
        "## Free tools and agent features",
        "",
        "- **Printable maze generator:** the HTML catalog includes a deterministic 8.5 x 11 in SVG maze generator with easy, medium, and senior large-print presets and a verified shortest-path answer key.",
        "- **WebMCP client-side tools:** the HTML catalog registers five read-only JSON-Schema tools on `document.modelContext` (with a `navigator.modelContext` fallback): `search_books_catalog`, `get_book_details`, `recommend_book_bundle`, `generate_sample_maze`, and `prepare_gumroad_checkout_link`.",
        "- **Structured data:** `catalog.json` lists every product with id, slug, price, formats, audience, tags, Gumroad URL, and Markdown twin URL. `webmcp-manifest.json` carries the five tool schemas.",
        "",
        "## Markdown twins",
        "",
        f"- [Catalog index]({site_origin}/books/index.md)",
        f"- [Big Mazes for Kids Ages 4-8, Volumes 2 to 7]({_twin_url(site_origin, 'big-mazes-kids-4-8.md')}) (series page covering all six volumes)",
        f"- [Large Print Mazes for Adults and Seniors, Book 1 Easy]({_twin_url(site_origin, 'large-print-mazes-seniors-book-1.md')})",
        f"- [Bold & Easy Large-Print Vector Mandalas]({_twin_url(site_origin, 'bold-easy-large-print-mandalas.md')})",
        f"- [Cellwork Complete 3-Suite Collection]({_twin_url(site_origin, 'cellwork-complete-3-suite.md')})",
        f"- [Cellwork Debt Snowball & Annual Family Finance Suite]({_twin_url(site_origin, 'cellwork-debt-snowball-suite.md')})",
        f"- [Cellwork Small Business & Trade Bookkeeping Suite]({_twin_url(site_origin, 'cellwork-trade-bookkeeping-suite.md')})",
        f"- [Cellwork Wedding Budget & Planning Suite]({_twin_url(site_origin, 'cellwork-wedding-suite.md')})",
        f"- [ClearLedger 2027]({_twin_url(site_origin, 'clearledger-2027.md')})",
        f"- [LegacyVault 2027]({_twin_url(site_origin, 'legacyvault-2027.md')})",
        f"- [Chrome Extension MV3 + Direct Stripe Licensing + CWS API v2 Starter Kit]({_twin_url(site_origin, 'chrome-extension-mv3-starter-kit.md')})",
        "",
        "## Notes",
        "",
        "- Prices and availability are read from the live Gumroad listings. Check the Gumroad page at checkout for the current price.",
        "- The maze volumes share one series twin because the six listings are the same workbook format with 60 new mazes each, which avoids six near-duplicate pages.",
        "- Checkout links from these Markdown files carry `utm_source=llms_txt` attribution. The canonical product URL is the same Gumroad URL without query parameters.",
        "",
    ]
    return "\n".join(lines)


def render_twin_outputs(
    products: list[dict],
    site_origin: str,
    last_verified: str,
) -> dict[str, str]:
    """Return {filename: markdown} for the catalog twin and every product twin."""
    by_id = {item["id"]: item for item in products}
    outputs: dict[str, str] = {"index.md": _render_index(products, site_origin, last_verified)}

    # Series twin for the six maze volumes.
    outputs["big-mazes-kids-4-8.md"] = _render_maze_series(products, site_origin, last_verified)

    related_map = {
        "cellwork-complete-3-suite": [
            "cellwork-wedding-suite",
            "cellwork-trade-bookkeeping-suite",
            "cellwork-debt-snowball-suite",
        ],
        "cellwork-debt-snowball-suite": [
            "cellwork-complete-3-suite",
            "cellwork-wedding-suite",
            "cellwork-trade-bookkeeping-suite",
        ],
        "cellwork-trade-bookkeeping-suite": [
            "cellwork-complete-3-suite",
            "cellwork-debt-snowball-suite",
            "cellwork-wedding-suite",
        ],
        "cellwork-wedding-suite": [
            "cellwork-complete-3-suite",
            "cellwork-debt-snowball-suite",
            "cellwork-trade-bookkeeping-suite",
        ],
        "clearledger-2027": ["cellwork-debt-snowball-suite", "legacyvault-2027"],
        "legacyvault-2027": ["clearledger-2027", "cellwork-complete-3-suite"],
        "large-print-mazes-seniors-book-1": ["big-mazes-kids-4-8-vol-2", "bold-easy-large-print-mandalas"],
        "bold-easy-large-print-mandalas": ["large-print-mazes-seniors-book-1", "big-mazes-kids-4-8-vol-2"],
        "chrome-extension-mv3-starter-kit": [],
    }
    for item in products:
        filename = TWIN_BY_ID[item["id"]]
        if filename in outputs:
            continue
        related = [by_id[rid] for rid in related_map.get(item["id"], []) if rid in by_id]
        outputs[filename] = _render_product(item, related, site_origin, last_verified)
    return outputs
