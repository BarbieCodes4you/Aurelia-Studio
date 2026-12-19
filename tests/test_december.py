"""The December 2026 changes: the signed-in profile, uploads that show in the preview, the design step,
testimonials, calendar links and the other customer-facing improvements."""
import re
import struct
import unittest
import zlib

from tests.helpers import Client, fresh_app, find, login, make_user  # noqa: F401  (helpers sets env first)

from app import db


def tiny_png(w: int = 2, h: int = 2) -> bytes:
    """A real (tiny) PNG, so the upload checks that sniff the file's bytes accept it."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + b"\xd4\xaf\x37" * w for _ in range(h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.app = fresh_app("profile")
        self.c = Client(self.app)
        self.user = make_user()

    def test_signed_out_header_offers_log_in_not_a_profile(self):
        r = self.c.get("/")
        self.assertIn('href="/login"', r.text)
        self.assertNotIn("data-profile-menu", r.text)

    def test_signed_in_header_shows_who_is_signed_in(self):
        login(self.c)
        for path in ("/", "/pricing", "/templates"):
            text = self.c.get(path).text
            self.assertIn("data-profile-menu", text, path)
            self.assertIn(">TM<", text, path)                        # initials on the gold ring
            self.assertIn("Thandi", text, path)
            self.assertIn("organiser@example.com", text, path)
            self.assertIn('action="/logout"', text, path)
            self.assertNotIn('>Log in</a>', text, path)
        dash = self.c.get("/dashboard").text
        self.assertIn('class="side-profile"', dash)
        self.assertIn('class="topbar__me"', dash)

    def test_new_customer_gets_a_welcome_with_the_three_steps(self):
        login(self.c)
        text = self.c.get("/dashboard").text
        self.assertIn("your account is ready", text)
        for step in ("Choose a template", "Add your details", "Preview it free"):
            self.assertIn(step, text)
        self.assertIn("Add a profile photo", text)

    def test_create_page_says_which_account_it_saves_to(self):
        self.assertNotIn("Saving to your account", self.c.get("/create").text)
        login(self.c)
        text = self.c.get("/create").text
        self.assertIn("Saving to your account", text)
        self.assertIn("organiser@example.com", text)
        self.assertNotIn('name="contact_email"', text)

    def test_profile_photo_upload_show_and_remove(self):
        login(self.c)
        self.assertEqual(self.c.get("/account/photo").status, 404)
        r = self.c.multipart("/account", {"action": "photo"}, {"photo": ("me.png", tiny_png(), "image/png")})
        self.assertEqual(r.status, 303)
        key = db.val("SELECT avatar_key FROM users WHERE id = ?", (self.user["id"],))
        self.assertTrue(key and key.startswith(f"avatars/{self.user['id']}-") and key.endswith(".png"))
        photo = self.c.get("/account/photo")
        self.assertEqual(photo.status, 200)
        self.assertEqual(photo.header("Content-Type"), "image/png")
        self.assertIn("private", photo.header("Cache-Control"))
        self.assertTrue(photo.body.startswith(b"\x89PNG"))
        self.assertIn('src="/account/photo?v=', self.c.get("/").text)    # the header shows the photo, not initials
        # someone else never sees it
        other = Client(self.app)
        make_user("someone@example.com")
        login(other, "someone@example.com")
        self.assertEqual(other.get("/account/photo").status, 404)
        self.assertEqual(Client(self.app).get("/account/photo").status, 303)   # signed out: sent to log in
        # a file that isn't a photo is refused
        r = self.c.multipart("/account", {"action": "photo"}, {"photo": ("me.png", b"not really a picture", "image/png")})
        self.assertIn("Upload a JPG, PNG or WebP photo.", self.c.get(r.location).text)
        self.assertEqual(db.val("SELECT avatar_key FROM users WHERE id = ?", (self.user["id"],)), key)
        # remove it
        r = self.c.post("/account", {"action": "photo", "remove": "1"})
        self.assertEqual(r.status, 303)
        self.assertIsNone(db.val("SELECT avatar_key FROM users WHERE id = ?", (self.user["id"],)))
        self.assertEqual(self.c.get("/account/photo").status, 404)

    def test_password_boxes_have_an_eye(self):
        for path in ("/login", "/register"):
            text = self.c.get(path).text
            self.assertIn("data-pw-toggle", text, path)
            self.assertIn('aria-label="Show password"', text, path)


if __name__ == "__main__":
    unittest.main()
