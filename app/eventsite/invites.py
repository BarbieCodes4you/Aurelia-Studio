"""The invitation collection: event websites that open like a real invitation.

Each design opens on its own stage (openings.py), then carries on as the full event website (RSVP, programme, menu,
seating...), set by suite.py around the shared section builders in designs.py. Here are the words every opening
carries, each in one place, and Terracotta, a retired design that events made with it still use.

Motion lives in the stylesheets. The finished invitation is the base style: animations only add an entrance or a gentle
loop, and they are off for visitors who ask for reduced motion, so nothing has to animate (or run JavaScript) to be read.
"""
from __future__ import annotations

import re

from ..web import esc
from . import designs as D


# --- the words of an invitation --------------------------------------------------------------------------
def balloon_text(ctx) -> str:
    """What the chrome balloons spell: an age from the title (\"Thabo turns 40\" → 40), else a word."""
    m = re.search(r"(?<!\d)(\d{1,3})(?:st|nd|rd|th)?(?!\d)", f'{ctx["title"]} {ctx["hosts"]}')
    if m:
        return m.group(1)
    if ctx["group"] == "baby":
        return "oh baby"
    if ctx["group"] == "weddings":
        return "I do"
    d = ctx["date"]
    return str(d.year) if (ctx["group"] == "other" and d) else "party"


def life_years(ctx) -> str:
    m = re.search(r"(1[89]\d\d|20\d\d)\s*[–—-]\s*(1[89]\d\d|20\d\d)", f'{ctx["title"]} {ctx["description"]}')
    return f"{m.group(1)} – {m.group(2)}" if m else ""


def date_row(ctx, cls: str = "iv-daterow") -> str:
    dp = D.date_parts(ctx)
    if not dp["day"]:
        return f'<p class="{cls} {cls}--tba">{esc(ctx["date_text"])}</p>'
    return (f'<p class="{cls}"><span class="{cls}__side">{esc(dp["weekday"])}</span>'
            f'<span class="{cls}__mid"><b>{esc(dp["day"])}</b> <span>{esc(dp["month"])}</span></span>'
            f'<span class="{cls}__side">{esc(dp["year"])}</span></p>')


def families(ctx) -> str:
    sides = [s for s in (ctx["gs"].get("sides") or []) if s][:2]
    if len(sides) == 2 and ctx["group"] in ("weddings", "other"):
        return (f'<p class="iv-families"><span class="iv-families__f">{esc(sides[0])}</span> <span class="iv-families__and">and</span> '
                f'<span class="iv-families__f">{esc(sides[1])}</span></p>')
    return ""


def where(ctx, cls: str = "iv-where") -> str:
    v = ctx["venue"]
    out = ""
    if ctx["time_text"]:
        out += f'<span class="{cls}__time">{esc(ctx["time_text"])}</span>'
    if v.get("name"):
        out += f'<span class="{cls}__venue">{esc(v["name"])}</span>'
    if v.get("address"):
        out += f'<span class="{cls}__addr">{esc(v["address"])}</span>'
    return f'<p class="{cls}">{out}</p>' if out else ""


def reply_by(ctx) -> str:
    if ctx["show"].get("rsvp") and ctx["gs"].get("rsvp_deadline"):
        return f'<p class="iv-by">Kindly reply by {esc(ctx["deadline_text"])}</p>'
    return ""


def actions(ctx, label: str = "RSVP") -> str:
    btns = D.rsvp_cta(ctx, label)
    if ctx["show"].get("venue") and ctx["map_url"]:
        btns += f'<a class="ev-btn ev-btn--ghost" href="#venue">Directions</a>'
    return f'<div class="ev-actions iv-actions">{btns}</div>' if btns else ""


def crest(ctx) -> str:
    """The client's logo or crest above the welcome: shown whole (contained), never cropped or stretched."""
    return f'<div class="iv-crest"><img src="{esc(ctx["logo"])}" alt=""></div>' if ctx.get("logo") else ""


# --- Terracotta: cream paper, beadwork, a Nguni cow between two shields, a basket and a clay pot ------------
COW = """<svg class="cow" viewBox="0 0 120 100" aria-hidden="true" focusable="false"><defs>
<linearGradient id="cow-horn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B2A1F"/><stop offset=".32" stop-color="#C9B48F"/><stop offset="1" stop-color="#F3EADA"/></linearGradient>
<clipPath id="cow-face"><path d="M60 25C70 25 77 30 77 40 77 52 73 64 71 74 70 80 72 86 70 90 67 95 53 95 50 90 48 86 50 80 49 74 47 64 43 52 43 40 43 30 50 25 60 25Z"/></clipPath></defs>
<g class="cow__horns" fill="url(#cow-horn)" stroke="#3B2A1E" stroke-width=".8"><path d="M47 33C36 34 24 32 18 24 13 18 11 11 13 4 16 11 20 18 27 22 33 25 41 26 49 26Z"/>
<path d="M73 33C84 34 96 32 102 24 107 18 109 11 107 4 104 11 100 18 93 22 87 25 79 26 71 26Z"/></g>
<g class="cow__ears" stroke="#3B2A1E" stroke-width=".8"><path class="cow-a" d="M46 38C38 34 28 35 21 41 28 47 39 47 46 43Z"/><path class="cow-a" d="M74 38C82 34 92 35 99 41 92 47 81 47 74 43Z"/>
<path class="cow-in" d="M43 40C37 38.4 31 39 26.5 41.3 31.5 44 38 44 43 42.4Z"/><path class="cow-in" d="M77 40C83 38.4 89 39 93.5 41.3 88.5 44 82 44 77 42.4Z"/></g>
<path class="cow-base" d="M60 25C70 25 77 30 77 40 77 52 73 64 71 74 70 80 72 86 70 90 67 95 53 95 50 90 48 86 50 80 49 74 47 64 43 52 43 40 43 30 50 25 60 25Z"/>
<g clip-path="url(#cow-face)"><path class="cow-a" d="M40 30C49 27 57 34 57 45 57 54 52 62 45 66L38 60Z"/><path class="cow-b" d="M63 24C72 23 79 30 78 38 72 40 66 36 63 24Z"/>
<circle class="cow-a" cx="60" cy="53" r="1.6"/><circle class="cow-a" cx="56.5" cy="59" r="1.2"/><circle class="cow-b" cx="66" cy="62" r="1.1"/><circle class="cow-a" cx="61.5" cy="47" r=".9"/></g>
<path d="M60 25C70 25 77 30 77 40 77 52 73 64 71 74 70 80 72 86 70 90 67 95 53 95 50 90 48 86 50 80 49 74 47 64 43 52 43 40 43 30 50 25 60 25Z" fill="none" stroke="#3B2A1E" stroke-width=".9"/>
<path d="M53 27.5c2-3.5 5.5-4 7-1.4 1.6-2.6 5-2.1 6.8 1.4" fill="none" stroke="#B9A27C" stroke-width="1.1" stroke-linecap="round"/>
<ellipse class="cow-eye" cx="51" cy="47.5" rx="2.3" ry="2.7"/><ellipse class="cow-eye" cx="69" cy="47.5" rx="2.3" ry="2.7"/><circle cx="51.8" cy="46.6" r=".7" fill="#fff"/><circle cx="69.8" cy="46.6" r=".7" fill="#fff"/>
<ellipse class="cow-muzzle" cx="60" cy="87.5" rx="11.5" ry="7.6"/><ellipse cx="55.6" cy="88.6" rx="1.9" ry="1.25" fill="#3A2A22"/><ellipse cx="64.4" cy="88.6" rx="1.9" ry="1.25" fill="#3A2A22"/>
<path d="M56 93.2c2.6 1.1 5.4 1.1 8 0" fill="none" stroke="#7A5246" stroke-width=".8" stroke-linecap="round"/></svg>"""

_SHIELD_SM = ('<ellipse class="sh-body" pathLength="1" cx="0" cy="0" rx="12" ry="22"/>'
              '<path class="sh-spots" d="M-5-13c3-2 7-1 8 2-1 3-6 4-8 2-1-1-1-3 0-4Zm7 14c3 0 5 3 4 6-3 2-7 1-8-2 0-2 2-4 4-4Zm-10 7c2-1 4 1 4 3-1 2-4 2-5 1-1-1 0-3 1-4Z"/>'
              '<path class="sh-stick" pathLength="1" d="M0-24v48"/>')

# The lobola crest: a Nguni cow (lobola is counted in cattle) between two shields, over crossed spears.
CREST = ('<svg class="crest" viewBox="0 -8 150 92" aria-hidden="true" focusable="false">'
         '<g class="sh-spear" fill="none" stroke-linecap="round"><path pathLength="1" d="M22 80 128 6"/><path pathLength="1" d="M128 80 22 6"/></g>'
         '<ellipse class="sh-tip" cx="128.5" cy="5.5" rx="6" ry="2.2" transform="rotate(-35 128.5 5.5)"/>'
         '<ellipse class="sh-tip" cx="21.5" cy="5.5" rx="6" ry="2.2" transform="rotate(35 21.5 5.5)"/>'
         f'<g transform="translate(27 50) rotate(-12)"><g class="crest__shield">{_SHIELD_SM}</g></g>'
         f'<g transform="translate(123 50) rotate(12)"><g class="crest__shield">{_SHIELD_SM}</g></g>'
         '<g class="crest__cow"><svg x="22" y="-10" width="106" height="88" viewBox="0 0 120 100">'
         + COW[COW.index(">") + 1:-len("</svg>")] + '</svg></g></svg>')

POT = """<svg class="pot" viewBox="0 0 60 60" aria-hidden="true" focusable="false"><path class="pot__body" d="M14 18h32c-1 3-2 4-4 5 8 4 12 11 12 19 0 11-10 17-24 17S6 53 6 42c0-8 4-15 12-19-2-1-3-2-4-5Z"/>
<path d="M9 36h42" stroke="#F3DDB8" stroke-width="1.4"/><path d="M10 40l4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4 4-4 4 4" fill="none" stroke="#2A1A10" stroke-width="1.2"/><path d="M16 18h28" stroke="#6E3520" stroke-width="2"/></svg>"""

BASKET_BOWL = """<svg class="bowl" viewBox="0 0 70 50" aria-hidden="true" focusable="false"><path d="M4 14h62c0 18-12 32-31 32S4 32 4 14Z" fill="#C9A26B"/><ellipse cx="35" cy="14" rx="31" ry="6" fill="#DDBB85"/>
<path d="M8 24l6 6 6-6 6 6 6-6 6 6 6-6 6 6 6-6 6 6" fill="none" stroke="#3B2A1E" stroke-width="1.6"/><path d="M13 34l5 4 5-4 5 4 5-4 5 4 5-4 5 4 5-4" fill="none" stroke="#8E3B22" stroke-width="1.4"/></svg>"""

ORNAMENT = """<svg class="tc-orn" viewBox="0 0 120 10" aria-hidden="true" focusable="false"><path d="M2 5h40M78 5h40" fill="none" stroke-width=".8"/><path class="tc-orn__d" d="M50 5 53 2l3 3-3 3ZM64 5l3-3 3 3-3 3Z"/>
<path class="tc-orn__h" d="M60 8.5c-3-2.2-5-3.8-5-5.6 0-1.3 1-2.2 2.2-2.2.9 0 1.8.5 2.8 1.6 1-1.1 1.9-1.6 2.8-1.6 1.2 0 2.2.9 2.2 2.2 0 1.8-2 3.4-5 5.6Z"/></svg>"""

ICONS = {
    "date": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M9 3v4M15 3v4"/></svg>',
    "time": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>',
    "venue": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-6-5.6-6-10a6 6 0 0 1 12 0c0 4.4-6 10-6 10Z"/><circle cx="12" cy="11" r="2.2"/></svg>',
}

OCCASION = {
    "lobola": ("Lobola", "Celebration"), "traditional-wedding": ("Traditional", "Wedding"),
    "white-wedding": ("Wedding", "Celebration"), "engagement": ("Engagement", "Celebration"),
    "multi-day-wedding": ("Wedding", "Celebrations"), "family-celebration": ("Family", "Celebration"),
    "graduation": ("Graduation", "Celebration"), "anniversary": ("Anniversary", "Celebration"),
    "birthday": ("Birthday", "Celebration"), "baby-shower": ("Baby", "Shower"), "welcome-baby": ("Welcome", "Baby"),
}


def occasion(ctx) -> tuple:
    cat = ctx["ev"].get("category") or ""
    if cat in OCCASION:
        return OCCASION[cat]
    from .. import catalog
    words = catalog.category_name(cat).split() if cat else []
    return (words[0].capitalize(), " ".join(words[1:]).capitalize() or "Celebration") if words else ("You're", "Invited")


def body(ctx, secs, cls: str, divider: str = "") -> str:
    out = []
    for n, (k, html) in enumerate(secs):
        title = ""
        if k == "venue" and len(ctx["functions"]) > 1:
            title = "The ceremonies" if ctx["group"] in ("weddings", "other") else "Where and when"
        out.append(D.section(k, html, title=title, cls=f"iv-sec {cls} rv"))
        if divider and n < len(secs) - 1:
            out.append(divider)
    return "".join(out)


def photo(ctx, cls: str) -> str:
    return f'<div class="iv-photo {cls} rv" id="ev-photo">{D.hero_image(ctx)}</div>' if ctx["hero"] else ""


def terracotta(ctx) -> str:
    """Terracotta: cream paper, beadwork, a shield and spears, and a Nguni cow among the baskets and pots."""
    secs = D.collect(ctx)
    title, sub = occasion(ctx)
    count = D.s_countdown(ctx) if ctx["show"].get("countdown") else ""
    facts = []
    dp = D.date_parts(ctx)
    facts.append(("date", "Date", f'{dp["day"]} {dp["month"]} {dp["year"]}'.strip() or ctx["date_text"]))
    if ctx["time_text"]:
        facts.append(("time", "Time", ctx["time_text"].split(" – ")[0]))
    if ctx["venue"].get("name"):
        facts.append(("venue", "Venue", ctx["venue"]["name"]))
    fact_html = "".join(f'<div>{ICONS[k]}<b>{esc(lab)}</b><span>{esc(val)}</span></div>' for k, lab, val in facts)
    hero = (f'<header class="tc-hero" id="welcome"><span class="tc-beads" aria-hidden="true"></span><div class="tc-card">'
            f'{CREST}<p class="tc-title">{esc(title)}</p><p class="tc-sub">{esc(sub)}</p>{crest(ctx)}{D.greeting(ctx)}'
            f'<p class="tc-intro">{esc(ctx["wording"]["welcome"])}</p>'
            f'<h1 class="tc-names">{D.names_html(ctx, "&amp;")}</h1>{ORNAMENT}{families(ctx)}'
            f'<div class="tc-facts">{fact_html}</div>{count}{actions(ctx, "RSVP")}{reply_by(ctx)}</div>'
            f'<div class="tc-still" aria-hidden="true">{BASKET_BOWL}{POT}</div></header>')
    divider = f'<div class="tc-div" aria-hidden="true">{ORNAMENT}</div>'
    rest = [(k, h) for k, h in secs if k != "countdown"]
    return hero + D.nav(ctx, secs, "ev-nav iv-nav tc-nav") + photo(ctx, "tc-photo") + f'<div class="tc-body">{body(ctx, rest, "tc-sec", divider)}</div>'


# the designs with a living opening (openings.py, studio.py) and the suite of sections below it (suite.py)
SUITE = {"festive", "matcha", "heritage", "nguni", "ribbon", "weave", "teddy", "reveal", "glitter", "cheers", "memorial"}

from .openings import OPENINGS  # noqa: E402  (it takes the words above)

LAYOUTS = {**OPENINGS, "terracotta": terracotta}
