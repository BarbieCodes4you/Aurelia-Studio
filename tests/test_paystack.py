"""Paystack: checkout opens Paystack's page; only a signed webhook or Paystack's own verify answer marks an order paid."""
import hashlib
import hmac
import io
import json
import unittest
import urllib.error
from unittest import mock

from tests.helpers import Client, fresh_app, login, make_user  # noqa: F401  (helpers sets env first)

from app import config, db, events
from app.services import payments

KEY = "sk_test_" + "a1" * 20


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class PaystackTest(unittest.TestCase):
    def setUp(self):
        self.patches = [mock.patch.object(config, "PAYMENT_GATEWAY", "paystack"),
                        mock.patch.object(config, "PAYSTACK_SECRET_KEY", KEY)]
        for p in self.patches:
            p.start()
        payments._last_check.clear()
        self.app = fresh_app("paystack")
        self.c = Client(self.app)
        self.user = make_user()
        login(self.c)
        self.ev = events.create(self.user["id"], "white-wedding", "atelier", "Wedding", "Ayanda & Kabelo")
        events.touch(self.ev["id"], event_date="2027-06-01")
        self.calls = []

    def tearDown(self):
        for p in self.patches:
            p.stop()

    def fake_paystack(self, verify_status="success", amount=None, currency="ZAR"):
        def urlopen(req, timeout=None):
            self.calls.append((req.get_method(), req.full_url, req.data, dict(req.header_items())))
            if req.full_url.endswith("/transaction/initialize"):
                body = json.loads(req.data)
                return FakeResponse(json.dumps({"status": True, "data": {
                    "authorization_url": "https://checkout.paystack.com/abc123", "reference": body["reference"]}}).encode())
            ref = req.full_url.rsplit("/", 1)[1]
            order = db.one("SELECT * FROM orders WHERE uid = ?", (ref,))
            return FakeResponse(json.dumps({"status": True, "data": {
                "id": 987, "reference": ref, "status": verify_status, "currency": currency,
                "amount": order["amount_cents"] if amount is None else amount}}).encode())
        return mock.patch("urllib.request.urlopen", urlopen)

    def checkout(self):
        with self.fake_paystack():
            r = self.c.post(f"/dashboard/events/{self.ev['uid']}/checkout", {"package": "premium", "accept": "1"})
        self.assertEqual((r.status, r.location), (303, "https://checkout.paystack.com/abc123"))
        return db.one("SELECT * FROM orders ORDER BY id DESC LIMIT 1")

    def webhook(self, payload, key=KEY):
        body = json.dumps(payload).encode()
        sig = hmac.new(key.encode(), body, hashlib.sha512).hexdigest()
        return Client(self.app).post("/webhooks/payments/paystack", body=body,
                                     headers={"Content-Type": "application/json", "X-Paystack-Signature": sig})

    def test_checkout_sends_amount_in_cents_with_reference_and_return_address(self):
        order = self.checkout()
        self.assertEqual((order["gateway"], order["mode"], order["amount_cents"]), ("paystack", "sandbox", 986_000))  # Premium, R9,860
        method, url, data, headers = self.calls[0]
        self.assertEqual((method, url), ("POST", "https://api.paystack.co/transaction/initialize"))
        sent = json.loads(data)
        self.assertEqual((sent["amount"], sent["currency"], sent["reference"]), (986_000, "ZAR", order["uid"]))
        self.assertTrue(sent["callback_url"].endswith(f"/payment/{order['uid']}"))
        self.assertTrue(sent["metadata"]["cancel_action"].endswith(f"/pay/cancel/{order['uid']}"))
        self.assertEqual(headers["Authorization"], f"Bearer {KEY}")

    def test_signed_webhook_marks_paid_and_publishes(self):
        order = self.checkout()
        r = self.webhook({"event": "charge.success", "data": {"id": 1, "reference": order["uid"], "status": "success",
                                                              "amount": order["amount_cents"], "currency": "ZAR"}})
        self.assertEqual(r.status, 200)
        self.assertEqual(db.val("SELECT status FROM orders WHERE id = ?", (order["id"],)), "paid")
        self.assertEqual(events.get(self.ev["uid"])["paid_package"], "premium")
        # a replay changes nothing
        self.webhook({"event": "charge.success", "data": {"id": 1, "reference": order["uid"], "status": "success",
                                                          "amount": order["amount_cents"], "currency": "ZAR"}})
        self.assertEqual(db.val("SELECT COUNT(*) FROM orders WHERE status = 'paid'"), 1)

    def test_forged_or_wrong_webhooks_are_refused(self):
        order = self.checkout()
        good = {"event": "charge.success", "data": {"id": 1, "reference": order["uid"], "status": "success",
                                                    "amount": order["amount_cents"], "currency": "ZAR"}}
        self.assertEqual(self.webhook(good, key="sk_test_wrong").status, 401)
        cheap = json.loads(json.dumps(good))
        cheap["data"]["amount"] = 100
        self.webhook(cheap)
        other = json.loads(json.dumps(good))
        other["data"]["currency"] = "NGN"
        self.webhook(other)
        self.assertEqual(db.val("SELECT status FROM orders WHERE id = ?", (order["id"],)), "pending")
        self.assertEqual(self.webhook({"event": "transfer.success", "data": {}}).status, 200)   # ignored, not an error

    def test_return_page_asks_paystack_and_publishes(self):
        order = self.checkout()
        with self.fake_paystack("success"):
            r = self.c.get(f"/dashboard/events/{self.ev['uid']}/payment/{order['uid']}")
        self.assertIn("Payment confirmed", r.text)
        self.assertEqual(self.calls[-1][1], f"https://api.paystack.co/transaction/verify/{order['uid']}")
        self.assertEqual(db.val("SELECT status FROM orders WHERE id = ?", (order["id"],)), "paid")

    def test_return_page_waits_while_unpaid_and_never_trusts_the_browser(self):
        order = self.checkout()
        with self.fake_paystack("abandoned"):
            r = self.c.get(f"/dashboard/events/{self.ev['uid']}/payment/{order['uid']}?reference={order['uid']}&trxref=x")
        self.assertIn("Waiting for the payment gateway", r.text)
        payments._last_check.clear()
        with self.fake_paystack("success", amount=100):          # Paystack says paid, but for less
            self.c.get(f"/api/orders/{order['uid']}/status")
        self.assertEqual(db.val("SELECT status FROM orders WHERE id = ?", (order["id"],)), "pending")

    def test_paystack_down_keeps_order_pending(self):
        order = self.checkout()
        def down(req, timeout=None):
            raise urllib.error.URLError("no route")
        with mock.patch("urllib.request.urlopen", down):
            r = self.c.get(f"/dashboard/events/{self.ev['uid']}/payment/{order['uid']}")
            self.assertIn("Waiting for the payment gateway", r.text)
            r = self.c.post(f"/dashboard/events/{self.ev['uid']}/checkout", {"package": "premium", "accept": "1"})
        self.assertIn("/setup/8", r.location)

    def test_sandbox_checkout_is_off_and_launch_checks_guide(self):
        self.assertEqual(self.c.get("/pay/sandbox/AUR-X").status, 404)
        from app.views import admin as admin_view
        texts = [t for _, t in admin_view.launch_checks()]
        self.assertTrue(any("Paystack is in test mode" in t for t in texts))
        self.assertTrue(any("/webhooks/payments/paystack" in t for t in texts))
        self.assertFalse(any(KEY in t for t in texts))
        with mock.patch.object(config, "PAYSTACK_SECRET_KEY", "pk_test_abc"):
            self.assertTrue(any("public key" in t for _, t in admin_view.launch_checks()))
        with mock.patch.object(config, "PAYSTACK_SECRET_KEY", ""):
            self.assertTrue(any("no PAYSTACK_SECRET_KEY" in t for _, t in admin_view.launch_checks()))


if __name__ == "__main__":
    unittest.main()
