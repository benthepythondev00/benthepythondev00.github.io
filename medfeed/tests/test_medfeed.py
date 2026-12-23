import csv
import hashlib
import hmac
import io
import json
import os
import sqlite3
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
TEMP = tempfile.TemporaryDirectory()
os.environ.update(MEDFEED_MODE="qa", MEDFEED_DATA=TEMP.name)
import app
import billing
import feed
import refresh
import worker


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.example = feed.sample_rows()[0]
        self.npi = self.example["npi"]
        self.profile = (
            self.npi,
            "KRISTEN",
            "HAWTHORNE",
            "",
            "AUSTIN",
            "TX",
            "Ophthalmology",
            "2023-03-07",
        )
        self.cms = dict(
            zip(refresh.COLUMNS, (self.npi, "Ophthalmology", "2525", "734", "212597.27"))
        )
        feed.index_flags(
            self.db,
            [
                {"NPI": "9999999999"},
                {
                    "NPI": "0000000000",
                    "FIRSTNAME": "Mary",
                    "LASTNAME": "O'Brien",
                    "BUSNAME": "",
                    "STATE": "UT",
                },
                {
                    "NPI": "",
                    "FIRSTNAME": "",
                    "LASTNAME": "",
                    "BUSNAME": "Group Inc.",
                    "STATE": "WA",
                },
            ],
            "2026-12-23",
        )

    def test_exact_and_possible_flags(self):
        self.assertIn("NPI match", feed.flag(self.db, "9999999999", ""))
        for key in [
            feed.identity("Mary", "OBrien", "", "UT"),
            feed.identity("", "", "Group Inc", "WA"),
        ]:
            self.assertIn("Possible", feed.flag(self.db, self.npi, key))
        self.assertIn(
            "No match", feed.flag(self.db, self.npi, feed.identity("Mary", "OBrien", "", "AZ"))
        )

    def test_provider_join_and_missing_value(self):
        self.assertEqual(self.example, feed.joined(self.db, self.profile, self.cms, "2026-12-23"))
        self.assertIsNone(feed.joined(self.db, self.profile, None, "2026-12-23")["services"])
        with self.assertRaises(ValueError):
            feed.joined(self.db, self.profile, {"Rndrng_NPI": "9999999999"}, "2026-12-23")

    def test_registry_status_and_invalid_payload(self):
        self.assertIsNone(feed.registry_record({"result_count": 0}, self.npi))
        with self.assertRaises(ValueError):
            feed.registry_record({"Errors": [{}]}, self.npi)
        self.assertIsNone(
            feed.registry_record(
                {"result_count": 1, "results": [{"number": self.npi, "basic": {"status": "D"}}]},
                self.npi,
            )
        )

    def test_update_and_deactivation(self):
        refresh.schema(self.db)
        self.db.execute(f"CREATE TABLE utilization({','.join(refresh.COLUMNS)})")
        self.db.execute("INSERT INTO utilization VALUES (?,?,?,?,?)", tuple(self.cms.values()))
        row = (*self.profile[:-1], "03/07/2023")
        refresh.apply(self.db, [(*row, "", "")], "2026-12-23")
        self.assertEqual(self.db.execute("SELECT services FROM records").fetchone()[0], 2525)
        refresh.apply(self.db, [(*row, "03/01/2026", "")], "2026-12-23")
        self.assertEqual(self.db.execute("SELECT count(*) FROM records").fetchone()[0], 0)

    def test_release_order_and_ambiguity(self):
        files = ["121426_122026_Weekly", "December_2026", "120726_121326_Weekly"]
        tags = "".join(f"href='./NPPES_Data_Dissemination_{f}_V2.zip'" for f in files)
        self.assertIn("December", refresh.releases(tags)[0])
        self.assertIn("121426", refresh.releases(tags)[-1])
        with self.assertRaises(ValueError):
            refresh.releases(tags + tags)

    def test_sample_columns_and_spreadsheet_safety(self):
        rows = list(csv.DictReader(io.StringIO(feed.csv_text(feed.sample_rows(), True))))
        self.assertEqual(len(set(r["npi"] for r in rows)), 25)
        self.assertEqual(set(rows[0]), {*feed.FIELDS, "source"})
        self.assertIn("Powered by Listingrail", rows[0]["source"])
        self.assertIn("'=1", feed.csv_text([{**self.example, "name": "=1"}]))


class BillingTests(unittest.TestCase):
    def setUp(self):
        self.db = billing.database(":memory:")
        self.addCleanup(self.db.close)
        billing.initialize(self.db)

    def purchase(self, code, amount, interval):
        args = billing.checkout_args(code, "probe@example.com", "qa-session", {"gclid": "probe"})
        price = args["line_items"][0]["price_data"]
        self.assertEqual(price["unit_amount"], amount * 100)
        self.assertEqual(price["recurring"]["interval"], interval)
        self.assertEqual(args["client_reference_id"], "qa-session")
        self.assertEqual(args["subscription_data"]["metadata"]["gclid"], "probe")
        self.db.execute(
            """INSERT INTO subscriptions(stripe_session_id,plan,amount_usd,sid,
                        email,status) VALUES(?,?,?,'qa-session','probe@example.com','pending')""",
            (code, code, amount),
        )
        sub = {
            "id": "sub" + code,
            "metadata": args["metadata"],
            "status": "active",
            "customer": "cus",
            "items": {"data": [{"price": price, "quantity": 1, "current_period_end": 2000000000}]},
        }
        item = {
            "payment_status": "paid",
            "id": code,
            "subscription": sub["id"],
            "customer": "cus",
            "amount_total": amount * 100,
            "currency": "usd",
            "client_reference_id": "qa-session",
        }
        return {"id": code, "type": "checkout.session.completed", "data": {"object": item}}, sub

    @patch("billing.stripe.Subscription.retrieve")
    def test_shared_stripe_account_rejects_foreign_missing_and_unknown_checkouts(self, retrieve):
        event, sub = self.purchase("starter", 149, "month")
        obj = event["data"]["object"]
        retrieve.return_value.to_dict.return_value = sub
        for kind in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
            for overrides in (
                {},
                {"metadata": None},
                {"metadata": {}},
                {"metadata": {"product": ""}},
                {"metadata": dict(sub["metadata"], product="other")},
                {"metadata": sub["metadata"], "id": "another_order"},
                {"metadata": sub["metadata"], "client_reference_id": "different"},
                {"metadata": dict(sub["metadata"], plan="pro")},
            ):
                billing.handle_webhook(
                    self.db, dict(event, type=kind, data={"object": dict(obj, **overrides)}), "test"
                )
        for kind, foreign in (
            ("invoice.paid", {"subscription": "other"}),
            ("customer.subscription.deleted", {"id": "other"}),
        ):
            billing.handle_webhook(self.db, {"type": kind, "data": {"object": foreign}}, "test")
        retrieve.assert_not_called()
        self.assertEqual(self.db.execute("SELECT count(*) FROM mail").fetchone()[0], 0)
        self.assertEqual(
            self.db.execute("SELECT status FROM subscriptions").fetchone()[0], "pending"
        )
        obj["metadata"] = sub["metadata"]
        billing.handle_webhook(self.db, event, "test")
        retrieve.assert_called_once_with(sub["id"], api_key="test")
        self.assertEqual(
            self.db.execute("SELECT status FROM subscriptions").fetchone()[0], "active"
        )

    def test_default_checkout_renew_cancel_and_replay(self):
        expected = {"starter": 149, "growth": 349, "pro": 799}
        self.assertEqual(set(billing.PLANS), set(expected))
        for name, monthly in expected.items():
            for code, amount, interval in [
                (name, monthly, "month"),
                (name + "_annual", monthly * 10, "year"),
            ]:
                with self.subTest(plan=code):
                    event, sub = self.purchase(code, amount, interval)
                    for _ in range(2):
                        billing.apply_event(self.db, event, sub)
                    self.assertEqual(
                        self.db.execute(
                            "SELECT status FROM subscriptions WHERE plan=?", (code,)
                        ).fetchone()[0],
                        "active",
                    )
                    sub["items"]["data"][0]["current_period_end"] += 500
                    billing.apply_event(
                        self.db, dict(event, type="invoice.paid", id="renew" + code), sub
                    )
                    self.assertEqual(
                        self.db.execute(
                            "SELECT paid_until FROM subscriptions WHERE plan=?", (code,)
                        ).fetchone()[0],
                        2000000500,
                    )
                    billing.apply_event(
                        self.db,
                        dict(event, type="customer.subscription.deleted", id="cancel" + code),
                        dict(sub, status="canceled"),
                    )
                    self.assertEqual(
                        self.db.execute(
                            "SELECT status FROM subscriptions WHERE plan=?", (code,)
                        ).fetchone()[0],
                        "canceled",
                    )
        self.assertEqual(self.db.execute("SELECT count(*) FROM mail").fetchone()[0], 6)

    def test_mismatch_and_unpaid(self):
        event, sub = self.purchase("starter", 149, "month")
        item = event["data"]["object"]
        item["amount_total"] = 1
        with self.assertRaises(ValueError):
            billing.apply_event(self.db, event, sub)
        item["payment_status"] = "unpaid"
        billing.apply_event(self.db, event, sub)
        self.assertEqual(
            self.db.execute("SELECT status FROM subscriptions").fetchone()[0], "pending"
        )

    @patch("billing.requests.post")
    def test_email_status_and_idempotency(self, post):
        event, sub = self.purchase("starter", 149, "month")
        billing.apply_event(self.db, event, sub)
        post.return_value = Mock(
            ok=True,
            json=lambda: {
                "id": "abc",
                "message": "accepted for delivery, no recipients refused, 0 errors",
            },
        )
        billing.deliver(self.db, "qa")
        billing.apply_event(self.db, event, sub)
        billing.deliver(self.db, "qa")
        self.assertEqual(post.call_count, 1)
        self.assertEqual(self.db.execute("SELECT state FROM mail").fetchone()[0], "sent")
        self.assertTrue(billing.login_link(self.db, 1))
        self.assertIsNone(billing.login_link(self.db, 1))
        post.return_value = Mock(
            ok=False, status_code=403, json=lambda: {"message": "no refused recipients"}
        )
        with self.assertRaises(RuntimeError):
            billing.deliver(self.db, "qa")

    def test_retention_and_month_rollover(self):
        event, sub = self.purchase("starter", 149, "month")
        billing.apply_event(self.db, event, sub)
        self.db.execute("UPDATE subscriptions SET created_at='2024-01-01'")
        self.db.execute("INSERT INTO usage VALUES(1,'2026-01',10000)")
        self.db.execute("INSERT INTO usage VALUES(1,'2026-02',4)")
        # 2026-02-01 is both the first of a month and a Sunday in UTC.
        from datetime import UTC, datetime

        worker.purge(self.db, datetime(2026, 2, 1, tzinfo=UTC).timestamp())
        self.assertEqual(self.db.execute("SELECT rows FROM usage").fetchone()[0], 4)
        self.assertIsNone(self.db.execute("SELECT sid FROM subscriptions").fetchone()[0])
        billing.apply_event(self.db, dict(event, type="invoice.paid", id="renew"), sub)
        self.assertEqual(
            self.db.execute("SELECT status FROM subscriptions").fetchone()[0], "active"
        )

    def test_usage_boundaries(self):
        for i, t in enumerate(billing.PLANS.values()):
            self.assertTrue(billing.reserve(self.db, i, t, t["rows"] or 9000000))
            self.assertEqual(billing.reserve(self.db, i, t, 1), t["rows"] is None)


class SiteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        accounts = Path(tmp.name) / "accounts.db"
        setting = patch.object(app, "ACCOUNTS", accounts)
        setting.start()
        self.addCleanup(setting.stop)
        self.db = billing.database(accounts)
        self.addCleanup(self.db.close)
        billing.initialize(self.db)
        self.client = app.app.test_client()

    def test_public_routes_schema_and_gates(self):
        for route in (
            *app.PUBLIC,
            "/favicon.ico",
            "/robots.txt",
            "/sitemap.xml",
            "/llms.txt",
            "/sample.csv",
        ):
            with self.client.get(route) as response:
                self.assertEqual(response.status_code, 200)
        for method, route in [("post", "/key"), ("post", "/portal"), ("get", "/export")]:
            self.assertEqual(getattr(self.client, method)(route).location, "/account")
        self.assertEqual(self.client.get("/v1/providers").status_code, 401)
        self.assertEqual(self.client.get("/" + app.KEY + ".txt").text, app.KEY)
        self.assertEqual(self.client.head("/" + app.KEY + ".txt").status_code, 200)
        self.assertIn("No active provider", self.client.get("/lookup?npi=0000000000").text)
        self.assertIn("10 digits", self.client.get("/lookup?npi=invalid").text)
        self.assertEqual(self.client.post("/event", json={"event": "invalid"}).status_code, 400)
        self.assertEqual(
            self.client.post("/key", headers={"Origin": "https://other.invalid"}).status_code, 403
        )

    def test_all_plans_and_api(self):
        for code, tier in billing.TERMS.items():
            with self.subTest(plan=code):
                c = app.app.test_client()
                args = dict(
                    plan=code,
                    email=code + "@example.com",
                    sid="campaign-session",
                    gclid="qa",
                    utm_term="npi",
                )
                checkout = c.post("/checkout", data=args)
                self.assertEqual(checkout.status_code, 303)
                c.post(checkout.location)
                row = self.db.execute(
                    "SELECT * FROM subscriptions WHERE plan=?", (code,)
                ).fetchone()
                self.assertEqual(row["amount_usd"], tier["amount"])
                self.assertEqual(row["gclid"], "qa")
                self.assertEqual(json.loads(row["attribution"])["utm_term"], "npi")
                with c.session_transaction() as state:
                    state["owner"] = row["id"]
                self.assertEqual(
                    len(list(csv.DictReader(io.StringIO(c.get("/export?state=TX&limit=2").text)))),
                    2,
                )
                self.assertEqual(c.get("/export?state=bad").status_code, 400)
                self.assertEqual(c.get("/export?state=WA").location, "/account?empty=1")
                with patch("app.secrets.token_urlsafe", return_value="example-test-key-" + code):
                    key = c.post("/key")
                self.assertEqual(key.status_code, 200 if tier["api"] else 302)
                res = c.get(
                    "/v1/providers?state=TX&limit=1&after=1003019092",
                    headers={"Authorization": "Bearer example-test-key-" + code},
                )
                self.assertEqual(res.status_code, 200 if tier["api"] else 401)
                if tier["api"]:
                    self.assertEqual(res.json["records"][0]["npi"], "1003026469")

    def test_upstream_errors_are_neutral(self):
        with (
            patch.object(app, "TEST", False),
            patch.object(app, "fresh", return_value=True),
            patch.object(app, "records"),
        ):
            for status in (401, 402, 403):
                with patch(
                    "feed.fetch",
                    side_effect=requests.HTTPError(f"{status} provider account limit private"),
                ):
                    page = self.client.get("/lookup?npi=1003019092").text
                    self.assertIn("temporarily unavailable", page)
                    self.assertNotIn("provider account", page)
        self.assertEqual(self.db.execute("SELECT count(*) FROM usage").fetchone()[0], 0)

    @patch("app.requests.post")
    def test_telemetry_filters_probes_and_does_not_forward_click_ids(self, send):
        event = {"event": "pricing_view", "sid": "test-funnel-record", "gclid": "private"}
        with (
            patch.object(app, "TEST", False),
            patch.dict(os.environ, {"IE_DISABLE_FUNNEL_FORWARD": "0"}),
        ):
            self.client.post("/event", json=event, headers={"X-IE-Probe": "1"})
            send.assert_not_called()
            self.client.post("/event", json={**event, "consent": False})
            self.assertFalse(send.call_args.kwargs["json"]["consent"])
            self.assertNotIn("gclid", send.call_args.kwargs["json"])
            self.assertEqual(send.call_args.kwargs["headers"]["X-IE-Session"], event["sid"])
            send.side_effect = requests.Timeout()
            self.assertEqual(self.client.post("/event", json=event).status_code, 204)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 2)

    @patch("app.stripe.checkout.Session.create")
    def test_provider_checkout_refusal_and_retry(self, create):
        form = {"plan": "starter", "email": "test@example.com", "sid": "test-funnel-record"}
        with patch.object(app, "TEST", False), patch.object(app, "fresh", return_value=True):
            for status in (401, 402, 403):
                create.side_effect = app.stripe.StripeError(
                    "private console refusal", http_status=status
                )
                response = self.client.post("/checkout", data=form)
                self.assertIn("temporarily unavailable", response.text)
                self.assertNotIn("private console", response.text)
            self.assertEqual(self.db.execute("SELECT count(*) FROM subscriptions").fetchone()[0], 0)
            create.side_effect = None
            create.return_value = Mock(id="session", url="https://checkout.stripe.com/")
            for _ in range(2):
                self.assertEqual(self.client.post("/checkout", data=form).status_code, 303)
            self.assertEqual(self.db.execute("SELECT count(*) FROM subscriptions").fetchone()[0], 1)

    def test_webhook_signature(self):
        raw = json.dumps(
            {
                "id": "evt_test",
                "type": "invoice.paid",
                "object": "event",
                "livemode": True,
                "data": {"object": {}},
            }
        )
        now = int(time.time())
        signature = hmac.new(b"qa", f"{now}.{raw}".encode(), hashlib.sha256).hexdigest()
        with (
            patch.object(app, "TEST", False),
            patch.object(app, "WEBHOOK", "qa"),
            patch("billing.handle_webhook") as handler,
        ):
            self.assertEqual(self.client.post("/stripe/webhook", data=raw).status_code, 400)
            result = self.client.post(
                "/stripe/webhook", data=raw, headers={"Stripe-Signature": f"t={now},v1={signature}"}
            )
            self.assertEqual(result.status_code, 204)
            handler.assert_called_once()


class IntegrationTests(unittest.TestCase):
    def test_collector_mapping(self):
        from integration import bindings

        specs = bindings()
        self.assertEqual(
            specs["google_conversions"]["plan_usd"],
            {
                "starter": 149,
                "starter_annual": 1490,
                "growth": 349,
                "growth_annual": 3490,
                "pro": 799,
                "pro_annual": 7990,
            },
        )
        self.assertEqual(
            specs["lifecycle_emails"]["annual_savings"]["growth"], ["$349/mo", "$3,490/yr", "$698"]
        )

    def test_failed_import_preserves_snapshot(self):
        with tempfile.TemporaryDirectory() as work:
            snapshot = Path(work) / "feed.db"
            snapshot.write_bytes(b"previous")
            with patch("refresh.csv_stream", return_value=[]), self.assertRaises(ValueError):
                refresh.publish(Path(work))
            self.assertEqual(snapshot.read_bytes(), b"previous")


class SnapshotSmokeTests(unittest.TestCase):
    def test_api_composes_three_real_schemas(self):
        registry = {
            "result_count": 1,
            "results": [
                {
                    "number": 1003019092,
                    "basic": {
                        "status": "A",
                        "first_name": "KRISTEN",
                        "last_name": "HAWTHORNE",
                        "last_updated": "2023-03-07",
                    },
                    "taxonomies": [{"primary": True, "desc": "Ophthalmology"}],
                    "addresses": [{"address_purpose": "LOCATION", "city": "Austin", "state": "TX"}],
                }
            ],
        }
        cms = dict(
            zip(refresh.COLUMNS, ("1003019092", "Ophthalmology", "2525", "734", "212597.27"))
        )
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        feed.index_flags(db, [{"NPI": "9999999999"}], "2026-12-23")
        with patch(
            "feed.fetch", side_effect=[Mock(json=lambda: registry), Mock(json=lambda: [cms])]
        ) as fetch:
            self.assertEqual(feed.lookup(db, "1003019092"), feed.sample_rows()[0])
            self.assertEqual(
                fetch.call_args_list[1].kwargs["params"]["filter[Rndrng_NPI]"], "1003019092"
            )

    def test_paid_event_calls_reconciliation_with_latest_subscription(self):
        db = billing.database(":memory:")
        self.addCleanup(db.close)
        billing.initialize(db)
        db.execute("INSERT INTO subscriptions(stripe_subscription_id) VALUES('sub_qa')")
        obj = {"parent": {"subscription_details": {"subscription": "sub_qa"}}}
        event = {"type": "invoice.paid", "data": {"object": obj}}
        with (
            patch("billing.stripe.Subscription.retrieve") as retrieve,
            patch("billing.apply_event") as apply,
        ):
            retrieve.return_value.to_dict.return_value = {"id": "sub_qa"}
            billing.handle_webhook(db, event, "test")
            retrieve.assert_called_once_with("sub_qa", api_key="test")
            apply.assert_called_once_with(db, event, {"id": "sub_qa"})
