"""The January 2027 templates: real 3D art, openings that move and answer the pointer, and template cards that come alive."""
import json
import re
import struct
import unittest
from unittest import mock

from tests.helpers import Client, fresh_app, login, make_user  # noqa: F401  (helpers sets env first)

from app import catalog, config, db, stock
from app.eventsite import kits, studio, suite, themes
from app.eventsite.demo import demo_event
from app.eventsite.render import build_context, contrast, render

DESIGNS = ("festive", "matcha", "heritage", "nguni", "ribbon", "weave", "teddy", "reveal", "glitter", "cheers", "memorial")
LOOKS = [(d, p[0]) for d in DESIGNS for p in themes.palettes(d)]
ICONS = {"ball", "balloon", "book", "cal", "camera", "candle", "car", "chat", "clock", "cloche", "cup", "disco", "dress", "gift",
         "glass", "heart", "key", "lily", "mail", "mic", "music", "pin", "plane", "rings", "route", "seat", "spark", "star"}
ART = config.STATIC_DIR / "img" / "studio"


def webp_size(data: bytes) -> tuple:
    """Width and height from a WebP's own header (lossy, lossless or extended)."""
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    kind = data[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if kind == b"VP8L":
        bits = struct.unpack("<I", data[21:25])[0]
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    w, h = struct.unpack("<HH", data[26:30])
    return w & 0x3FFF, h & 0x3FFF


class StudioArtTest(unittest.TestCase):
    """The pictures: every design in every palette has its own, and what a page asks for is there."""

    @classmethod
    def setUpClass(cls):
        cls.app = fresh_app("studio-art")
        cls.c = Client(cls.app)
        cls.manifest = json.loads((ART / "manifest.json").read_text())

    def test_the_manifest_matches_the_pictures(self):
        found = {str(f.relative_to(ART).with_suffix("")) for f in ART.rglob("*.webp")}
        want = set(self.manifest) | {k + "-s" for k, v in self.manifest.items() if len(v) > 2}
        self.assertEqual(found, want)                                       # nothing missing, nothing left behind
        for k, (w, h, *small) in self.manifest.items():
            self.assertEqual(webp_size((ART / f"{k}.webp").read_bytes()), (w, h), k)
            if small:
                self.assertEqual(webp_size((ART / f"{k}-s.webp").read_bytes())[0], small[0], k)
                self.assertLess((ART / f"{k}-s.webp").stat().st_size, (ART / f"{k}.webp").stat().st_size, k)
            self.assertLess((ART / f"{k}.webp").stat().st_size, 300_000, k)          # kind to a phone on mobile data

    def test_every_palette_has_its_own_icons_and_town(self):
        self.assertEqual(len(LOOKS), 43)
        for d, pal in LOOKS:
            have = {k.rsplit("/", 1)[1] for k in self.manifest if k.startswith(f"{d}/{pal}/i/")}
            self.assertEqual(have, ICONS, (d, pal))
            self.assertIn(f"{d}/{pal}/map", self.manifest)

    def test_every_icon_the_pages_can_ask_for_exists(self):
        names = set(suite.BADGES.values()) | set(suite.PROG.values()) | {i for _, i in suite.FUNCS} | set(suite.FUNC_FALLBACK)
        for d in DESIGNS:
            k = kits.kit(build_context(demo_event(d, "weddings"), "demo"))
            names |= set(k.get("badges", {}).values()) | set(k.get("prog", {}).values()) | {i for _, i in k.get("funcs", [])} | set(k.get("answers", ()))
        self.assertEqual(names - ICONS, set())

    def test_every_picture_on_every_page_is_there(self):
        for d, pal in LOOKS:
            for group in db.loads(catalog.template(d)["groups"], []):
                text = self.c.get(f"/templates/{d}/preview?group={group}&palette={pal}").text
                urls = set(re.findall(r"/static/(img/studio/[\w./-]+?\.webp)", text))
                self.assertGreater(len(urls), 20, (d, pal))
                for u in urls:
                    self.assertTrue((config.STATIC_DIR / u).is_file(), (d, pal, u))

    def test_a_palette_wears_its_own_colours(self):
        """Art whose colour belongs to the palette is never another palette's (white lilies and pearls are shared)."""
        shared = {"matcha": {"bubble"}, "ribbon": {"pearl", "pearls"}, "cheers": {"cork"}, "nguni": {"pampas", "rings"},
                  "memorial": {"flame", "lilies", "sprig", "petal1"}}
        for d, pal in LOOKS:
            text = self.c.get(f"/templates/{d}/preview?palette={pal}").text
            others = {(p, n.removesuffix("-s")) for p, n in re.findall(rf"/static/img/studio/{d}/([\w-]+)/((?:i/)?[\w-]+)\.webp", text) if p != pal}
            self.assertEqual({n for _, n in others} - shared.get(d, set()), set(), (d, pal))

    def test_a_phone_is_not_sent_the_whole_page_at_once(self):
        """Only the opening's art loads straight away; the rest waits until it is near."""
        for d in DESIGNS:
            text = self.c.get(f"/templates/{d}/preview").text
            tags = re.findall(r'<img[^>]*src="/static/img/studio/[^>]*>', text)
            now = [t for t in tags if 'loading="lazy"' not in t]
            self.assertTrue(now, d)
            weight = {}
            for t in now:
                small = re.search(r'srcset="/static/([^"? ]+)', t) or re.search(r'src="/static/([^"? ]+)', t)
                weight[small.group(1)] = (config.STATIC_DIR / small.group(1)).stat().st_size
            self.assertLess(sum(weight.values()), 420_000, (d, weight))

    def test_a_palette_without_its_own_art_borrows_the_first_ones(self):
        ctx = {"design": "glitter", "theme": {"palette": "a-new-one"}}
        self.assertEqual(studio.key(ctx, "disco"), "glitter/silver/disco")
        self.assertEqual(studio.key(ctx, "no-such-thing"), "")
        self.assertEqual(studio.img(dict(ctx, mode="demo"), "no-such-thing"), "")


class StudioWordsTest(unittest.TestCase):
    """The words on the art: as large as they can be, and always easy to read."""

    def test_deep_bands_are_readable_in_every_palette(self):
        seen = 0
        for d, pal in LOOKS:
            ev = demo_event(d, "weddings")
            ev["design"] = {"palette": pal}
            for part, tone in kits.kit(build_context(ev, "demo"))["tone"].items():
                v = dict(x.split(":") for x in tone.split(";"))
                for ink in ("--deep-ink", "--deep-soft", "--deep-acc"):
                    for back in ("--deep", "--deep-2"):                      # the band runs from one colour to the other
                        self.assertGreaterEqual(contrast(v[ink], v[back]), 4.5, (d, pal, part, ink, back))
                        seen += 1
        self.assertGreater(seen, 400)

    def test_names_are_as_large_as_their_longest_line_allows(self):
        def size(*names, shape=(2, 1), **k):
            return {a: float(b) for a, b in (x.split(":") for x in studio.fit({"names": list(names), "theme": {"display": "Outfit"}}, shape, **k).split(";"))}
        self.assertEqual(size("Mia")["--lines"], 1)
        self.assertEqual(size("Anri", "Pieter")["--lines"], 2.45)             # one above the other, with the "and" between
        row = size("Anri", "Pieter", shape=(6, 2), row=True)
        self.assertEqual(row["--lines"], 1)                                   # or side by side on a wide screen,
        self.assertEqual(row["--mlines"], 2.45)                               # and still stacked on a phone
        wide, tall = size("Christmas at the Mokoenas", shape=(6, 1)), size("Christmas at the Mokoenas", shape=(1, 1))
        self.assertLess(wide["--lines"], tall["--lines"])                     # a wide room takes them on fewer lines
        self.assertGreater(wide["--len"], tall["--len"])
        for names in (["Nomvuselelo Thandeka van der Westhuizen"], ["A"], ["Ünal Ñandú"], ["莉莉"], [""]):
            s = size(*names)
            self.assertGreater(s["--len"], 0)
            self.assertGreaterEqual(s["--lines"], 1)

    def test_every_opening_says_the_same_things(self):
        for d in DESIGNS:
            ev = demo_event(d, "weddings" if d != "memorial" else "other")
            ev.update(hosts="Nomvuselelo & Bartholomeus", name="The wedding of Nomvuselelo & Bartholomeus") if d != "memorial" else None
            text = render(ev, "demo")
            at = text.index('data-stage="')
            opening = text[at:text.index("</header>", at)]
            self.assertEqual(opening.count("<h1 "), 1, d)
            for name in (["Nomvuselelo", "Bartholomeus"] if d != "memorial" else ["Dlamini"]):
                self.assertIn(name, opening, d)
            self.assertIn('class="sx-date', opening, d)
            self.assertIn(ev["venue"]["name"].split(" (")[0].replace("'", "&#x27;"), opening, d)
            self.assertEqual(opening.count('href="#rsvp"'), 1, d)

    def test_names_cannot_break_out_of_the_page(self):
        nasty = '<script>alert(1)</script> & "><img src=x onerror=alert(1)>'
        for d in DESIGNS:
            ev = demo_event(d, "weddings")
            ev.update(hosts=nasty, name=nasty)
            ev["venue"] = dict(ev["venue"], name=nasty)
            text = render(ev, "demo")
            self.assertNotIn("<script>alert(1)", text, d)
            self.assertNotIn("<img src=x", text, d)


class LiveCardsTest(unittest.TestCase):
    """The templates page: a picture of each opening that becomes the real website when you point at it."""

    def setUp(self):
        self.app = fresh_app("studio-cards")
        self.c = Client(self.app)

    def test_every_template_has_a_picture_for_every_occasion(self):
        for t in catalog.templates():
            for g in db.loads(t["groups"], []):
                f = config.STATIC_DIR / f"img/posters/{t['slug']}-{g}.webp"
                self.assertTrue(f.is_file(), f"{f.name}: run tools/posters.js")
                self.assertEqual(webp_size(f.read_bytes()), (1024, 794), f.name)
                self.assertIn(f.name, stock.poster(t["slug"], g))

    def test_a_card_is_a_picture_until_it_is_pointed_at(self):
        text = self.c.get("/templates").text
        cards = re.findall(r'<article class="tpl-card".*?</article>', text, re.S)
        self.assertEqual(len(cards), len(catalog.templates()))
        for card in cards:
            self.assertNotIn("<iframe", card)                                 # eleven websites at once would be slow
            live = re.search(r'data-live="([^"]+)"', card).group(1).replace("&amp;", "&")
            self.assertRegex(card, r'<img src="/static/img/posters/[a-z]+-[a-z]+\.webp\?v=\w+" alt="" width="1024" height="794" loading="lazy"')
            page = self.c.get(live)
            self.assertEqual(page.status, 200)
            self.assertIn("sx-card", re.search(r'<body class="([^"]*)"', page.text).group(1).split())     # asleep until app.js wakes it
            self.assertNotIn("ev-ribbon", page.text)
            for href in re.findall(r'<a class="tpl-dot" href="([^"]+)"', card):      # a colour leads to the template's page in it
                self.assertIn('aria-current="true"', self.c.get(href.replace("&amp;", "&")).text)

    def test_a_card_without_a_picture_shows_the_website(self):
        with mock.patch.object(stock, "poster", lambda *a: ""):
            text = self.c.get("/templates").text
            self.assertEqual(len(re.findall(r'<iframe src="/templates/\w+/preview\?', text)), len(catalog.templates()))
            self.assertEqual(self.c.get("/").status, 200)
            login_page = self.c.get("/create")
            self.assertIn("palette-swatches", login_page.text)                # and the choice cards, the colours

    def test_the_preview_itself_is_awake(self):
        text = self.c.get("/templates/festive/preview").text
        self.assertNotIn("sx-card", re.search(r'<body class="([^"]*)"', text).group(1).split())


class LookPickerTest(unittest.TestCase):
    """A template's own page offers every colour and culture it comes in, and carries the choice to the new event."""

    def setUp(self):
        self.app = fresh_app("studio-looks")
        self.c = Client(self.app)

    def test_every_look_is_offered(self):
        for d in DESIGNS:
            text = self.c.get(f"/templates/{d}").text
            looks = re.findall(r'data-look="([\w-]+)"', text)
            for pal in themes.palettes(d):
                self.assertIn(pal[0], looks, d)
            self.assertEqual(len(re.findall(r'data-look="[\w-]+"[^>]*aria-current="true"', text)), 2 if d == "heritage" else 1, d)

    def test_a_look_goes_from_the_link_to_the_preview_to_the_new_event(self):
        text = self.c.get("/templates/glitter?group=parties&style=gold").text
        self.assertIn('<iframe src="/templates/glitter/preview?group=parties&amp;palette=gold"', text)
        self.assertRegex(text, r'data-look-use href="/create\?template=glitter&group=parties&amp;palette=gold"')
        self.assertRegex(text, r'data-look="gold" aria-current="true"')
        make_user()
        login(self.c)
        self.assertIn('name="palette" value="gold"', self.c.get("/create?template=glitter&group=parties&palette=gold").text)
        r = self.c.post("/create", {"category": "birthday", "template": "glitter", "hosts": "Naledi", "palette": "gold"})
        uid = r.location.split("/events/")[1].split("/")[0]
        self.assertEqual(db.loads(db.val("SELECT design FROM events WHERE uid = ?", (uid,)), {})["palette"], "gold")
        self.assertIn("/static/img/studio/glitter/gold/disco.webp", self.c.get(f"/dashboard/events/{uid}/preview").text)

    def test_an_unknown_look_is_ignored(self):
        text = self.c.get('/templates/glitter?style="><script>').text
        self.assertNotIn('"><script>', text.split("</head>", 1)[1].split("<footer", 1)[0].replace('"></script><script>', ""))
        self.assertRegex(text, r'data-look="silver" aria-current="true"')
        self.assertNotIn("palette=", re.search(r'data-look-use href="([^"]+)"', text).group(1))

    def test_templates_are_chosen_by_their_picture(self):
        for path in ("/create", "/create?group=baby"):
            text = self.c.get(path).text
            self.assertIn("/static/img/posters/", text, path)
            self.assertNotIn("palette-swatches", text, path)                  # the picture already shows the colours


class HomeReelTest(unittest.TestCase):
    def test_the_phone_on_the_home_page_shows_finished_websites(self):
        from app.views import marketing
        text = Client(fresh_app("studio-home")).get("/").text
        reel = re.search(r'<div class="phone__screen reel">.*?</div></div>', text, re.S).group(0)
        shots = re.findall(r'<img src="/static/(img/posters/[\w-]+\.webp)\?v=\w+" alt="" width="546" height="1173"', reel)
        self.assertEqual(shots, [f"img/posters/{slug}-phone.webp" for slug, _ in marketing.REEL])
        for s in shots:
            self.assertEqual(webp_size((config.STATIC_DIR / s).read_bytes()), (546, 1173), s)
        self.assertEqual(shots[0], "img/posters/nguni-phone.webp")
        css = (config.STATIC_DIR / "css/app.css").read_text()
        at = css.index("@keyframes reel ")
        self.assertIn("prefers-reduced-motion", css)
        self.assertGreater(at, 0)


class StudioScriptTest(unittest.TestCase):
    """What the browser is asked to do, checked in the files themselves (tools and eyes check the rest)."""

    def test_nothing_moves_for_visitors_who_prefer_less_motion(self):
        js = (config.STATIC_DIR / "js/studio.js").read_text()
        self.assertIn('if (mm("(prefers-reduced-motion: reduce)")) return;', js)

    def test_the_old_flat_drawings_are_gone(self):
        from app.eventsite import invites
        for name in ("COW", "CREST", "POT", "BASKET_BOWL"):
            self.assertTrue(hasattr(invites, name), name)                     # Terracotta's own, still used by events made with it
        for name in ("hide", "seal", "disco", "balloons", "TEDDY", "CANDLE", "name_fit", "nv_body"):
            self.assertFalse(hasattr(invites, name), name)


if __name__ == "__main__":
    unittest.main()
