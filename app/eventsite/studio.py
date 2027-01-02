"""The studio (January 2027): real 3D art, and opening screens that move and answer the pointer.

Every picture here was modelled and rendered for Aurelia (tools/studio3d): satin bows, glass baubles, beadwork,
cowhide, a plush bear, foil balloons, and a set of icons, each in every palette's own colours. They live in
static/img/studio/<design>/<palette>/ with a manifest of their sizes.

An opening is a stage: a lit backdrop, pieces of art at different depths, the words, and a light layer of
particles. Each piece says where it stands (x, y in percent of the stage, w its width), how deep it is, and how
it behaves (data-act): it floats, hangs and swings, or spins. static/js/studio.js moves the pieces with the
pointer or finger and the scroll, and lets them be nudged, dragged and thrown; without it, or for a visitor who
asks for less motion, the stage is a still picture with every word in place.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache

from ..config import STATIC_DIR
from ..web import asset, esc
from . import designs as D
from . import themes

ROOT = "img/studio"


@lru_cache(maxsize=1)
def _manifest() -> dict:
    try:
        return json.loads((STATIC_DIR / ROOT / "manifest.json").read_text())
    except (OSError, ValueError):
        return {}


def key(ctx, name: str) -> str:
    """The picture for this design and palette; art that is the same in every palette sits with the first one."""
    man = _manifest()
    d, pal = ctx["design"], str(ctx["theme"].get("palette") or "")
    first = themes.palettes(d)[0][0]
    for k in (f"{d}/{pal}/{name}", f"{d}/{first}/{name}"):
        if k in man:
            return k
    return ""


def url(ctx, name: str) -> str:
    k = key(ctx, name)
    return asset(f"{ROOT}/{k}.webp") if k else ""


def card(ctx) -> bool:
    """Is this the little live picture of a template on the templates page?"""
    return ctx["mode"] == "demo" and ctx.get("req") is not None and ctx["req"].arg("card") == "1"


def img(ctx, name: str, cls: str = "", sizes: str = "40vw", eager: bool = False, attrs: str = "") -> str:
    """One picture, decorative (the words beside it say what matters), with room reserved for it."""
    k = key(ctx, name)
    if not k:
        return ""
    w, h, *small = _manifest()[k]
    full = asset(f"{ROOT}/{k}.webp")
    srcset = f' srcset="{asset(f"{ROOT}/{k}-s.webp")} {small[0]}w, {full} {w}w" sizes="{sizes}"' if small else ""
    if small and card(ctx):
        full, srcset = asset(f"{ROOT}/{k}-s.webp"), ""
    load = ' fetchpriority="high"' if eager else ' loading="lazy"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{full}"{srcset} width="{w}" height="{h}" alt="" decoding="async" draggable="false"{load}{attrs}>'


def icon(ctx, name: str, cls: str = "") -> str:
    """A small 3D icon in the palette's own colours and finish."""
    tag = img(ctx, f"i/{name}") or img(ctx, "i/spark")
    url_ = re.search(r'src="([^"]+)"', tag)
    sheen = f' style="--ic:url({url_.group(1)})"' if url_ else ""
    return f'<span class="st-i st-i--{name}{" " + cls if cls else ""}"{sheen}>{tag}</span>'


def piece(ctx, name: str, x: float, y: float, w: float, depth: float = .5, rot: float = 0, act: str = "float",
          m: tuple | None = None, cls: str = "", i: int = 0, eager: bool = False, inner: str = "", flip: bool = False) -> str:
    """One piece of art on a stage. x, y: where its centre stands, in % of the stage. w: its width, in hundredths of
    the stage. m: (x, y, w) on a phone, or () to leave it out there. act: float, hang, sway, spin or still."""
    art = inner or img(ctx, name, sizes=f"(max-width: 720px) {round(m[2] if m else w * 1.6)}vw, {round(w)}vw", eager=eager)
    if not art:
        return ""
    st = f"--x:{x:g};--y:{y:g};--w:{w:g};--d:{depth:g};--i:{i}"
    if rot:
        st += f";--r:{rot:g}deg"
    if m:
        st += f";--mx:{m[0]:g};--my:{m[1]:g};--mw:{m[2]:g}"
    c = f"sx-o sx-o--{act}" + (f" {cls}" if cls else "") + (" sx-o--flip" if flip else "") + (" sx-o--desk" if m == () else "")
    return f'<span class="{c}" data-act="{act}" style="{st}"><span class="sx-o__p"><span class="sx-o__f">{art}</span></span></span>'


def flow(ctx, name: str, cls: str = "", depth: float = .3, act: str = "float", sizes: str = "40vw", inner: str = "", i: int = 0, rot: float = 0, eager: bool = True) -> str:
    """A piece that stands in line with the words instead of at a spot on the stage (its width comes from the skin)."""
    art = inner or img(ctx, name, sizes=sizes, eager=eager)
    if not art:
        return ""
    r = f";--r:{rot:g}deg" if rot else ""
    return (f'<span class="sx-o sx-o--in sx-o--{act}{" " + cls if cls else ""}" data-act="{act}" style="--d:{depth:g};--i:{i}{r}" aria-hidden="true">'
            f'<span class="sx-o__p"><span class="sx-o__f">{art}</span></span></span>')


def stack(ctx, *parts: tuple, sizes: str = "40vw", eager: bool = True) -> str:
    """Layers of one picture drawn over each other: (name, class, how far it follows the pointer in %)."""
    out = ""
    for k, (name, cls, look) in enumerate(parts):
        tag = img(ctx, name, sizes=sizes, eager=eager)
        if tag:
            out += f'<span class="sx-l {cls}"{f" data-look={look:g}" if look else ""}>{tag}</span>'
    return f'<span class="sx-stack">{out}</span>' if out else ""


HANGING = re.compile(r'<span class="sx-o sx-o--hang.*?</span></span></span>', re.S)


def layer(*pieces: str, cls: str = "") -> str:
    return f'<div class="sx-objs{" " + cls if cls else ""}" aria-hidden="true">{"".join(pieces)}</div>'


def layers(pieces: str) -> str:
    """A section's art. What hangs from its top edge has a layer of its own, cut off where the section begins."""
    hang = "".join(HANGING.findall(pieces))
    rest = HANGING.sub("", pieces)
    return (layer(hang, cls="sx-objs--hang") if hang else "") + (layer(rest) if rest else "")


def fx(kind: str, colors: str = "", n: float = 1, cls: str = "", sprite: str = "") -> str:
    """A light layer of particles (studio.js draws them): snow, bubbles, confetti, petals, gold, spots, fizz."""
    c = f' data-c="{colors}"' if colors else ""
    s = f' data-sprite="{sprite}"' if sprite else ""
    return f'<canvas class="sx-fx{" " + cls if cls else ""}" data-fx="{kind}" data-n="{n:g}"{c}{s} aria-hidden="true"></canvas>'


# The room a letter takes next to an average one, and how wide each display face runs at the weight its design uses, in
# hundredths of its size. Names are set as large as their longest line allows, so these decide how large that is.
ROOM = {c: w for letters, w in ((" .,ijl'\u2019", .5), ("ft", .7), ("-1Irs", .85), ("024689EFLSbdghknopqu", 1.15), ("ABCGPRTUVXYZ", 1.35), ("&DHKNOQw", 1.6), ("MWm", 1.8))
        for c in letters}
GLYPH = {"Cormorant Garamond": 46, "Bodoni Moda": 53, "Pinyon Script": 48, "Great Vibes": 48, "Cinzel": 63, "Italiana": 46, "Outfit": 51,
         "Fredoka": 50, "Syne": 62, "Space Grotesk": 53, "EB Garamond": 45, "Fraunces": 54, "Playfair Display": 50, "Instrument Serif": 35,
         "Gloock": 51, "DM Serif Display": 49, "Unbounded": 72, "Bricolage Grotesque": 53, "Baloo 2": 48, "Limelight": 62}


def room(text: str) -> float:
    return sum(ROOM.get(c, 1) for c in text)


def _rows(words: list, most: float) -> int:
    """How many lines these words take when a line has this much room."""
    rows, used = 1, 0.0
    for w in words:
        if used and used + .5 + room(w) > most + .01:
            rows, used = rows + 1, 0.0
        used += room(w) + (.5 if used else 0)
    return rows


def fit(ctx, shape: tuple = (2, 1), row: bool = False, amp: float = .45, run: bool = False) -> str:
    """The custom properties the names are sized from. The best way to break them over lines depends on the room they
    get, so each design gives the shape of that room (width over height) on a wide screen and on a phone, and this
    finds the break that lets the letters be largest: --len letters in the longest line, over --lines lines.
    `run`: the names follow each other like a sentence ("Anri & Pieter"), on a phone too."""
    groups = [[w for w in n.split() if w] for n in ctx["names"]]
    groups = [g for g in groups if g] or [["Aurelia"]]
    g = GLYPH.get(ctx["theme"].get("display", ""), 55) / 100
    out = []
    for k, aspect in enumerate(shape):
        sets = [sum(([*x, "&"] for x in groups), [])[:-1]] if run or (row and not k) else groups        # both names on one line
        longest = max(room(w) for x in sets for w in x)
        best = (0, longest, 1)
        for most in sorted({room(" ".join(x[i:j])) for x in sets for i in range(len(x)) for j in range(i + 1, len(x) + 1)}):
            if most < longest:
                continue
            rows = sum(_rows(x, most) for x in sets) + amp * (len(sets) - 1)
            size = min(aspect / (most * g), 1 / (rows * .98))
            if size > best[0] + 1e-6:
                best = (size, most, rows)
        out.append(best[1:])
    (a, b), (c, d) = out
    return f"--len:{max(a, 2.6):.4g};--lines:{b:g};--mlen:{max(c, 2.6):.4g};--mlines:{d:g};--gw:{g:.2f}"


def names(ctx, cls: str, amp: str = "&amp;", nid: str = "", shape: tuple = (2, 1), row: bool = False) -> str:
    i = f' id="{nid}"' if nid else ""
    return f'<h1 class="sx-names {cls}{" sx-names--row" if row else ""}"{i} style="{fit(ctx, shape, row)}" data-letters>{D.names_html(ctx, amp)}</h1>'


def marquee(ctx) -> str:
    """The names, the day and the place running past between the opening and the page (said again below, so decorative)."""
    bits = [" & ".join(ctx["names"]) or ctx["hosts"]]
    if ctx["date"]:
        bits.append(ctx["date_text"])
    if ctx["venue"].get("name"):
        bits.append(ctx["venue"]["name"])
    run = "".join(f"<span>{esc(b)}</span><i></i>" for b in bits if b)
    return f'<div class="sx-mq" aria-hidden="true"><div class="sx-mq__run">{f"<div>{run * 2}</div>" * 2}</div></div>'


def band(ctx, cls: str = "") -> str:
    """A strip of beadwork in the culture's own pattern that runs on and on."""
    k = key(ctx, "band")
    if not k:
        return ""
    w, h = _manifest()[k][:2]
    return f'<div class="cu-band{" " + cls if cls else ""}" aria-hidden="true" style="--tile:{w / h:.4f};--bandimg:url({url(ctx, "band")})"><i></i></div>'
