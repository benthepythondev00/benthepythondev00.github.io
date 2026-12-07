# RailWatch API reference

RailWatch watches a page, a rental search, a Best Buy SKU, a job board or a stock ticker on a schedule, compares the result field by field, and delivers what changed to email, Slack, Discord, Telegram or a signed JSON webhook.

This is the reference for the HTTP API at `https://alerts.listingrail.com`. The product pages are at [alerts.listingrail.com](https://alerts.listingrail.com), and the free tier gives you one watch checked every six hours.

Three endpoints, no API key:

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/v1/verticals` | The four monitor types, with their fields, change types and filter defaults. Public. |
| `POST` | `/v1/watches` | Create a watch and the account it belongs to. Returns a session token. |
| `POST` | `/v1/watches/{watch_id}/toggle` | Pause or re-activate a watch. |

Everything is JSON in and JSON out. Every failure returns `{"detail": "..."}` with a message that names the rule that failed.

## Quickstart

Read the verticals. This call needs no credential and returns real rows:

```bash
curl -s https://alerts.listingrail.com/v1/verticals
```

```json
{
  "verticals": [
    {
      "slug": "real-estate-rent-drops",
      "path": "/monitors/real-estate-rent-drops/",
      "short_name": "Real Estate Rent & Price Drops",
      "source_actor": "zumper-rental-scraper",
      "tracked_fields": ["price_min", "price_max", "beds_min", "beds_max", "baths_min", "date_available", "url"],
      "event_labels": {
        "new_listing": "New Listing",
        "price_drop": "Rent Drop",
        "price_increase": "Rent Increase",
        "details_changed": "Availability / Terms Updated"
      },
      "query_placeholder": "https://www.zumper.com/apartments-for-rent/austin-tx/2-beds",
      "default_filters": { "min_drop_pct": 5, "max_price": 3200, "event_types": ["new_listing", "price_drop"] }
    }
  ]
}
```

Create a watch. This creates a free account for the email and returns the token you reuse for every later call on it:

```bash
curl -s -X POST https://alerts.listingrail.com/v1/watches \
  -H 'Content-Type: application/json' \
  -d '{
    "email": "you@example.com",
    "vertical_slug": "real-estate-rent-drops",
    "query": "austin-tx 2br under 2000",
    "channel": "email",
    "filters": { "event_types": ["new_listing", "price_drop"], "min_drop_pct": 8, "max_price": 2000 }
  }'
```

```json
{
  "ok": true,
  "watchId": "wat_2f1c9b4e7a",
  "sharedQueryId": "sq_9d3c71",
  "sharedSubscribers": 1,
  "plan": "free",
  "dashboardPath": "/app?token=tok_8a1d",
  "dashboardUrl": "https://alerts.listingrail.com/app?token=tok_8a1d",
  "sessionToken": "tok_8a1d"
}
```

Same thing in Python:

```python
import httpx

BASE = "https://alerts.listingrail.com"

verticals = httpx.get(f"{BASE}/v1/verticals", timeout=20).json()["verticals"]
slug = verticals[0]["slug"]

created = httpx.post(
    f"{BASE}/v1/watches",
    json={
        "email": "you@example.com",
        "vertical_slug": slug,
        "query": "austin-tx 2br under 2000",
        "channel": "email",
        "interval_minutes": 360,
        "filters": {"event_types": ["new_listing", "price_drop"], "min_drop_pct": 8},
    },
    timeout=20,
)
created.raise_for_status()
watch = created.json()
token = watch["sessionToken"]          # the credential for this account
print(watch["watchId"], watch["dashboardUrl"])

paused = httpx.post(
    f"{BASE}/v1/watches/{watch['watchId']}/toggle",
    json={"session_token": token},
    timeout=20,
).json()
print("active after toggle:", paused["active"])
```

Node, with the webhook channel:

```js
const BASE = "https://alerts.listingrail.com";

const res = await fetch(`${BASE}/v1/watches`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    email: "you@example.com",
    vertical_slug: "best-buy-open-box-drops",
    query: "https://www.bestbuy.com/site/searchpage.jsp?st=open+box+laptop",
    channel: "webhook",
    channel_target: "https://hooks.example.com/railwatch",
    channel_secret: "a-32-character-secret-from-your-app",
    interval_minutes: 15,
    filters: { event_types: ["open_box_arrival", "price_drop"], min_drop_pct: 10 },
  }),
});

if (!res.ok) throw new Error((await res.json()).detail);
const { watchId, sessionToken, channelSecret } = await res.json();
console.log(watchId, Boolean(sessionToken), Boolean(channelSecret));
```

## Authentication

There is no API key and no header to set.

`GET /v1/verticals` is public. `POST /v1/watches` is how an account comes into existence: pass `email`, and if no account exists for it the API creates a free one and returns `sessionToken`. Send that token as `session_token` in the body of later calls. To add a second watch to an account you already have, send `email` plus `session_token` together.

Treat `sessionToken` like a password. It is in the dashboard URL, so anyone holding it can change that account's watches.

Plan limits are enforced by the account's plan, not by a key:

| Plan | Price | Active watches | Fastest check | Channels |
| --- | --- | --- | --- | --- |
| Free Trial | $0 | 1 | 360 minutes | Email |
| Starter | $19/mo, $182/yr | 5 | 60 minutes | Email, Slack, Discord, Telegram |
| Pro | $49/mo, $470/yr | 25 | 15 minutes | All, plus signed webhooks, no footer branding |
| Agency | $149/mo, $1,430/yr | 150 | 5 minutes | All, white-label |

## GET /v1/verticals

Returns one object per live monitor type. Use its `slug` as `vertical_slug` when creating a watch.

Each object carries:

- `slug`, `path`, `short_name`, `category`, `badge`, and the page `title` and `meta_description` of the public monitor page.
- `source_actor`, `actor_id`, `secondary_actors`: the Apify actors that read the source site.
- `identity_fields`: the fields that say two checks found the same record.
- `tracked_fields`: every field compared between checks.
- `price_field`, `secondary_price_field`, `title_field`, `url_field`, `availability_field`: which tracked field plays which role.
- `event_labels`: the change types this vertical can emit, keyed by the value that appears as `change_type`.
- `query_placeholder`, `query_help`, `sample_query`: what to put in `query`, and a readable example of it.
- `default_filters`: the filter set the public monitor page starts with.
- `use_cases`: who watches this, in plain sentences.

The live list on 7 December 2026:

| Slug | Monitor | Reads | Change types |
| --- | --- | --- | --- |
| `real-estate-rent-drops` | Real Estate Rent & Price Drops | Zumper, Redfin, PadMapper, Craigslist | `new_listing`, `price_drop`, `price_increase`, `details_changed` |
| `best-buy-open-box-drops` | Best Buy Open-Box & Price Drops | Best Buy | `new_listing`, `open_box_arrival`, `price_drop`, `price_increase`, `restock`, `details_changed` |
| `tech-hiring-stack-alerts` | Tech Hiring & Tech-Stack Alerts | Greenhouse, company sites | `new_listing`, `new_job`, `tech_added`, `tech_removed`, `details_changed` |
| `yahoo-finance-alerts` | Yahoo Finance Stock Signals & News | Yahoo Finance | `new_listing`, `price_drop`, `price_increase`, `analyst_update`, `news_alert`, `sentiment_shift`, `valuation_change`, `volume_spike`, `details_changed` |

Each object also carries `sample_diffs`, `sample_metrics` and `faqs` for its public monitor page. They are presentational and not needed to create a watch.

## POST /v1/watches

Creates the watch, and the account if the email is new.

### Body

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `vertical_slug` | string | yes | A `slug` from `GET /v1/verticals`. |
| `query` | string | yes | A search URL, a city with filters, a SKU, a domain or a ticker, depending on the vertical. |
| `email` | string | when `session_token` does not match | Lowercased. Creates a free account when none exists. |
| `session_token` | string | no | Add the watch to an existing account. |
| `channel` | string | no | `email` (default), `slack`, `discord`, `telegram`, `webhook`. Plan-gated. |
| `channel_target` | string | no | Email address, Slack or Discord webhook URL, `bot_token:chat_id`, or your HTTPS endpoint. Defaults to the account email for `channel=email`. |
| `channel_secret` | string | no | Webhook signing secret, 16 to 256 printable characters with no spaces. Generated and returned once if omitted. Ignored for other channels. |
| `interval_minutes` | integer | no | Default 360. Clamped up to the plan minimum. |
| `name` | string | no | Defaults to the vertical name and the first 55 characters of the query. |
| `filters` | object | no | See the filter table below. |
| `remove_branding` | boolean | no | Pro and Agency only. |
| `ref_code` | string | no | `^[a-z0-9][a-z0-9-]{2,31}$`. An invalid code is dropped, not rejected. |
| `utm_source`, `utm_medium`, `utm_campaign`, `landing_path` | string | no | Stored with the account for attribution. |

### Validation order

The API checks in this order and returns the first failure, so an empty body reports the vertical, not the email:

1. `channel_secret` shape, for `channel=webhook` only: `400 channel_secret must be 16 to 256 characters with no spaces.`
2. `interval_minutes` parses as an integer greater than zero: `400 interval_minutes must be a positive integer.`
3. `vertical_slug` exists: `400 Unknown vertical '<value>'`
4. `query` is not empty: `400 Please enter a target URL, city, SKU, or domain to monitor.`
5. Account: an existing `session_token`, or a valid `email`: `400 Please enter a valid email address.`
6. `channel_target` is present after defaulting: `400 Please provide a destination target for channel '<channel>'.`
7. Plan: active watches, channel, check interval and branding. A failure here is `402` and writes nothing.

### Response 201

| Field | Notes |
| --- | --- |
| `ok` | `true`. |
| `watchId` | Use it in the toggle path. |
| `sharedQueryId` | The upstream fetch this watch shares with other subscribers. |
| `sharedSubscribers` | How many watches now share that fetch, this one included. |
| `plan` | The account plan. |
| `dashboardPath`, `dashboardUrl` | Where the owner manages the watch. The URL carries the token. |
| `sessionToken` | Credential for this account. |
| `channelSecret` | Present once, `channel=webhook` only. Store it; it is not returned again. |

### Filters

Filters run per subscriber on every change found for the shared query. Every key is independent, and an absent key does not filter.

| Key | Type | Effect |
| --- | --- | --- |
| `event_types` | array of change types | Keep only these. Absent or empty means every type the vertical emits. |
| `min_drop_pct` | number | `price_drop` only: keep when the drop is at least this percent. A drop with no measurable delta is filtered out. |
| `max_price` | number | Keep when `current_price` is at or below this. A change with no price is kept. |
| `only_open_box` | boolean | Drop changes with no open-box condition. |
| `keywords` | string (comma separated) or array | Keep when any keyword appears in the title, the summary, or the added or removed tech list. Case-insensitive. |

Because one query is fetched once for every subscriber, a change that fails your filters costs you nothing except the parse. That is why a narrow filter set is cheap.

## POST /v1/watches/{watch_id}/toggle

Flips `active`. Re-activating re-checks the plan, so a watch on a downgraded plan returns `402` instead of resuming.

```bash
curl -s -X POST https://alerts.listingrail.com/v1/watches/wat_2f1c9b4e7a/toggle \
  -H 'Content-Type: application/json' \
  -d '{"session_token":"tok_8a1d"}'
```

```json
{ "ok": true, "watchId": "wat_2f1c9b4e7a", "active": false }
```

`401` is never returned. A watch that does not belong to the token is `404 Watch not found`, which is the same answer for a watch that does not exist.

## Webhook deliveries

A `channel=webhook` watch sends one HTTP POST per check that found changes, to your `channel_target`, with every change in that check in one body.

Headers:

| Header | Value |
| --- | --- |
| `Content-Type` | `application/json` |
| `X-RailWatch-Delivery-Id` | `dlv_...`, the delivery row |
| `X-RailWatch-Signature` | `sha256=<hex>`, HMAC-SHA256 of the exact request body, keyed with `channelSecret` |

Body:

```json
{
  "delivery_id": "dlv_5b2e91",
  "watch_id": "wat_2f1c9b4e7a",
  "watch_name": "Best Buy Open-Box, laptop",
  "vertical": "best-buy-open-box-drops",
  "event_count": 1,
  "events": [
    {
      "id": "evt_71c4",
      "identity": "sku:6501234",
      "change_type": "price_drop",
      "title": "HP Envy x360 14 (Open-Box Excellent)",
      "summary": "Price drop of $120.00 (18.2%) to $539.99",
      "url": "https://www.bestbuy.com/site/hp-envy-x360-14/6501234.p",
      "previous_price": 659.99,
      "current_price": 539.99,
      "delta_amount": -120.0,
      "delta_pct": -18.2,
      "added": [],
      "removed": [],
      "detected_at": "2026-12-07T15:10:04Z"
    }
  ]
}
```

`attribution` is present on plans that keep the RailWatch footer line.

Any 2xx marks the delivery sent. A non-2xx response or a timeout marks it failed and records the error. There is no automatic retry, so an endpoint that is down for a check misses that check.

### Verify the signature in Python

```python
import hashlib
import hmac

def valid(secret: str, raw_body: bytes, signature_header: str) -> bool:
    expected = "sha256=" + hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature_header or "")

# Flask: verify the raw bytes, before the JSON parser touches them
@app.post("/railwatch")
def receive():
    raw = request.get_data()
    if not valid(SECRET, raw, request.headers.get("X-RailWatch-Signature", "")):
        return "", 401
    envelope = json.loads(raw)
    ...
    return "", 204
```

### Verify the signature in Node

```js
import crypto from "node:crypto";

function valid(secret, rawBody, header) {
  const expected = "sha256=" + crypto.createHmac("sha256", secret).update(rawBody).digest("hex");
  const a = Buffer.from(expected);
  const b = Buffer.from(header || "");
  return a.length === b.length && crypto.timingSafeEqual(a, b);
}

// Express: keep the body as a Buffer for this route
app.post("/railwatch", express.raw({ type: "application/json" }), (req, res) => {
  if (!valid(process.env.RAILWATCH_SECRET, req.body, req.get("X-RailWatch-Signature"))) {
    return res.sendStatus(401);
  }
  const envelope = JSON.parse(req.body.toString("utf8"));
  res.sendStatus(204);
});
```

Two things go wrong most often: parsing the JSON before hashing (the bytes must be the bytes that arrived), and comparing with `==` instead of a constant-time compare.

## Change types

Fourteen change types exist across the four verticals. Which ones a vertical emits is in its `event_labels`.

| Type | Meaning | Fields it sets |
| --- | --- | --- |
| `new_listing` | A record that was not in the previous check | `title`, `current_price`, `url` |
| `price_drop` | Price fell, by any amount | `previous_price`, `current_price`, `delta_amount`, `delta_pct` |
| `price_increase` | Price rose | same as `price_drop`, positive delta |
| `details_changed` | A tracked field other than price changed | `added`, `removed` |
| `open_box_arrival` | A Best Buy open-box unit appeared | `title`, `current_price`, `url` |
| `restock` | A previously unavailable item is available | `title`, `url` |
| `new_job` | A new posting on a watched board | `title`, `url` |
| `tech_added` | A new entry in a site's tech stack | `added` |
| `tech_removed` | A tech stack entry disappeared | `removed` |
| `analyst_update` | An analyst rating or price target moved | `summary` |
| `news_alert` | A new item in the ticker's news feed | `title`, `url` |
| `sentiment_shift` | Sentiment score crossed the change threshold | `previous_price`, `current_price` (scores) |
| `valuation_change` | A valuation measure such as P/E moved | `previous_price`, `current_price` |
| `volume_spike` | Trading volume rose sharply against its baseline | `delta_pct` |

## Errors

| Status | When | `detail` example |
| --- | --- | --- |
| `400` | A body field fails validation | `Unknown vertical 'nope'` |
| `402` | The plan does not allow the watch or the channel | `Channel 'webhook' requires Pro ($49/mo) or higher.` |
| `404` | Toggle with a watch id that is not on that token | `Watch not found` |
| `422` | The request body is not valid JSON | Framework validation error, not a RailWatch message |

`402` messages already name the plan that unlocks the request, so an integration can show the message as is.

## Rate limits and cost

There is no per-IP rate limit on these endpoints. The cost model is the check schedule: one upstream fetch per shared query per interval, shared by every watch on it. A watch on `austin-tx 2br under 2000` and a second watch on the same query poll together, and `sharedSubscribers` on the response tells you how many that is.

Creating many watches on the same query does not multiply the fetch count. Creating many watches on different queries multiplies it by the interval, which is what the plan's watch count and minimum interval bound.

## FAQ

**Do I need an API key?** No. `GET /v1/verticals` is public, and `POST /v1/watches` returns the `sessionToken` that identifies the account it just created. Send it as `session_token` afterwards.

**Why did creating a watch return 402 and no watch?** The plan limit was hit before the watch was written: active watches, channel, check interval or branding. The `detail` names which. `GET` the dashboard URL from a previous create to see the plan and the active count.

**Can I get the webhook secret again?** No. It is returned once, on the create response, and used to sign each delivery. There is no endpoint that reads it back. If it is lost, pause that watch and create a replacement with a new `channel_secret`.

**Does a failed delivery retry?** No. The delivery is marked failed with the error and the next check sends its own body. Alert on a gap in `delivery_id` values if your endpoint must not miss a check.

**What identifies the same record across checks?** The vertical's `identity_fields`, returned in `identity` on each event. For rentals that is `listing_id` and `url`; for Best Buy it is the SKU.

## Related

- Product and monitor pages: [alerts.listingrail.com](https://alerts.listingrail.com)
- OpenAPI 3.1 description of this API: [openapi-3.1.json](./openapi-3.1.json)
- Machine-readable summary for agents: [llms.txt](./llms.txt)
- Built by [Listingrail](https://listingrail.com/). This reference documents the live API as served on 7 December 2026.
