"""What each design brings to the page below its opening (suite.py): its words, its layout, its colours and its art.

`lay` picks how each part is laid out, so no two designs read the same way down the page:
  lt-*  the letter        lt-center: in the middle, its art above; lt-split: the words beside a large piece of art
  hd-*  the headings      hd-center, hd-left, or hd-side (the heading stays beside its section as you scroll)
  ct-*  the countdown     ct-slab: glass slabs; ct-art: each number on a piece of art; ct-line: bare numerals
  pg-*  the programme     pg-zig: a thread down the middle; pg-cards; pg-tix: a run of tickets; pg-list: an editorial list
  mn-*  the menu          mn-cards: a card for each course; mn-sheet: one printed menu

The deep bands take their colour from the palette, darkened (or lightened) until the words on them read easily.
"""
from __future__ import annotations

import colorsys

from . import studio as X


MEMORIAL_TITLES = {"invitation": "In loving memory", "venue": "The service", "programme": "Order of service",
                   "rsvp": "Let the family know", "registry": "In lieu of flowers", "gallery": "Memories",
                   "contact": "Family contacts", "dress_code": "Dress", "menu": "Refreshments", "seating": "Your seat"}
MEMORIAL_NAV = {"invitation": "Memory", "venue": "Service", "programme": "Order of service", "rsvp": "RSVP",
                "registry": "Donations", "gallery": "Memories", "contact": "Family", "menu": "Refreshments"}


def _rc():
    from . import render as R
    return R


def _hls(h: str):
    return colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def _hex(h: float, l: float, s: float) -> str:
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02X}" for v in colorsys.hls_to_rgb(h % 1, l, s))


def safe(bg: str, ink: str, want: float = 6.0) -> str:
    """The colour, deepened (or lightened) until the ink reads on it, keeping it rich rather than greying it."""
    R = _rc()
    h, l, s = _hls(bg)
    down, out = R.luminance(ink) > .4, bg
    for _ in range(80):
        if R.contrast(out, ink) >= want:
            break
        l = l - .01 if down else l + .01
        out = _hex(h, l, s)
    return out


def near(bg: str, turn: float = .014, up: float = .08) -> str:
    """A neighbour of a colour, a little lighter and a step round the colour wheel, for light falling across a band."""
    h, l, s = _hls(bg)
    return _hex(h + turn, min(.94, l + up), s)


def tone(bg: str, ink: str = "#FFFFFF", acc: str = "", bg2: str = "", want: float = 6.0) -> str:
    """A deep band: its two colours, and the words, the quieter words and the accent that read on both."""
    R = _rc()
    a = safe(bg, ink, want)
    b = safe(bg2 or near(a), ink, max(4.9, want - 1.4))
    worst = min((a, b), key=lambda c: R.contrast(c, ink))
    soft = ink
    for t in (.3, .24, .18, .12, .06):
        if R.contrast(R.mix(ink, worst, t), worst) >= 4.6:
            soft = R.mix(ink, worst, t)
            break
    accent = R.ink(acc or ink, worst, 4.6)
    return f"--deep:{a};--deep-2:{b};--deep-ink:{ink};--deep-soft:{soft};--deep-acc:{accent}"


def _p(ctx):
    return lambda *a, **k: X.piece(ctx, *a, **k)


def _f(ctx, name, cls="", **k):
    return X.flow(ctx, name, "sx-shadow " + cls, eager=False, **k)


def _tex(ctx, name, cls=""):
    u = X.url(ctx, name)
    return f'<span class="st-tex{" " + cls if cls else ""}" style="--tex:url({u})"></span>' if u else ""


def festive(ctx) -> dict:
    """Velvet red and pine green rooms with falling snow; the countdown hangs as four glass baubles."""
    c, o, pal = ctx["theme"]["colors"], _p(ctx), ctx["theme"].get("palette")
    red, green = {"evergreen": (c["accent2"], "#16452F"), "frost": (c["accent"], "#1C3A5C")}.get(pal, (c["accent"], c["accent2"]))
    cream = "#FFF6E6"

    def art(_, k):
        return {
            "invitation": o("pine", 2, 10, 34, .5, rot=-28, act="sway", cls="sx-shadow", m=(-4, 3, 78), i=1) + o("canes", 95, 74, 13, .9, rot=12, cls="sx-shadow", m=(95, 101, 20), i=2)
            + o("bauble3", 88, 2, 8, .5, act="hang", cls="sx-shadow", m=(90, 0, 17), i=3) + o("bauble2", 95.5, -3, 6, .4, act="hang", cls="sx-shadow", m=(), i=4),
            "countdown": o("pine", 4, 2, 40, .45, rot=-10, act="sway", cls="sx-shadow", m=(0, 0, 84), i=1) + o("pine", 97, 2, 38, .45, rot=10, act="sway", cls="sx-shadow", m=(100, 0, 80), i=2, flip=True)
            + o("gift", 5, 92, 15, .8, cls="sx-shadow", m=(9, 103, 26), i=3) + o("canes", 95, 88, 11, .9, rot=8, cls="sx-shadow", m=(93, 96, 21), i=4),
            "programme": o("bauble1", 4, 0, 9, .5, act="hang", cls="sx-shadow", m=(), i=2) + o("bauble4", 96, 4, 9, .7, act="hang", cls="sx-shadow", m=(94, 0, 18), i=3),
            "menu": o("pine", 99, 4, 34, .4, rot=16, act="sway", cls="sx-shadow", m=(100, 0, 70), i=1, flip=True),
            "dress_code": o("bow", 77, 52, 34, .7, rot=8, cls="sx-shadow", m=(82, 10, 42), i=1) + o("bauble3", 95, 0, 8, .6, act="hang", cls="sx-shadow", m=(), i=2),
            "rsvp": o("bauble2", 47, 0, 7, .5, act="hang", cls="sx-shadow", m=(12, 0, 16), i=1) + o("bauble1", 97, -4, 10, .8, act="hang", cls="sx-shadow", m=(92, -1, 20), i=2)
            + o("pine", 2, 97, 36, .5, rot=-150, act="sway", cls="sx-shadow", m=(0, 99, 70), i=3),
        }.get(k, "")
    return {"p": "fs", "lay": "lt-center hd-center ct-slab pg-zig mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": tone(red, cream, "#FFD98A"), "rsvp": tone(green, cream, "#FFD98A")},
            "kickers": {"countdown": "Until we celebrate", "menu": "The festive table", "dress_code": "Dress the part"},
            "prog": {"activity": "gift", "reception": "cloche"}, "answers": ("gift", "plane"), "edges": ("countdown", "menu", "rsvp"),
            "count": ('<span class="fs-orb"></span>',),
            "emblem": lambda _: _f(ctx, "gift"), "art": art, "reply": lambda _: _f(ctx, "bow"),
            "fx": lambda _, k: X.fx("snow", n=1) if k in ("countdown", "rsvp") else "",
            "tiles": [("bauble1", "a"), ("gift", "b"), ("canes", "c"), ("bauble4", "a"), (X.img(ctx, "pine", "st-tile__fill"), "e"), ("bow", "b")]}


def matcha(ctx) -> dict:
    """Soft blocks of colour with dripping edges; numbers float inside bubbles that pop."""
    c, o = ctx["theme"]["colors"], _p(ctx)

    def art(_, k):
        return {
            "invitation": o("berry", 92, 14, 8, .9, rot=14, cls="sx-shadow", m=(92, 3, 17), i=1) + o("whisk", 4, 88, 10, .6, rot=-18, cls="sx-shadow", m=(79, 27, 15), i=2),
            "countdown": o("pball", 99, 92, 20, .5, cls="sx-shadow", m=(95, 101, 30), i=1) + o("berry", 96, 17, 9, 1, rot=16, cls="sx-shadow", m=(94, 6, 18), i=2),
            "programme": o("pball", 99, 82, 19, .5, cls="sx-shadow", m=(100, 99, 38), i=1),
            "menu": o("latte", 93, 8, 15, .7, rot=8, cls="sx-shadow", m=(88, 1, 27), i=1) + o("berry", 3, 74, 9, .9, rot=-14, cls="sx-shadow", m=(4, 99, 18), i=2),
            "dress_code": o("bow", 86, 30, 20, .7, rot=10, cls="sx-shadow", m=(86, 7, 32), i=1) + o("pball", 72, 92, 11, .9, cls="sx-shadow", m=(94, 96, 24), i=2),
            "rsvp": o("berry", 47, 90, 8, .9, rot=-10, cls="sx-shadow", m=(8, 99, 18), i=1) + o("whisk", 97, 6, 10, .6, rot=18, cls="sx-shadow", m=(93, 1, 19), i=2),
        }.get(k, "")
    return {"p": "mt", "lay": "lt-split hd-left ct-art pg-cards mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": tone(c["accent2"], "#FFFFFF", "#FFE3EA"), "rsvp": tone(c["accent"], c["text"], c["text"], want=5.6)},
            "kickers": {"countdown": "Slowly, slowly", "menu": "On the menu", "programme": "The morning"},
            "prog": {"activity": "ball", "reception": "cup", "other": "spark"}, "count": ("bubble",), "edges": ("countdown", "menu", "rsvp"),
            "emblem": lambda _: _f(ctx, "latte", rot=6), "art": art, "reply": lambda _: _f(ctx, "bow"),
            "fx": lambda _, k: X.fx("bubbles", "#ffffff,#ffc9d6,#d8e6b0", .9, sprite=X.url(ctx, "bubble")) if k in ("countdown", "rsvp") else "",
            "tiles": [("latte", "a"), ("pball", "b"), ("whisk", "c"), ("bow", "d"), ("berry", "e"), ("bubble", "b")]}


def ribbon(ctx) -> dict:
    """An editorial: fine lines, tall light letters, satin that runs from one section into the next."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    pale = _rc().luminance(c["accent"]) > .24          # blush and powder blue stay pale, with dark words

    def art(_, k):
        return {
            "invitation": o("curl", 92, 30, 10, .7, rot=12, act="sway", cls="sx-shadow", m=(94, 8, 19), i=1) + o("pearls", 8, 90, 24, .6, rot=-10, cls="sx-shadow", m=(8, 98, 52), i=2),
            "countdown": o("wave", 50, 88, 112, .6, act="still", m=(50, 92, 240), cls="rb-band-wave"),
            "programme": o("curl", -.5, 78, 8, .6, rot=-10, act="sway", cls="sx-shadow", m=(), i=1),
            "menu": o("bow", 86, 4, 17, .7, rot=10, act="sway", cls="sx-shadow", m=(84, 1, 34), i=1),
            "dress_code": o("pearls", 84, 84, 30, .8, rot=6, cls="sx-shadow", m=(80, 96, 60), i=1),
            "rsvp": o("wave", 50, 90, 130, .5, act="still", m=(50, 97, 300), cls="rb-band-wave", flip=True) + o("pearl", 47, 16, 3.4, 1.1, cls="sx-shadow", m=(), i=1) + o("pearl", 95, 10, 5, 1.3, cls="sx-shadow", m=(92, 4, 9), i=2),
        }.get(k, "")
    return {"p": "rb", "lay": "lt-center hd-side ct-line pg-list mn-sheet rs-split", "bands": {"countdown": "tint", "rsvp": "deep"},
            "tone": {"rsvp": tone(c["accent"], c["text"], c["text"], want=5.6) if pale else tone(c["accent"], "#FFFFFF", c["accent2"])},
            "kickers": {"countdown": "Until we say I do" if ctx["group"] == "weddings" else "Until the day"},
            "emblem": lambda _: _f(ctx, "bow", act="sway"), "art": art, "reply": lambda _: _f(ctx, "bow", act="sway"),
            "fx": lambda _, k: X.fx("gold", "#ffffff,#FFF3DC", .5) if k == "rsvp" else "",
            "tiles": [("bow", "a"), ("pearls", "e"), ("curl", "c"), ("wave", "b"), ("pearl", "d"), ("bow", "e")]}


def weave(ctx) -> dict:
    """Cloth and thread: bands of weaving, stitched cards, tassels that swing from the edges."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    cloth = X.img(ctx, "cloth", sizes="(max-width: 860px) 44vw, 20vw")

    def art(_, k):
        return {
            "invitation": o("tassel", 93, 0, 7, .7, act="hang", cls="sx-shadow", m=(92, 0, 14), i=1) + o("tassel", 87, -6, 5, .5, act="hang", cls="sx-shadow", m=(), i=2),
            "countdown": o("threads", 50, 91, 112, .5, act="still", m=(50, 101, 240), cls="wv-band-hills") + o("tassel", 3.5, 0, 6, .7, act="hang", cls="sx-shadow", m=(), i=1) + o("tassel", 96.5, 0, 6, .7, act="hang", cls="sx-shadow", m=(95, 0, 13), i=2),
            "programme": o("tassel", 97, 0, 6, .6, act="hang", cls="sx-shadow", m=(), i=1),
            "menu": o("tassel", 97, 0, 5, .6, act="hang", cls="sx-shadow", m=(93, 0, 12), i=1),
            "dress_code": o("tassel", 88, -2, 9, .8, act="hang", cls="sx-shadow", m=(78, -10, 11), i=2) + o("tassel", 96, 2, 8, 1, act="hang", cls="sx-shadow", m=(92, -5, 13), i=3),
            "rsvp": o("threads", 50, 91, 122, .5, act="still", m=(50, 97, 290), cls="wv-band-hills", flip=True) + o("tassel", 47, 0, 5.6, .6, act="hang", cls="sx-shadow", m=(92, 0, 13), i=1),
        }.get(k, "")
    return {"p": "wv", "lay": "lt-split hd-side ct-slab pg-zig mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": tone(c["accent"], "#FFFFFF", "#FFE2C8"), "rsvp": tone(c["text"], "#FFFFFF", c["accent2"])},
            "count": (f'<span class="wv-patch">{cloth}</span>',), "vars": f"--wv-cloth:url({X.url(ctx, 'cloth')}) center/440px",
            "emblem": lambda _: f'<span class="wv-loom">{X.img(ctx, "cloth", sizes="(max-width: 860px) 70vw, 34vw")}</span>' + _f(ctx, "seal", "wv-loom__seal", act="float"),
            "art": art, "reply": lambda _: _f(ctx, "seal"),
            "fx": lambda _, k: X.fx("gold", "#FFE7C2,#ffffff", .7) if k in ("countdown", "rsvp") else "",
            "tiles": [(X.img(ctx, "cloth", "st-tile__fill"), "a"), ("tassel", "b"), (X.img(ctx, "threads", "st-tile__fill"), "c"), ("seal", "d"), ("tassel tassel", "e"), (X.img(ctx, "cloth", "st-tile__fill"), "b")]}


def heritage(ctx) -> dict:
    """Beadwork everywhere: bands of it run along every edge, and each number sits at the heart of a turning medallion."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    edge = X.band(ctx, "cu-band--edge cu-band--t") + X.band(ctx, "cu-band--edge cu-band--b cu-band--back")

    def art(_, k):
        return {
            "invitation": o("strand", 3, 0, 9, .5, act="hang", cls="sx-shadow", m=(5, 0, 17), i=1) + o("strand", 97, 0, 9, .5, act="hang", cls="sx-shadow", m=(95, 0, 17), i=2),
            "programme": o("medal", 107, 66, 38, .4, act="spin", cls="sx-shadow", m=(103, 5, 54), i=1),
            "dress_code": o("medal", 88, 52, 40, .5, act="spin", cls="sx-shadow", m=(103, 8, 58), i=1),
            "rsvp": o("strand", 47.5, 4, 7, .5, act="hang", cls="sx-shadow", m=(), i=1) + o("medal", 1, 92, 32, .4, act="spin", cls="sx-shadow", m=(0, 98, 66), i=2),
        }.get(k, "")
    return {"p": "cu", "lay": "lt-center hd-center ct-art pg-zig mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": tone(c["accent2"], "#FFFFFF", "#FFDFA6", want=7), "rsvp": tone(c["text"], "#FFFFFF", "#FFDFA6", want=7)},
            "count": ("medal",), "vars": f"--cu-bead:url({X.url(ctx, 'band')})", "emblem": lambda _: _f(ctx, "emblem"), "art": art, "reply": lambda _: _f(ctx, "emblem"),
            "bg": lambda _, k: _tex(ctx, "panel") + edge, "fx": lambda _, k: X.fx("gold", "#FFD98A,#FFF1CC", .6) if k in ("countdown", "rsvp") else "",
            "tiles": [(X.img(ctx, "panel", "st-tile__fill"), "a"), ("emblem", "d"), ("medal", "c"), ("strand", "e"), (X.img(ctx, "band", "st-tile__fill"), "b"), ("emblem medal", "a")]}


def nguni(ctx) -> dict:
    """Cowhide and gold: bands with a hide edge, ivory cards, and each number pressed into a gold wax seal."""
    c, o = ctx["theme"]["colors"], _p(ctx)

    def art(_, k):
        return {
            "invitation": o("pampas", 3, 62, 24, .4, rot=-14, act="sway", cls="sx-shadow", m=(4, 19, 34), i=1) + o("pampas", 97, 60, 24, .4, rot=14, act="sway", cls="sx-shadow", m=(96, 19, 34), i=2, flip=True),
            "countdown": o("pampas", 2, 74, 24, .5, rot=-12, act="sway", cls="sx-shadow", m=(0, 95, 48), i=1) + o("pampas", 98, 74, 24, .5, rot=12, act="sway", cls="sx-shadow", m=(100, 95, 48), i=2, flip=True),
            "programme": o("baskets", 99, 88, 20, .5, cls="sx-shadow", m=(98, 99, 44), i=1),
            "menu": o("baskets", 3, 10, 21, .5, cls="sx-shadow", m=(6, 2, 42), i=1),
            "dress_code": o("baskets", 87, 46, 27, .6, rot=6, cls="sx-shadow", m=(88, 88, 50), i=1),
            "rsvp": o("pampas", 1, 80, 26, .5, rot=-14, act="sway", cls="sx-shadow", m=(0, 97, 50), i=1) + o("rings", 48, 92, 9, .9, rot=-8, cls="sx-shadow", m=(90, 98, 24), i=2),
        }.get(k, "")
    return {"p": "nv", "lay": "lt-center hd-center ct-art pg-cards mn-sheet rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {k: tone(_rc().mix(c["accent2"], "#160D07", .55), "#FFF8EA", "#F0CF8C", want=8) for k in ("countdown", "rsvp")},
            "count": ("seal",), "emblem": lambda _: _f(ctx, "rings", rot=-6), "art": art, "reply": lambda _: _f(ctx, "seal"),
            "bg": lambda _, k: _tex(ctx, "hide", "nv-edge nv-edge--t") + _tex(ctx, "hide2", "nv-edge nv-edge--b"),
            "fx": lambda _, k: X.fx("gold", "#E8C983,#FFF1CC", .8) if k in ("countdown", "rsvp") else "",
            "tiles": [(X.img(ctx, "hide", "st-tile__fill"), "a"), ("rings", "d"), ("baskets", "e"), ("pampas", "c"), ("seal", "b"), (X.img(ctx, "hide2", "st-tile__fill"), "a")]}


def teddy(ctx) -> dict:
    """A bedtime story: clouds to sit on, a night sky with a moon for the sleeps still to go, and the bear at the end."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    R = _rc()

    def art(_, k):
        return {
            "invitation": o("cloud", 2, 24, 22, .4, m=(0, 8, 40), i=1) + o("cloud", 98, 70, 26, .5, m=(101, 103, 38), i=2) + o("balloon_a", 93, 22, 8, .9, rot=8, cls="sx-shadow", m=(92, 12, 15), i=3),
            "countdown": o("moon", 88, 17, 13, .5, rot=-8, act="sway", cls="sx-shadow", m=(84, 7, 25), i=1) + o("cloud", 4, 88, 26, .6, m=(-3, 105, 46), i=2) + o("cloud", 97, 92, 28, .7, m=(103, 108, 46), i=3),
            "programme": o("balloon_w", 97, 24, 8, .8, rot=7, cls="sx-shadow", m=(), i=1) + o("balloon_a", 2.5, 62, 8.5, .8, rot=-7, cls="sx-shadow", m=(), i=2),
            "menu": o("cloud", 99, 8, 22, .4, m=(98, 1, 42), i=1),
            "dress_code": o("balloon_a", 82, 42, 12, .8, rot=-6, cls="sx-shadow", m=(78, 14, 17), i=1) + o("balloon_w", 92, 52, 10, .6, rot=8, cls="sx-shadow", m=(92, 18, 14), i=2) + o("cloud", 86, 86, 26, .5, m=(90, 96, 44), i=3),
            "rsvp": o("cloud", 2, 90, 30, .5, m=(0, 98, 50), i=1) + o("cloud", 99, 12, 26, .5, m=(100, 2, 44), i=2) + o("balloon_w", 46, 22, 7, .9, rot=-6, cls="sx-shadow", m=(), i=3),
        }.get(k, "")

    def sitting():
        return X.stack(ctx, ("bear_body", "", 0), ("bear_arm", "tb-arm", 0), ("bear_head", "tb-head", 1.1), ("bear_face", "tb-head", 2.3), ("bear_eyes", "tb-head tb-eyes", 2.9),
                       ("bear_bow", "tb-head", .6), sizes="(max-width: 860px) 60vw, 24vw", eager=False)

    def bear(_):
        return X.flow(ctx, "bear_body", "tb-bear2", .35, "still", eager=False, inner=sitting())
    return {"p": "tb", "lay": "lt-center hd-center ct-art pg-cards mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": tone(R.mix(c["text"], c["accent"], .18), "#FFFDF4", "#FFE7AE", want=7), "rsvp": tone(c["accent"], c["text"], c["text"], want=5.6)},
            "kickers": {"countdown": "Counting the sleeps" if ctx["group"] == "baby" else "Until the party", "menu": "Nibbles and treats"},
            "prog": {"other": "balloon", "activity": "star", "reception": "cup", "entertainment": "music"}, "count": ("cloud",), "answers": ("balloon", "plane"), "edges": ("countdown", "menu", "rsvp"),
            "emblem": lambda _: _f(ctx, "moon", act="sway"), "art": art, "reply": bear,
            "fx": lambda _, k: X.fx("gold", "#FFF3C9,#FFFFFF", 1 if k == "countdown" else .5) if k in ("countdown", "rsvp") else "",
            "tiles": [("balloon_a", "a"), ("moon", "c"), ("cloud", "b"), ("balloon_w balloon_a", "e"), (f'<span class="st-tile__p tb-tile">{sitting()}</span>', "d"), ("cloud", "a")]}


def reveal(ctx) -> dict:
    """Two sides to everything: pink and blue share every band, and the numbers go up on balloons."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    ink = "#1E1B2E"
    pink, blue = safe(c["accent"], ink, 5.6), safe(c["accent2"], ink, 5.6)
    split = f"--deep:{pink};--deep-2:{blue};--deep-ink:{ink};--deep-soft:{ink};--deep-acc:{ink}"

    def art(_, k):
        return {
            "invitation": o("balloon_a", 6, 74, 9, .8, rot=-8, cls="sx-shadow", m=(9, 21, 15), i=1) + o("balloon_b", 95, 18, 10, .9, rot=8, cls="sx-shadow", m=(92, 4, 17), i=2),
            "countdown": o("balloon_a", 3, 24, 8, 1, rot=-10, cls="sx-shadow", m=(6, 3, 14), i=1) + o("balloon_b", 97, 76, 9, 1, rot=10, cls="sx-shadow", m=(95, 98, 15), i=2),
            "programme": o("bunch_b", 99, 30, 17, .5, rot=6, cls="sx-shadow", m=(), i=1),
            "menu": o("bunch_a", 97, 12, 16, .5, rot=8, cls="sx-shadow", m=(92, 2, 28), i=1),
            "dress_code": o("bunch_a", 76, 46, 19, .7, rot=-7, cls="sx-shadow", m=(72, 12, 26), i=1) + o("bunch_b", 91, 52, 19, .7, rot=7, cls="sx-shadow", m=(92, 13, 26), i=2),
            "rsvp": o("bunch_a", 3, 84, 18, .5, rot=-6, cls="sx-shadow", m=(4, 97, 34), i=1) + o("bunch_b", 98, 12, 17, .5, rot=6, cls="sx-shadow", m=(96, 2, 30), i=2),
        }.get(k, "")
    return {"p": "rv", "lay": "lt-center hd-left ct-art pg-cards mn-cards rs-split", "bands": {"countdown": "deep", "menu": "tint", "rsvp": "deep"},
            "tone": {"countdown": split, "rsvp": split},
            "kickers": {"countdown": "Until we find out", "dress_code": "Pink or blue?"}, "count": ("balloon_a", "balloon_b"), "answers": ("balloon", "plane"),
            "prog": {"other": "balloon", "activity": "star", "entertainment": "spark"},
            "emblem": lambda _: _f(ctx, "qmark"), "art": art, "reply": lambda _: _f(ctx, "qmark"),
            "fx": lambda _, k: X.fx("confetti", "#FFFFFF,#FFE08A,#FF8FB6,#7FBBF2", .9) if k in ("countdown", "rsvp") else "",
            "tiles": [("balloon_a", "a"), ("balloon_b", "b"), ("qmark", "d"), ("bunch_a", "b"), ("bunch_b", "a"), ("balloon_a balloon_b", "e")]}


def glitter(ctx) -> dict:
    """The club: a dark room, chrome, moving light, and a run of backstage passes for the night."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    R = _rc()
    dark = R.luminance(c["bg"]) < .2
    room = tone(R.mix(c["surface"], c["accent2"], .07) if dark else c["text"], "#FFFFFF", c["accent"] if dark else "#FFB3D3", R.mix(c["surface"], c["accent2"], .3) if dark else R.mix(c["text"], c["accent"], .4), want=8)

    def ball(_):
        return (f'<span class="sx-o sx-o--in sx-o--still gl-ball2" data-act="still" style="--d:.3;--i:0"><span class="sx-o__p"><span class="sx-o__f">{X.img(ctx, "disco", sizes="(max-width: 860px) 60vw, 26vw")}'
                f'<canvas class="gl-live" data-ball></canvas></span></span></span>')

    def art(_, k):
        return {
            "invitation": o("foilstar", 3, 96, 13, .7, rot=-12, m=(90, 6, 22), i=1) + o("foilstar", 96, 88, 9, 1, rot=14, m=(94, 97, 17), i=2),
            "countdown": o("foilstar", 91, 15, 10, .8, rot=-10, m=(88, 4, 20), i=1) + o("foilstar", 97, 84, 13, 1, rot=12, m=(95, 98, 23), i=2),
            "programme": o("foilstar", 97, 10, 9, .8, rot=10, m=(92, 1, 17), i=1),
            "menu": o("foilstar", 2, 92, 10, .8, rot=-16, m=(), i=1),
            "dress_code": o("disco", 86, 0, 23, .4, act="hang", cls="sx-shadow", m=(84, 0, 34), i=1) + o("foilstar", 68, 80, 7, 1, rot=14, m=(), i=2),
            "rsvp": o("foilstar", 97.5, 7, 9, 1, rot=12, m=(90, 2, 15), i=1) + o("foilstar", 3, 92, 11, .8, rot=-12, m=(6, 99, 20), i=2),
        }.get(k, "")
    return {"p": "gl", "lay": "lt-split hd-left ct-slab pg-tix mn-cards rs-split", "bands": {"countdown": "deep", "rsvp": "deep"},
            "tone": {"countdown": room, "rsvp": room},
            "kickers": {"countdown": "Until the party", "dress_code": "Dress to shine", "menu": "Food and drinks"},
            "prog": {"entertainment": "disco", "reception": "glass", "speech": "mic", "other": "spark"}, "answers": ("star", "plane"),
            "count": ('<span class="gl-rim"></span>',), "emblem": ball, "art": art, "reply": lambda _: _f(ctx, "foilstar", rot=-8),
            "fx": lambda _, k: (X.fx("spots", "#FFFFFFF0,#FF9CCBE6,#A5C0FFE6", 1, "sx-fx--back") + X.fx("gold", "#ffffff,#FFD3EA", .7)) if k in ("countdown", "rsvp") else "",
            "tiles": [("disco", "a"), ("foilstar", "b"), ("foilstar foilstar", "c"), ("disco", "d"), ("foilstar", "e"), ("disco foilstar", "b")]}


def cheers(ctx) -> dict:
    """Gold on midnight: thin deco lines, bare golden numerals, tickets for the night, and a golden room to reply in."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    R = _rc()
    dark = R.luminance(c["bg"]) < .2
    night = tone(R.mix(c["bg"], "#000000", .35) if dark else c["text"], "#FFF8E8", c["accent"], R.mix(c["surface"], c["accent"], .12) if dark else R.mix(c["text"], c["accent"], .2), want=8)
    gold = tone("#E9C877", "#1B1408", "#1B1408", "#F8E6B4", want=8)
    eve = ctx["date"] and ctx["date"].month == 12 and ctx["date"].day == 31

    def art(_, k):
        return {
            "invitation": o("bottle", 5, 72, 12, .6, rot=-14, act="sway", cls="sx-shadow", m=(4, 94, 20), i=1) + o("cork", 93, 24, 5, 1.1, rot=20, m=(92, 5, 10), i=2),
            "countdown": o("coupe", 3, 84, 13, .7, rot=-10, cls="sx-shadow", m=(5, 97, 24), i=1) + o("coupe", 97, 84, 13, .7, rot=10, cls="sx-shadow", m=(95, 97, 24), i=2, flip=True),
            "programme": o("bottle", 98, 30, 12, .5, rot=12, act="sway", cls="sx-shadow", m=(), i=1),
            "menu": o("coupe", 90, 7, 13, .6, rot=10, cls="sx-shadow", m=(88, 2, 24), i=1),
            "dress_code": o("bottle", 88, 50, 15, .6, rot=14, act="sway", cls="sx-shadow", m=(91, 97, 23), i=1) + o("cork", 74, 24, 5, 1.1, rot=-20, m=(), i=2),
            "rsvp": o("bottle", 2.5, 76, 14, .6, rot=-12, act="sway", cls="sx-shadow", m=(3, 96, 24), i=1) + o("cork", 47.5, 20, 4.6, 1.2, rot=24, m=(90, 3, 9), i=2),
        }.get(k, "")
    return {"p": "cs", "lay": "lt-center hd-center ct-line pg-tix mn-sheet rs-split", "bands": {"countdown": "deep", "rsvp": "deep"},
            "tone": {"countdown": night, "rsvp": gold},
            "kickers": {"countdown": "Until midnight" if eve else "Until we raise a glass", "programme": "The night", "menu": "Dinner"},
            "prog": {"speech": "glass", "entertainment": "music", "reception": "cloche", "other": "spark"}, "answers": ("glass", "plane"),
            "emblem": lambda _: _f(ctx, "toast"), "art": art, "reply": lambda _: _f(ctx, "toast"),
            "fx": lambda _, k: X.fx("fizz", "#F7E3AE,#FFF3D1" if k == "countdown" else "#8A6420,#B98D33", 1.1) if k in ("countdown", "rsvp") else "",
            "tiles": [("toast", "a"), ("bottle", "b"), ("coupe", "c"), ("cork cork", "e"), ("toast", "d"), ("bottle", "a")]}


def memorial(ctx) -> dict:
    """Quiet: an order of service set like a printed leaflet, white lilies, and candlelight for the reply."""
    c, o = ctx["theme"]["colors"], _p(ctx)
    R = _rc()
    dark = R.luminance(c["bg"]) < .2
    night = tone(R.mix(c["surface"], c["accent"], .05) if dark else c["text"], "#FFFBF2", "#F0D9A8", R.mix(c["surface"] if dark else c["text"], c["accent"], .3), want=8)
    flames = "".join(f'<i class="mm-flame" style="--fx:{x}%;--fy:{y}%;--fs:{s}%">{X.img(ctx, "flame")}</i>' for x, y, s in ((50.5, 4.5, 11), (20.5, 32, 9), (80, 51, 8)))

    def art(_, k):
        return {
            "invitation": o("sprig", 3, 70, 12, .4, rot=-12, act="sway", cls="sx-shadow", m=(4, 95, 24), i=1) + o("sprig", 97, 30, 12, .4, rot=14, act="sway", cls="sx-shadow", m=(96, 5, 24), i=2, flip=True),
            "programme": o("lilies", 99, 104, 22, .4, rot=8, act="still", cls="sx-shadow", m=(2, 99, 44), i=1, flip=True),
            "dress_code": o("sprig", 88, 50, 16, .5, rot=10, act="sway", cls="sx-shadow", m=(90, 84, 26), i=1),
            "rsvp": o("lilies", 2, 96, 24, .4, rot=-6, act="still", cls="sx-shadow", m=(0, 99, 48), i=1),
        }.get(k, "")
    return {"p": "mm", "lay": "lt-center hd-side pg-list mn-sheet rs-split", "bands": {"programme": "tint", "rsvp": "deep"}, "tone": {"rsvp": night},
            "titles": MEMORIAL_TITLES, "letter_heading": True,
            "kickers": {"venue": "Where we gather", "programme": "The service", "rsvp": "Kindly let us know", "gallery": "Remembering",
                        "registry": "With gratitude", "contact": "The family", "menu": "Afterwards", "dress_code": "Dress"},
            "badges": {"programme": "book", "menu": "cup", "registry": "lily", "venue": "pin"}, "answers": ("heart", "mail"),
            "prog": {"ceremony": "candle", "speech": "book", "other": "lily", "reception": "cup", "entertainment": "music"},
            "funcs": [(r"funeral|memorial|vigil|service", "candle"), (r"burial|cemetery|graveside", "lily"), (r"refreshment|tea|lunch|meal|reception", "cup")],
            "emblem": lambda _: _f(ctx, "lilies", act="still"), "art": art,
            "reply": lambda _: X.flow(ctx, "candles", "mm-lit", .2, "still", eager=False, inner=X.img(ctx, "candles", sizes="(max-width: 860px) 60vw, 26vw") + flames),
            "fx": lambda _, k: X.fx("petals", n=.5, sprite=X.url(ctx, "petal1")) if k == "rsvp" else "",
            "tiles": [("lilies", "a"), ("candles", "c"), ("sprig", "b"), ("lilies", "e"), ("sprig", "d"), ("candles", "a")]}


KITS = {"festive": festive, "matcha": matcha, "heritage": heritage, "nguni": nguni, "ribbon": ribbon, "weave": weave, "teddy": teddy,
        "reveal": reveal, "glitter": glitter, "cheers": cheers, "memorial": memorial}


def kit(ctx) -> dict:
    """The kit for this website's design, in its own palette."""
    return KITS[ctx["design"]](ctx)

