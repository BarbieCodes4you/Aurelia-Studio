"""The suite (rebuilt January 2027): the page below the opening of each invitation design.

Each design opens on its own living stage (openings.py). Below it the page carries on in the same world: the
words of the invitation light up as they are read, the countdown stands in a room of its own, the venue is a
little 3D town with a pin that bounces, the day runs down a thread that fills as you scroll, the menu is a set of
cards that tilt in the hand, and every part has a real 3D icon in the palette's own colours.

Nothing here is a flat drawing: icons and art are the studio's own renders (studio.py, tools/studio3d). Cards
carry the class `tl`, which studio.js tilts towards the pointer; sections with art of their own are scenes
(`data-scene`), whose pieces can be nudged, caught and thrown. Without JavaScript, or for a visitor who asks for
less motion, every word and picture is simply there.

A design passes a kit (kits.py): its class prefix, how its parts are laid out, the words above each title, which
parts stand on a band, and its art. The information itself comes from the shared sections (designs.py), so every
design says exactly the same things.
"""
from __future__ import annotations

import re

from ..web import esc
from . import designs as D
from . import studio as X

ORDER = ["invitation", "countdown", "venue", "programme", "menu", "dress_code", "rsvp", "seating",
         "gallery", "accommodation", "registry", "contact"]
KICKERS = {"countdown": "Until the day", "venue": "Where to be", "programme": "On the day", "menu": "At the table",
           "dress_code": "What to wear", "rsvp": "Kindly reply", "seating": "Your place", "gallery": "Moments",
           "accommodation": "Staying over", "registry": "With thanks", "contact": "Get in touch"}
INFO = ("accommodation", "registry", "contact")          # shown side by side on wide screens
BADGES = {"countdown": "cal", "venue": "pin", "programme": "clock", "menu": "cloche", "dress_code": "dress",
          "rsvp": "mail", "seating": "seat", "gallery": "camera", "accommodation": "key", "registry": "gift",
          "contact": "chat"}
PROG = {"ceremony": "rings", "reception": "cloche", "speech": "mic", "entertainment": "music",
        "activity": "star", "other": "spark"}
FUNCS = [(r"funeral|memorial|vigil|service", "candle"), (r"burial|cemetery|graveside", "lily"),
         (r"refreshment|tea|brunch|breakfast", "cup"), (r"wedding|ceremony|vows|umembeso|lobola|church|nuptial|umabo|umtshato",
                                                         "rings"),
         (r"reception|dinner|lunch|party|celebration|drinks|cocktail|feast", "glass"), (r"danc|after", "music")]
FUNC_FALLBACK = ["rings", "glass", "music", "star"]


GLOW = '<i class="st-glow"></i>'           # light that follows the pointer across a band


def _call(v, ctx, *a):
    return v(ctx, *a) if callable(v) else (v or "")


def _title(sec: str, key: str) -> str:
    """Wrap the title so it can rise into view from behind its own edge."""
    return re.sub(rf'(<h2 id="{key}-h"(?: class="[^"]*")?>)(.*?)(</h2>)', r'\1<span class="st-tt"><span>\2</span></span>\3', sec, count=1)


def func_icon(name: str, n: int, kit: dict) -> str:
    low = (name or "").lower()
    for pat, ic in kit.get("funcs", FUNCS):
        if re.search(pat, low):
            return ic
    return FUNC_FALLBACK[n % len(FUNC_FALLBACK)]


# --- each part's own setting -------------------------------------------------------------------------------
def map_art(ctx) -> str:
    """The venue in a little 3D town in the palette's colours, a pin bouncing where the roads meet."""
    land = X.img(ctx, "map", sizes="(max-width: 860px) 92vw, 46vw")
    if not land:
        return ""
    return (f'<div class="st-map" aria-hidden="true"><div class="st-map__in">{land}<i class="st-map__ring"></i><i class="st-map__ring"></i>'
            f'<span class="st-map__pin">{X.img(ctx, "i/pin")}</span></div></div>')


def _countdown(ctx, html: str, kit: dict) -> str:
    """Each number stands on a piece of the design's own art when the kit names one (a cloud, a balloon, a bauble)."""
    art = kit.get("count") or ()
    n = 0

    def cell(_):
        nonlocal n
        pic = (art[n % len(art)] if art[0].startswith("<") else X.img(ctx, art[n % len(art)], sizes="(max-width: 860px) 44vw, 20vw")) if art else ""
        out = (f'<div class="ev-count__cell tl{" has-art" if pic else ""}" style="--k:{n}">'
               + (f'<span class="st-slab" aria-hidden="true">{pic}</span>' if pic else ""))
        n += 1
        return out
    html = re.sub(r'<div class="ev-count__cell">', cell, html)
    html = re.sub(r'(<b data-u="\w">.*?</b>)', r'<span class="st-num">\1</span>', html)        # a window the numbers roll through
    when = " · ".join(x for x in (ctx["date_text"], ctx["venue"].get("name") or "") if x)
    return html + (f'<p class="st-when">{esc(when)}</p>' if when else "")


def _venue(ctx, html: str, kit: dict) -> str:
    """The venue beside its 3D town, then each ceremony as a card, then the practical notes."""
    a, b = html.find('<div class="ev-notes">'), html.find('<ol class="ev-funcs">')
    if 0 <= a < b:
        html = html[:a] + html[b:] + html[a:b]
    if html.startswith('<div class="ev-venue">'):
        end = min((i for i in (html.find('<ol class="ev-funcs">'), html.find('<div class="ev-notes">')) if i > 0), default=len(html))
        card = html[:end].replace('<div class="ev-venue">', f'<div class="ev-venue st-card rv">{map_art(ctx)}<div class="st-venue__txt">', 1)
        html = card[:-len("</div>")] + "</div></div>" + html[end:]
    n = 0

    def stop(m):
        nonlocal n
        name = re.sub(r"<[^>]+>", "", m.group(1))
        out = f'<li class="ev-func st-card tl rv" style="--k:{n}">{X.icon(ctx, func_icon(name, n, kit), "st-pop")}<h3>{m.group(1)}</h3>'
        n += 1
        return out
    html = re.sub(r'<li class="ev-func"><h3>(.*?)</h3>', stop, html)
    html = re.sub(r"\d\d:\d\d – \d\d:\d\d", r'<span class="st-nb">\g<0></span>', html)        # a time range stays on one line
    for k, (word, ic) in enumerate((("Parking", "car"), ("Directions", "route"))):
        html = html.replace(f'<div class="ev-note"><h4>{word}</h4>',
                            f'<div class="ev-note st-card tl rv" style="--k:{k}">{X.icon(ctx, ic, "st-pop")}<h4>{word}</h4>', 1)
    return html


def _programme(ctx, html: str, kit: dict) -> str:
    """The day: a thread, a set of cards, a run of tickets or a list, as the kit's layout says."""
    prog = dict(PROG, **kit.get("prog", {}))
    card = " st-card tl" if re.search(r"\bpg-(cards|tix)\b", kit.get("lay", "")) else ""
    n = 0

    def node(m):
        nonlocal n
        n += 1
        return (f'<li class="ev-prog__item ev-kind-{m.group(1)}{card} rv" style="--k:{(n - 1) % 4}">'
                f'<span class="st-node">{X.icon(ctx, prog.get(m.group(1), "spark"), "st-pop")}</span>')
    html = re.sub(r'<li class="ev-prog__item ev-kind-([a-z_-]+)">', node, html)
    return html.replace('<ol class="ev-prog">', '<ol class="ev-prog" data-line>')


def _menu(ctx, html: str, kit: dict) -> str:
    """A card for each course, or one printed menu with the courses down it."""
    sheet, n = "mn-sheet" in kit.get("lay", ""), 0
    if html.count('<div class="ev-menu">') == 1:         # one menu called "Menu" under a heading that says Menu: say it once
        html = html.replace('<h3 class="ev-menu__name">Menu</h3>', '<h3 class="sr-only">Menu</h3>', 1)

    def course(m):
        nonlocal n
        n += 1
        card = "" if sheet else " st-card tl rv"
        return f'<div class="st-course{card}" style="--k:{(n - 1) % 4}">{m.group(0)}</div>'
    html = re.sub(r'<h4 class="ev-menu__course">.*?</h4><ul class="ev-menu__items">.*?</ul>', course, html, flags=re.S)
    if sheet:
        html = html.replace('<div class="ev-menu">', '<div class="ev-menu st-card tl rv" data-deg="4">')
    for word, ic in (("Drinks", "glass"), ("Catering notes", "cloche")):
        html = html.replace(f'<div class="ev-note"><h4>{word}</h4>', f'<div class="ev-note st-card tl rv">{X.icon(ctx, ic, "st-pop")}<h4>{word}</h4>', 1)
    i = html.find('<div class="ev-note st-card')
    return f'{html[:i]}<div class="ev-notes">{html[i:]}</div>' if i >= 0 else html


SETS = {1: ["41"], 2: ["21", "21"], 3: ["21", "11", "11"], 4: ["22", "12", "11", "11"], 5: ["22", "11", "11", "11", "11"]}


def spans(n: int) -> list:
    """How n photos share a bento four columns wide (two on a phone) so that no corner is ever left empty: each
    name is columns then rows."""
    out, k = [], 0
    while n > 0:
        take = n if n <= 5 else (4, 5)[k % 2]
        if n - take == 1:                       # never a last photo on its own
            take = 9 - take
        group = [f"g-{s}" for s in SETS[take]]
        if k % 2 and take > 3:                  # the big one changes sides
            group[0] += " g-r"
        out += group
        n, k = n - take, k + 1
    return out


def _gallery(ctx, html: str, kit: dict) -> str:
    """Photos in a bento; a sample gallery (no photos yet) shows the design's own art, each piece lit in its own room."""
    art = kit.get("tiles") or []
    sizes = spans(html.count('<figure class="ev-gal__item'))
    n = 0

    def tile(m):
        nonlocal n
        g, mark = sizes[n], m.group(1)
        n += 1
        k = re.search(r"ev-art-(\d)", mark)
        inner = ""
        if k and int(k.group(1)) < len(art):
            what, tone = art[int(k.group(1))]
            pics = what if what.startswith("<") else "".join(
                X.img(ctx, p, f"st-tile__p st-tile__p--{j}", "(max-width: 860px) 60vw, 30vw") for j, p in enumerate(what.split()))
            inner = f'<span class="st-tile st-tile--{tone}">{pics}</span>'
        return f'<figure class="ev-gal__item {g}{mark} tl rv" style="--k:{(n - 1) % 4}"{m.group(2)}>{inner}'
    return re.sub(r'<figure class="ev-gal__item((?: ev-gal__art ev-art-\d)?)"((?: aria-hidden="true")?)>', tile, html)


def _rsvp(ctx, html: str, kit: dict) -> str:
    """The two answers carry an icon each, so the choice is easy to see and to press."""
    yes, no = kit.get("answers", ("heart", "plane"))
    for value, ic in (("attending", yes), ("declined", no)):
        html = re.sub(rf'(<label class="ev-radio"><input type="radio" name="status" value="{value}"[^>]*>)<span>',
                      lambda m, ic=ic: f'{m.group(1)}<span>{X.icon(ctx, ic)}', html, count=1)
    return html


# --- composing the page -----------------------------------------------------------------------------------
def compose(ctx, secs, kit: dict) -> str:
    """The suite for one design. `kit`: p (class prefix), lay (classes that choose the layout of each part), kickers,
    titles, bands {key: "deep"|"tint"}, art(ctx, key) -> pieces of a section's scene, fx(ctx, key) -> its particles,
    bg(ctx, key) -> what a band is made of, emblem(ctx) for the letter and reply(ctx) for the RSVP, count (the art
    under each number, or its markup), tiles [(art names, tone)], prog {kind: icon}, funcs [(regex, icon)], badges
    {key: icon}, edges (the bands with a shaped edge), vars (custom properties for the skin)."""
    from .render import luminance
    p = kit["p"]
    kick = dict(KICKERS, **kit.get("kickers", {}))
    titles = kit.get("titles", {})
    bands = kit.get("bands", {"countdown": "deep", "menu": "tint", "rsvp": "deep"})
    badges = dict(BADGES, **kit.get("badges", {}))
    dark = luminance(ctx["theme"]["colors"]["bg"]) < .2
    out, info = [], []
    for k, html in secs:
        band = bands.get(k)
        cls = f"st-sec st-{k.replace('_', '-')}" + (f" st-band st-band--{band}" if band else "") + (" has-edge" if k in kit.get("edges", ()) else "")
        title = titles.get(k, "")
        if k == "venue" and len(ctx["functions"]) > 1 and not title:
            title = "The ceremonies" if ctx["group"] in ("weddings", "other") else "Where and when"
        before = f'<div class="st-band__bg" aria-hidden="true">{_call(kit.get("bg"), ctx, k) + GLOW if band == "deep" else ""}</div>' if band else ""
        pieces, fx = _call(kit.get("art"), ctx, k), _call(kit.get("fx"), ctx, k)
        before += (X.layers(pieces) if pieces else "") + fx
        inside = ""
        heading = k != "invitation" or bool(kit.get("letter_heading"))
        if k == "invitation":        # the words, large, lighting up as they are read
            html = html.replace('<p class="ev-lead">', '<p class="ev-lead" data-words>', 1)
            emblem = _call(kit.get("emblem"), ctx)
            inside = f'<div class="st-emblem" aria-hidden="true">{emblem}</div>' if emblem else ""
        elif k == "countdown":
            html = _countdown(ctx, html, kit)
        elif k == "venue":
            html = _venue(ctx, html, kit)
        elif k == "programme":
            html = _programme(ctx, html, kit)
        elif k == "menu":
            html = _menu(ctx, html, kit)
        elif k == "dress_code":
            html += '<span class="st-swatches rv" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'
        elif k == "rsvp":
            html = _rsvp(ctx, html, kit)
        elif k == "seating":
            html = html.replace('<div class="ev-table">', '<div class="ev-table st-card tl rv">', 1)
        elif k == "gallery":
            html = _gallery(ctx, html, kit)
        sec = D.section(k, html, title=title, kicker=kick.get(k, "") if heading else "", cls=cls, heading=heading)
        sec = sec.replace('<header class="ev-h">', f'<header class="ev-h{"" if k in INFO else " rv"}"><span class="st-badge" aria-hidden="true">{X.icon(ctx, badges.get(k, "spark"))}</span>', 1)
        if k == "rsvp":          # the heading and its art keep you company beside the form
            emblem = _call(kit.get("reply"), ctx) or X.icon(ctx, "mail")
            sec = re.sub(r'(<header class="ev-h.*?</header>)', lambda m: f'<div class="st-side">{m.group(1)}<div class="st-reply__emblem" aria-hidden="true">{emblem}</div></div>', sec, count=1, flags=re.S)
        card = f' st-card tl rv" style="--k:{len(info)}' if k in INFO else ""
        sec = sec.replace('<div class="ev-sec__in">', f'{before}<div class="ev-sec__in{card}">{inside}', 1)
        tone = (kit.get("tone") or {}).get(k, "") if band == "deep" else ""
        sec = sec.replace(f' id="{k}"', f' id="{k}"{f" style={chr(34)}{tone}{chr(34)}" if tone else ""}{" data-scene" if pieces or fx or k == "venue" else ""}', 1)
        sec = _title(sec, k) if heading else sec
        if k in INFO:
            info.append(sec)
            continue
        if info:
            out.append(f'<div class="st-info st-info--{len(info)}">{"".join(info)}</div>')
            info = []
        out.append(sec)
    if info:
        out.append(f'<div class="st-info st-info--{len(info)}">{"".join(info)}</div>')
    lay = f' {kit["lay"]}' if kit.get("lay") else ""
    own = f' style="{kit["vars"]}"' if kit.get("vars") else ""
    return f'<div class="st-body {p}-suite{lay}{" st-dark" if dark else ""}"{own}>{"".join(out)}</div>'


def photo(ctx, p: str) -> str:
    """The client's own photo, edge to edge between the opening and the suite."""
    if not ctx["hero"]:
        return ""
    return f'<div class="iv-photo st-photo {p}-photo rv" id="ev-photo">{D.hero_image(ctx)}</div>'
