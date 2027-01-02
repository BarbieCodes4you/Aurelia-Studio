"""The living openings of the invitation collection (January 2027).

Each design opens on its own stage (studio.py): real 3D art that moves with the pointer, the scroll and the phone in
your hand, the names set as large as they can go, and the day, the place and the reply on one bar. No two share a
composition: a red room hung with baubles, a medallion of beads turning like a wheel, a cowhide envelope that opens,
a satin ribbon running through the names, a bear waving behind the card, a room lit by a mirror ball.

Every opening says the same things in the same order, as real text: crest, greeting, welcome, names, families, day,
time, place, reply. The art is decoration and hidden from screen readers.
"""
from __future__ import annotations

from ..web import esc
from . import designs as D
from . import studio as X
from . import suite as S
from . import themes
from .invites import actions, balloon_text, crest, date_row, families, life_years, reply_by, where
from .kits import MEMORIAL_NAV, kit

MESH = '<span class="sx-mesh"><i></i><i></i><i></i></span>'


def _pieces(ctx):
    return lambda *a, **k: X.piece(ctx, *a, **k)


def bar(ctx, p: str, label: str = "RSVP", extra: str = "") -> str:
    """The bar under the names: the day, the time and the place, and what to do next."""
    return (f'<div class="sx-bar {p}-bar">{date_row(ctx, "sx-date")}{where(ctx, "sx-where")}'
            f'<div class="sx-act">{actions(ctx, label)}{reply_by(ctx)}</div>{extra}</div>')


def welcome(ctx, p: str, cls: str = "sx-pill") -> str:
    return f'<p class="{cls} sx-kick {p}-kicker">{esc(ctx["wording"]["welcome"])}</p>'


def stage(ctx, p: str, copy: str, back: str = "", front: str = "", bg: str = "", fx: str = "", attrs: str = "") -> str:
    """One opening: the backdrop, the art behind the words, the words, the art in front and the particles."""
    return (f'<header class="{p}-hero" id="welcome" data-stage="{ctx["design"]}"{attrs}><div class="sx-bg" aria-hidden="true">{bg}<i class="sx-glow"></i></div>'
            f'{back}{fx}<div class="sx-copy">{copy}</div>{front}</header>')


def words(ctx, p: str, label: str = "RSVP", above: str = "", below: str = "", amp: str = "&amp;", shape: tuple = (2, 1),
          row: bool = False, kick: str = "sx-pill") -> str:
    """The words every opening carries, in reading order."""
    return (f'{above}{crest(ctx)}{D.greeting(ctx)}{welcome(ctx, p, kick) if kick else ""}{X.names(ctx, f"{p}-names", amp, shape=shape, row=row)}'
            f'{families(ctx)}{below}{bar(ctx, p, label)}')


def page(ctx, p: str, hero: str, secs: list, nav: str = "") -> str:
    return (hero + (nav or D.nav(ctx, secs, f"ev-nav iv-nav {p}-nav")) + X.marquee(ctx) + S.photo(ctx, p) + S.compose(ctx, secs, kit(ctx)))


def festive(ctx) -> str:
    """Festive: a red room hung with glass and gold baubles that swing when you brush past, pine, gifts and falling snow."""
    o = _pieces(ctx)
    back = X.layer(
        o("bauble3", 30, 7, 7.5, .2, act="hang", cls="sx-o--soft", m=(30, 4, 14), i=2), o("bauble4", 69.5, 6, 9.5, .3, act="hang", m=(68, 3.5, 18), i=3),
        o("bauble2", 15, 10, 9.5, .42, act="hang", cls="sx-shadow", m=(), i=4), o("bauble1", 86.5, 13, 11, .5, act="hang", cls="sx-shadow", m=(), i=5),
        o("bauble2", 56, 2, 5.5, .15, act="hang", cls="sx-o--soft", m=(), i=1))
    front = X.layer(
        o("bauble1", 4, 36, 16, .95, act="hang", cls="sx-shadow", m=(8, 8, 25), i=3, eager=True),
        o("bauble3", 97, 42, 14.5, .9, act="hang", cls="sx-shadow", m=(93, 7, 24), i=4, eager=True),
        o("pine", 13, 3, 44, .6, rot=-6, act="sway", cls="fs-pine sx-shadow", m=(12, 1, 88), i=1, eager=True),
        o("pine", 88, 2, 40, .55, rot=7, act="sway", cls="fs-pine fs-pine--r sx-shadow", m=(92, 0, 80), i=2, flip=True),
        o("gift", 9.5, 85, 19, .8, cls="sx-shadow fs-floor", m=(14, 92.5, 34), i=6, act="still"),
        o("canes", 91.5, 83, 14, .85, rot=8, cls="sx-shadow fs-floor", m=(90, 92.5, 24), i=7, act="sway"), cls="sx-objs--front")
    hero = stage(ctx, "fs", words(ctx, "fs", shape=(3.1, 1)), back, front, '<span class="fs-spot"></span>', X.fx("snow", n=1.1))
    return page(ctx, "fs", hero, D.collect(ctx, S.ORDER))


def matcha(ctx) -> str:
    """Matcha: an iced strawberry matcha, a pilates ball, a bamboo whisk and bubbles that pop, in soft pink light."""
    o = _pieces(ctx)
    back = X.layer(o("pball", 65, 73, 25, .45, cls="sx-shadow", m=(20, 84, 46), i=3), o("whisk", 93, 23, 12.5, .35, rot=14, cls="sx-shadow", m=(92, 8, 23), i=4),
                   o("bow", 7.5, 11, 15, .3, rot=-16, cls="sx-shadow", m=(9, 6, 27), i=1))
    front = X.layer(o("latte", 80, 49, 27, .8, rot=5, cls="sx-shadow mt-latte", m=(70, 83.5, 41), i=2, eager=True), o("berry", 94.5, 81, 11, 1.1, rot=12, cls="sx-shadow", m=(95, 94, 22), i=5),
                    o("berry", 55, 91, 7, .7, rot=-20, cls="sx-shadow", m=(46, 93, 14), i=6), cls="sx-objs--front")
    hero = stage(ctx, "mt", words(ctx, "mt", "Save my spot", shape=(1.8, 1.36)), back, front, MESH, X.fx("bubbles", "#ffffff,#ffc9d6,#d8e6b0", sprite=X.url(ctx, "bubble")))
    return page(ctx, "mt", hero, D.collect(ctx, S.ORDER))


def ribbon(ctx) -> str:
    """Ribbon: the names set across the page like a magazine cover, a satin ribbon sweeping between them to a full bow, and pearls."""
    o = _pieces(ctx)
    said, one = ctx, ctx["names"][0].split() if len(ctx["names"]) == 1 else []
    if len(one) > 1:          # a single name of several words stands either side of the ribbon as well
        cut = min(range(1, len(one)), key=lambda k: abs(X.room(" ".join(one[:k])) - X.room(" ".join(one[k:]))))
        said = {**ctx, "names": [" ".join(one[:cut]), " ".join(one[cut:])], "_halves": True}
    low = 14 if len(one) == 1 else 0          # a single word stands above it
    back = X.layer(o("wave", 50, 42 + low, 126, .5, rot=-12, act="still", m=(50, 37 + low, 230), cls="rb-wave", flip=True, eager=True), o("curl", 4.5, 10, 9, .25, rot=14, act="sway", cls="sx-shadow", m=(5, 6, 20), i=2),
                   o("pearls", 9, 84, 22, .7, rot=-8, cls="sx-shadow", m=(10, 92, 60), i=3))
    front = X.layer(o("bow", 80, 18 + low, 27, .85, rot=4, act="sway", cls="sx-shadow rb-bigbow", m=(80, 8, 46), i=1, eager=True),
                    o("pearl", 65, 11, 3, 1, cls="sx-shadow", m=(), i=4), o("pearl", 95, 72, 4.6, 1.2, cls="sx-shadow", m=(90, 96.5, 7), i=5), cls="sx-objs--front")
    hero = stage(ctx, "rb", words(said, "rb", "Kindly reply", kick="rb-kick", shape=(1.5, 1.2)), back, front, MESH)
    return page(ctx, "rb", hero, D.collect(ctx, S.ORDER))


def weave(ctx) -> str:
    """Weave: hills made of thread, a woven sun rising behind them, and silk tassels that swing."""
    o = _pieces(ctx)
    sun = f'<span class="wv-disc">{X.img(ctx, "cloth", sizes="36vw", eager=True)}</span>'
    back = X.layer(o("cloth", 78, 42, 33, .3, act="spin", cls="wv-sun", m=(76, 7, 52), i=1, inner=sun), o("threads", 50, 87, 122, .55, act="still", cls="wv-hills", m=(50, 84, 260), i=0, eager=True))
    front = X.layer(o("tassel", 95.5, 0, 6.4, .9, act="hang", cls="sx-shadow", m=(93, -3, 13), i=2, eager=True), o("tassel", 89.5, -9, 5.2, .7, act="hang", cls="sx-shadow", m=(80, -9, 11), i=3),
                    o("tassel", 3.5, -16, 5, .6, act="hang", cls="sx-shadow", m=(6, -12, 11), i=4), cls="sx-objs--front")
    hero = stage(ctx, "wv", words(ctx, "wv", shape=(2.05, 1.45)), back, front, MESH)
    return page(ctx, "wv", hero, D.collect(ctx, S.ORDER))


def heritage(ctx) -> str:
    """Heritage: a medallion of glass beads turning like a wheel, each culture's own pattern, strands that swing and a band of beads that never ends."""
    from .cultures import WORDS
    o = _pieces(ctx)
    key = themes.culture("heritage", ctx["theme"]["palette"]) or "classic"
    word, line = WORDS[key]
    back = X.layer(o("medal", 82, 47, 64, .35, act="spin", cls="cu-medal", m=(50, 5.5, 106), i=1, eager=True),
                   o("strand", 50.5, 0, 9, .25, act="hang", cls="sx-o--soft", m=(), i=4))
    front = X.layer(o("emblem", 81, 48, 23, .95, cls="sx-shadow cu-emblem", m=(50, 9, 42), i=2, eager=True),
                    o("strand", 97, 0, 13, .7, act="hang", cls="sx-shadow", m=(95, 0, 21), i=3), o("strand", -.4, 0, 10.5, .6, act="hang", cls="sx-shadow", m=(3, 0, 20), i=5), cls="sx-objs--front")
    above = (f'<p class="cu-word">{esc(word)}</p>' if word else "") + f'<p class="cu-line">{esc(line)}</p>'
    hero = stage(ctx, "cu", words(ctx, "cu", below=welcome(ctx, "cu", "cu-welcome"), above=above, kick="", shape=(2.5, 1.7)), back, front + X.band(ctx), "", attrs=f' data-culture="{key}"')
    return page(ctx, "cu", hero, D.collect(ctx, S.ORDER))


def teddy(ctx) -> str:
    """Teddy: a plush bear waves from behind the card and follows you with its eyes, under clouds, a moon and balloons."""
    o = _pieces(ctx)
    back = X.layer(o("moon", 85, 19, 13, .3, rot=-8, act="sway", cls="sx-shadow", m=(85, 9, 24), i=2), o("cloud", 15, 20, 25, .25, m=(10, 9, 46), i=1), o("cloud", 66, 11, 14, .15, cls="sx-o--soft", m=(), i=3),
                   o("cloud", 82, 58, 27, .4, m=(96, 42, 44), i=4), o("cloud", 9, 66, 30, .45, m=(0, 47, 40), i=5))
    front = X.layer(o("balloon_a", 15.5, 46, 12.5, .9, rot=-7, cls="sx-shadow", m=(8, 42, 19), i=2, eager=True), o("balloon_w", 24, 56, 8.5, .6, rot=6, cls="sx-shadow", m=(), i=4),
                    o("balloon_w", 85, 44, 11.5, .9, rot=8, cls="sx-shadow", m=(93, 40, 17), i=3), o("balloon_a", 76.5, 57, 8, .6, rot=-6, cls="sx-shadow", m=(), i=5), cls="sx-objs--front")
    bear = X.flow(ctx, "bear_body", "tb-bear", .35, "still", inner=X.stack(ctx, ("bear_body", "", 0), ("bear_arm", "tb-arm", 0), ("bear_head", "tb-head", 1.1), ("bear_face", "tb-head", 2.3), ("bear_eyes", "tb-head tb-eyes", 2.9), ("bear_bow", "tb-head", .6), sizes="(max-width: 860px) 60vw, 30vw"))
    tag = '<p class="tb-tag">We can bearly wait!</p>' if ctx["group"] == "baby" else ""
    hero = stage(ctx, "tb", words(ctx, "tb", below=tag + bear, shape=(4.7, 2.4)), back, front, MESH, X.fx("gold", "#FFF3C9,#FFFFFF", .5, "sx-fx--back"))
    return page(ctx, "tb", hero, D.collect(ctx, S.ORDER))


def reveal(ctx) -> str:
    """Reveal: the page itself is split pink and blue and leans to whichever side you choose, round a mirror-bright question mark."""
    o = _pieces(ctx)
    back = X.layer(o("bunch_a", 12, 47, 27, .5, rot=-5, cls="sx-shadow", m=(8, 20, 42), i=1, eager=True), o("bunch_b", 88, 47, 27, .5, rot=5, cls="sx-shadow", m=(92, 20, 42), i=2, eager=True))
    front = X.layer(o("balloon_a", 28, 30, 8, 1, rot=-10, cls="sx-shadow", m=(5, 45, 15), i=3), o("balloon_b", 73, 26, 8.5, 1, rot=10, cls="sx-shadow", m=(95, 47, 15), i=4), cls="sx-objs--front")
    q = X.flow(ctx, "qmark", "rv-q sx-shadow", .7, "float", "(max-width: 860px) 40vw, 20vw")
    teams = ('<p class="rv-teams"><button type="button" class="rv-team rv-team--pink" data-side="pink">Team pink</button><span class="rv-or">or</span>'
             '<button type="button" class="rv-team rv-team--blue" data-side="blue">Team blue</button></p>')
    hero = stage(ctx, "rv", words(ctx, "rv", above=q, below=teams, shape=(5.6, 2.7), row=True), back, front, '<span class="rv-pink"></span><span class="rv-blue"></span>',
                 X.fx("confetti", "#FF8FB6,#7FBBF2,#FFFFFF,#FFE08A", .8), ' data-split')
    return page(ctx, "rv", hero, D.collect(ctx, S.ORDER))


def glitter(ctx) -> str:
    """Glitter: a dark room, a real mirror ball throwing light round it, and the big number in chrome foil."""
    o = _pieces(ctx)
    ball = f'{X.img(ctx, "disco", sizes="26vw", eager=True)}<canvas class="gl-live" data-ball></canvas>'
    text = balloon_text(ctx)
    size = max(2, len(text))
    foil = "".join(X.flow(ctx, f"foil_{'I' if ch == 'I' else ch.lower()}", "gl-foil", .55 + .12 * (k % 2), "float", f"{round(70 / size)}vw", i=k, rot=(-5, 4, -3, 6)[k % 4])
                   if ch != " " else '<span class="gl-gap"></span>' for k, ch in enumerate(text))
    back = X.layer(o("disco", 80, -3, 25, .25, act="hang", cls="gl-ball", m=(86, -5, 40), i=0, inner=ball), o("foilstar", 13, 23, 12, .5, rot=-14, m=(12, 15, 22), i=3),
                   o("foilstar", 27, 7, 5, .25, rot=20, cls="sx-o--soft", m=(), i=1))
    front = X.layer(o("foilstar", 93, 66, 11, 1, rot=12, m=(94, 47, 17), i=2), o("foilstar", 4.5, 76, 10, 1.1, rot=-8, m=(5, 52, 14), i=5), cls="sx-objs--front")
    hero = stage(ctx, "gl", words(ctx, "gl", "Count me in", above=f'<p class="gl-balloons" aria-hidden="true" style="--n:{size}">{foil}</p>', shape=(5.9, 2.5)), back, front, '<span class="gl-room"></span>',
                 X.fx("spots", "#FFFFFFF0,#FF9CCBE6,#A5C0FFE6", 1, "sx-fx--back") + X.fx("gold", "#ffffff,#FFD3EA", .8))
    return page(ctx, "gl", hero, D.collect(ctx, S.ORDER))


def cheers(ctx) -> str:
    """Cheers: two coupes meet with a splash, a bottle has just popped, gold falls, and the details are on a golden ticket."""
    o = _pieces(ctx)
    dp = D.date_parts(ctx)
    stub = (f'<span class="cs-stub" aria-hidden="true"><span class="cs-admit">Admit one</span><b>{esc(dp["day"])}</b><span>{esc(dp["mon"])} {esc(dp["year"])}</span></span>') if dp["day"] else ""
    back = X.layer(o("bottle", 91, 59, 15, .4, rot=17, act="sway", cls="sx-shadow cs-bottle", m=(96, 21, 24), i=1, eager=True),
                   o("bottle", 8, 60, 18, .8, rot=-11, act="sway", cls="sx-shadow cs-bottle", m=(4, 25, 27), i=2, eager=True))
    front = X.layer(o("cork", 23, 13, 5, 1.2, rot=-24, cls="cs-cork", m=(27, 8, 9), i=4), cls="sx-objs--front")
    toast = X.flow(ctx, "toast", "cs-toast", .6, "float", "(max-width: 860px) 70vw, 32vw")
    copy = (f'{toast}{crest(ctx)}{D.greeting(ctx)}{welcome(ctx, "cs")}{X.names(ctx, "cs-names", shape=(5.5, 2))}{families(ctx)}'
            f'<div class="cs-ticket">{bar(ctx, "cs", "Count me in", stub)}</div>')
    hero = stage(ctx, "cs", copy, back, front, '<span class="cs-bokeh"></span>', X.fx("fizz", "#F7E3AE,#FFF3D1", 1, "sx-fx--back") + X.fx("confetti", "#F4D27A,#FFF0C2,#C99A3B,#FFFFFF", .8, "cs-confetti"))
    return page(ctx, "cs", hero, D.collect(ctx, S.ORDER))


def nguni(ctx) -> str:
    """Traditional wedding: a cowhide envelope fills the screen, its wax seal gives, and the invitation rises out of it among pampas grass."""
    o = _pieces(ctx)
    back = X.layer(o("pampas", 13.5, 44, 30, .35, rot=-13, act="sway", cls="sx-shadow nv-grass", m=(3, 30, 62), i=1, eager=True), o("pampas", 86.5, 43, 31, .35, rot=13, act="sway", cls="sx-shadow nv-grass", m=(97, 29, 62), i=2, flip=True, eager=True),
                   o("baskets", 15, 73, 24, .5, cls="sx-shadow", m=(5, 76, 42), i=3), o("baskets", 87, 76, 18, .5, rot=8, cls="sx-shadow", m=(), i=4, flip=True))
    hide, hide2 = X.img(ctx, "hide", sizes="100vw", eager=True), X.img(ctx, "hide2", sizes="100vw", eager=True)
    front = (f'<div class="nv-pocket" aria-hidden="true"><span class="nv-hide">{hide}</span></div>'
             + X.layer(o("rings", 83, 84, 15, 1, rot=-6, cls="sx-shadow", m=(80, 90.5, 30), i=5), o("seal", 50, 93.5, 10, .9, cls="sx-shadow nv-front-seal", m=(50, 95, 22), i=6), cls="sx-objs--front")
             + f'<div class="nv-flap" aria-hidden="true"><span class="nv-flap__in"><span class="nv-hide">{hide2}</span></span><span class="nv-flap__seal">{X.img(ctx, "seal", eager=True)}</span></div>')
    card = (f'<article class="nv-card" aria-labelledby="nv-names">{crest(ctx)}{D.greeting(ctx)}{families(ctx)}{welcome(ctx, "nv", "nv-kick")}'
            f'{X.names(ctx, "nv-names", "and", "nv-names", shape=(1.7, 1.35))}<div class="nv-rule" aria-hidden="true"><i></i></div>{bar(ctx, "nv")}</article>')
    hero = stage(ctx, "nv", card, back, front, MESH, X.fx("gold", "#E8C983,#FFF1CC", .6))
    return page(ctx, "nv", hero, D.collect(ctx, S.ORDER))


def memorial(ctx) -> str:
    """Memorial: a portrait in an arch of soft light, white lilies, candles whose flames tremble, and petals falling slowly."""
    o = _pieces(ctx)
    secs = [(k, h) for k, h in D.collect(ctx, S.ORDER) if k != "countdown"]
    years = life_years(ctx)
    flames = "".join(f'<i class="mm-flame" style="--fx:{x}%;--fy:{y}%;--fs:{s}%">{X.img(ctx, "flame")}</i>' for x, y, s in ((50.5, 4.5, 11), (20.5, 32, 9), (80, 51, 8)))
    candles = f'{X.img(ctx, "candles", sizes="(max-width: 860px) 46vw, 24vw", eager=True)}{flames}'
    inside = D.hero_image(ctx, "ev-photo mm-photo") if ctx["hero"] else '<span class="mm-dawn" aria-hidden="true"></span>'
    arch = (f'<div class="mm-side"><div class="mm-arch{"" if ctx["hero"] else " mm-arch--candle"}">{inside}</div>'
            + X.layer(o("lilies", 22, 89, 20, .5, act="still", cls="sx-shadow mm-lilies", m=(14, 84, 50), i=1, eager=True, rot=-6),
                      o("sprig", 101, 16, 12, .3, act="still", cls="sx-shadow mm-sprig", m=(99, 20, 24), i=2, rot=18),
                      o("candles", 83, 91, 21, .7, act="still", cls="mm-candles", m=(84, 90, 44), i=3, inner=candles), cls="sx-objs--front") + '</div>')
    copy = (f'{arch}<div class="mm-copy">{crest(ctx)}{D.greeting(ctx)}{welcome(ctx, "mm", "mm-kick")}'
            f'<h1 class="sx-names mm-name" style="{X.fit({**ctx, "names": [ctx["hosts"]]}, (2.05, 1.85))}" data-letters><span class="ev-name">{esc(ctx["hosts"])}</span></h1>'
            f'{f"<p class=mm-years>{esc(years)}</p>" if years else ""}{bar(ctx, "mm", "Let the family know")}</div>')
    hero = stage(ctx, "mm", copy, bg='<span class="mm-rays"></span>', fx=X.fx("petals", n=.7, cls="sx-fx--back", sprite=X.url(ctx, "petal1")))
    nav = D.nav(ctx, secs, "ev-nav iv-nav mm-nav")
    for k, label in MEMORIAL_NAV.items():
        nav = nav.replace(f'href="#{k}">{esc(D.NAV_LABELS[k])}<', f'href="#{k}">{esc(label)}<')
    return page(ctx, "mm", hero, secs, nav)


OPENINGS = {"festive": festive, "matcha": matcha, "ribbon": ribbon, "weave": weave, "heritage": heritage, "teddy": teddy, "reveal": reveal,
            "glitter": glitter, "cheers": cheers, "nguni": nguni, "memorial": memorial}
