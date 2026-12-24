# Listing research: Diff Threads post CSV snapshots with author redaction (n8n.io workflow library)

Date: 2026-12-24
Store: n8n.io workflow library
Source product: Threads User Posts Ops Pack ($59 one-time on Gumroad, `factory_bundles:threads-user-posts-ops-pack`)

## Search terms

Counts read from `GET https://api.n8n.io/api/templates/search?search=<term>&rows=20` on 2026-12-24; our staged template is not listed yet, so every rank before is not found.

- meta threads: rank before: not found of 1
- threads posts: rank before: not found of 15
- threads notion: rank before: not found of 1
- threads apify: rank before: not found of 5
- threads user posts: rank before: not found of 41
- threads csv: rank before: not found of 41

## Rivals

Opened the live pages on 2026-12-24 (all HTTP 200).

- [Automatically import your Meta Threads posts into Notion](https://n8n.io/workflows/2802-automatically-import-your-meta-threads-posts-into-notion/): "This workflow uses the Meta Threads API to automatically retrieve your posts and import them into a Notion database."; free ($0); leads with pulling live posts via a long-lived Meta Threads Developer access token and storing author usernames in Notion; 2,970 views.
- [Generate trending X, Facebook, and Threads posts with Apify, Gemini, and Buffer](https://n8n.io/workflows/14961-generate-trending-x-facebook-and-threads-posts-with-apify-gemini-and-buffer/): "This workflow automatically discovers trending topics, generates engaging social media content using AI, and publishes posts to X (Twitter) and Facebook via Buffer."; free ($0); leads with AI trend publishing; requires Google Gemini API key, Apify API key and Buffer API access token; 281 views.
- [Find hiring posts on Threads with Apify, AI filtering, and Telegram alerts](https://n8n.io/workflows/9004-find-hiring-posts-on-threads-with-apify-ai-filtering-and-telegram-alerts/): "Automatically scrape Meta Threads for posts hiring specific roles (e.g. automation engineers, video editors, graphic designers), filter true hiring intent, deduplicate, and send alerts."; free ($0); leads with live Threads scraping via Apify, AI filtering, Google Sheets and Telegram alerts; 245 views.
- [Publish AI social posts from Telegram to LinkedIn, Instagram, Facebook and Threads with OpenAI and Blotato](https://n8n.io/workflows/17057-publish-ai-social-posts-from-telegram-to-linkedin-instagram-facebook-and-threads-with-openai-and-blotato/): "This workflow listens for a Telegram message or voice note, uses OpenAI to turn it into a cross-platform social caption and matching AI image, publishes the post via Blotato to LinkedIn, Instagram, Facebook, and Threads, then sends a confirmation back to Telegram."; free ($0); requires Telegram bot token, OpenAI API key and Blotato community node + API credential; 204 views.

## Applied

- Title: `Diff Threads post CSV snapshots with author redaction` (53 characters).
- Headline: `Social-ops, brand-safety, compliance and research teams that export dated CSV snapshots of Meta Threads posts and need a clean change log of new and edited posts with author handles stripped out before sharing reports internally.`
- Description: structured markdown with Who it is for, How it works, Setup and Requirements and limits. Setup states zero credentials, the five-column CSV header (`post_id,author_handle,edit_timestamp,text_version,snapshot_date`), `eventFilter` default `any`, `minDuplicatesSuppressed` default `0`, `postIdPrefix` default empty and `includeUnchanged` default `false`. How it works names the exact default 8-row sample outputs (`POST-101` edited with 1 duplicate suppressed, `POST-102` new, `POST-104` edited, `POST-103` unchanged excluded), same-day conflict rejection and strict `author_handle` redaction. No external links or checkout promotion appear in the workflow, sticky notes or description (n8n Self-Serve Terms forbid advertising or promotion for another company or site in published templates).
- Why: the four highest-viewed Meta Threads rivals on n8n.io all require external credentials (Meta Threads Developer access token + Notion in #2802, Apify + Gemini + Buffer in #14961, Apify + AI + Sheets + Telegram in #9004, Telegram + OpenAI + Blotato community node in #17057), and n8n community users explicitly report getting stuck in Meta Threads API docs and hitting 500 errors. None of the rivals diff offline CSV post snapshots, suppress same-day duplicate rows with a count, reject conflicting same-day versions or strip `author_handle` for privacy-safe internal reporting. Our free template runs on built-in n8n nodes with zero credentials and serves as the free organic entry point to the $59 Threads User Posts Ops Pack.

## Feature baseline

Read on the rivals' live pages on 2026-12-24.

- Importable n8n workflow JSON: baseline (4 of 4 rivals); ours: yes, staged `products/threads-user-posts-ops-pack/n8n/workflow.json`, validated by `tests/test_threads_user_posts_n8n_crosslist.py`.
- Runs on built-in nodes without credentials, Meta API tokens or community nodes: differentiator (0 of 4 rivals; #2802 needs Meta Threads API token + Notion, #14961 needs Apify + Gemini + Buffer, #9004 needs Apify + AI + Sheets + Telegram, #17057 needs Telegram + OpenAI + Blotato community node); ours: yes, tested with zero credential fields and zero external URLs.
- Live Meta Threads API calls, scraping or publishing: baseline (4 of 4 rivals); ours: missing deliberately (offline CSV snapshots only, no scraping, no Meta developer app setup, no paid API keys).
- CSV row validation (required columns, ISO 8601 edit timestamps, `YYYY-MM-DD` snapshot dates, quoted fields): differentiator (0 of 4 rivals); ours: yes, tested for missing columns, bad timestamps, bad snapshot dates, empty values and unclosed quotes.
- Dated-snapshot diff (`new_post` vs `edited_post`) with same-day duplicate suppression (`duplicates_suppressed`): differentiator (0 of 4 rivals; #9004 deduplicates scraped hiring alerts but does not diff post text versions across dated CSV snapshots); ours: yes, tested on the 8-row default sample (3 outputs) and the exact V2 pack's 400-row fixture (299 outputs: 199 `new_post`, 100 `edited_post`, 1 duplicate suppressed).
- Strict author redaction (`author_handle` omitted, `author_redacted: true` on every output item): differentiator (0 of 4 rivals; #2802 explicitly stores post author usernames); ours: yes, tested across every emitted item.
- Conflict stop for differing versions of the same `post_id` on one `snapshot_date`: differentiator (0 of 4 rivals); ours: yes, tested error path.
- Review filters (`eventFilter`, `minDuplicatesSuppressed`, `postIdPrefix`, `includeUnchanged`): differentiator (0 of 4 rivals); ours: yes, each filter tested by `tests/test_threads_user_posts_n8n_crosslist.py`.
- External storage or notification step (Notion, Sheets, Telegram, Buffer): baseline (4 of 4 rivals); ours: missing (returns redacted items; Setup explains how to replace **Report settings** or connect a destination node).
- Paid-pack extras (400-row synthetic CSV, verified expected output JSON, ROI calculator, Notion blueprint, playbook): differentiator (0 of 4 n8n rivals ship these); ours: yes in the source $59 Gumroad pack, not bundled into the free n8n template.

## AI search (GEO/AEO)

- What does this n8n workflow do?: answered by the title and first paragraph of `description.md`: parses dated CSV snapshots of Meta Threads posts, suppresses same-day duplicate rows, compares the two latest dates for new and edited posts, and redacts `author_handle` from every output item.
- Does this workflow need a Meta Threads API token, Apify key or Notion account?: answered by Setup and the overview sticky note: no credentials, Meta Developer tokens or external services are required.
- What CSV columns and filter settings does it accept?: answered by Setup: header `post_id,author_handle,edit_timestamp,text_version,snapshot_date` (`author_handle` is optional and always redacted), with `eventFilter` (`any`, `new_post`, `edited_post`), `minDuplicatesSuppressed`, `postIdPrefix` and `includeUnchanged`.
- How does it handle duplicate rows or conflicting same-day edits?: answered by How it works and Requirements and limits: identical same-day rows are collapsed into `duplicates_suppressed`, while conflicting versions for the same `post_id` on one date stop the run with an explicit error.
- How much does it cost?: answered by `listing.json` (`priceUsd: 0`, free n8n.io template); the optional $59 Threads User Posts Ops Pack on Gumroad is separate and is not promoted inside the n8n template.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
