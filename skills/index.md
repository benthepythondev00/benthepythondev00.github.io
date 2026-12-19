# Apify Actors as agent skills

24 skills, one per production Apify Actor from benthepythondev. Each skill carries the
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
- Price: $0.0045 per result + $0.005 per Actor start + $0.003 salary extracted
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-remote-jobs`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-remote-jobs/SKILL.md
- Use when: You need remote job rows you can actually apply to: each row is labelled worldwide, region-restricted or unclear, and the employer's own sentence is kept as evidence. Set eligibleFrom to the countries you can work from and restricted jobs fall away.
- Not for: on-site jobs, or exhaustive coverage of one national job board (arbeitsagentur-jobs-scraper for Germany, apec-jobs-scraper for French executive roles).

### apify-yahoo-finance

Yahoo Finance scraper and yfinance alternative: quotes, ratios, OHLCV history, financial statements, holders, news. One charge per ticker, no API key.

- Actor: https://apify.com/benthepythondev/yahoo-finance-scraper
- Price: $0.00375 per result + $0.005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-yahoo-finance`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-yahoo-finance/SKILL.md
- Use when: You are replacing yfinance or reading Yahoo Finance pages: quotes, ratios, OHLCV history, financial statements, holders and news, charged once per ticker.
- Not for: tick-level or intraday market data, or anything that needs an exchange feed.

### apify-arbeitsagentur-jobs

Scrape Bundesagentur für Arbeit jobs with titles, employers, descriptions, locations, remote status, schedules and contacts. Export German jobs to JSON or CSV.

- Actor: https://apify.com/benthepythondev/arbeitsagentur-jobs-scraper
- Price: $0.005 per Actor start + $0.0035 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-arbeitsagentur-jobs`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-arbeitsagentur-jobs/SKILL.md
- Use when: You want German vacancies from Bundesagentur fuer Arbeit with employer, location, remote status, schedule, description and contact details, not a translated sample of them.
- Not for: non-German boards, or the aggregator view across countries (apify-remote-jobs).

### apify-best-buy-prices

Best Buy API alternative: export product prices, deals, open-box offers and SKUs, or schedule it to catch new deals and price drops automatically. JSON & CSV.

- Actor: https://apify.com/benthepythondev/bestbuy-scraper
- Price: $0.004 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-best-buy-prices`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-best-buy-prices/SKILL.md
- Use when: You track Best Buy prices: product rows with price, deals, open-box offers and SKU, and a scheduled monitor that flags new deals and price drops.
- Not for: other retailers, or a general price comparison across stores.

### apify-favicon-extractor

Get favicons and logos from a list of domains in bulk: best icon size, apple-touch and manifest icons, PNG download, og:image. $2 per 1,000 sites.

- Actor: https://apify.com/benthepythondev/favicon-extractor
- Price: $0.005 per Actor start + $0.0018 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-favicon-extractor`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-favicon-extractor/SKILL.md
- Use when: You have a list of domains and need each site's best icon or logo at the largest size available, plus apple-touch, manifest icons and og:image, as a downloadable PNG.
- Not for: brand recognition or logo similarity search: a domain that publishes no icon returns no icon.

### apify-x-profiles

Scrape X/Twitter profiles without login: bio, followers, following, posts count, verification and latest posts with likes and views. Export JSON/CSV.

- Actor: https://apify.com/benthepythondev/x-profile-scraper
- Price: $0.0004 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-x-profiles`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-x-profiles/SKILL.md
- Use when: You need X (Twitter) profiles without an account or API key: bio, followers, verification, join date, pictures and the latest posts a logged-out visitor sees with likes, reposts, replies and views.
- Not for: full post history, follower lists, search or replies to a post; this reads the profile record and the posts shown on the profile page.

### apify-casa-it

Scrape Casa.it Italy listings: price, rooms, surface, location, coordinates, agency name and phone. For sale or rent. Export to JSON, CSV or Excel.

- Actor: https://apify.com/benthepythondev/casa-it-scraper
- Price: $0.00005 per Actor start + $0.005 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-casa-it`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-casa-it/SKILL.md
- Use when: You need Italian property listings from Casa.it for sale or rent: price, surface, rooms, floor, full address, coordinates, energy class, photos and the listing agency's phone and office address.
- Not for: portals outside Italy, or listings that Casa.it does not publish; includeDetails opens each listing page for the agency contact and price per square metre.

### apify-facebook-profiles

Scrape public Facebook profiles & Pages with no login: exact followers, bio, verified badge, work, education, email, phone, links & latest post. JSON, CSV, MCP.

- Actor: https://apify.com/benthepythondev/facebook-profile-scraper
- Price: $0.00005 per Actor start + $0.004 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-facebook-profiles`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-facebook-profiles/SKILL.md
- Use when: You need what a logged-out visitor sees on public Facebook profiles and Pages: exact follower count, bio, verified badge, work, education, city, links, published email, phone, address and latest post date.
- Not for: private profiles, friends-only content, follower lists or posts; this reads the public profile card only.

### apify-google-maps-leads

Build local lead lists from Google Maps: name, phone, website, address and rating for any niche in any city. Emails from websites included. CSV or JSON.

- Actor: https://apify.com/benthepythondev/google-maps-business-scraper
- Price: $0.005 per Actor start + $0.004 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-google-maps-leads`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-google-maps-leads/SKILL.md
- Use when: You are building a local lead list for a niche in a city and need name, phone, website, address, rating and the emails published on each business's own site.
- Not for: private owner data, or emails the business does not publish on its own site.

### apify-cars-com

Scrape Cars.com listings: price, mileage, VIN, specs, CARFAX, dealer info, photos, deal ratings & flip scores. Search by ZIP or URL. Export JSON/CSV/Excel.

- Actor: https://apify.com/benthepythondev/cars-com-scraper
- Price: $0.0025 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-cars-com`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-cars-com/SKILL.md
- Use when: You need Cars.com listings with price, mileage, VIN, specs, CARFAX, dealer details, deal ratings and flip scores, searched by ZIP or by a search URL.
- Not for: other car marketplaces, or dealer inventory that is not published on Cars.com.

### apify-reddit-feed

Keep a subreddit feed after Reddit ends RSS on Nov 13, 2026. Scheduled runs return only new posts as RSS, JSON or CSV. $0.003 per post, no login.

- Actor: https://apify.com/benthepythondev/reddit-scraper
- Price: $0.003 per result + $0.005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-reddit-feed`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-reddit-feed/SKILL.md
- Use when: You need a subreddit feed that survives the Reddit RSS shutdown: posts with full comment threads, and a scheduled mode that returns only posts it has not seen before.
- Not for: backfilling years of history before the Actor's archive window (reddit-archive-scraper reads dated archive pages instead).

### apify-relocate-me-jobs

Scrape Relocate.me international tech jobs with title, company, country, city, relocation support signals, description and URL.

- Actor: https://apify.com/benthepythondev/relocate-me-jobs-scraper
- Price: $0.00005 per Actor start + $0.003 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-relocate-me-jobs`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-relocate-me-jobs/SKILL.md
- Use when: You want Relocate.me tech jobs that mention relocation support or visa sponsorship, with title, company, country, city, description and listing link, searched by keyword or a Relocate.me URL.
- Not for: general job boards or remote-only listings; Relocate.me carries a smaller set focused on international roles.

### apify-threads-user-posts

Export every public post of any Threads account: text, date, likes, replies, reposts, media and links. Replies and reposts tabs too. No login needed.

- Actor: https://apify.com/benthepythondev/threads-user-posts-scraper
- Price: $0.00005 per Actor start + $0.003 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-threads-user-posts`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-threads-user-posts/SKILL.md
- Use when: You need every public post, reply or repost of a Threads account back to its first, with text, dates, likes, replies, reposts, media and links; set postedAfter and postedBefore for a date window.
- Not for: private accounts, DMs or search across Threads; it reads the posts, replies and reposts tabs of the accounts you name.

### apify-expired-domains

Scrape ExpiredDomains.net listings with domain, backlinks, domain pop, archive age, drops, related domains and TLD status.

- Actor: https://apify.com/benthepythondev/expired-domains-scraper
- Price: $0.00005 per Actor start + $0.0025 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-expired-domains`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-expired-domains/SKILL.md
- Use when: You are sourcing expired or deleted domains from ExpiredDomains.net and need backlinks, domain pop, Archive.org age, drop date, WHOIS status and TLD flags, filtered by TLD, backlinks, age or name length before saving.
- Not for: live domain registration, appraisal or purchase flows; it reads the public listing tables and can open a domain's ExpiredDomains search page.

### apify-tiktok-profiles

Export public TikTok profiles to CSV or JSON: exact followers, likes, bios, business category and the latest videos with play counts. No login needed.

- Actor: https://apify.com/benthepythondev/tiktok-profile-scraper
- Price: $0.003 per result + $0.005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-tiktok-profiles`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-tiktok-profiles/SKILL.md
- Use when: You export public TikTok profiles with exact follower and like counts, bios, business category and the latest videos with play counts, without a login.
- Not for: private accounts, direct messages, or video downloads (instagram-video-downloader covers Instagram video only).

### apify-socialblade

Scrape SocialBlade stats for YouTube, TikTok, Instagram and Twitch: audience, grade, ranks, profile fields and 15-day history. Export JSON, CSV or Excel.

- Actor: https://apify.com/benthepythondev/socialblade-scraper
- Price: $0.00005 per Actor start + $0.003 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-socialblade`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-socialblade/SKILL.md
- Use when: You are vetting or benchmarking YouTube, TikTok, Instagram and Twitch creators and need SocialBlade grade, ranks, audience counts and up to 15 days of daily history, or the platform ranking list.
- Not for: private analytics or a creator's real-time view count; SocialBlade publishes the stats and history this returns.

### apify-zumper-rentals

Zumper rental scraper with built-in rent-drop monitor and scheduled rental data feed. Catch US apartment rent cuts with previous price as JSON, CSV, or API.

- Actor: https://apify.com/benthepythondev/zumper-rental-scraper
- Price: $0.015 per result + $0.00005 per Actor start + $0.01 contact phone
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-zumper-rentals`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-zumper-rentals/SKILL.md
- Use when: You export Zumper rentals for a US city, or schedule it so new listings and rent changes arrive with the previous price attached.
- Not for: rental portals outside Zumper's US coverage.

### apify-snapchat-stories

Snapchat API alternative: scrape active public Snapchat stories and highlights with media URLs, previews, timestamps and creator profiles. No login, fast HTTP.

- Actor: https://apify.com/benthepythondev/snapchat-stories-scraper
- Price: $0.00005 per Actor start + $0.002 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-snapchat-stories`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-snapchat-stories/SKILL.md
- Use when: You need the public Snapchat stories and saved highlights of creators as rows: media link, preview, type, timestamp, location and creator profile, with active stories kept separate from curated highlights.
- Not for: friends-only Snaps, private accounts, messages or a complete historical archive; it reads only what anonymous public profile pages expose.

### apify-coingecko-market-data

Scrape CoinGecko crypto data: live prices, market caps, historical charts, trending coins & categories. Bitcoin, Ethereum & more. No API key. Export JSON/CSV.

- Actor: https://apify.com/benthepythondev/crypto-intelligence
- Price: $0.001 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-coingecko-market-data`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-coingecko-market-data/SKILL.md
- Use when: You need CoinGecko market data without an API key: live prices, market caps, historical charts, trending coins and categories.
- Not for: order books, exchange trading or anything that needs millisecond prices.

### apify-tech-stack-detector

Find a website's email provider and connected SaaS tools from DNS, plus its CMS, frameworks, analytics, payments and CDN. Bulk URLs, JSON, CSV and API.

- Actor: https://apify.com/benthepythondev/tech-stack-detector
- Price: $0.002875 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-tech-stack-detector`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-tech-stack-detector/SKILL.md
- Use when: You are qualifying a list of domains and need the email provider and SaaS tools read from DNS, plus CMS, frameworks, analytics, payments and CDN from the pages.
- Not for: proving what a site loads at runtime in a logged-in session; the DNS and page markers are the evidence.

### apify-stock-sentiment

Track trending stocks and crypto on Reddit and WallStreetBets. Get mentions, upvotes, 24-hour momentum, and bullish or bearish signals. Export JSON or CSV.

- Actor: https://apify.com/benthepythondev/stock-sentiment-intelligence
- Price: $0.004 per result + $0.005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-stock-sentiment`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-stock-sentiment/SKILL.md
- Use when: You want to see which stocks or crypto tickers Reddit is talking about now: mentions and upvotes in 24 hours, rank change, mention growth and a BULLISH, BEARISH or NEUTRAL signal from WallStreetBets, r/stocks and r/investing.
- Not for: price quotes, order books or trading signals by themselves; the sentiment comes from Reddit mentions and may lag the market.

### apify-craigslist-real-estate

Extract Craigslist FSBO homes and rentals with monitor mode (new & price drops), neighborhood rent-vs-median benchmarks, scam flags, photos and lead scores.

- Actor: https://apify.com/benthepythondev/craigslist-real-estate-scraper
- Price: $0.01 per result + $0.00005 per Actor start
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-craigslist-real-estate`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-craigslist-real-estate/SKILL.md
- Use when: You need Craigslist FSBO homes, apartments or rooms in a city with price, beds, baths, photos and owner contact flags, plus optional monitor mode that emits only new listings and price drops with neighborhood rent medians and a 0 to 100 lead score.
- Not for: rental portals other than Craigslist, or proving a listing is still live without a new run; monitor mode only tracks what the Actor has seen before.

### apify-instagram-highlights

Scrape Instagram story highlights from public profiles: titles, covers and every story with image and video URLs, link stickers and mentions. No login.

- Actor: https://apify.com/benthepythondev/instagram-highlights-scraper
- Price: $0.00005 per Actor start + $0.005 per result
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-instagram-highlights`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-instagram-highlights/SKILL.md
- Use when: You need the story highlights of public Instagram profiles: titles, covers, dates and every story inside with image, video, link stickers and mentions, without a login. Pass highlightUrls to read a specific highlight beyond the first ten shown on a profile.
- Not for: private accounts, unsaved active stories, or a profile's posts and followers.

### apify-tiktok-videos

Scrape TikTok profile videos by date range with views, likes, saves, sound and bio. Add comments and transcripts. No login. $1.50 per 1,000 videos.

- Actor: https://apify.com/benthepythondev/tiktok-scraper
- Price: $0.00005 per Actor start + $0.0015 video + $0.0003 comment
- Install: `npx skills add benthepythondev00/benthepythondev00.github.io --skill apify-tiktok-videos`
- SKILL.md: https://benthepythondev00.github.io/skills/apify-tiktok-videos/SKILL.md
- Use when: You need TikTok profile videos or single videos with exact dates, views, likes, shares, saves, sound and author bio, optionally with comments and transcripts, without a login or browser.
- Not for: hashtag, keyword or music search, related videos and follower lists; TikTok serves those to signed requests and this Actor reads profiles and single videos only.

New to Apify: https://apify.com/?fpr=qolupv (affiliate link; the price you pay is unchanged).
