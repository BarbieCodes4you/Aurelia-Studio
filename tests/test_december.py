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
        from app.eventsite import themes
        self.assertEqual(text.count('name="font_pair"'), len(themes.FONT_PAIRS))      # every style is on offer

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
    """Item 16: every invitation template gets the same premium finish (light, a living opening, glass sections, a
    signed footer, a reading line and an RSVP shortcut), and the review step shows the website on devices."""
    ACTIVE = ("festive", "matcha", "heritage", "nguni", "ribbon", "weave", "teddy", "reveal", "glitter", "cheers", "memorial")
    # what drifts through each opening (None: its own art moves instead)
    LIGHT = {"festive": "snow", "matcha": "bubbles", "nguni": "gold", "teddy": "gold", "reveal": "confetti", "glitter": "spots",
             "cheers": "fizz", "memorial": "petals", "heritage": None, "ribbon": None, "weave": None}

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
            self.assertRegex(text, rf'<header class="\w\w-hero" id="welcome" data-stage="{slug}"', slug)    # it opens on a stage
            self.assertIn("/static/js/studio.js", text, slug)                                            # that answers the pointer
            self.assertNotRegex(text, r'<(?:section|header|h2)[^>]* data-n=', slug)   # no number behind section titles (it ran through them on phones)
            self.assertIn('class="ev-foot__sign"', text, slug)                       # the names sign the footer

    def test_each_opening_has_its_own_light(self):
        for slug, kind in self.LIGHT.items():
            text = self.c.get(f"/templates/{slug}/preview").text
            stage = text[text.index('id="welcome"'):text.index("</header>", text.index('id="welcome"'))]
            layers = re.findall(r'<canvas class="sx-fx[^"]*" data-fx="(\w+)"[^>]*>', stage)
            self.assertEqual(layers[:1], [kind] if kind else [], slug)
            self.assertNotIn('class="sig-dust"', text, slug)                          # the plain dust is Terracotta's now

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


class TraditionalWeddingRedesignTest(unittest.TestCase):
    """The Traditional wedding template: a cowhide envelope that opens on the invitation, and the same cowhide, gold
    seals, pampas and baskets carried down the page, each part of the day in its own setting."""

    def setUp(self):
        self.app = fresh_app("nguni-redesign")
        self.c = Client(self.app)
        self.text = self.c.get("/templates/nguni/preview").text

    def section(self, key):
        m = re.search(rf'<section class="ev-sec ev-sec--{key} ([^"]*)".*?</section>', self.text, re.S)
        self.assertIsNotNone(m, key)
        return m.group(1).split(), m.group(0)

    def test_the_envelope_opens_on_the_invitation(self):
        stage = self.text[self.text.index('data-stage="nguni"'):self.text.index("</header>", self.text.index('data-stage="nguni"'))]
        for mark in ('class="nv-pocket"', 'class="nv-flap"', 'class="nv-flap__seal"', "/brown-hide/hide.webp", "/brown-hide/hide2.webp",
                     "/brown-hide/seal.webp", "/brown-hide/pampas.webp", "/brown-hide/rings.webp", "/brown-hide/baskets.webp"):
            self.assertIn(mark, stage, mark)
        card = re.search(r'<article class="nv-card".*?</article>', stage, re.S).group(0)
        for words in ("Lerato", "Sipho", "The Dlamini family", 'href="#rsvp"', 'href="#venue"'):
            self.assertIn(words, card, words)

    def test_each_part_of_the_day_has_its_own_setting(self):
        for key, band in (("countdown", "st-band--deep"), ("menu", "st-band--tint"), ("rsvp", "st-band--deep")):
            self.assertIn(band, self.section(key)[0], key)
        for key in ("countdown", "rsvp"):                                    # dark bands with a cowhide edge above and below
            self.assertIn("nv-edge--t", self.section(key)[1], key)
            self.assertIn("nv-edge--b", self.section(key)[1], key)
        count = self.section("countdown")[1]
        self.assertEqual(len(re.findall(r'<span class="st-slab" aria-hidden="true"><img src="[^"]*/seal(?:-s)?\.webp', count)), 4)   # each number on a gold seal
        self.assertIn('class="st-when"', count)                              # the day and the place under the countdown
        self.assertIn("/rings.webp", re.search(r'<div class="st-emblem".*?</div>', self.section("invitation")[1], re.S).group(0))
        self.assertIn("/seal.webp", re.search(r'<div class="st-reply__emblem".*?</div>', self.section("rsvp")[1], re.S).group(0))
        self.assertIn('class="st-map__pin"', self.section("venue")[1])
        self.assertIn("/baskets.webp", self.section("dress_code")[1])
        for art in ("hide", "baskets", "pampas", "seal", "rings"):           # a sample gallery shows the suite's materials
            self.assertIn(f"/{art}.webp", self.section("gallery")[1], art)
        for kicker in ("Until the day", "Where to be", "On the day", "At the table", "Kindly reply", "Get in touch"):
            self.assertIn(f'<p class="ev-kicker">{kicker}</p>', self.text, kicker)

    def test_the_page_follows_the_order_of_the_day(self):
        order = re.findall(r'<section class="ev-sec ev-sec--(\w+)', self.text)
        self.assertEqual(order, ["invitation", "countdown", "venue", "programme", "menu", "dress_code", "rsvp",
                                 "seating", "gallery", "accommodation", "registry", "contact"])
        nav = re.search(r'<nav class="ev-nav iv-nav nv-nav".*?</nav>', self.text, re.S).group(0)
        links = re.findall(r'href="#(\w+)"', nav)
        self.assertEqual(links, [k for k in order if k != "countdown"])     # the menu at the top agrees
        # the practical notes sit side by side on wide screens
        info = re.search(r'<div class="st-info st-info--3">(.*?)</div></section></div>', self.text, re.S)
        self.assertIsNotNone(info)
        self.assertEqual(re.findall(r'ev-sec--(\w+)', info.group(1)), ["accommodation", "registry", "contact"])

    def test_no_id_is_used_twice(self):
        ids = re.findall(r'\sid="([^"]+)"', self.text)
        self.assertEqual(sorted(k for k in set(ids) if ids.count(k) > 1), [])

    def test_sections_with_nothing_to_show_are_left_out(self):
        from app.eventsite import demo, render as R
        ev = demo.demo_event("nguni", "weddings")
        ev["_functions"] = ev["_functions"][:1]
        ev["_schedule"], ev["_menus"], ev["_gallery"], ev["_hero"] = [], [], [], ""
        ev["info"].update(registry=[], accommodation=[], gift_note="", dress_code="", dress_code_notes="", drinks="")
        text = R.render(ev, "demo", None, None)
        self.assertEqual(re.findall(r'<section class="ev-sec ev-sec--(\w+)', text),
                         ["invitation", "countdown", "venue", "rsvp", "seating", "contact"])
        self.assertIn('<div class="st-info st-info--1">', text)
        self.assertNotIn('class="iv-photo', text)                             # no photo: the letter stands alone
        self.assertIn('class="st-emblem"', text)

    def test_long_names_are_set_smaller_not_broken_mid_word(self):
        """The names are as large as their longest line allows (studio.fit), and a line never holds less than a whole word."""
        from app.eventsite import studio
        size = lambda *names: dict(x.split(":") for x in studio.fit({"names": list(names), "theme": {"display": "Cormorant Garamond"}}, (1.7, 1.35)).split(";"))
        short, long_ = size("Lerato", "Sipho"), size("Nomvuselelo Thandeka", "Sipho")
        for k in ("--len", "--mlen"):
            self.assertGreater(float(long_[k]), float(short[k]), k)           # more letters to a line: smaller letters
            self.assertGreaterEqual(float(long_[k]), round(studio.room("Nomvuselelo"), 2), k)
        self.assertGreaterEqual(float(size("Ntokozo-Nomaswazi")["--len"]), round(studio.room("Ntokozo-Nomaswazi"), 2))
        self.assertEqual(float(size()["--lines"]), 1)                         # no names yet: one line, no error
        from pathlib import Path
        css = (Path(__file__).resolve().parent.parent / "static/css/studio.css").read_text()
        self.assertRegex(css, r"\.ev \.sx-names \{[^}]*font-size: min\(calc\(var\(--sx-wide, 88vw\) / var\(--len\) / var\(--gw\)\)")

    def test_the_layout_stays_inside_the_screen_and_the_gallery_has_no_holes(self):
        """Checked in a browser on phones and laptops too; these rules are what make it so."""
        from pathlib import Path
        from app.eventsite.suite import spans
        root = Path(__file__).resolve().parent.parent / "static/css"
        self.assertRegex((root / "studio.css").read_text(), r"\[data-stage\] \{[^}]*overflow: clip")      # the art never widens the page
        self.assertRegex((root / "suite.css").read_text(), r"\.st-sec \{[^}]*overflow-x: clip|\.st-body \{[^}]*overflow-x: clip|\.st-body \{[^}]*overflow: clip")
        sizes = {"g-41": (4, 2), "g-21": (2, 1), "g-22": (2, 2), "g-12": (1, 2), "g-11": (1, 1)}              # suite.css, on a laptop
        phone = {"g-41": (2, 1), "g-21": (2, 1), "g-22": (2, 2), "g-12": (1, 2), "g-11": (1, 1)}              # two columns
        for n in range(1, 25):
            tiles = spans(n)
            self.assertEqual(len(tiles), n)
            for columns, of in ((4, sizes), (2, phone)):
                self.assertEqual(self.holes([of[t.split()[0]] for t in tiles], ["g-r" in t and columns == 4 for t in tiles], columns), 0, (n, columns, tiles))

    @staticmethod
    def holes(tiles, right, columns) -> int:
        """Lay tiles out the way `grid-auto-flow: dense` does, and count the empty cells."""
        taken = set()
        for (w, h), r in zip(tiles, right):
            y = 0
            while True:
                x = next((x for x in ([2] if r else range(columns - w + 1))
                          if not any((x + i, y + j) in taken for i in range(w) for j in range(h))), None)
                if x is not None:
                    break
                y += 1
            taken |= {(x + i, y + j) for i in range(w) for j in range(h)}
        return columns * (max(y for _, y in taken) + 1) - len(taken)


class TemplateSuiteTest(unittest.TestCase):
    """The ten other invitation templates below their openings: one suite of sections (a letter, a countdown in a room
    of its own, the venue on a little 3D town, the programme, the menu, a reply form and a bento gallery), each laid
    out, coloured and furnished by its own design."""
    DESIGNS = {"festive": "fs", "matcha": "mt", "heritage": "cu", "ribbon": "rb", "weave": "wv",
               "teddy": "tb", "reveal": "rv", "glitter": "gl", "cheers": "cs", "memorial": "mm"}
    # every piece of 3D art a design brings (static/img/studio/<design>/<its first palette>/)
    ART = {"festive": ("bauble1", "bauble2", "bauble3", "bauble4", "canes", "pine", "gift", "bow"),
           "matcha": ("latte", "pball", "whisk", "berry", "bubble", "bow"),
           "heritage": ("medal", "strand", "band", "panel", "emblem"),
           "ribbon": ("bow", "wave", "curl", "pearls", "pearl"),
           "weave": ("threads", "cloth", "tassel", "seal"),
           "teddy": ("bear_body", "bear_arm", "bear_head", "bear_face", "bear_eyes", "bear_bow", "cloud", "moon", "balloon_a", "balloon_w"),
           "reveal": ("qmark", "bunch_a", "bunch_b", "balloon_a", "balloon_b"),
           "glitter": ("disco", "foilstar", "foil_2", "foil_1"),
           "cheers": ("toast", "bottle", "coupe", "cork"),
           "memorial": ("candles", "flame", "lilies", "sprig", "petal1")}

    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("template-suite")
        cls.c = Client(cls.app)
        cls.pages = {d: cls.c.get(f"/templates/{d}/preview").text for d in cls.DESIGNS}

    def test_every_design_follows_the_order_of_the_day(self):
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent
        for d, p in self.DESIGNS.items():
            text = self.pages[d]
            self.assertIn(f'<div class="st-body {p}-suite', text, d)
            self.assertIn(f"css/skins/{d}.css", text, d)                                   # its own skin
            self.assertTrue((root / f"static/css/skins/{d}.css").stat().st_size > 2000, d)
            order = re.findall(r'<section class="ev-sec ev-sec--(\w+) st-sec', text)
            self.assertEqual(len(order), text.count('<section class="ev-sec '), d)           # every section belongs to the suite
            want = [k for k in ("invitation", "countdown", "venue", "programme", "menu", "dress_code", "rsvp",
                                "seating", "gallery", "accommodation", "registry", "contact") if k in order]
            self.assertEqual(order, want, d)
            self.assertGreaterEqual(len(order), 9, d)
            self.assertEqual("countdown" in order, d != "memorial", d)                    # no countdown to a funeral
            self.assertIn('class="st-map"', text, d)                                       # the 3D town
            self.assertIn('class="st-reply__emblem"', text, d)

    def test_no_two_designs_read_the_same_way(self):
        """Each design chooses how its letter, headings, countdown, programme and menu are laid out."""
        lays = {d: re.search(rf'<div class="st-body {p}-suite ([^"]*)"', self.pages[d]).group(1).replace(" st-dark", "") for d, p in self.DESIGNS.items()}
        for d, lay in lays.items():
            for part in ("lt-", "hd-", "pg-", "mn-", "rs-") + (() if d == "memorial" else ("ct-",)):
                self.assertEqual(len([c for c in lay.split() if c.startswith(part)]), 1, (d, part, lay))
        self.assertGreaterEqual(len(set(lays.values())), 7, lays)

    def test_each_design_brings_its_own_art(self):
        from app.eventsite import themes
        for d, names in self.ART.items():
            first = themes.palettes(d)[0][0]
            for name in names:
                self.assertRegex(self.pages[d], rf"/static/img/studio/{d}/{first}/{name}(?:-s)?\.webp", (d, name))
            others = set(re.findall(r"/static/img/studio/(\w+)/", self.pages[d])) - {d}
            self.assertEqual(others, set(), d)                                             # and nobody else's
        self.assertIn("Order of service", self.pages["memorial"])
        self.assertIn("Counting the sleeps", self.c.get("/templates/teddy/preview?group=baby").text)

    def test_art_is_decoration_and_the_words_are_real(self):
        """Pictures carry no meaning of their own (empty alt, hidden from screen readers) and the names are text."""
        for d, text in self.pages.items():
            for tag in re.findall(r'<img[^>]*src="/static/img/studio/[^>]*>', text):
                self.assertIn('alt=""', tag, d)
                self.assertRegex(tag, r'width="\d+" height="\d+"', d)                     # room is kept for it while it loads
            self.assertEqual(len(re.findall(r"<h1[ >]", text)), 1, d)
            heading = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S).group(1)
            self.assertTrue(re.sub(r"<[^>]+>|\s|&\w+;", "", heading), d)

    def test_no_id_is_used_twice_in_any_palette(self):
        """In every palette, with art or without: a repeated id would send a link, or a label, to the wrong place."""
        from app.eventsite import themes
        for d in self.DESIGNS:
            for pal in themes.palettes(d):
                text = self.c.get(f"/templates/{d}/preview?palette={pal[0]}").text
                ids = re.findall(r'\sid="([^"]+)"', text)
                self.assertEqual(sorted(k for k in set(ids) if ids.count(k) > 1), [], (d, pal[0]))

    def test_dark_palettes_and_the_palette_are_marked_on_the_page(self):
        body = lambda text: re.search(r'<body class="([^"]+)"', text).group(1).split()
        self.assertIn("ev-dark", body(self.pages["glitter"]))
        self.assertIn("pal-silver", body(self.pages["glitter"]))
        self.assertNotIn("ev-dark", body(self.pages["festive"]))
        self.assertIn("ev-dark", body(self.c.get("/templates/festive/preview?palette=evergreen").text))
        self.assertIn("st-dark", self.pages["cheers"])

    def test_sections_with_nothing_to_show_are_left_out(self):
        from app.eventsite import demo, render as R
        ev = demo.demo_event("cheers", "parties")
        ev["_functions"] = ev["_functions"][:1]
        ev["_schedule"], ev["_menus"], ev["_gallery"], ev["_hero"] = [], [], [], ""
        ev["info"].update(registry=[], accommodation=[], gift_note="", dress_code="", dress_code_notes="", drinks="")
        text = R.render(ev, "demo", None, None)
        self.assertEqual(re.findall(r'<section class="ev-sec ev-sec--(\w+)', text),
                         ["invitation", "countdown", "venue", "rsvp", "seating", "contact"])
        self.assertIn('<div class="st-info st-info--1">', text)
        self.assertNotIn('class="iv-photo', text)

    def test_motion_waits_for_visitors_who_welcome_it(self):
        """The openings, the suite and every skin keep their animations inside the no-preference block, like invites.css."""
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent / "static/css"
        for f in [root / "studio.css", root / "suite.css", *sorted((root / "skins").glob("*.css"))]:
            css, stack, outside = f.read_text(), [], []
            for i, ch in enumerate(css):
                if ch == "{":
                    start = max(css.rfind("}", 0, i), css.rfind("{", 0, i), css.rfind("*/", 0, i))
                    stack.append(css[start + 1:i].strip())
                elif ch == "}":
                    stack.pop()
                elif css.startswith("animation:", i) or css.startswith("animation-name:", i):
                    if not any("prefers-reduced-motion: no-preference" in sel for sel in stack):
                        outside.append(css[max(0, i - 60):i + 40])
            self.assertEqual(stack, [], f.name)                                            # every block closes
            self.assertEqual(outside, [], f.name)

    def test_unedited_descriptions_take_the_new_wording(self):
        from app import catalog
        now = {t[0]: t for t in catalog.TEMPLATES}
        for slug, olds in catalog._REFRESH_TEXT.items():
            for old in olds:                                                               # however long ago it was written
                self.assertNotEqual(old, now[slug][5], slug)
                db.run("UPDATE templates SET description = ?, direction = ? WHERE slug = ?", (old, catalog._REFRESH_DIRECTION.get(slug, now[slug][3]), slug))
                catalog.ensure_catalog()
                self.assertEqual((catalog.template(slug)["description"], catalog.template(slug)["direction"]), (now[slug][5], now[slug][3]), slug)
        self.assertIn("glass baubles", catalog.template("festive")["description"])
        db.run("UPDATE templates SET description = 'Our own words.', direction = 'Our own line' WHERE slug = 'cheers'")
        catalog.ensure_catalog()
        self.assertEqual(catalog.template("cheers")["description"], "Our own words.")      # an admin's wording stays
        self.assertEqual(catalog.template("cheers")["direction"], "Our own line")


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


class DoorCheckInTest(unittest.TestCase):
    """Item 18 (ideas from RSVPify): a door check-in list for the day, a private link for helpers,
    QR entry passes for guests who said yes, and calendar buttons after a yes."""

    def setUp(self):
        from app import events
        self.app = fresh_app("door")
        self.c = Client(self.app)
        self.user = make_user()
        login(self.c)
        ev = events.create(self.user["id"], "white-wedding", "ribbon", "Emma & Daniel's wedding", "Emma & Daniel")
        events.touch(ev["id"], paid_package="premium", selected_package="premium", status="published",
                     published_at=db.now(), event_date="2027-04-16", start_time="14:00", end_time="23:30",
                     venue=db.dumps({"name": "The Glasshouse", "address": "12 Oakridge Lane, Muldersdrift"}))
        self.ev = events.by_id(ev["id"])
        self.root = f"/dashboard/events/{self.ev['uid']}/door"
        self.yes = self.guest("Marike", "Sithole", "attending", plus_ones=1, children=1, email="marike@example.com")
        self.maybe = self.guest("Sipho", "Dlamini", "pending")

    def guest(self, first, last, status, **extra):
        from app import events
        now = db.now()
        gid = db.insert("guests", {"event_id": self.ev["id"], "token": events.new_guest_token(), "first_name": first,
                                   "last_name": last, "status": status, "plus_ones_allowed": extra.get("plus_ones", 0),
                                   "children_allowed": extra.get("children", 0), "created_at": now, "updated_at": now, **extra})
        return db.one("SELECT * FROM guests WHERE id = ?", (gid,))

    def here(self, g):
        return db.val("SELECT checked_in_at FROM guests WHERE id = ?", (g["id"],))

    def settings(self, action):
        return self.c.post(self.root + "/settings", {"action": action})

    def fresh_event(self):
        from app import events
        return events.by_id(self.ev["id"])

    def test_the_door_list_ticks_guests_in_and_counts_people(self):
        self.assertIn(f'href="/dashboard/events/{self.ev["uid"]}/door"', self.c.get(f"/dashboard/events/{self.ev['uid']}/guests").text)
        page = self.c.get(self.root)
        self.assertEqual(page.status, 200)
        self.assertIn("noindex", page.header("X-Robots-Tag"))
        self.assertIn("Marike Sithole", page.text)
        self.assertIn("Party of 3", page.text)                    # herself, a plus-one and a child
        self.assertIn("No reply yet", page.text)                  # Sipho hasn't replied, but can still be let in
        self.assertNotIn("marike@example.com", page.text)         # the door never shows contact details
        r = self.c.post(f"{self.root}/{self.yes['id']}", {"action": "in"}, headers={"Accept": "application/json"})
        j = r.json() if hasattr(r, "json") else __import__("json").loads(r.text)
        self.assertTrue(j["here"])
        self.assertEqual((j["counts"]["here"], j["counts"]["people"], j["counts"]["to_arrive"]), (3, 3, 0))
        first = self.here(self.yes)
        self.c.post(f"{self.root}/{self.yes['id']}", {"action": "in"})   # a second tap keeps the first arrival time
        self.assertEqual(self.here(self.yes), first)
        self.assertIn("1 checked in at the door", self.c.get(f"/dashboard/events/{self.ev['uid']}/guests").text)
        self.c.post(f"{self.root}/{self.yes['id']}", {"action": "out"})
        self.assertIsNone(self.here(self.yes))
        state = __import__("json").loads(self.c.get(self.root + "/state").text)
        self.assertEqual(state["here"], {})
        self.assertEqual(state["total"], 2)

    def test_walk_ins_are_added_and_checked_in(self):
        self.c.post(self.root + "/walk-in", {"first_name": "Lindiwe", "last_name": "Khumalo", "people": "3"})
        g = db.one("SELECT * FROM guests WHERE first_name = 'Lindiwe'")
        self.assertEqual((g["status"], g["source"], g["plus_ones"]), ("attending", "door", 2))
        self.assertTrue(g["checked_in_at"])
        self.assertIn("Walk-in", self.c.get(self.root).text)
        self.assertIn("Walk-in at the door", self.c.get(f"/dashboard/events/{self.ev['uid']}/rsvps").text)

    def test_only_the_hosts_and_their_helpers_get_in(self):
        stranger = Client(self.app)
        make_user("someone@example.com")
        login(stranger, "someone@example.com")
        self.assertEqual(stranger.get(self.root).status, 404)
        self.assertEqual(stranger.post(f"{self.root}/{self.yes['id']}", {"action": "in"}).status, 404)
        self.assertIsNone(self.here(self.yes))
        from app import events
        events.touch(self.ev["id"], paid_package="essential", selected_package="essential")    # no guest management
        self.assertIn("Door check-in is part of the", self.c.get(self.root).text)
        self.assertEqual(self.c.post(f"{self.root}/{self.yes['id']}", {"action": "in"}).status, 403)

    def test_the_helper_link_works_without_an_account_until_it_is_changed(self):
        from app import events
        self.assertNotIn("door_key", self.fresh_event()["guest_settings"])
        self.settings("link_on")
        key = events.door_key(self.fresh_event())
        self.assertTrue(len(key) >= 20)
        helper = Client(self.app)
        page = helper.get(f"/events/{self.ev['slug']}/door/{key}")
        self.assertEqual(page.status, 200)
        self.assertIn("Marike Sithole", page.text)
        self.assertNotIn("Helpers and entry passes", page.text)        # the settings are the hosts' only
        self.assertEqual(helper.get(f"/events/{self.ev['slug']}/door/wrong-key").status, 404)
        helper.post(f"/events/{self.ev['slug']}/door/{key}/{self.yes['id']}", {"action": "in"})
        self.assertTrue(self.here(self.yes))
        helper.post(f"/events/{self.ev['slug']}/door/{key}/walk-in", {"first_name": "Ayanda", "people": "1"})
        self.assertEqual(db.val("SELECT source FROM guests WHERE first_name = 'Ayanda'"), "door")
        self.settings("link_new")                                    # the old link stops working at once
        self.assertEqual(helper.get(f"/events/{self.ev['slug']}/door/{key}").status, 404)
        self.assertEqual(helper.post(f"/events/{self.ev['slug']}/door/{key}/{self.yes['id']}", {"action": "out"}).status, 404)
        self.settings("link_off")
        self.assertEqual(events.door_key(self.fresh_event()), "")
        self.assertEqual(self.c.post(self.root + "/settings", {"action": "anything"}).status, 400)

    def test_entry_passes_for_guests_who_said_yes(self):
        from app import events
        invite = f"/events/{self.ev['slug']}/i/{self.yes['token']}"
        self.assertNotIn("Your entry pass", Client(self.app).get(invite).text)      # off until the hosts turn it on
        self.assertEqual(Client(self.app).get(invite + "/pass").status, 303)
        self.settings("passes_on")
        guest = Client(self.app)
        text = guest.get(invite).text
        self.assertIn("Your entry pass", text)
        self.assertIn("Admits 3", text)
        self.assertIn(f'href="{invite}/pass"', text)
        self.assertIn('class="sig-rsvp" href="' + invite + '/pass"', text)          # the floating pill opens it
        page = guest.get(invite + "/pass")
        self.assertEqual(page.status, 200)
        self.assertIn("Entry pass QR code for Marike Sithole", page.text)
        self.assertIn("no-store", page.header("Cache-Control"))
        png = guest.get(invite + "/pass.png")
        self.assertEqual(png.header("Content-Type"), "image/png")
        self.assertTrue(png.body.startswith(b"\x89PNG"))
        # no pass for a guest who hasn't said yes
        self.assertNotIn("Your entry pass", guest.get(f"/events/{self.ev['slug']}/i/{self.maybe['token']}").text)
        self.assertEqual(guest.get(f"/events/{self.ev['slug']}/i/{self.maybe['token']}/pass.png").status, 404)
        # the code checks a guest in but never opens their RSVP link
        code = events.pass_code(self.yes)
        self.assertNotIn(self.yes["token"], code)
        self.assertEqual(events.guest_by_pass(code)["id"], self.yes["id"])
        self.assertIsNone(events.guest_by_pass(code[:-1] + ("0" if code[-1] != "0" else "1")))
        self.assertIsNone(events.guest_by_pass(f"{self.maybe['id']}-{code.split('-')[1]}"))

    def test_scanning_a_pass(self):
        from app import events
        self.settings("passes_on")
        code = events.pass_code(self.yes)
        anyone = Client(self.app).get(f"/c/{code}")
        self.assertIn("This is an entry pass for", anyone.text)
        self.assertNotIn("Marike", anyone.text)                     # nothing personal for someone else
        self.assertEqual(Client(self.app).post(f"/c/{code}", {"action": "in"}).status, 200)
        self.assertIsNone(self.here(self.yes))
        self.assertEqual(Client(self.app).get("/c/1-0000000000000000").status, 404)
        card = self.c.get(f"/c/{code}").text                          # the hosts, signed in
        self.assertIn("Check in Marike", card)
        self.assertIn("Party of 3", card)
        r = self.c.post(f"/c/{code}", {"action": "in"})
        self.assertEqual(r.status, 303)
        self.assertTrue(self.here(self.yes))
        self.assertIn("Welcome in!", self.c.get(r.location).text)
        self.assertIn("Already checked in at", self.c.get(f"/c/{code}").text)   # a pass used twice is flagged
        # a helper who opened the door link on their phone can check guests in by scanning
        self.settings("link_on")
        helper = Client(self.app)
        helper.get(f"/events/{self.ev['slug']}/door/{events.door_key(self.fresh_event())}")
        self.assertIn("Undo the check-in", helper.get(f"/c/{code}").text)
        helper.post(f"/c/{code}", {"action": "out"})
        self.assertIsNone(self.here(self.yes))

    def test_the_confirmation_email_carries_the_pass(self):
        from app import config
        self.settings("passes_on")
        guest = Client(self.app)
        guest.post(f"/events/{self.ev['slug']}/rsvp", {"token": self.yes["token"], "status": "attending",
                                                       "plus_ones": "1", "children": "1"})
        log = db.one("SELECT * FROM email_logs WHERE template_key = 'rsvp_confirmation' ORDER BY id DESC")
        self.assertIsNotNone(log)
        body = (config.OUTBOX_DIR / f"{log['outbox_file']}.html").read_text()
        self.assertIn(f"/events/{self.ev['slug']}/i/{self.yes['token']}/pass.png", body)
        self.assertIn("Your entry pass", body)

    def test_calendar_buttons_after_a_yes(self):
        from app import events
        guest = Client(self.app)
        r = guest.post(f"/events/{self.ev['slug']}/rsvp", {"token": self.yes["token"], "status": "attending",
                                                           "plus_ones": "1", "children": "1"})
        thanks = guest.get(r.location.split("#")[0]).text
        self.assertIn('class="ev-cal"', thanks)
        self.assertIn("calendar.google.com/calendar/render?action=TEMPLATE", thanks)
        self.assertIn("dates=20270416T120000Z%2F20270416T213000Z", thanks)          # 14:00–23:30 in Johannesburg
        # a general-link reply that says no gets no calendar buttons
        r = guest.post(f"/events/{self.ev['slug']}/rsvp", {"first_name": "Zola", "last_name": "Nkosi",
                                                           "email": "zola@example.com", "status": "declined"})
        self.assertNotIn("going=1", r.location)
        self.assertNotIn('class="ev-cal"', guest.get(r.location.split("#")[0]).text)
        r = guest.post(f"/events/{self.ev['slug']}/rsvp", {"first_name": "Thabo", "last_name": "Nkosi",
                                                           "email": "thabo@example.com", "status": "attending"})
        self.assertIn("going=1", r.location)
        self.assertIn('class="ev-cal"', guest.get(r.location.split("#")[0]).text)
        ics = guest.get(f"/events/{self.ev['slug']}/calendar.ics").text
        self.assertIn("DTSTART:20270416T120000Z", ics)
        self.assertIn("DTEND:20270416T213000Z", ics)
        self.assertIn("LOCATION:The Glasshouse\\, 12 Oakridge Lane\\, Muldersdrift", ics)
        self.assertEqual(events.google_calendar_url({**self.ev, "event_date": None}), "")
