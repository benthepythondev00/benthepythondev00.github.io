# Apify Actors as agent skills

12 skills, one per production Apify Actor from benthepythondev. Each skill carries the
Actor's current input schema, its own example input, the output fields its README documents and
its price, read from the Apify API when the catalog was built.

## Install

```bash
npx skills add benthepythondev00/benthepythondev00.github.io          # from the GitHub repository
npx skills add benthepythondev00.github.io   # from the discovery index on the site
```

## Skills

### apify-remote-jobs

Remote jobs API alternative: aggregate remote listings across 7 boards with verified worldwide vs US-only eligibility proof and new-job monitoring. JSON & CSV.

- Actor: https://apify.com/benthepythondev/remote-jobs-aggregator
- Price: $0.015 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-remote-jobs`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-remote-jobs/SKILL.md
- Use when: You need remote job rows you can actually apply to: each row is labelled worldwide, region-restricted or unclear, and the employer's own sentence is kept as evidence. Set eligibleFrom to the countries you can work from and restricted jobs fall away.
- Not for: on-site jobs, or exhaustive coverage of one national job board (arbeitsagentur-jobs-scraper for Germany, apec-jobs-scraper for French executive roles).

### apify-arbeitsagentur-jobs

Scrape Bundesagentur für Arbeit jobs with titles, employers, descriptions, locations, remote status, schedules and contacts. Export German jobs to JSON or CSV.

- Actor: https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper
- Price: $0.00005 per Actor start + $0.0012 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-arbeitsagentur-jobs`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-arbeitsagentur-jobs/SKILL.md
- Use when: You want German vacancies from Bundesagentur fuer Arbeit with employer, location, remote status, schedule, description and contact details, not a translated sample of them.
- Not for: non-German boards, or the aggregator view across countries (apify-remote-jobs).

### apify-favicon-extractor

Get favicons and logos from a list of domains in bulk: best icon size, apple-touch and manifest icons, PNG download, og:image. $2 per 1,000 sites.

- Actor: https://apify.com/benthepythondev/favicon-extractor
- Price: $0.00005 per Actor start + $0.001 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-favicon-extractor`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-favicon-extractor/SKILL.md
- Use when: You have a list of domains and need each site's best icon or logo at the largest size available, plus apple-touch, manifest icons and og:image, as a downloadable PNG.
- Not for: brand recognition or logo similarity search: a domain that publishes no icon returns no icon.

### apify-yahoo-finance

Yahoo Finance scraper and yfinance alternative: quotes, ratios, OHLCV history, financial statements, holders, news. One charge per ticker, no API key.

- Actor: https://apify.com/benthepythondev/yahoo-finance-scraper
- Price: $0.002 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-yahoo-finance`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-yahoo-finance/SKILL.md
- Use when: You are replacing yfinance or reading Yahoo Finance pages: quotes, ratios, OHLCV history, financial statements, holders and news, charged once per ticker.
- Not for: tick-level or intraday market data, or anything that needs an exchange feed.

### apify-best-buy-prices

Best Buy API alternative: export product prices, deals, open-box offers and SKUs, or schedule it to catch new deals and price drops automatically. JSON & CSV.

- Actor: https://apify.com/benthepythondev/bestbuy-scraper
- Price: $0.0025 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-best-buy-prices`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-best-buy-prices/SKILL.md
- Use when: You track Best Buy prices: product rows with price, deals, open-box offers and SKU, and a scheduled monitor that flags new deals and price drops.
- Not for: other retailers, or a general price comparison across stores.

### apify-google-maps-leads

Build local lead lists from Google Maps: name, phone, website, address and rating for any niche in any city. Emails from websites included. CSV or JSON.

- Actor: https://apify.com/benthepythondev/google-maps-business-scraper
- Price: $0.01 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-google-maps-leads`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-google-maps-leads/SKILL.md
- Use when: You are building a local lead list for a niche in a city and need name, phone, website, address, rating and the emails published on each business's own site.
- Not for: private owner data, or emails the business does not publish on its own site.

### apify-reddit-feed

Keep a subreddit feed after Reddit ends RSS on Nov 13, 2026. Scheduled runs return only new posts as RSS, JSON or CSV. $0.003 per post, no login.

- Actor: https://apify.com/benthepythondev/reddit-scraper
- Price: $0.001 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-reddit-feed`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-reddit-feed/SKILL.md
- Use when: You need a subreddit feed that survives the Reddit RSS shutdown: posts with full comment threads, and a scheduled mode that returns only posts it has not seen before.
- Not for: backfilling years of history before the Actor's archive window (reddit-archive-scraper reads dated archive pages instead).

### apify-cars-com

Scrape Cars.com listings: price, mileage, VIN, specs, CARFAX, dealer info, photos, deal ratings & flip scores. Search by ZIP or URL. Export JSON/CSV/Excel.

- Actor: https://apify.com/benthepythondev/cars-com-scraper
- Price: $0.0025 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-cars-com`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-cars-com/SKILL.md
- Use when: You need Cars.com listings with price, mileage, VIN, specs, CARFAX, dealer details, deal ratings and flip scores, searched by ZIP or by a search URL.
- Not for: other car marketplaces, or dealer inventory that is not published on Cars.com.

### apify-zumper-rentals

Export Zumper apartment and house rentals for any US city. Schedule it to catch new listings and rent changes with the previous price. JSON, CSV, API.

- Actor: https://apify.com/benthepythondev/zumper-rental-scraper
- Price: $0.015 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-zumper-rentals`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-zumper-rentals/SKILL.md
- Use when: You export Zumper rentals for a US city, or schedule it so new listings and rent changes arrive with the previous price attached.
- Not for: rental portals outside Zumper's US coverage.

### apify-tiktok-profiles

Export public TikTok profiles to CSV or JSON: exact followers, likes, bios, business category and the latest videos with play counts. No login needed.

- Actor: https://apify.com/benthepythondev/tiktok-profile-scraper
- Price: $0.0015 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-tiktok-profiles`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-tiktok-profiles/SKILL.md
- Use when: You export public TikTok profiles with exact follower and like counts, bios, business category and the latest videos with play counts, without a login.
- Not for: private accounts, direct messages, or video downloads (instagram-video-downloader covers Instagram video only).

### apify-coingecko-market-data

Scrape CoinGecko crypto data: live prices, market caps, historical charts, trending coins & categories. Bitcoin, Ethereum & more. No API key. Export JSON/CSV.

- Actor: https://apify.com/benthepythondev/crypto-intelligence
- Price: $0.001 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-coingecko-market-data`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-coingecko-market-data/SKILL.md
- Use when: You need CoinGecko market data without an API key: live prices, market caps, historical charts, trending coins and categories.
- Not for: order books, exchange trading or anything that needs millisecond prices.

### apify-tech-stack-detector

Find a website's email provider and connected SaaS tools from DNS, plus its CMS, frameworks, analytics, payments and CDN. Bulk URLs, JSON, CSV and API.

- Actor: https://apify.com/benthepythondev/tech-stack-detector
- Price: $0.0025 per dataset row
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-tech-stack-detector`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-tech-stack-detector/SKILL.md
- Use when: You are qualifying a list of domains and need the email provider and SaaS tools read from DNS, plus CMS, frameworks, analytics, payments and CDN from the pages.
- Not for: proving what a site loads at runtime in a logged-in session; the DNS and page markers are the evidence.

New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged).
