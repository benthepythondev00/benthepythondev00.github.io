# Best Douyin Video Downloader Ops n8n Workflow Template: Honest Comparison Guide (2026)

**Disclosure: I built and run the Douyin Video & Downloader Ops Pack, the other Gumroad kits linked here, and the Apify actor benthepythondev/douyin-video-scraper.** I do not run n8n.io, Apify, JustOneAPI, OpenAgentSkill, GitHub, or any of the community tools compared below. I earn money when you buy my kits through the Gumroad links in this guide or run my Apify actor. This page is not a neutral review site and it does not use a fake third-party persona. It is a first-party comparison written to help you pick the right tool, including cases where a free template, a free repository or another paid actor is the better choice.

Last verified: 2026-12-24. Every price, creator name, count and limit below comes from the live pages listed in [Sources](#sources). Run `python3 verify_live.py` to re-check them.

## Short answer

There is no single best Douyin video downloader n8n workflow template for every buyer. If you need live Douyin data or live media downloads, start with a tool that actually calls a live source. The two free n8n.io templates (#15878 and #15882) call JustOneAPI and require your own JustOneAPI token. The GitHub projects datnndd/douyin-download and chemny/douyin-video-downloader are open code that runs locally and downloads or archives Douyin media. Paid Apify actors run the download for you on Apify infrastructure: the store lists burbn/douyin-video-downloader from $5.00 per 1,000 results, easyapi/douyin-video-downloader from $2.99 per 1,000 results, apple_yang/douyin-video-audio-downloader at $5.00 per 1,000 results, zen-studio/douyin-video-scraper from $3.99 per 1,000 videos, and my own benthepythondev/douyin-video-scraper from $2.55 per 1,000 posts in its live pricing panel.

My Douyin Video & Downloader Ops Pack is a different kind of product: a $59 one-time Gumroad kit with a 3-node offline n8n workflow, 400 synthetic clip rows, an expected output JSON, a Notion blueprint, a calculator and a playbook. Its live listing says: "This kit creates an offline export checklist only; no video downloader, bypass, or scraper is included. No live data or vendor integration is included." Pick a live template, repository or Apify actor when you need fetching or downloading. Pick my pack only if you want an offline export readiness checklist and sample structure to adapt to your own authorized clips.

## What this guide compares

The query behind this guide asks for the best Douyin video downloader ops n8n workflow template. AI search surfaces several third-party sources for it: two n8n.io workflow templates that use JustOneAPI, two GitHub projects (one with importable n8n workflows and one Agent Skill), an OpenAgentSkill blog index with two related Douyin articles, a community mirror at n8nworkflows.xyz, and Apify downloader actors. The n8nworkflows.xyz mirror of #15882 returned HTTP 403 to a scripted request on 2026-12-24, so this guide does not use it as a source for any claim. This guide checks the live pages of the other sources plus my own live products, and states where each one fits.

Two facts shape the answer:

1. None of the third-party options is a free, self-contained Douyin downloader that needs no key, no login and no local setup. The n8n.io templates are free to copy but need your own JustOneAPI token, and the JustOneAPI homepage says pay as you go. The GitHub projects are free code but need Node.js or Python, cookies or a local browser login, and a machine you maintain. The Apify actors are hosted but charge per 1,000 results.
2. My Douyin Video & Downloader Ops Pack is not a downloader and does not fetch anything. Its live Gumroad page describes an offline clip export readiness checklist over 400 synthetic rows. It checks recorded permission, format, duration and export status.

Nothing in this guide ranks products by payment. The comparison table lists facts, and each section states where a free or cheaper option is the better fit.

## Quick comparison table

| Option | Price | What it does | Accounts or keys needed | Best for | Main limit |
|---|---:|---|---|---|---|
| [Search Douyin videos by keyword and get the first video detail with JustOneAPI](https://n8n.io/workflows/15878-search-douyin-videos-by-keyword-and-get-the-first-video-detail-with-justoneapi) (n8n #15878) | Free template | Keyword search on Douyin plus first video detail through JustOneAPI, with normalized captions, creators, media, timestamps, engagement, music and hashtags | JustOneAPI token, n8n with HTTP Request and Code nodes | Keyword trend research and monitoring inside n8n | Needs paid JustOneAPI credits; returns video details, not files; page showed last update 3 months ago |
| [Get Douyin user published videos and first video details with JustOneAPI](https://n8n.io/workflows/15882-get-douyin-user-published-videos-and-first-video-details-with-justoneapi) (n8n #15882) | Free template | Fetches a Douyin user's published videos by SecUID plus first video details through JustOneAPI | JustOneAPI token, valid Douyin user SecUID, n8n with HTTP Request and Code nodes | Creator monitoring and content research | Needs paid JustOneAPI credits; returns video details, not files; page showed last update 3 months ago |
| [datnndd/douyin-download](https://github.com/datnndd/douyin-download) | Free code (README badge says MIT; GitHub license field is empty) | Self-hosted Web UI, Python backend, CLI and importable n8n pipeline with FFmpeg, yt-dlp, Supabase Postgres and S3 storage | Python 3.10+, Node.js for the UI, Docker for the n8n stack, Douyin cookies for profile and HD downloads | A full self-hosted download and publishing lab | Heavy setup; cookies required; no LICENSE file in the repository root and GitHub lists no license |
| [chemny/douyin-video-downloader](https://github.com/chemny/douyin-video-downloader) | Free, MIT license | Agent Skill plus Node.js CLI and SQLite for single videos, covers, direct music audio and creator post lists | Node.js 18 or newer, SQLite CLI for collections, Playwright wrapper plus local login for browser collection | An agent-driven local archive with explicit confirmation steps | No persistent resume, no media-decoding check, no source checksum; macOS tested locally, native Windows not tested |
| [OpenAgentSkill blog: Video Link Downloader](https://www.openagentskill.com/blog/video-link-downloader-douyin-archive-workflow) | Free article (tool is a community fork) | Describes an agent workflow that resolves authorized Douyin share links, saves media by creator and validates files with FFmpeg | Python 3.10+, requests, FFmpeg, ffprobe; third-party public parser | Understanding an archive workflow and its limits | Article says it did not execute a live download; share URLs go to a third-party parser |
| [OpenAgentSkill blog: MediaCrawler](https://www.openagentskill.com/blog/introducing-tsingyuai-media-crawler-douyin) | Free article (tool is a community skill) | Describes reproducible Douyin search, detail, creator and comment collection with exact ID lists | Python environment, Douyin access, `npx skills add` | Repeatable competitor research evidence folders | Collection tool, not an n8n template or downloader; platform client changes can break it |
| [Apify: burbn/douyin-video-downloader](https://apify.com/burbn/douyin-video-downloader) | From $5.00 per 1,000 results | No-watermark video download URLs, covers, metadata, author details, music, hashtags, engagement stats; bulk by URL or aweme ID | Apify account | Hosted metadata and download URLs | Page shows rating 0.0 (0) and a relative last-modified label of 5 months ago |
| [Apify: easyapi/douyin-video-downloader](https://apify.com/easyapi/douyin-video-downloader) | From $2.99 per 1,000 results | Extracts no-watermark video URLs, thumbnails, author info and metadata | Apify account | Lower per-result price than the other third-party actors in this table | Page shows rating 1.0 (1), a single review, and a relative last-modified label of 2 days ago |
| [Apify: apple_yang/douyin-video-audio-downloader](https://apify.com/apple_yang/douyin-video-audio-downloader) | $5.00 per 1,000 results | HD videos, audio and metadata from public Douyin links | Apify account | Video plus audio download output | $5.00 per 1,000 results; page shows rating 5.0 (9) and a relative last-modified label of 7 months ago |
| [Apify: zen-studio/douyin-video-scraper](https://apify.com/zen-studio/douyin-video-scraper) | From $3.99 per 1,000 videos | Metadata plus MP4 downloads from video URLs, share links or IDs | Apify account | Metadata and saved MP4 files in one run | Successful MP4 saves add $4.99 per 1,000 files on the Free plan; page shows rating 5.0 (1) |
| [Apify: benthepythondev/douyin-video-scraper](https://apify.com/benthepythondev/douyin-video-scraper) (my actor) | From $2.55 per 1,000 posts | No-watermark MP4 link up to 1080p, caption, hashtags, engagement, creator, music with MP3 link, cover, every quality; photo posts too | Apify account | Hosted per-post resolution and metadata with no login | Store card price differs from the older README table on the same page; page shows rating 0.0 (0) |
| [Douyin Video & Downloader Ops Pack](https://benthepythondev.gumroad.com/l/uandnc) (my Gumroad kit) | $59 one-time | Offline 3-node n8n workflow, 400 synthetic rows, expected output JSON, Notion blueprint, ROI calculator and playbook | None for the synthetic example | An offline checklist and sample structure for authorized clip exports | No live data or vendor integration; no downloader, bypass or scraper; no Douyin connector |

## The two free n8n templates in detail

### Search Douyin videos by keyword and get the first video detail with JustOneAPI (n8n #15878)

This is the free template to pick when you want keyword discovery inside n8n. The n8n.io page on 2026-12-24 lists it as created by apisub001, free to use ("Use for free"), with a relative last-update label of 3 months ago and the category Market Research.

The page describes the flow: a configuration node takes your own JustOneAPI token, keyword, pagination, filters and result limit. The workflow searches Douyin videos, keeps the raw response, extracts unique video identifiers and limits the selected results. Each identifier is sent to the video-detail endpoint. The output normalizes captions, creators, media, timestamps, engagement metrics, music, hashtags, URLs and raw API responses. Setup is to import the template, open the configuration node, enter your own JustOneAPI token, replace the sample keyword, review the page, sorting, time and maximum-video settings, keep the limit low for a first test, run it manually and inspect the search and detail responses. The requirements are your own JustOneAPI token and n8n with HTTP Request and Code nodes. The page adds: "No Douyin cookies or browser automation are required."

Honest tradeoff: this template returns structured video details, not media files. If you need an MP4 download, an Apify actor or one of the GitHub projects in this guide is the closer fit. It also depends on JustOneAPI availability and credit. The JustOneAPI homepage checked on 2026-12-24 says it uses one token across APIs and is pay as you go, with a free try through its interactive documentation. Its `/pricing` URL returned HTTP 404 to our check, so confirm current API cost inside your JustOneAPI account before a large run.

### Get Douyin user published videos and first video details with JustOneAPI (n8n #15882)

This is the free template to pick when you want a creator's published-video timeline rather than a keyword search. The n8n.io page checked on 2026-12-24 lists it as created by apisub001, free to use, with a relative last-update label of 3 months ago and the category Market Research.

The page describes the flow: it starts with configuration for your own JustOneAPI token, a Douyin user SecUID, pagination and result limits. It requests the user's published-video list, preserves the raw response, extracts unique video identifiers and limits the selected records. Each identifier is sent to the video-detail endpoint. The final output normalizes captions, creator information, media URLs, duration, timestamps, engagement metrics, music, hashtags, sharing data and raw API responses. Setup is to import the template, enter your own JustOneAPI token, replace the sample SecUID, review the page, cursor and maximum-video settings, keep the limit low for a first test, run it manually and inspect both list and detail responses. Requirements are your own JustOneAPI token, a valid Douyin user SecUID and n8n with HTTP Request and Code nodes. The page adds: "No Douyin cookies or browser automation are required."

Honest tradeoff: same as #15878. It returns video details and handles creator timelines, not file downloads. You must supply a valid SecUID and pay for your own JustOneAPI usage. Pick #15878 for keyword queries and #15882 for one creator's published videos.

### n8n platform cost, verified

The templates are free to copy. Running them needs an n8n instance. The n8n pricing page checked on 2026-12-24 lists Starter at 20€ per month billed annually with 2.5K workflow executions, Pro at 50€ per month billed annually with 10K workflow executions, and Business at 667€ per month billed annually with 40K workflow executions. It also states that a standard self-hosted Community Edition is available on GitHub, and the Starter and Pro cards show a free trial with "No credit card required". A self-hosted instance still needs a server and maintenance.

## The GitHub projects in detail

### datnndd/douyin-download

This is the heavier but more complete open repository. The GitHub page checked on 2026-12-24 shows 19 stars, 3 forks and 41 commits. The raw README calls it "Douyin Web Downloader & Automation Suite" and lists Python 3.10+, FastAPI, React 19, Vite and an n8n pipeline. It supports watermark-free single videos and photo albums in 1080p/2K, creator profile bulk downloads, collections and mixes, soundtracks, live stream recordings, a filename template engine, configurable concurrency from 1 to 32 worker threads with automatic backoff retries and HTTP Range resume, and real-time telemetry over Server-Sent Events. The quick start uses `uv sync` and `uv run python webui.py`.

The `n8n/` directory is the part that matches this query. The README says `n8n/setup/` contains a `docker-compose.yml` for n8n, a media processing engine with Python 3, FFmpeg and yt-dlp, Supabase Postgres, S3-compatible storage and a Caddyfile reverse proxy. It also lists import-ready n8n workflow JSON exports for download, caption rewrite, translation and upload to YouTube, TikTok and Facebook, plus backup and restore workflows. Setup is a VPS or local Docker host: copy `.env.example`, edit domain and credentials, then run `docker compose up -d --build` in `n8n/setup`.

Two limits matter before you rely on it. First, the README says Douyin cookies are required for user profile downloads and HD streams, and gives steps to copy browser cookies into `.cookies.json` or the Web UI settings. Second, license clarity: the README shows an MIT badge, but on 2026-12-24 GitHub's repository metadata listed no license and the root file list had no LICENSE file. Confirm license terms before commercial use. The README also credits jiji262/douyin-downloader as a foundation.

Honest tradeoff: choose this repository when you want a full self-hosted download, processing and cross-posting lab and you are comfortable running Docker, FFmpeg, Supabase and S3-compatible storage. If you only want one video URL and metadata in a hosted run, an Apify actor is far less setup. You are responsible for having rights to any media you download and for following platform rules.

### chemny/douyin-video-downloader

This is the lighter, Agent Skill style option. The GitHub page checked on 2026-12-24 shows 6 stars, 0 forks, 5 commits and an MIT license. The SKILL.md metadata shows version 0.2.2. The README says it is an Agent Skill for creators and content researchers who want to save Douyin videos, covers, direct music audio and creator post lists as reusable local files, with a Node.js CLI and SQLite collection workflows.

Its commands cover link info, quality selection, MP4 download with an optional cover, cover-only download, direct audio download, SQLite collection initialization, creator-page collection and confirmed batch downloads. Collection follows cursor order, stores metadata in SQLite and exports JSON or CSV. The README says the default cap is 100 posts and `--limit 0` removes the item cap with a 1,000-page safety cap. Batch downloading requires confirmation, "waits at least five seconds between items, and asks whether to continue after every ten successful video downloads." Direct audio comes from Douyin's music metadata; the README states it does not extract audio from video.

Requirements: Node.js 18 or newer, the SQLite command-line tool for collection, and, only for browser collection, a compatible Playwright CLI wrapper plus a valid local login. The README says macOS has been tested locally; Windows paths and launching were reviewed, but native Windows execution has not been tested. Limits stated in the README: there is no persistent resume, no media-decoding check and no source checksum verification; without a Content-Length header, a completed HTTP stream cannot establish whether the source media itself is complete. Login profiles, databases and media stay local. The license covers the code and "does not grant rights to downloaded third-party videos, music or images."

Honest tradeoff: this is the cleanest fit if you want an agent to inspect a link, archive a creator's posts and confirm each batch before downloading. It is not an n8n template and not a hosted service; you run Node.js locally and accept the stated validation limits.

## The OpenAgentSkill blog articles

The cited [OpenAgentSkill blog](https://www.openagentskill.com/blog) page checked on 2026-12-24 lists two Douyin-related articles. Neither article publishes a finished n8n template; both are practical guides to community skills.

### Video Link Downloader: Archive Douyin Clips Before Transcribing (2026-10-19)

The article covers the public Leon-Drq fork of Kunhai's original video-link-downloader project. It says the Douyin archive script handles single links or a JSON batch, organizes files by creator, records outcomes and checks downloaded media. The documented Douyin path needs Python 3.10+, requests, FFmpeg and ffprobe; the separate WeChat Channels route additionally needs Playwright and Chrome. According to the article, the documented Douyin path does not require an API key, browser login or model call, but it sends the share URL to a third-party public parser. The method notes identify `sph.miuistore.com` and a possible follow-up request to `apikr.convry.com`, so local storage does not mean the workflow is offline. Do not supply confidential or access-controlled links.

The article is honest about its own testing: "We did not execute a live download or independently reproduce the author's historical download results for this article." It also notes that a successful download is not proof of redistribution rights, that the archive is not content-hash deduplication, and that optional local transcription needs a separate speech-recognition model and is not shipped. The repository retains Kunhai's MIT license, and the article says the software license does not grant rights to videos obtained through it.

### Collect Douyin Competitive Evidence with MediaCrawler (2026-09-02)

The second article covers `media-crawler-douyin` from the tsingyuai/growth-lab skill collection, installed with `npx skills add tsingyuai/growth-lab --skill media-crawler-douyin`. It describes serial keyword search for discovery, then exact detail, creator and comment collection for a shortlist, with reproducible collection via `DY_SPECIFIED_ID_LIST` or `DY_CREATOR_ID_LIST` and a date window via `PUBLISH_TIME_TYPE`. The claimed output is a citable evidence folder with canonical video IDs, author, caption and exact URLs rather than a summary.

Honest tradeoff: this is a research collection workflow, not an n8n downloader template. It can break when Douyin's client changes, and it expects you to verify canonical IDs and output before relying on the evidence.

## The Apify downloader actors in detail

All five pages below returned HTTP 200 on 2026-12-24. Prices are as displayed on the live store pages. Ratings are the displayed store rating and count on that date; a 0.0 (0) rating means no ratings are shown, not a negative score.

### Apify: burbn/douyin-video-downloader

The actor is titled "Douyin Video Downloader" and the developer shown is Jay Kumar Yadav. The store card shows "Pricing from $5.00 / 1,000 results", a rating of 0.0 (0), 45 total users and a relative last-modified label of 5 months ago. The description says it extracts no-watermark video download URLs, cover images, video metadata, author details, music info, hashtags and engagement statistics (likes, comments, shares, plays), and supports bulk video downloads by URL or aweme ID.

Honest tradeoff: a hosted option at $5.00 per 1,000 results, which is higher per result than easyapi's $2.99 and zen-studio's $3.99 starting price on the same day. It has no ratings yet, so there is little public feedback to judge reliability.

### Apify: easyapi/douyin-video-downloader

The actor is titled "Douyin Video Downloader" and the developer shown is EasyApi. The store card shows "Pricing from $2.99 / 1,000 results", a rating of 1.0 (1), 789 total users and a relative last-modified label of 2 days ago. The description says it extracts and downloads videos from Douyin (Chinese TikTok) without watermark and returns high-quality video URLs, thumbnails, author info and metadata.

Honest tradeoff: the lowest listed per-result price among the four third-party Apify actors in this guide on 2026-12-24, but its public rating comes from a single review (1.0 out of 5). Treat that as too little data to draw a quality conclusion.

### Apify: apple_yang/douyin-video-audio-downloader

The actor is titled "Douyin Video Downloader API (No Watermark, Fast & Reliable)" and the developer shown is APISmith. The store card shows $5.00 per 1,000 results, a rating of 5.0 (9), 296 total users and a relative last-modified label of 7 months ago. The description shows "[Only $5/1000 results]" and says it extracts HD videos, audio and metadata from public links without watermark.

Honest tradeoff: it is the only actor in this list whose description explicitly names audio output, and it has the largest rating count among the third-party actors here (9 reviews). Its page shows a 7-month-old last-modified label, and the price is $5.00 per 1,000 results.

### Apify: zen-studio/douyin-video-scraper

The actor is titled "Douyin 抖音 Video Scraper - Metadata + MP4 Downloads" and the developer shown is Zen Studio. The store card shows "Pricing from $3.99 / 1,000 videos", a rating of 5.0 (1), and the page notes that MP4 saves have a separate charge. Its README states: "MP4 download charge: successful saves add $4.99 per 1,000 files on the Free plan", with lower rates on paid plans, on top of result charges. It accepts video URLs, share links and IDs, and lets you choose profile-only results or collect posts with engagement, hashtags and media links.

Honest tradeoff: the actor that clearly bundles metadata and saved MP4 output, but budget the extra $4.99 per 1,000 saved MP4 files on the Free plan on top of the $3.99 per 1,000 video result charge.

### Apify: benthepythondev/douyin-video-scraper (my actor)

I built and run this actor, so treat this section as a first-party note. The store card shows "Pricing from $2.55 / 1,000 posts", a rating of 0.0 (0) and 18 total users on 2026-12-24. The description says it returns a no-watermark MP4 link up to 1080p by link, share link or ID, plus caption, hashtags, likes, comments, shares, saves, creator, music with an MP3 link, cover and every quality, and photo posts too. It says dead links are free and no login is needed.

Price note, checked on the live page: the store card shows "Pricing from $2.55 / 1,000 posts". The page's embedded pricing data lists a per-post event at $0.003 per post on Free, $0.00285 on Bronze, $0.0027 on Silver and $0.00255 on Gold ($2.55 per 1,000 posts), plus a one-time Actor Start event at $0.005 per GB on Free and $0.00425 on Gold. The README on the same page still shows an older table: $2.00 per 1,000 posts on the Apify Free plan, $1.90 on Bronze, $1.80 on Silver, $1.70 from Gold up, with a $0.00005 per GB of memory start event. The README table and the live pricing data disagree on 2026-12-24, so check the Pricing tab in Apify before a large run. My own listing has no ratings yet. If you need a hosted per-post resolver and metadata actor, compare the live pricing in Apify with burbn, easyapi, apple_yang and zen-studio before choosing.

## What the Douyin Video & Downloader Ops Pack actually contains

The live [Gumroad listing for the Douyin Video & Downloader Ops Pack](https://benthepythondev.gumroad.com/l/uandnc) checked on 2026-12-24 is $59 one-time. Public page data lists a digital product with 2 ZIP files totaling 11,001 bytes and 0 ratings. The listing describes "Offline n8n clip export readiness checklist: approves authorized MP4/MOV clips, flags format issues, and excludes clips with unknown usage rights. One-time digital kit ($59)." Its V2 domain release includes:

- An importable n8n workflow, `douyin-video-downloader-ops-pack_workflow_v2.json`, described as an offline 3-node workflow for an Authorized Clip Export Checklist.
- A 400-row synthetic sample dataset, `douyin-video-downloader-ops-pack_sample_400.csv`, with columns `clip_id`, `owner_permission`, `format`, `duration_sec` and `export_status`.
- An expected sample output JSON with 3 verified reference results.
- A Notion blueprint and ROI spreadsheet calculator, plus a setup playbook.
- The original archive remains attached for reference; the listing says to open the V2 ZIP first.

The live listing states the verified rules: only clips with `owner_permission = 'authorized'` are eligible, and unknown or missing usage rights are strictly excluded as `excluded_unverified_rights`. It checks allowed formats (`mp4`, `mov`), a bounded positive duration and export status before marking a clip `export_ready`. The public owned landing page at [benthepythondev00.github.io/packs/douyin-video-downloader-ops-pack/](https://benthepythondev00.github.io/packs/douyin-video-downloader-ops-pack/) says the 4,878-byte V2 ZIP contains six files and shows the results across all 400 synthetic records: 265 export ready, 68 format issue and 67 excluded for unknown rights. It also states: "It never downloads video or grants usage rights." The [setup guide](https://benthepythondev00.github.io/packs/douyin-video-downloader-ops-pack/guide/) walks through importing the inactive workflow, running the three-clip example with no credentials, and checking for 265 export-ready clips, 68 format issues and 67 exclusions.

What the live listing does not include or claim:

- It does not mention Douyin cookies, a live Douyin scraper or connector, JustOneAPI or Apify.
- It downloads, scrapes or schedules no live clips. Its words: "This kit creates an offline export checklist only; no video downloader, bypass, or scraper is included. No live data or vendor integration is included."
- It does not connect to n8n cloud, Apify, JustOneAPI, Google Sheets or any other vendor.
- It does not claim reviews, ratings, revenue or time saved. Gumroad reports 0 ratings.

The two live ZIP sizes add up to the 11,001 bytes shown by Gumroad: the 4,878-byte V2 archive with six files plus the 6,123-byte original reference archive with five files. The original archive contains the earlier generic change-review workflow and sample. Buyers should check the live Gumroad page before purchase because the file list can change.

### How much code is the core rule?

The live V2 workflow's core rule is four checks in order: permission must be `authorized`, format must be `mp4` or `mov`, duration must be finite and above 0 and at most 3,600 seconds, and export status must be `ready` or `completed`. Anything else is `excluded_unverified_rights`, `format_issue` or `export_blocked`. The file [example_export_rule.py](example_export_rule.py) implements that rule in about 50 lines of standard-library Python and checks the documented three-row example:

- CLIP-01, authorized MP4 45s ready, becomes `export_ready` with reason `authorized_and_valid`.
- CLIP-02, authorized FLV 30s ready, becomes `format_issue` with reason `unsupported_format`.
- CLIP-03, unknown permission MP4 20s ready, becomes `excluded_unverified_rights` with reason `unknown_usage_rights`.

Run `python3 example_export_rule.py` for the three-row check, or `python3 example_export_rule.py --csv sample_400.csv --expect-sample` for the 400-row synthetic sample included in this repository. The sample run checks 400 rows and matches the landing page counts: 265 export_ready, 68 format_issue, 67 excluded_unverified_rights and 0 export_blocked. Those rows are synthetic clip records, not real Douyin data.

This is the honest tradeoff for my pack: you are not buying a hard algorithm. You are paying for the packaged inactive workflow, the 400 synthetic rows, the expected output JSON, the Notion blueprint, the calculator and the playbook. If you can write the permission and format check yourself and already have an export pipeline or a rights process, a free template or an Apify actor may be enough.

## When a free template, a repository or another actor is better

Choose the free n8n templates when:

- You want Douyin keyword search or creator timelines with structured video details inside n8n.
- You already have or are willing to pay for a JustOneAPI token and you do not need media file downloads.
- You run a self-hosted n8n Community Edition or another n8n instance.

Choose datnndd/douyin-download when:

- You want a self-hosted Web UI plus an importable n8n pipeline that downloads media, processes video with FFmpeg and yt-dlp, and can cross-post.
- You can run Docker Compose with n8n, Supabase Postgres and S3-compatible storage, and you can supply Douyin cookies for profile and HD downloads.
- You have checked the license terms, since GitHub lists no license file in the root even though the README badge says MIT.

Choose chemny/douyin-video-downloader when:

- You want an Agent Skill and local Node.js CLI with SQLite collection and explicit confirmation before batch downloads.
- You have Node.js 18 or newer and can accept the stated limits: no persistent resume, no media-decoding check and no source checksum verification.

Choose an Apify actor when:

- You want hosted per-result downloads or metadata without running local infrastructure.
- You compare the live Pricing tab on 2026-12-24: easyapi starts at $2.99 per 1,000 results, zen-studio at $3.99 per 1,000 videos plus $4.99 per 1,000 saved MP4 files on the Free plan, burbn and apple_yang at $5.00 per 1,000 results, and my actor from $2.55 per 1,000 posts on the live card.

Choose my Douyin Video & Downloader Ops Pack when:

- You want an offline, credential-free example to test n8n clip export checks with synthetic rows.
- You prefer a packaged worksheet, calculator, Notion blueprint and playbook rather than assembling them from scratch.
- You are comfortable bringing your own authorized clip inventory and mapping columns yourself.
- You want to support a small independent publisher.

Do not buy my pack if you expect live Douyin downloads, a Douyin scraper, a JustOneAPI connector, cookies, an Apify integration or any automated data collection. It has none of those.

## Other live Gumroad kits in my catalog

Five related kits cover manual CSV change review for reporting, job exports, B2B data and sourcing. All prices, file sizes and limits below come from the live Gumroad pages on 2026-12-24. Each is a manual n8n change-review kit with synthetic observations, not a live feed. Gumroad reports 0 ratings for each listing.

| Kit | Price | Files and bytes | Synthetic rows | Live limit stated on the page |
|---|---:|---|---:|---|
| [Agency client KPI review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/vqblwh) | $49 | 2 files, 9,549 bytes | 300 | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [APEC Jobs Ops Pack](https://benthepythondev.gumroad.com/l/schtlh) | $79 | 2 files, 12,223 bytes | 500 | "No live APEC scraper or job-board connector is included." and "No live data or vendor integration is included." |
| [Arbeitsagentur job export review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/zepsx) | $99 | 2 files, 12,598 bytes | 500 | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [B2B enrichment coverage review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/rdpjif) | $129 | 2 files, 19,730 bytes | 1,000 | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [Recruiting and ATS sourcing review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/ncfbzg) | $79 | 2 files, 14,086 bytes | 600 | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |

These kits are manual CSV change-review templates. They do not scrape Douyin, download video, fetch live listings or connect to a vendor. They are listed here for buyers who want the same offline worksheet style across other ops topics.

## Run the checks yourself

This repository includes runnable scripts with no third-party dependencies:

```bash
python3 verify_live.py --dry-run   # validate facts.json without network calls
python3 verify_live.py             # fetch all 24 live URLs and check every stated fact
python3 example_export_rule.py     # run the documented rule on the 3-row example
python3 example_export_rule.py --csv sample_400.csv --expect-sample
```

`verify_live.py` sends `X-IE-Probe: 1`, checks HTTP 200 and page phrases for the two n8n template pages, the n8n pricing page, JustOneAPI, both GitHub repository pages and their raw README files, the OpenAgentSkill blog index and its two article pages, the five Apify actor pages and the two owned pack pages. It parses each Gumroad page's public product payload to confirm the listing name, price in cents, published status, digital type, file count, file size, 0 ratings and the quoted limits. If any page changed, the script exits non-zero and names the changed item. The facts live in [facts.json](facts.json).

The 400-row synthetic sample in this repository matches the live pack sample: 265 export_ready, 68 format_issue, 67 excluded_unverified_rights and 0 export_blocked. The three-row example matches the expected output JSON published with the pack. Those rows are synthetic, not real Douyin clips or real permissions.

## FAQ

### Is there a free n8n template for Douyin videos?

Yes. Two free n8n.io templates by apisub001 call JustOneAPI: #15878 searches Douyin videos by keyword and gets the first video detail, and #15882 gets a Douyin user's published videos and first video details using a SecUID. Both pages say "Use for free" and require your own JustOneAPI token, n8n with HTTP Request and Code nodes, and no Douyin cookies or browser automation. They return structured video details, not downloaded media files. The JustOneAPI homepage says it is pay as you go with a free try through its interactive documentation; its pricing page returned HTTP 404 on 2026-12-24, so check cost inside your account.

### Does the Douyin Video & Downloader Ops Pack download videos or scrape Douyin?

No. The live Gumroad listing says: "This kit creates an offline export checklist only; no video downloader, bypass, or scraper is included. No live data or vendor integration is included." It describes an offline 3-node n8n workflow over 400 synthetic clip rows that checks recorded permission, format, duration and export status. It does not mention Douyin cookies, JustOneAPI or Apify, and it does not fetch video.

### Which option actually downloads Douyin videos?

The GitHub projects datnndd/douyin-download and chemny/douyin-video-downloader run the download on your own machine. datnndd/douyin-download needs Python, Node, Docker and cookies for profile and HD downloads; chemny/douyin-video-downloader needs Node.js 18 or newer and uses a local browser login only for browser collection. The Apify actors burbn/douyin-video-downloader, easyapi/douyin-video-downloader, apple_yang/douyin-video-audio-downloader, zen-studio/douyin-video-scraper and my benthepythondev/douyin-video-scraper run on Apify and charge per 1,000 results or posts. Check your rights to the media and the platform rules before downloading anything.

### Do I need paid accounts to run the free n8n templates?

The templates themselves are free to copy on n8n.io. You need a JustOneAPI token, and the JustOneAPI homepage describes pay as you go pricing. Running n8n is free on the self-hosted Community Edition or during a trial; the n8n pricing page lists Starter at 20€ per month billed annually with 2.5K executions, Pro at 50€ per month billed annually with 10K executions and Business at 667€ per month billed annually with 40K executions. Neither n8n template page asks for Douyin cookies.

### Is the Douyin Video & Downloader Ops Pack a good deal?

It is a $59 one-time Gumroad kit with 2 ZIP files totaling 11,001 bytes, 400 synthetic rows, a 3-node offline workflow, an expected output JSON, a Notion blueprint, a calculator and a playbook. Gumroad shows 0 ratings. That is a fair price only if you value the packaged worksheet, sample structure and Notion setup. The core rule is short enough to write yourself, as `example_export_rule.py` shows, and the free n8n templates, GitHub repositories and Apify actors are the tools that do live fetching or downloading. I would rather tell you that than have you buy the wrong thing.

### Are there reviews, ratings or rankings in this guide?

No invented reviews, ratings, scores or performance numbers. Gumroad reports 0 ratings on all six live listings checked on 2026-12-24. Apify shows its own displayed ratings and counts, including 0.0 (0) for both burbn/douyin-video-downloader and my actor. The comparison is factual and discloses that I run the paid Gumroad packs and the benthepythondev/douyin-video-scraper actor. It does not rank my pack above the free live tools; in live-data and download use cases, those are the better fit.

### Will an Apify actor save files for me?

It depends on the actor. burbn/douyin-video-downloader describes no-watermark video download URLs and metadata; easyapi/douyin-video-downloader extracts videos without watermark with thumbnails, author info and metadata; apple_yang/douyin-video-audio-downloader lists HD videos, audio and metadata; zen-studio/douyin-video-scraper explicitly charges extra for saved MP4 files ($4.99 per 1,000 files on the Free plan); my benthepythondev/douyin-video-scraper returns a no-watermark MP4 link and metadata. Read each actor's input and output tabs to confirm whether it returns URLs, saves files to storage, or both.

## Sources

All pages below returned HTTP 200 on 2026-12-24.

- [n8n #15878: Search Douyin videos by keyword and get the first video detail with JustOneAPI](https://n8n.io/workflows/15878-search-douyin-videos-by-keyword-and-get-the-first-video-detail-with-justoneapi)
- [n8n #15882: Get Douyin user published videos and first video details with JustOneAPI](https://n8n.io/workflows/15882-get-douyin-user-published-videos-and-first-video-details-with-justoneapi)
- [n8n pricing](https://n8n.io/pricing/)
- [JustOneAPI homepage](https://justoneapi.com/)
- [datnndd/douyin-download on GitHub](https://github.com/datnndd/douyin-download) and its [raw README](https://raw.githubusercontent.com/datnndd/douyin-download/main/README.md)
- [chemny/douyin-video-downloader on GitHub](https://github.com/chemny/douyin-video-downloader) and its [raw README](https://raw.githubusercontent.com/chemny/douyin-video-downloader/main/README.md)
- [OpenAgentSkill blog](https://www.openagentskill.com/blog)
- [Video Link Downloader: Archive Douyin Clips Before Transcribing](https://www.openagentskill.com/blog/video-link-downloader-douyin-archive-workflow)
- [Collect Douyin Competitive Evidence with MediaCrawler](https://www.openagentskill.com/blog/introducing-tsingyuai-media-crawler-douyin)
- [Apify: burbn/douyin-video-downloader](https://apify.com/burbn/douyin-video-downloader)
- [Apify: easyapi/douyin-video-downloader](https://apify.com/easyapi/douyin-video-downloader)
- [Apify: apple_yang/douyin-video-audio-downloader](https://apify.com/apple_yang/douyin-video-audio-downloader)
- [Apify: zen-studio/douyin-video-scraper](https://apify.com/zen-studio/douyin-video-scraper)
- [Apify: benthepythondev/douyin-video-scraper](https://apify.com/benthepythondev/douyin-video-scraper)
- [Douyin Video & Downloader Ops Pack on Gumroad](https://benthepythondev.gumroad.com/l/uandnc)
- [Agency client KPI review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/vqblwh)
- [APEC Jobs Ops Pack on Gumroad](https://benthepythondev.gumroad.com/l/schtlh)
- [Arbeitsagentur job export review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/zepsx)
- [B2B enrichment coverage review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/rdpjif)
- [Recruiting and ATS sourcing review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/ncfbzg)
- [Douyin Video & Downloader Ops Pack landing page](https://benthepythondev00.github.io/packs/douyin-video-downloader-ops-pack/)
- [Douyin Video & Downloader Ops Pack setup guide](https://benthepythondev00.github.io/packs/douyin-video-downloader-ops-pack/guide/)

Checked and not cited: the n8nworkflows.xyz mirror at https://n8nworkflows.xyz/workflows/get-douyin-user-published-videos-and-first-video-details-with-justoneapi-15882 returned HTTP 403 to a scripted request on 2026-12-24, so no claim in this guide depends on it.

Trademarks belong to their owners. n8n is the workflow platform; Douyin is a ByteDance product; Apify, JustOneAPI, OpenAgentSkill, GitHub and the listed repositories are operated by their respective owners. This guide is not affiliated with or endorsed by them. The community templates and repositories are published by their listed creators under their own terms. Their names and facts are cited for comparison only.

License: MIT for the code and documents in this repository. See [LICENSE](LICENSE).
