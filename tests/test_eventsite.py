"""Event websites, template previews, RSVP and media access."""
from __future__ import annotations

import unittest
from datetime import date, timedelta

from tests.helpers import Client, fresh_app, make_user, login, find  # noqa: F401  (helpers first)

from app import catalog, db, events
from app.eventsite.render import render
from app.eventsite.demo import demo_event

PNG = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
       b"\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7V\xbd\xfa\x00\x00\x00\x00IEND\xaeB`\x82")


def make_event(owner, template="atelier", paid="premium", status="published", **gs_over):
    ev = events.create(owner["id"], "white-wedding", template, "The wedding of Ayanda & Lwazi", "Ayanda & Lwazi")
    gs = dict(ev["guest_settings"], plus_one_policy="per_guest", plus_ones_default=1, children_allowed=True,
              max_children=2, rsvp_deadline=(date.today() + timedelta(days=30)).isoformat())
    gs.update(gs_over)
    events.save_json(ev["id"], "guest_settings", gs)
    events.save_json(ev["id"], "venue", {"name": "Test Hall", "address": "1 Main Road, Durban"})
    fields = {"event_date": (date.today() + timedelta(days=60)).isoformat(), "start_time": "15:00", "status": status}
    if paid:
        fields["paid_package"] = paid
    events.touch(ev["id"], **fields)
    return events.by_id(ev["id"])


def add_guest(ev, first, last, email="", plus_allowed=0, kids_allowed=0):
    now = db.now()
    gid = db.insert("guests", {"event_id": ev["id"], "token": events.new_guest_token(), "first_name": first,
                               "last_name": last, "email": email, "plus_ones_allowed": plus_allowed,
                               "children_allowed": kids_allowed, "created_at": now, "updated_at": now})
    return db.one("SELECT * FROM guests WHERE id = ?", (gid,))


class TemplateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-templates")

    def test_every_template_renders_demo(self):
        c = Client(self.app)
        slugs = [t["slug"] for t in catalog.templates()]
        self.assertGreaterEqual(len(slugs), 9)
        bodies = set()
        for slug in slugs:
            for group in ("weddings", "baby", "parties", "other"):
                r = c.get(f"/templates/{slug}/preview?group={group}")
                self.assertEqual(r.status, 200, (slug, group))
                self.assertIn("Sample content", r.text)
                self.assertIn(f"d-{catalog.template(slug)['design']}", r.text)
            bodies.add(r.text.split('<main id="ev-main">')[1][:400])
        self.assertEqual(len(bodies), len(slugs), "each design should have its own structure")

    def test_unknown_template_404(self):
        self.assertEqual(Client(self.app).get("/templates/nope/preview").status, 404)

    def test_a_template_can_have_its_own_sample_photo(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        from app import stock
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(stock, "DIR", Path(tmp)):
                self.assertEqual(demo_event("heritage", "weddings")["_hero"], "")
                Path(tmp, "tpl-heritage.jpg").write_bytes(b"x")
                self.assertEqual(demo_event("heritage", "weddings")["_hero"], "/static/img/stock/tpl-heritage.jpg")
                self.assertEqual(demo_event("atelier", "weddings")["_hero"], "")       # others unchanged

    def test_render_function_direct(self):
        html = render(demo_event("heritage", "weddings"), "demo")
        self.assertIn("Two families", html)
        self.assertIn("The ceremonies", html)


class InvitationCollectionTests(unittest.TestCase):
    """The animated invitation designs replace the original ones in the catalogue."""

    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-invites")
        cls.owner = make_user("invites-owner@example.com")

    def test_catalogue_offers_the_invitation_collection_only(self):
        offered = [t["slug"] for t in catalog.templates()]
        self.assertEqual(offered[:3], ["festive", "matcha", "heritage"])                  # the three the owner chose
        self.assertEqual(catalog.template("matcha")["name"], "Pilates and matcha")
        for slug in ("teddy", "reveal", "memorial"):
            self.assertIn(slug, offered)
        self.assertIn("heritage", offered)
        for slug in catalog.RETIRED:
            self.assertNotIn(slug, offered)
            self.assertEqual(catalog.template(slug)["active"], 0)                         # kept, switched off
        c = Client(self.app)
        self.assertEqual(c.get("/templates/bloom/preview").status, 404)
        home = c.get("/").text
        for slug in ("festive", "matcha", "heritage"):
            self.assertIn(f"/templates/{slug}/preview", home)
        self.assertNotIn("/templates/champagne/preview", home)
        self.assertIn('class="phone__screen reel"', home)              # the phone slides through finished websites
        self.assertLess(home.index("/static/img/posters/nguni-phone.webp"), home.index("/static/img/posters/glitter-phone.webp"))   # the cowhide envelope first
        for key in ("ndebele", "zulu", "xhosa", "pedi", "venda", "tsonga", "swati"):
            self.assertIn(f'data-culture="{key}"', home)              # each cultural edition one tap away

    def test_each_design_opens_like_an_invitation(self):
        c = Client(self.app)
        marks = {"nguni": ("nv-flap", "nv-hide", "nv-flap__seal"), "weave": ("wv-sun", "wv-hills", "/tassel.webp"),
                 "ribbon": ("rb-wave", "rb-bigbow", "/pearls.webp"),
                 "glitter": ("gl-balloons", "data-ball", "/foil_2.webp"), "matcha": ("mt-latte", "/pball.webp", "/whisk.webp"),
                 "festive": ("fs-pine", "/bauble1.webp", 'data-fx="snow"'), "cheers": ("cs-bottle", "cs-ticket", "cs-confetti", "Admit one"),
                 "teddy": ("tb-bear", "tb-arm", "tb-eyes", "/balloon_a.webp"), "reveal": ("rv-q", "/bunch_a.webp", "Team pink"),
                 "memorial": ("mm-candles", "mm-flame", "/lilies.webp", "mm-name"), "heritage": ("cu-medal", "cu-emblem", "cu-band")}
        for slug, needles in marks.items():
            r = c.get(f"/templates/{slug}/preview")
            self.assertEqual(r.status, 200, slug)
            self.assertIn("/static/css/invites.css", r.text, slug)
            opening = r.text[r.text.index('<header class="'):r.text.index("</header>", r.text.index('<header class="'))]
            for n in needles:
                self.assertIn(n, opening, (slug, n))
            # the same things, in the same order, whatever the art: who, then when and where, then what to do
            at = [opening.index(x) for x in ("<h1 ", 'class="sx-date', 'href="#rsvp"')]
            self.assertEqual(at, sorted(at), slug)
        self.assertNotIn("invites.css", render(make_event(self.owner, template="atelier", paid=""), "preview"))   # only where used
        kept = render(make_event(self.owner, template="terracotta", paid=""), "preview")     # retired, yet events using it still open
        for n in ('class="crest"', "tc-beads", 'class="sig-halo"', 'class="sig-dust"', 'class="sig-rail"'):
            self.assertIn(n, kept)
        self.assertNotIn("studio.js", kept)

    def test_glitter_balloons_spell_the_age(self):
        from app.eventsite import invites
        from app.eventsite.render import build_context
        for hosts, name, group, want in [("Thabo's 40th", "Thabo turns 40", "parties", "40"),
                                         ("Naledi", "Naledi turns 21", "parties", "21"),
                                         ("Amahle", "Baby shower for Amahle", "baby", "oh baby")]:
            ev = demo_event("glitter", group)
            ev.update(hosts=hosts, name=name)
            self.assertEqual(invites.balloon_text(build_context(ev, "demo")), want)

    def test_motion_is_only_for_visitors_who_welcome_it(self):
        """Every animation in invites.css sits inside @media (prefers-reduced-motion: no-preference)."""
        from pathlib import Path
        css = (Path(__file__).resolve().parent.parent / "static/css/invites.css").read_text()
        depth, stack, outside = 0, [], []
        i = 0
        while i < len(css):
            ch = css[i]
            if ch == "{":
                start = css.rfind("}", 0, i)
                start = max(start, css.rfind("{", 0, i), css.rfind("*/", 0, i))
                stack.append(css[start + 1:i].strip())
                depth += 1
            elif ch == "}":
                stack.pop()
                depth -= 1
            elif css.startswith("animation:", i) or css.startswith("animation-name:", i):
                if not any("prefers-reduced-motion: no-preference" in sel for sel in stack):
                    outside.append(css[max(0, i - 60):i + 40])
            i += 1
        self.assertEqual(outside, [])

    def test_funeral_service_is_worded_with_care(self):
        from app import suggestions
        self.assertEqual(suggestions.auto_event_name("funeral", "Grace Dlamini"), "Funeral service for Grace Dlamini")
        self.assertIn("funeral", [c["slug"] for c in catalog.categories()])
        ev = demo_event("memorial", "other")
        html = render(ev, "demo")
        self.assertIn("Celebrating the life of", html)
        self.assertIn("1948 – 2026", html)
        self.assertIn("I will attend", html)
        self.assertIn("Order of service", html)
        for word in ("Joyfully accepts", "Regretfully declines", "can't wait", 'id="countdown"', "You're invited"):
            self.assertNotIn(word, html)

    def test_gender_reveal_and_baby_shower(self):
        html = render(demo_event("reveal", "baby"), "demo")
        self.assertIn("Boy or girl?", html)
        self.assertIn("Team blue", html)
        self.assertIn("We can bearly wait!", render(demo_event("teddy", "baby"), "demo"))
        self.assertNotIn("We can bearly wait!", render(demo_event("teddy", "parties"), "demo"))

    def test_existing_events_keep_a_retired_design(self):
        ev = make_event(self.owner, template="atelier", paid="")
        c = Client(self.app)
        login(c, "invites-owner@example.com")
        r = c.get(f"/dashboard/events/{ev['uid']}/setup/2")
        self.assertEqual(r.status, 200)
        self.assertIn('value="atelier" checked', r.text)                 # still shown as the current design
        r = c.post(f"/dashboard/events/{ev['uid']}/setup/2", {"template": "atelier", "nav": "stay"})
        self.assertEqual(r.status, 303, r.text[:300])
        self.assertIn("d-atelier", render(events.by_id(ev["id"]), "preview"))
        r = c.post(f"/dashboard/events/{ev['uid']}/setup/2", {"template": "folio", "nav": "stay"})
        self.assertEqual(r.status, 200)                                   # but can't switch to another retired one
        self.assertEqual(events.by_id(ev["id"])["template"], "atelier")


class ExtrasAndTidyUpTests(unittest.TestCase):
    """Traditional wedding rename, Terracotta retired, the Extras shop, and the finishing touches."""

    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-extras")

    def test_nguni_is_the_traditional_wedding_and_terracotta_is_retired(self):
        self.assertEqual(catalog.template("nguni")["name"], "Traditional wedding")
        self.assertEqual(catalog.template("terracotta")["active"], 0)
        c = Client(self.app)
        listing = c.get("/templates").text
        self.assertIn("Traditional wedding", listing)
        self.assertNotIn("/templates/terracotta", listing)
        self.assertEqual(c.get("/templates/terracotta/preview").status, 404)

    def test_live_catalogue_is_renamed_once(self):
        fresh_app("eventsite-extras-upgrade")
        db.run("UPDATE templates SET name = 'Nguni', active = 1 WHERE slug IN ('nguni', 'terracotta')")
        db.run("UPDATE templates SET name = 'Terracotta' WHERE slug = 'terracotta'")
        db.run("DELETE FROM schema_migrations WHERE name = '006_traditional_wedding.sql'")
        self.assertIn("006_traditional_wedding.sql", db.migrate())
        self.assertEqual(catalog.template("nguni")["name"], "Traditional wedding")
        self.assertEqual(catalog.template("terracotta")["active"], 0)
        self.__class__.app = fresh_app("eventsite-extras")

    def test_culture_chips_are_words_only(self):
        home = Client(self.app).get("/").text
        chips = home.split('class="culture-chips"', 1)[1].split("</div>", 1)[0]
        self.assertIn("Zulu", chips)
        self.assertNotIn("<i", chips)                                  # no flag-like colour swatches

    def test_thumbnails_leave_out_the_sample_ribbon(self):
        c = Client(self.app)
        self.assertIn("ev-ribbon", c.get("/templates/festive/preview?group=parties").text)
        self.assertNotIn("ev-ribbon", c.get("/templates/festive/preview?group=parties&thumb=1").text)
        home = c.get("/").text
        self.assertIn("/templates/festive/preview?group=parties&amp;thumb=1", home)

    def test_each_culture_shows_only_its_own_photo(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        from app import stock
        c = Client(self.app)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "tpl-heritage-zulu.jpg").write_bytes(b"x")
            with mock.patch.object(stock, "DIR", Path(tmp)):
                self.assertIn("tpl-heritage-zulu.jpg", c.get("/templates/heritage/preview?group=weddings&palette=zulu").text)
                self.assertNotIn("tpl-heritage-zulu.jpg", c.get("/templates/heritage/preview?group=weddings&palette=xhosa").text)

    def test_each_sample_photo_matches_its_occasion(self):
        import tempfile
        from pathlib import Path
        from unittest import mock
        from app import stock
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("tpl-festive", "tpl-festive-other", "tpl-glitter", "tpl-cheers", "baby", "other", "weddings"):
                Path(tmp, f"{name}.jpg").write_bytes(b"x")
            with mock.patch.object(stock, "DIR", Path(tmp)):
                hero = lambda slug, group: demo_event(slug, group)["_hero"].rsplit("/", 1)[-1]
                self.assertEqual(hero("festive", "parties"), "tpl-festive.jpg")          # its own occasion
                self.assertEqual(hero("festive", "other"), "tpl-festive-other.jpg")      # a photo made for that pairing
                self.assertEqual(hero("glitter", "baby"), "baby.jpg")                    # not the 21st photo on a baby shower
                self.assertEqual(hero("cheers", "weddings"), "tpl-cheers.jpg")           # a toast suits every occasion
                self.assertEqual(demo_event("memorial", "other")["_hero"], "")           # the candle, never a party photo

    def test_sample_names_match_the_people_pictured(self):
        self.assertEqual(demo_event("ribbon", "weddings")["hosts"], "Anri & Pieter")
        self.assertEqual(demo_event("weave", "weddings")["hosts"], "Anisha & Rohan")
        self.assertEqual(demo_event("teddy", "baby")["hosts"], "Mia")
        self.assertEqual(demo_event("reveal", "baby")["hosts"], "Megan & Ruan")
        self.assertEqual(demo_event("nguni", "weddings")["hosts"], "Lerato & Sipho")

    def test_home_tiles_use_their_portrait_photos(self):
        from app import stock
        home = Client(self.app).get("/").text
        for key in ("weddings", "baby", "parties", "other"):
            if stock.url(f"tile-{key}"):
                self.assertIn(f"/static/img/stock/tile-{key}.jpg", home)

    def test_template_page_never_shows_a_local_address(self):
        from unittest import mock
        from app import config
        from app.views import marketing
        with mock.patch.object(config, "BASE_URL", "http://127.0.0.1:8040"):
            self.assertEqual(marketing.site_host(), "aureliastudios.co.za")
            page = Client(self.app).get("/templates/nguni").text
            self.assertIn("aureliastudios.co.za/events/sample", page)
            self.assertNotIn("127.0.0.1", page)
            self.assertLessEqual(page.count('class="tpl-card"'), 3)   # a short "you might also like"
        with mock.patch.object(config, "BASE_URL", "https://example.co.za"):
            self.assertEqual(marketing.site_host(), "example.co.za")

    def test_extras_page_lists_products_and_takes_a_quote_request(self):
        c = Client(self.app, ip="10.9.0.1")
        home = c.get("/").text
        self.assertIn("Extras for the day", home)
        self.assertIn('href="/products"', home)
        page = c.get("/products?want=camera-sleeves")
        self.assertEqual(page.status, 200)
        for name in ("Camera-cover phone sleeves", "QR table tags", "Guest wristbands", "Price on request"):
            self.assertIn(name, page.text)
        self.assertRegex(page.text, r'name="qty_camera-sleeves"[^>]*value="1"')         # the product they tapped
        empty = c.post("/products", {"name": "Lindi", "email": "lindi@example.com"})
        self.assertIn("Choose at least one product", empty.text)
        r = c.post("/products", {"name": "Lindi", "email": "lindi@example.com", "event_date": "2027-03-30",
                                 "guests": "150", "qty_camera-sleeves": "15", "qty_qr-table-tags": "20"})
        self.assertIn("reference is S-", r.text)
        req = db.one("SELECT * FROM support_requests WHERE topic = 'products'")
        self.assertIn("Camera-cover phone sleeves: 15", req["message"])
        self.assertIn("QR table tags: 20", req["message"])
        bad = c.post("/products", {"name": "Lindi", "email": "lindi@example.com", "qty_wristbands": "lots"})
        self.assertIn("Enter a whole number", bad.text)

    def test_wristbands_replace_the_nfc_tags(self):
        c = Client(self.app)
        home, page = c.get("/").text, c.get("/products").text
        self.assertIn("Guest wristbands", home)                         # one of the three on the home page
        self.assertIn("Guest wristbands", page)
        for text in (home, page):
            self.assertNotIn("NFC", text)
        self.assertIsNone(catalog.product("nfc-tags"))
        fresh_app("eventsite-extras-nfc")                                # a live catalogue that still has the NFC tags
        db.insert("products", {"slug": "nfc-tags", "name": "NFC tap tags", "summary": "", "description": "", "unit": "each",
                               "art": "nfc", "featured": 1, "sort": 3, "updated_at": db.now()})
        db.run("DELETE FROM schema_migrations WHERE name = '008_wristbands.sql'")
        self.assertIn("008_wristbands.sql", db.migrate())
        self.assertIsNone(catalog.product("nfc-tags"))
        self.assertIsNotNone(catalog.product("wristbands"))
        self.__class__.app = fresh_app("eventsite-extras")

    def test_admin_sets_a_product_price(self):
        admin = make_user("extras-admin@example.com", role="admin")
        c = Client(self.app)
        self.assertNotEqual(c.get("/admin/products").status, 200)          # not for visitors
        login(c, admin["email"])
        self.assertIn("Camera-cover phone sleeves", c.get("/admin/products").text)
        form = c.get("/admin/products/camera-sleeves")
        self.assertEqual(form.status, 200)
        r = c.post("/admin/products/camera-sleeves", {"name": "Camera-cover phone sleeves", "summary": "Sleeves",
                                                      "description": "Slip-on sleeves.", "price": "450", "unit": "pack of 10",
                                                      "sort": "0", "featured": "1", "active": "1"})
        self.assertIn(r.status, (200, 303))
        self.assertEqual(catalog.product("camera-sleeves")["price_cents"], 45000)
        self.assertIn("R450", Client(self.app).get("/products").text)


class CatalogueUpgradeTests(unittest.TestCase):
    def test_an_existing_catalogue_is_renamed_and_reordered_once(self):
        fresh_app("eventsite-upgrade")
        db.run("UPDATE templates SET name = 'Matcha', sort = 5 WHERE slug = 'matcha'")
        db.run("UPDATE templates SET sort = 0 WHERE slug = 'nguni'")
        db.run("DELETE FROM templates WHERE slug IN ('teddy', 'reveal', 'memorial')")
        db.run("DELETE FROM categories WHERE slug = 'funeral'")
        db.run("DELETE FROM schema_migrations WHERE name = '005_names_and_order.sql'")
        self.assertIn("005_names_and_order.sql", db.migrate())
        catalog.ensure_catalog()
        offered = [t["slug"] for t in catalog.templates()]
        self.assertEqual(offered[:3], ["festive", "matcha", "heritage"])
        self.assertEqual(catalog.template("matcha")["name"], "Pilates and matcha")
        self.assertTrue({"teddy", "reveal", "memorial"} <= set(offered))
        self.assertIsNotNone(catalog.category("funeral"))
        db.run("UPDATE templates SET name = 'Matcha mornings' WHERE slug = 'matcha'")     # the admin's own name stays
        self.assertEqual(db.migrate(), [])
        catalog.ensure_catalog()
        self.assertEqual(catalog.template("matcha")["name"], "Matcha mornings")


class CulturalStyleTests(unittest.TestCase):
    """Heritage can be styled Ndebele, Zulu, Xhosa, Pedi, Venda, Tsonga or Swati."""

    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-cultures")

    def test_each_culture_renders_its_own_pattern_and_colours(self):
        from app.eventsite import cultures, themes
        self.assertEqual(set(themes.CULTURES), {"ndebele", "zulu", "xhosa", "pedi", "venda", "tsonga", "swati"})
        for key, (name, _, palette, motif) in themes.CULTURES.items():
            ev = demo_event("heritage", "weddings")
            ev["design"] = {"palette": key}
            html = render(ev, "demo")
            self.assertIn(f"cult-{key}", html)
            self.assertIn(f'data-culture="{key}"', html)
            for art in ("emblem", "medal", "band", "panel", "strand"):   # the culture's own emblem, and its own beadwork
                self.assertIn(f"/static/img/studio/heritage/{key}/{art}.webp", html, key)
            self.assertIn(f"--m1:{motif[0]}", html)
            self.assertIn(f"--ev-accent:{palette['accent']}", html)
            word, line = cultures.WORDS[key]
            self.assertIn(line, html)
            if word:
                self.assertIn(f">{word}<", html)
        self.assertEqual(cultures.WORDS["ndebele"][0], "")               # no source confirmed the word, so none is shown
        from app import config
        for art in ("band", "panel", "medal", "emblem"):                 # seven different patterns, and seven emblems
            pictures = {(config.STATIC_DIR / f"img/studio/heritage/{k}/{art}.webp").read_bytes() for k in themes.CULTURES}
            self.assertEqual(len(pictures), 7, art)
        classic = render(demo_event("heritage", "weddings"), "demo")
        self.assertNotIn("cult-", classic)
        self.assertIn('data-culture="classic"', classic)
        self.assertIn("A traditional wedding", classic)

    def test_template_page_previews_a_culture_and_carries_it_to_create(self):
        c = Client(self.app)
        r = c.get("/templates/heritage?group=weddings&style=zulu")
        self.assertEqual(r.status, 200)
        self.assertIn("preview?group=weddings&amp;palette=zulu", r.text)
        self.assertIn("/create?template=heritage&group=weddings&amp;palette=zulu", r.text)
        self.assertIn("Cultural style", r.text)
        self.assertIn("cult-zulu", c.get("/templates/heritage/preview?group=weddings&palette=zulu").text)
        self.assertNotIn("cult-", c.get("/templates/atelier/preview?group=weddings&palette=zulu").text)

    def test_design_step_offers_cultures_and_create_keeps_the_choice(self):
        make_user("culture@example.com")
        c = Client(self.app)
        login(c, "culture@example.com")
        r = c.post("/create", {"category": "traditional-wedding", "template": "heritage", "hosts": "Zanele & Musa", "palette": "xhosa"})
        self.assertEqual(r.status, 303, r.text[:300])
        ev = db.one("SELECT e.* FROM events e JOIN users u ON u.id = e.owner_id WHERE u.email = ?", ("culture@example.com",))
        self.assertEqual(db.loads(ev["design"], {}).get("palette"), "xhosa")
        step2 = c.get(f"/dashboard/events/{ev['uid']}/setup/2").text
        self.assertIn("Cultural style", step2)
        self.assertIn('value="xhosa" checked', step2)


class PublicSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-public")
        cls.owner = make_user("owner@example.com")
        cls.other = make_user("other@example.com")

    def test_draft_is_private(self):
        ev = make_event(self.owner, paid=None, status="draft")
        anon = Client(self.app)
        r = anon.get(f"/events/{ev['slug']}")
        self.assertEqual(r.status, 404)
        self.assertNotIn("Ayanda", r.text)
        stranger = Client(self.app)
        login(stranger, "other@example.com")
        self.assertEqual(stranger.get(f"/events/{ev['slug']}").status, 404)
        self.assertEqual(stranger.get(f"/dashboard/events/{ev['uid']}/preview").status, 404)
        owner = Client(self.app)
        login(owner, "owner@example.com")
        r = owner.get(f"/events/{ev['slug']}")
        self.assertEqual(r.status, 200)
        self.assertIn("Preview", r.text)
        self.assertEqual(owner.get(f"/dashboard/events/{ev['uid']}/preview").status, 200)

    def test_published_paid_renders(self):
        ev = make_event(self.owner, template="champagne")
        r = Client(self.app).get(f"/events/{ev['slug']}")
        self.assertEqual(r.status, 200)
        self.assertIn("Ayanda", r.text)
        self.assertIn("d-champagne", r.text)
        self.assertIn('action="/events/' + ev["slug"] + '/rsvp"', r.text)
        ics = Client(self.app).get(f"/events/{ev['slug']}/calendar.ics")
        self.assertEqual(ics.status, 200)
        self.assertIn("BEGIN:VEVENT", ics.text)

    def test_published_without_payment_is_private(self):
        ev = make_event(self.owner, paid=None, status="published")
        self.assertEqual(Client(self.app).get(f"/events/{ev['slug']}").status, 404)

    def test_hosting_expired(self):
        ev = make_event(self.owner)
        events.touch(ev["id"], hosting_until=(date.today() - timedelta(days=1)).isoformat())
        self.assertEqual(Client(self.app).get(f"/events/{ev['slug']}").status, 404)


class RSVPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-rsvp")
        cls.owner = make_user("host@example.com")

    def test_personal_rsvp_caps_plus_ones(self):
        ev = make_event(self.owner)
        g = add_guest(ev, "Zola", "Mthembu", "zola@example.com", plus_allowed=1)
        c = Client(self.app)
        page = c.get(f"/events/{ev['slug']}/i/{g['token']}")
        self.assertEqual(page.status, 200)
        self.assertIn("Zola", page.text)
        # over the allowance is refused
        r = c.post(f"/events/{ev['slug']}/rsvp", {"token": g["token"], "status": "attending", "plus_ones": "3"})
        self.assertEqual(r.status, 400)
        self.assertEqual(db.one("SELECT status FROM guests WHERE id = ?", (g["id"],))["status"], "pending")
        r = c.post(f"/events/{ev['slug']}/rsvp", {"token": g["token"], "status": "attending", "plus_ones": "1",
                                                   "plus_one_names": "Sizwe", "children": "1"})
        self.assertEqual(r.status, 303)
        self.assertIn("rsvp=thanks", r.location)
        row = db.one("SELECT * FROM guests WHERE id = ?", (g["id"],))
        self.assertEqual((row["status"], row["plus_ones"], row["children"]), ("attending", 1, 1))
        self.assertEqual(db.val("SELECT COUNT(*) FROM rsvp_responses WHERE guest_id = ?", (g["id"],)), 1)
        logs = {r["template_key"] for r in db.q("SELECT template_key FROM email_logs WHERE event_id = ?", (ev["id"],))}
        self.assertIn("rsvp_confirmation", logs)
        self.assertIn("new_rsvp", logs)
        thanks = c.get(r.location.split("#")[0])
        self.assertIn("Reply received", thanks.text)

    def test_general_rsvp_creates_guest_and_matches_pending(self):
        ev = make_event(self.owner, template="aurora")
        c = Client(self.app)
        r = c.post(f"/events/{ev['slug']}/rsvp", {"first_name": "New", "last_name": "Person", "email": "new@example.com",
                                                   "status": "declined"})
        self.assertEqual(r.status, 303)
        g = db.one("SELECT * FROM guests WHERE event_id = ? AND email = ?", (ev["id"], "new@example.com"))
        self.assertEqual((g["status"], g["source"]), ("declined", "general_link"))
        invited = add_guest(ev, "Kate", "Naidoo", "kate@example.com")
        c.post(f"/events/{ev['slug']}/rsvp", {"first_name": "Kate", "last_name": "N", "email": "KATE@example.com",
                                              "status": "attending"})
        self.assertEqual(db.one("SELECT status FROM guests WHERE id = ?", (invited["id"],))["status"], "attending")
        self.assertEqual(db.val("SELECT COUNT(*) FROM guests WHERE event_id = ?", (ev["id"],)), 2)

    def test_general_rsvp_validates(self):
        ev = make_event(self.owner)
        r = Client(self.app).post(f"/events/{ev['slug']}/rsvp", {"first_name": "", "email": "bad", "status": "maybe"})
        self.assertEqual(r.status, 400)
        self.assertIn("ev-errors", r.text)

    def test_rsvp_after_deadline_refused(self):
        ev = make_event(self.owner, rsvp_deadline=(date.today() - timedelta(days=1)).isoformat())
        g = add_guest(ev, "Late", "Larry")
        c = Client(self.app)
        self.assertIn("RSVPs closed", c.get(f"/events/{ev['slug']}/i/{g['token']}").text)
        r = c.post(f"/events/{ev['slug']}/rsvp", {"token": g["token"], "status": "attending"})
        self.assertEqual(r.status, 409)
        self.assertEqual(db.one("SELECT status FROM guests WHERE id = ?", (g["id"],))["status"], "pending")

    def test_rsvp_refused_on_unpublished(self):
        ev = make_event(self.owner, paid=None, status="draft")
        r = Client(self.app).post(f"/events/{ev['slug']}/rsvp", {"first_name": "A", "last_name": "B",
                                                                  "email": "a@example.com", "status": "attending"})
        self.assertEqual(r.status, 404)
        self.assertEqual(db.val("SELECT COUNT(*) FROM guests WHERE event_id = ?", (ev["id"],)), 0)

    def test_guest_page_never_shows_other_guests(self):
        ev = make_event(self.owner)
        a = add_guest(ev, "Alpha", "Visible", "alpha@example.com")
        b = add_guest(ev, "Bravo", "Secretname", "bravo@example.com")
        c = Client(self.app)
        for path in (f"/events/{ev['slug']}", f"/events/{ev['slug']}/i/{a['token']}"):
            html = c.get(path).text
            self.assertNotIn("Secretname", html)
            self.assertNotIn("bravo@example.com", html)
            self.assertNotIn(b["token"], html)

    def test_seating_shown_only_on_personal_link(self):
        ev = make_event(self.owner)
        g = add_guest(ev, "Seat", "Holder")
        tid = db.insert("seating_tables", {"event_id": ev["id"], "name": "Table Protea", "capacity": 8})
        db.insert("seat_assignments", {"guest_id": g["id"], "table_id": tid, "event_id": ev["id"], "assigned_at": db.now()})
        c = Client(self.app)
        self.assertIn("Table Protea", c.get(f"/events/{ev['slug']}/i/{g['token']}").text)
        self.assertNotIn("Table Protea", c.get(f"/events/{ev['slug']}").text)

    def test_honeypot_and_unsubscribe(self):
        ev = make_event(self.owner)
        c = Client(self.app)
        r = c.post(f"/events/{ev['slug']}/rsvp", {"first_name": "Bot", "last_name": "Bot", "email": "bot@example.com",
                                                   "status": "attending", "website": "spam"})
        self.assertEqual(r.status, 303)
        self.assertIsNone(db.one("SELECT 1 FROM guests WHERE email = 'bot@example.com'"))
        g = add_guest(ev, "Unsub", "Me", "u@example.com")
        self.assertIn("POPIA", c.get(f"/events/{ev['slug']}/u/{g['token']}").text)
        c.post(f"/events/{ev['slug']}/u/{g['token']}", {})
        row = db.one("SELECT * FROM guests WHERE id = ?", (g["id"],))
        self.assertTrue(row["unsubscribed_at"])
        self.assertEqual(row["email_consent"], 0)

    def test_wrong_token_404(self):
        ev = make_event(self.owner)
        self.assertEqual(Client(self.app).get(f"/events/{ev['slug']}/i/notatoken").status, 404)


class MediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("eventsite-media")
        cls.owner = make_user("media@example.com")

    def _upload(self, ev):
        from app.services.storage import save_image
        from app.web import UploadedFile
        return save_image(UploadedFile("a.png", "image/png", PNG), ev, self.owner["id"], "gallery")

    def test_media_access(self):
        draft = make_event(self.owner, paid=None, status="draft")
        up = self._upload(draft)
        anon = Client(self.app)
        self.assertEqual(anon.get(f"/media/{up['storage_key']}").status, 404)
        owner = Client(self.app)
        login(owner, "media@example.com")
        r = owner.get(f"/media/{up['storage_key']}")
        self.assertEqual(r.status, 200)
        self.assertEqual(r.header("Content-Type"), "image/png")
        live = make_event(self.owner)
        up2 = self._upload(live)
        self.assertEqual(anon.get(f"/media/{up2['storage_key']}").status, 200)
        self.assertIn(up2["storage_key"], anon.get(f"/events/{live['slug']}").text)
        self.assertEqual(anon.get("/media/../aurelia.sqlite3").status, 404)


if __name__ == "__main__":
    unittest.main()
