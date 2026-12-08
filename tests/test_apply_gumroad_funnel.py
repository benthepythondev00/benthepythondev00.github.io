"""Unit tests for the Gumroad funnel applier: no duplicate listings, no price writes, and a drift check that bites."""

from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import apply_gumroad_funnel as a  # noqa: E402


def product(product_id: str, name: str, **extra) -> dict:
    base = {
        "id": product_id,
        "name": name,
        "price": 3900,
        "published": True,
        "tags": [],
        "files": [],
        "short_url": f"https://benthepythondev.gumroad.com/l/{product_id[:6]}",
        "description": "",
    }
    base.update(extra)
    return base


class FakeGumroad:
    """Stands in for the API. Records every call so a test can assert on the exact payload."""

    def __init__(self, products: list[dict], pages: int = 1):
        self.products = products
        self.pages = pages
        self.calls: list[tuple[str, str, bytes | None]] = []
        self.created: list[dict] = []

    def __call__(self, method: str, url: str, data: bytes | None = None, headers: dict | None = None, timeout: int = 60):
        self.calls.append((method, url, data))
        if method == "GET" and "/products?" in url or (method == "GET" and url.endswith("/products")):
            return {"success": True, "products": self.products, "next_page_key": None}
        if method == "GET" and "/sales?" in url:
            return {"success": True, "sales": []}
        if method == "GET" and "/products/" in url:
            pid = a.urllib.parse.unquote(url.split("/products/")[1].split("?")[0])
            for p in self.products:
                if p["id"] == pid:
                    return {"success": True, "product": p}
            return {"success": False, "message": "not found"}
        if method == "POST" and url.endswith("/products"):
            spec = dict(a.urllib.parse.parse_qsl((data or b"").decode()))
            new = product("new-id-==", spec["name"], price=int(spec["price"]), published=False,
                          description=spec.get("description", ""))
            self.created.append(spec)
            self.products.append(new)
            return {"success": True, "product": new}
        if method == "PUT" and "/products/" in url:
            pid = a.urllib.parse.unquote(url.split("/products/")[1].split("?")[0])
            if pid.endswith("/enable"):
                for p in self.products:
                    if p["id"] == pid[: -len("/enable")]:
                        p["published"] = True
                return {"success": True}
            fields = a.urllib.parse.parse_qsl((data or b"").decode())
            for p in self.products:
                if p["id"] == pid:
                    for key, value in fields:
                        if key == "tags[]":
                            p.setdefault("tags", []).append(value)
                        elif key in ("files[][url]", "files[][name]"):
                            if key == "files[][name]":
                                p["files"] = [{"name": value}]
                        elif key == "customizable_price":
                            p["customizable_price"] = value == "true"
                        elif key not in ("access_token",):
                            p[key] = value
                    p["published"] = True
            return {"success": True, "product": next(p for p in self.products if p["id"] == pid)}
        if method == "POST" and url.endswith("/covers"):
            return {"success": True}
        if method == "POST" and url.endswith("/files/presign"):
            return {"success": True, "upload_id": "u1", "key": "k1", "parts": [{"part_number": 1, "presigned_url": "https://s3.test/1"}]}
        if method == "POST" and url.endswith("/files/complete"):
            return {"success": True, "file_url": "https://files.test/uploaded.zip"}
        raise AssertionError(f"unexpected call {method} {url}")

    def payload(self, predicate) -> list[tuple[str, str]]:
        found: list[tuple[str, str]] = []
        for method, url, data in self.calls:
            if predicate(method, url):
                found += a.urllib.parse.parse_qsl((data or b"").decode())
        return found


class ListingTests(unittest.TestCase):
    def setUp(self):
        self.products = [
            product(a.CLEARLEDGER_ID, "ClearLedger 2027 — Automated Personal Finance & Debt Freedom Spreadsheet",
                    tags=["debt snowball"], description="old"),
            product(a.CELLWORK_DEBT_ID, "Cellwork — Debt Snowball & Annual Family Finance Suite", description="old"),
        ]

    def test_dry_run_writes_nothing(self):
        fake = FakeGumroad(self.products)
        plans = a.plan_listings(fake.products)
        out = a.apply_listing(plans[0], "tok", execute=False, call=fake)
        self.assertEqual(out["action"], "would update")
        self.assertTrue(out["name_changed"])
        self.assertEqual(fake.calls, [])

    def test_update_sends_name_description_and_tags_but_never_a_price(self):
        fake = FakeGumroad(self.products)
        plans = a.plan_listings(fake.products)
        out = a.apply_listing(plans[1], "tok", execute=True, call=fake)
        self.assertEqual(out["action"], "updated")
        sent = fake.payload(lambda m, u: m == "PUT" and "eBZ100VgyVHTjkLcBioP_w" in u)
        fields = dict(sent)
        self.assertEqual(fields["name"], a.CELLWORK_DEBT_NAME)
        self.assertIn("Vertex42", fields["description"])
        self.assertNotIn("price", fields, "the applier must never touch a price")
        self.assertEqual(sum(1 for k, _ in sent if k == "tags[]"), len(a.CELLWORK_DEBT_TAGS))

    def test_cellwork_takes_the_debt_snowball_tag_and_clearledger_gives_it_up(self):
        self.assertIn("debt snowball", a.CELLWORK_DEBT_TAGS)
        self.assertNotIn("debt snowball", a.CLEARLEDGER_TAGS)
        self.assertIn("tiller alternative", a.CLEARLEDGER_TAGS)

    def test_every_tag_fits_gumroads_twenty_character_limit(self):
        for tag in a.CLEARLEDGER_TAGS + a.CELLWORK_DEBT_TAGS + [t for m in a.MAGNETS for t in m["tags"]]:
            self.assertLess(len(tag), 20, f"tag {tag!r} is {len(tag)} chars")

    def test_each_listing_cross_links_the_other_and_a_named_rival(self):
        self.assertIn(a.CELLWORK_DEBT_URL, a.CLEARLEDGER_DESCRIPTION)
        self.assertIn(a.TILLER_URL, a.CLEARLEDGER_DESCRIPTION)
        self.assertIn(a.CLEARLEDGER_URL, a.CELLWORK_DEBT_DESCRIPTION)
        self.assertIn(a.VERTEX42_URL, a.CELLWORK_DEBT_DESCRIPTION)

    def test_no_em_dashes_in_the_new_description_prose(self):
        for text in (a.CLEARLEDGER_DESCRIPTION, a.CELLWORK_DEBT_DESCRIPTION):
            self.assertNotIn("—", text)
            self.assertNotIn("–", text)

    def test_missing_product_is_an_error_not_a_silent_skip(self):
        with self.assertRaises(a.GumroadError):
            a.plan_listings([product(a.CLEARLEDGER_ID, "x")])


class MagnetTests(unittest.TestCase):
    def setUp(self):
        self.products = [product(a.CLEARLEDGER_ID, "ClearLedger")]
        self.put_calls: list[str] = []
        self._real_put = a.http_put_part
        a.http_put_part = lambda url, body, timeout=180: self.put_calls.append(url) or "etag-1"

    def tearDown(self):
        a.http_put_part = self._real_put

    def test_absent_magnet_is_created_once_with_files_tags_and_cover(self):
        fake = FakeGumroad(self.products)
        spec = a.MAGNETS[0]
        out = a.apply_magnet(spec, fake.products, "tok", execute=True, call=fake)
        self.assertEqual(len(fake.created), 1)
        self.assertEqual(fake.created[0]["price"], "0")
        self.assertEqual(fake.created[0]["name"], spec["name"])
        self.assertEqual(out["price"], 0)
        self.assertTrue(out["customizable_price"])
        self.assertEqual(out["files"], [spec["file_name"]])
        self.assertEqual(out["url"].count("gumroad.com"), 1)
        self.assertEqual(out["missing_claims"], [])
        methods = [m for m, _, _ in fake.calls]
        self.assertIn("POST", methods)

    def test_a_second_run_updates_instead_of_creating_a_twin(self):
        fake = FakeGumroad(list(self.products))
        spec = a.MAGNETS[1]
        a.apply_magnet(spec, fake.products, "tok", execute=True, call=fake)
        created_after_first = len(fake.created)
        a.apply_magnet(spec, fake.products, "tok", execute=True, call=fake)
        self.assertEqual(len(fake.created), created_after_first, "the second run created a duplicate listing")
        self.assertEqual(sum(1 for p in fake.products if p["name"] == spec["name"]), 1)

    def test_matching_works_on_the_custom_permalink_too(self):
        spec = a.MAGNETS[2]
        self.products.append(product("perm-id-==", "a renamed listing", custom_permalink=spec["permalink"]))
        self.assertIsNotNone(a.find_magnet(self.products, spec))

    def test_upload_runs_presign_put_and_complete(self):
        fake = FakeGumroad([])
        url = a.upload_file(Path(a.ROOT / a.MAGNETS[0]["file"]), "tok", fake)
        self.assertEqual(url, "https://files.test/uploaded.zip")
        self.assertEqual(self.put_calls, ["https://s3.test/1"])
        complete = dict(fake.payload(lambda m, u: u.endswith("/files/complete")))
        self.assertEqual(complete["parts[][etag]"], "etag-1")
        self.assertEqual(complete["upload_id"], "u1")

    def test_every_magnet_file_exists_and_the_copy_points_at_its_paid_build(self):
        for spec in a.MAGNETS:
            self.assertTrue((a.ROOT / spec["file"]).is_file(), spec["file"])
            self.assertTrue(spec["receipt"].strip())
            self.assertIn("https://benthepythondev.gumroad.com/l/", spec["description"])

    def test_each_receipt_carries_the_day_zero_step_and_its_upgrade(self):
        for spec in a.MAGNETS:
            self.assertGreater(len(spec["receipt"]), 200)
            self.assertEqual(a.problem_list({"description": spec["receipt"]}, ["thanks"]), [])


class DriftTests(unittest.TestCase):
    def test_a_live_listing_without_the_copy_is_flagged(self):
        stale = product(a.CLEARLEDGER_ID, "ClearLedger 2027", description="old copy")
        self.assertEqual(a.problem_list(stale, ["Tiller", "one person"]), ["Tiller", "one person"])

    def test_a_written_listing_passes(self):
        fresh = product(a.CLEARLEDGER_ID, a.CLEARLEDGER_NAME, description=a.CLEARLEDGER_DESCRIPTION)
        self.assertEqual(a.problem_list(fresh, ["Tiller", "one person"]), [])

    def test_workflow_gate_reports_the_email_block(self):
        fake = FakeGumroad([])
        gate = a.workflow_gate("tok", fake)
        self.assertTrue(gate["emails_gated"])
        self.assertIn("$100", gate["gate"])


if __name__ == "__main__":
    unittest.main()
