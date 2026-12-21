"""The December 2026 changes: the signed-in profile, uploads that show in the preview, the design step,
testimonials, calendar links and the other customer-facing improvements."""
import html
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


class EmailBrandTest(unittest.TestCase):
    def setUp(self):
        self.app = fresh_app("emailbrand")
        self.c = Client(self.app)

    def test_every_email_opens_with_the_website_logo(self):
        from app import config
        from app.services import email as mail
        for key in ("login_link", "welcome", "verify_email", "password_reset"):
            html = mail.compose(key, {"first_name": "Thandi", "login_url": "x", "verify_url": "x", "reset_url": "x"})["html"]
            self.assertIn(f'src="{config.BASE_URL}/static/img/email/aurelia-logo-email.png"', html, key)
            self.assertIn('alt="Aurelia Studios"', html, key)
            self.assertIn('width="221" height="62"', html, key)
            self.assertNotIn("&#10022;", html, key)                 # the old star-and-Georgia stand-in is gone
        r = self.c.get("/static/img/email/aurelia-logo-email.png")
        self.assertEqual(r.status, 200)
        self.assertEqual(r.header("Content-Type"), "image/png")
        self.assertEqual(r.body[16:24], (663).to_bytes(4, "big") + (186).to_bytes(4, "big"))   # drawn at 3x for sharp phones

    def test_bimi_logo_is_svg_tiny_ps(self):
        r = self.c.get("/static/bimi/aurelia-logo.svg")
        self.assertEqual(r.status, 200)
        self.assertIn('baseProfile="tiny-ps"', r.text)
        self.assertIn("<title>Aurelia Studios</title>", r.text)
        self.assertNotRegex(r.text, r"<svg[^>]*\s[xy]=")           # BIMI refuses x/y on the root element
        self.assertNotIn("<script", r.text)
        self.assertNotIn("<image", r.text)


class PlacesTest(unittest.TestCase):
    """Address suggestions while typing a venue. The map services are never called in tests."""

    def setUp(self):
        from app.services import places
        self.places = places
        self.app = fresh_app("places")
        self.c = Client(self.app)
        self.user = make_user()
        places._cache.clear()
        self.calls = []
        self._orig = places._get_json
        places._get_json = self.fake

    def tearDown(self):
        self.places._get_json = self._orig

    def fake(self, url, data=None, headers=None):
        self.calls.append(url)
        return {"features": [
            {"geometry": {"coordinates": [18.7836, -33.9727]},
             "properties": {"name": "Spier Wine Farm", "street": "Baden Powell Drive", "city": "Stellenbosch",
                            "state": "Western Cape", "postcode": "7600", "countrycode": "ZA", "osm_type": "W", "osm_id": 42}},
            {"geometry": {"coordinates": [28.2669, -25.7653]},
             "properties": {"housenumber": "12", "street": "Spier Road", "locality": "Lynnwood", "city": "Pretoria",
                            "state": "Gauteng", "countrycode": "ZA"}},
        ]}

    def test_photon_results_become_suggestions_with_a_pin(self):
        out = self.places.suggest("Spier")
        self.assertEqual(out[0], {"id": "W42", "name": "Spier Wine Farm", "address": "Baden Powell Drive, Stellenbosch, Western Cape, 7600",
                                  "label": "Spier Wine Farm, Baden Powell Drive, Stellenbosch, Western Cape, 7600", "lat": -33.9727, "lng": 18.7836})
        self.assertEqual(out[1]["name"], "")
        self.assertEqual(out[1]["address"], "12 Spier Road, Lynnwood, Pretoria, Gauteng")
        self.assertIn("bbox=16.3%2C-35.0%2C33.0%2C-22.0", self.calls[0])           # South Africa only
        self.places.suggest("spier ")                                                  # cached: no second call
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.places.suggest("Sp"), [])                                # too short to search

    def test_route_needs_an_account_and_answers_json(self):
        self.assertEqual(self.c.get("/api/places?q=Spier").status, 303)
        login(self.c)
        r = self.c.get("/api/places?q=Spier")
        self.assertEqual(r.status, 200)
        data = __import__("json").loads(r.text)
        self.assertEqual(data["provider"], "photon")
        self.assertEqual(data["results"][0]["name"], "Spier Wine Farm")

    def test_a_service_failure_is_a_polite_message(self):
        def broken(*a, **k):
            raise self.places.PlacesError("down")
        self.places._get_json = broken
        login(self.c)
        r = self.c.get("/api/places?q=Somewhere%20new")
        self.assertEqual(r.status, 503)
        self.assertIn("Type the address in full", r.text)

    def test_pin_links_and_waze(self):
        url = self.places.pin_link(-33.9727, 18.7836)
        self.assertEqual(url, "https://www.google.com/maps/search/?api=1&query=-33.972700,18.783600")
        self.assertEqual(self.places.coords_from_link(url), (-33.9727, 18.7836))
        self.assertEqual(self.places.coords_from_link("https://www.google.com/maps/place/X/@-26.1574,28.0863,17z"), (-26.1574, 28.0863))
        self.assertIsNone(self.places.coords_from_link("https://maps.app.goo.gl/abc"))
        self.assertEqual(self.places.waze_link(-33.9727, 18.7836), "https://waze.com/ul?ll=-33.972700,18.783600&navigate=yes")

    def test_wizard_boxes_suggest_places_and_the_website_offers_waze(self):
        from app import events
        login(self.c)
        r = self.c.post("/create", {"category": "white-wedding", "template": "ribbon", "hosts": "Emma & Daniel"})
        uid = r.location.split("/events/")[1].split("/")[0]
        page1 = self.c.get(f"/dashboard/events/{uid}/setup/1").text
        self.assertIn('data-places="name"', page1)
        self.assertIn('data-places="address"', page1)
        self.assertIn('data-places-map="map_url"', page1)
        self.assertIn("pick your venue from the list to pin it", page1)
        ev = events.parse(db.one("SELECT * FROM events WHERE uid = ?", (uid,)))
        events.save_json(ev["id"], "venue", {"name": "Spier Wine Farm", "address": "Baden Powell Drive, Stellenbosch",
                                             "map_url": self.places.pin_link(-33.9727, 18.7836)})
        preview = self.c.get(f"/dashboard/events/{uid}/preview").text
        self.assertIn("https://waze.com/ul?ll=-33.972700,18.783600&amp;navigate=yes", preview)
        self.assertIn("Directions in Waze", preview)
        events.save_json(ev["id"], "venue", {"name": "Spier Wine Farm", "address": "Baden Powell Drive, Stellenbosch", "map_url": ""})
        self.assertNotIn("Directions in Waze", self.c.get(f"/dashboard/events/{uid}/preview").text)

    def test_suggestions_can_be_switched_off(self):
        from app import config
        old = config.PLACES_PROVIDER
        config.PLACES_PROVIDER = "off"
        try:
            self.assertEqual(self.places.suggest("Spier"), [])
            login(self.c)
            r = self.c.post("/create", {"category": "white-wedding", "template": "ribbon", "hosts": "Emma & Daniel"})
            uid = r.location.split("/events/")[1].split("/")[0]
            self.assertNotIn("data-places", self.c.get(f"/dashboard/events/{uid}/setup/1").text)
        finally:
            config.PLACES_PROVIDER = old


class DesignStepTest(unittest.TestCase):
    def setUp(self):
        self.app = fresh_app("designstep")
        self.c = Client(self.app)
        make_user()
        login(self.c)

    def new_event(self, template="ribbon", category="white-wedding"):
        r = self.c.post("/create", {"category": category, "template": template, "hosts": "Emma & Daniel"})
        return r.location.split("/events/")[1].split("/")[0]

    def test_no_palette_blocks_and_no_try_another_look(self):
        uid = self.new_event()
        text = self.c.get(f"/dashboard/events/{uid}/setup/2").text
        self.assertNotIn('name="palette"', text)
        self.assertNotIn("Try another look", text)
        self.assertNotIn("data-surprise", text)
        self.assertNotIn("Colour palette", text)
        self.assertIn("Use my own colours", text)                   # Premium's own colours stay

    def test_typography_is_shown_in_the_real_fonts(self):
        uid = self.new_event()
        text = self.c.get(f"/dashboard/events/{uid}/setup/2").text
        self.assertIn('class="choice font-choice"', text)
        self.assertRegex(text, r'font-choice__names" style="font-family:&#x27;Instrument Serif&#x27;|font-choice__names" style="font-family:\'Instrument Serif\'')
        self.assertIn(">Emma &amp; Daniel</span>", text)            # their own names, in each style
        self.assertIn("More typography (", text)
        link = next(h for h in re.findall(r'<link rel="stylesheet" href="(https://fonts.googleapis.com/css2\?[^"]+)"', text) if "text=" in h)
        self.assertIn("family=Pinyon+Script", link)
        self.assertIn("&amp;text=", link)                           # only the letters shown are downloaded
        self.assertEqual(text.count('name="font_pair"'), 16)

    def test_saving_keeps_the_palette_chosen_earlier(self):
        uid = self.new_event()
        ev_id = db.val("SELECT id FROM events WHERE uid = ?", (uid,))
        db.run("UPDATE events SET design = ? WHERE id = ?", (db.dumps({"palette": "burgundy"}), ev_id))
        r = self.c.post(f"/dashboard/events/{uid}/setup/2", {"template": "ribbon", "font_pair": "playfair-lato", "background": "plain", "nav": "stay"})
        self.assertEqual(r.status, 303)
        design = db.loads(db.val("SELECT design FROM events WHERE id = ?", (ev_id,)), {})
        self.assertEqual(design["palette"], "burgundy")
        self.assertEqual(design["font_pair"], "playfair-lato")

    def test_heritage_keeps_its_cultural_editions(self):
        uid = self.new_event("heritage", "traditional-wedding")
        text = self.c.get(f"/dashboard/events/{uid}/setup/2").text
        self.assertIn("Cultural style", text)
        self.assertEqual(text.count('name="palette"'), 8)            # the classic colours and seven cultures
        self.assertNotIn("Classic colours", text)


class PhotoUploadTest(unittest.TestCase):
    def setUp(self):
        self.app = fresh_app("photos")
        self.c = Client(self.app)
        make_user()
        login(self.c)
        r = self.c.post("/create", {"category": "white-wedding", "template": "ribbon", "hosts": "Emma & Daniel"})
        self.uid = r.location.split("/events/")[1].split("/")[0]
        self.ev_id = db.val("SELECT id FROM events WHERE uid = ?", (self.uid,))

    def up(self, kind, data=None, client=None):
        import json
        r = (client or self.c).multipart(f"/dashboard/events/{self.uid}/upload/{kind}", {}, {"file": ("p.png", data or tiny_png(), "image/png")})
        return r, (json.loads(r.text) if r.header("Content-Type") == "application/json" else None)

    def design(self):
        return db.loads(db.val("SELECT design FROM events WHERE id = ?", (self.ev_id,)), {})

    def test_design_step_photos_upload_as_soon_as_they_are_chosen(self):
        text = self.c.get(f"/dashboard/events/{self.uid}/setup/2").text
        for kind in ("hero", "background", "logo"):
            self.assertIn(f'data-instant-upload="{kind}"', text)
            self.assertIn(f'data-upload-url="/dashboard/events/{self.uid}/upload/{kind}"', text)
        self.assertIn("data-keep-png", text)                                   # logos keep their transparency

    def test_main_photo_shows_in_the_preview_with_its_focal_point(self):
        r, j = self.up("hero")
        self.assertEqual(r.status, 200)
        self.assertTrue(j["ok"])
        self.assertIn("data-focus-pick", j["html"])
        self.assertIn(j["url"], self.c.get(f"/dashboard/events/{self.uid}/preview").text)
        self.assertIn('id="ev-photo"', self.c.get(f"/dashboard/events/{self.uid}/preview").text)
        # a second photo replaces the first
        r, j2 = self.up("hero")
        self.assertEqual(db.val("SELECT COUNT(*) FROM uploads WHERE event_id = ? AND kind = 'hero'", (self.ev_id,)), 1)
        # the spot that stays in view
        self.c.post(f"/dashboard/events/{self.uid}/setup/2", {"template": "ribbon", "font_pair": "playfair-lato", "background": "paper",
                                                               "photo_focus": "30% 20%", "nav": "stay"})
        self.assertEqual(self.design()["photo_focus"], "30% 20%")
        self.assertIn("--ev-photo-pos:30% 20%;", self.c.get(f"/dashboard/events/{self.uid}/preview").text)
        self.c.post(f"/dashboard/events/{self.uid}/setup/2", {"template": "ribbon", "photo_focus": "url(x) 1%", "nav": "stay"})
        self.assertNotIn("photo_focus", self.design())                         # nonsense is never stored

    def test_background_photo_shows_behind_the_welcome(self):
        r, j = self.up("background")
        self.assertTrue(j["ok"])
        self.assertEqual(j["background"], "image")
        self.assertEqual(self.design()["background"], "image")
        page = self.c.get(f"/dashboard/events/{self.uid}/preview").text
        self.assertRegex(page, r'<body class="[^"]*bg-image[^"]*has-bg-photo')
        self.assertIn(f"--ev-bg-image:url('{j['url']}')", page)

    def test_logo_shows_whole_above_the_names_in_every_template(self):
        r, j = self.up("logo")
        self.assertTrue(j["ok"])
        from app.eventsite.invites import LAYOUTS
        for tpl in ("ribbon", "nguni", "glitter", "heritage"):
            db.run("UPDATE events SET template = ? WHERE id = ?", (tpl, self.ev_id))
            page = self.c.get(f"/dashboard/events/{self.uid}/preview").text
            self.assertIn(f'<div class="iv-crest"><img src="{j["url"]}" alt=""></div>', page, tpl)
        self.assertTrue(set(LAYOUTS) >= {"ribbon", "nguni", "glitter", "heritage"})

    def test_upload_refuses_strangers_and_non_images(self):
        r, j = self.up("hero", b"definitely not a picture")
        self.assertEqual(r.status, 400)
        self.assertFalse(j["ok"])
        self.assertIn("JPG, PNG, WebP or GIF", j["error"])
        self.assertEqual(self.c.multipart(f"/dashboard/events/{self.uid}/upload/gallery", {}, {"file": ("p.png", tiny_png(), "image/png")}).status, 404)
        other = Client(self.app)
        make_user("someone@example.com")
        login(other, "someone@example.com")
        r, j = self.up("hero", client=other)
        self.assertIn(r.status, (403, 404))
        self.assertEqual(db.val("SELECT COUNT(*) FROM uploads WHERE event_id = ?", (self.ev_id,)), 0)

    def test_gallery_photos_are_shrunk_before_they_upload(self):
        db.run("UPDATE events SET paid_package = 'premium' WHERE id = ?", (self.ev_id,))
        text = self.c.get(f"/dashboard/events/{self.uid}/setup/7").text
        self.assertIn('name="gallery" multiple', text)
        self.assertIn("data-shrink", text)


if __name__ == "__main__":
    unittest.main()


class HelpersTest(unittest.TestCase):
    """The readable "No list yet" note, helpers that glint, and suggestions Tab copies into a box."""
    def setUp(self):
        self.app = fresh_app("helpers")
        self.c = Client(self.app)
        make_user()
        login(self.c)

    def new_event(self, category="white-wedding", template="ribbon", hosts="Emma & Daniel"):
        r = self.c.post("/create", {"category": category, "template": template, "hosts": hosts})
        return r.location.split("/events/")[1].split("/")[0]

    def attr(self, text, name, attr):
        tag = re.search(r'<(?:input|textarea)[^>]*\sname="%s"[^>]*>' % name, text)
        self.assertIsNotNone(tag, name)
        a = re.search(r'\s%s="([^"]*)"' % attr, tag.group(0))
        return html.unescape(a.group(1)) if a else None

    def test_no_list_yet_note_is_easy_to_read(self):
        text = self.c.get(f"/dashboard/events/{self.new_event()}/setup/3").text
        self.assertIn('<div class="notice notice--tip">', text)
        self.assertIn("<b>No list yet? That's fine.</b>", text)
        self.assertNotIn('<p class="small muted">No list yet', text)

    def test_helpers_that_write_for_you_glint(self):
        uid = self.new_event()
        self.assertRegex(self.c.get(f"/dashboard/events/{uid}/setup/4").text, r'class="btn btn--magic btn--sm" type="submit" name="nav" value="sample"')
        design = self.c.get(f"/dashboard/events/{uid}/setup/2").text
        self.assertIn('class="btn btn--magic btn--sm" type="button" data-fill=', design)

    def test_wording_boxes_suggest_what_the_website_shows_when_empty(self):
        uid = self.new_event()
        text = self.c.get(f"/dashboard/events/{uid}/setup/2").text
        invitation = "Together with their families, Emma & Daniel invite you to share in the joy of their celebration."
        self.assertEqual(self.attr(text, "w_invitation", "data-suggest"), invitation)
        self.assertEqual(self.attr(text, "w_invitation", "placeholder"), invitation)
        self.assertEqual(self.attr(text, "w_welcome", "data-suggest"), "We're getting married")
        self.assertEqual(self.attr(text, "w_closing", "data-suggest"), "We can't wait to celebrate with you.")
        self.assertEqual(self.attr(text, "monogram", "data-suggest"), "ED")       # the initials the template uses
        self.assertIn("<kbd>Tab</kbd>", text)
        preview = self.c.get(f"/dashboard/events/{uid}/preview").text            # the same words on the website
        self.assertIn("Together with their families, Emma &amp; Daniel invite you to share in the joy", preview)

    def test_event_name_suggests_the_automatic_name(self):
        text = self.c.get(f"/dashboard/events/{self.new_event()}/setup/1").text
        self.assertEqual(self.attr(text, "name", "data-suggest"), "Emma & Daniel's wedding")
        self.assertIn('"white-wedding": "wedding"', self.attr(text, "name", "data-suggest-name"))

    def test_extras_suggestions_suit_the_occasion(self):
        wedding = self.c.get(f"/dashboard/events/{self.new_event()}/setup/7").text
        self.assertIn("honeymoon fund", self.attr(wedding, "gift_note", "data-suggest"))
        self.assertIn("Unplugged ceremony", self.attr(wedding, "instructions", "data-suggest"))
        self.assertEqual(self.attr(wedding, "dress_code_notes", "data-suggest-key"), "dress_code")
        self.assertIn('"Black tie": "Floor-length gowns', self.attr(wedding, "dress_code_notes", "data-suggest-map"))
        funeral = self.c.get(f"/dashboard/events/{self.new_event('funeral', 'ribbon', 'Gogo Nomsa Dlamini')}/setup/7").text
        self.assertIsNone(self.attr(funeral, "gift_note", "data-suggest"))           # no gift wording for a funeral
        self.assertEqual(self.attr(funeral, "gift_note", "placeholder"), "How guests can give, if they'd like to")
        self.assertIsNone(self.attr(funeral, "instructions", "data-suggest"))
        self.assertNotIn("honeymoon", funeral)


class SignatureFinishTest(unittest.TestCase):
    """Item 16: every invitation template gets the same premium finish (light, halo, numbered sections, a
    signed footer, a reading line and an RSVP shortcut), and the review step shows the website on devices."""
    ACTIVE = ("festive", "matcha", "heritage", "nguni", "ribbon", "weave", "teddy", "reveal", "glitter", "cheers", "memorial")

    def setUp(self):
        self.app = fresh_app("signature")
        self.c = Client(self.app)

    def test_every_active_template_has_the_finish(self):
        for slug in self.ACTIVE:
            text = self.c.get(f"/templates/{slug}/preview").text
            body = re.search(r'<body class="([^"]*)"', text)
            self.assertIsNotNone(body, slug)
            self.assertIn("ev-sig", body.group(1).split(), slug)
            self.assertIn('class="sig-light"', text, slug)
            self.assertIn('class="sig-progress"', text, slug)
            self.assertIn('class="sig-rail"', text, slug)
            self.assertIn('<header class="ev-h" data-n="01">', text, slug)          # numbered sections
            self.assertIn('data-n="02"', text, slug)
            self.assertIn('class="ev-foot__sign"', text, slug)                       # the names sign the footer
            if slug not in ("glitter", "memorial"):                                   # no card to tilt; and not at a funeral
                self.assertIn("data-tilt", text, slug)                               # the invitation tilts
            self.assertIn('class="sig-halo"', text, slug)

    def test_dust_only_where_the_design_has_none_of_its_own(self):
        for slug in ("festive", "glitter", "cheers", "reveal"):                       # snow, sparks and confetti already
            self.assertNotIn('class="sig-dust"', self.c.get(f"/templates/{slug}/preview").text, slug)
        for slug in ("ribbon", "nguni", "matcha"):
            self.assertIn('class="sig-dust"', self.c.get(f"/templates/{slug}/preview").text, slug)

    def test_rsvp_shortcut_but_never_on_a_memorial(self):
        self.assertIn('class="sig-rsvp" href="#rsvp" data-sig-rsvp hidden', self.c.get("/templates/ribbon/preview").text)
        self.assertNotIn("data-sig-rsvp", self.c.get("/templates/memorial/preview").text)

    def test_menu_and_programme_headings_keep_their_spacing(self):
        """`.ev h3/h4 { margin: 0 }` used to flatten the menu's course labels and the programme's groups."""
        from pathlib import Path
        css = (Path(__file__).resolve().parent.parent / "static/css/eventsite.css").read_text()
        self.assertIn(".ev .ev-menu__course { margin: 22px 0 8px;", css)
        self.assertIn(".ev .ev-prog__group { margin: 28px 0 12px;", css)

    def test_review_step_shows_the_website_on_a_laptop_and_a_phone(self):
        make_user()
        login(self.c)
        r = self.c.post("/create", {"category": "white-wedding", "template": "ribbon", "hosts": "Emma & Daniel"})
        uid = r.location.split("/events/")[1].split("/")[0]
        text = self.c.get(f"/dashboard/events/{uid}/setup/8").text
        self.assertIn('<section class="showroom"', text)
        self.assertLess(text.index('class="showroom"'), text.index('class="price-grid"'))   # before the prices
        self.assertIn(f'<iframe src="/dashboard/events/{uid}/preview?thumb=1" width="1440"', text)
        self.assertRegex(text, rf'<iframe src="/dashboard/events/{uid}/preview\?thumb=1" width="390"[^>]*data-autoscroll')
        self.assertIn("<b>The Ribbon design</b>", text)
        self.assertIn("<b>A personal RSVP link</b>", text)
        self.assertIn("<b>Private</b>: kept out of search engines", text)
        showroom = re.search(r'<section class="showroom".*?</section>', text, re.S).group(0)
        self.assertNotIn("Waze", showroom)                                       # no pin yet, so no Waze promise
        # on the devices: no strip across the top, but an unpaid draft keeps its watermark
        thumb = self.c.get(f"/dashboard/events/{uid}/preview?thumb=1").text
        self.assertNotIn('class="ev-banner', thumb)
        self.assertIn('class="ev-watermark"', thumb)
        self.assertIn('class="ev-banner ev-banner--draft"', self.c.get(f"/dashboard/events/{uid}/preview").text)


class TestimonialsTest(unittest.TestCase):
    """Item 17: reviews come only from hosts with a paid website (or from the team, with the host's permission),
    show only once approved, and the host can change or take theirs down at any time."""
    QUOTE = "Our guests kept saying how easy it was to RSVP, and the seating chart saved us hours."

    def setUp(self):
        from app import events
        self.app = fresh_app("reviews")
        self.c = Client(self.app)
        self.user = make_user()
        login(self.c)
        self.ev = events.create(self.user["id"], "white-wedding", "ribbon", "Emma & Daniel's wedding", "Emma & Daniel")

    def pay(self, days=-3):
        from datetime import date, timedelta
        from app import events
        events.touch(self.ev["id"], paid_package="premium", status="published", published_at=db.now(),
                     event_date=(date.today() + timedelta(days=days)).isoformat())

    def submit(self, **over):
        data = {"quote": self.QUOTE, "rating": "5", "name": "Thandi M.", "occasion": "Wedding", "city": "Durban", "consent": "1"}
        data.update(over)
        return self.c.post("/dashboard/review", data)

    def admin(self):
        make_user("boss@example.com", role="admin")
        a = Client(self.app)
        login(a, "boss@example.com")
        return a

    def test_only_hosts_with_a_paid_website_can_review(self):
        text = self.c.get("/dashboard/review").text
        self.assertIn("Reviews open once your website is paid for", text)
        self.assertNotIn('name="quote"', text)
        self.submit()
        self.assertEqual(db.val("SELECT COUNT(*) FROM testimonials"), 0)
        self.assertNotIn("Share a few words", self.c.get("/dashboard").text)

    def test_a_review_waits_for_approval_then_shows_on_the_website(self):
        self.pay()
        self.assertIn("How did we do?", self.c.get("/dashboard").text)          # their event has happened
        form = self.c.get("/dashboard/review").text
        self.assertIn('value="Thandi M."', form)                                  # first name and initial
        self.assertIn('value="Wedding"', form)
        self.assertEqual(self.submit().status, 303)
        t = db.one("SELECT * FROM testimonials")
        self.assertEqual((t["status"], t["source"], t["rating"], t["event_id"]), ("pending", "customer", 5, self.ev["id"]))
        self.assertNotIn("How did we do?", self.c.get("/dashboard").text)       # asked once
        self.assertNotIn("What hosts say", Client(self.app).get("/").text)      # nothing before approval
        a = self.admin()
        self.assertIn("1 review to approve", a.get("/admin").text)
        a.post(f"/admin/testimonials/{t['id']}", {"action": "approve"})
        home = Client(self.app).get("/").text
        self.assertIn("What hosts say", home)
        self.assertIn(self.QUOTE, home)
        self.assertIn("Verified host", home)
        self.assertIn('aria-label="5 out of 5 stars"', home)
        self.assertIn(self.QUOTE, Client(self.app).get("/pricing").text)
        self.assertIn(self.QUOTE, Client(self.app).get("/reviews").text)
        self.assertIn("/reviews", Client(self.app).get("/sitemap.xml").text)

    def test_before_the_event_the_ask_is_a_quiet_line(self):
        self.pay(days=30)
        dash = self.c.get("/dashboard").text
        self.assertNotIn("How did we do?", dash)
        self.assertIn("Share a few words", dash)

    def test_permission_is_required(self):
        self.pay()
        self.assertIn("Tick the box to let us show your review", self.submit(consent="").text)
        self.assertIn("Your review must be at least 20 characters", self.submit(quote="Lovely!").text)
        self.assertEqual(db.val("SELECT COUNT(*) FROM testimonials"), 0)

    def test_changed_words_are_checked_again_and_the_host_can_take_it_down(self):
        self.pay()
        self.submit()
        t_id = db.val("SELECT id FROM testimonials")
        db.run("UPDATE testimonials SET status = 'approved', featured = 1 WHERE id = ?", (t_id,))
        self.submit(quote="Even better than we hoped: the reminders brought in the last twenty replies.")
        t = db.one("SELECT * FROM testimonials WHERE id = ?", (t_id,))
        self.assertEqual((t["status"], t["featured"]), ("pending", 0))
        self.c.post("/dashboard/review", {"action": "remove"})
        self.assertEqual(db.val("SELECT COUNT(*) FROM testimonials"), 0)

    def test_the_team_adds_words_a_host_sent_only_with_permission(self):
        a = self.admin()
        words = {"quote": "The website made our lobola day so much calmer for both families.", "name": "Sipho D.",
                 "occasion": "Lobola", "city": "Soweto", "source_note": "WhatsApp from Sipho, 3 December 2026"}
        self.assertIn("Only add words the host agreed", a.post("/admin/testimonials", words).text)
        a.post("/admin/testimonials", dict(words, consent="1"))
        t = db.one("SELECT * FROM testimonials")
        self.assertEqual((t["status"], t["source"]), ("approved", "team"))
        home = Client(self.app).get("/").text
        self.assertIn("so much calmer for both families", home)
        self.assertNotIn("Verified host", home)                                  # not written in a paid host's own account
        self.assertNotIn("WhatsApp from Sipho", home)                            # where it came from is never shown

    def test_customers_cannot_moderate(self):
        self.pay()
        self.submit()
        t_id = db.val("SELECT id FROM testimonials")
        self.assertEqual(self.c.post(f"/admin/testimonials/{t_id}", {"action": "approve"}).status, 403)
        self.assertEqual(db.val("SELECT status FROM testimonials"), "pending")

    def test_the_post_event_email_asks_for_a_review(self):
        from app import events, notify
        from app.services import email as mail
        self.assertIn("[button: Share your experience | {{review_url}}]", mail.template("post_event")["body"])
        self.assertTrue(notify.event_vars(events.by_id(self.ev["id"]))["review_url"].endswith("/dashboard/review"))

    def test_a_deletion_request_takes_the_review_down_at_once(self):
        self.pay()
        self.submit()
        db.run("UPDATE testimonials SET status = 'approved'")
        db.insert("orders", {"uid": "ord_review", "user_id": self.user["id"], "event_id": self.ev["id"], "package_code": "premium",
                             "description": "Premium Experience", "amount_cents": 986_000, "currency": "ZAR", "status": "paid",
                             "gateway": "sandbox", "mode": "sandbox", "created_at": db.now(), "updated_at": db.now(), "paid_at": db.now()})
        self.c.post("/account", {"action": "delete", "confirm_email": "organiser@example.com"})
        self.assertEqual(db.val("SELECT status FROM testimonials"), "hidden")
        self.assertNotIn(self.QUOTE, Client(self.app).get("/").text)
