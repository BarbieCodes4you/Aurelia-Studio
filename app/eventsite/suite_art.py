"""Art for the suite (suite.py): the emblems, band scenes and gallery tiles each design brings below its opening.

Everything is drawn as layered SVG in the design's own colours: lacquered spheres (baubles, pearls,
balloons, bubbles) share the gradients suite.defs puts on the page once, so they follow the palette;
fixed materials (pearl, glass, bamboo) have their own gradients there too. Pieces that can appear twice on
a page carry no ids of their own; `reid` renames the ids of the older pieces when they are reused.
"""
from __future__ import annotations

import math
import re

from ..web import esc


def _rng(seed: int):
    x = seed * 2654435761 % 4294967296

    def r() -> float:
        nonlocal x
        x = (1103515245 * x + 12345) % 2147483648
        return x / 2147483648
    return r


def reid(svg: str, sfx: str) -> str:
    """The same drawing with every id it defines renamed, so it can appear twice on a page."""
    for i in set(re.findall(r'id="([^"]+)"', svg)):
        svg = svg.replace(f'id="{i}"', f'id="{i}-{sfx}"').replace(f"#{i})", f"#{i}-{sfx})").replace(f'#{i}"', f'#{i}-{sfx}"')
    return svg


def _svg(cls: str, box: str, inner: str) -> str:
    return f'<svg class="sa {cls}" viewBox="{box}" aria-hidden="true" focusable="false">{inner}</svg>'


def sphere(cx: float, cy: float, r: float, grad: str = "st-gs", cls: str = "sa-sph") -> str:
    """A lacquered sphere: the body, a soft highlight up and to the left, and a glint low on the right."""
    hx, hy = cx - r * .34, cy - r * .36
    return (f'<circle class="{cls}" cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="url(#{grad})"/>'
            f'<ellipse class="sa-hi" cx="{hx:.1f}" cy="{hy:.1f}" rx="{r * .36:.1f}" ry="{r * .2:.1f}" transform="rotate(-36 {hx:.1f} {hy:.1f})"/>'
            f'<circle class="sa-gl" cx="{cx + r * .4:.1f}" cy="{cy + r * .38:.1f}" r="{max(r * .07, .8):.1f}"/>')


def _star5(cx, cy, r, inner=.45):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    return "M" + "L".join(pts) + "Z"


def _spark4(cx, cy, r):
    return (f"M{cx} {cy - r}c{r * .1:.1f} {r * .6:.1f} {r * .4:.1f} {r * .9:.1f} {r} {r}"
            f"c{-r * .6:.1f} {r * .1:.1f} {-r * .9:.1f} {r * .4:.1f} {-r} {r}"
            f"c{-r * .1:.1f} {-r * .6:.1f} {-r * .4:.1f} {-r * .9:.1f} {-r} {-r}"
            f"c{r * .6:.1f} {-r * .1:.1f} {r * .9:.1f} {-r * .4:.1f} {r} {-r}Z")


SPARKLE = _svg("sa-sparkle", "0 0 100 100", f'<path class="sa-m" d="{_spark4(50, 50, 40)}"/><path class="sa-hi2" d="{_spark4(46, 44, 10)}"/>')


# --- festive -----------------------------------------------------------------------------------------------
def bauble(mono: str = "", grad: str = "st-gs", cls: str = "sa-bauble") -> str:
    mono = esc("".join(c for c in mono if c.strip())[:3])
    dots = "".join(f'<circle class="sa-dot" cx="{60 + 47 * math.cos(a):.1f}" cy="{90 + 9 * math.sin(a):.1f}" r="1.6"/>'
                   for a in (math.pi * (k / 9) for k in range(1, 9)))
    return _svg(cls, "0 0 120 150",
                '<path class="sa-str" d="M60 0v20"/><circle class="sa-ringm" cx="60" cy="18" r="4.4"/>'
                '<rect class="sa-m" x="50" y="21" width="20" height="13" rx="2.4"/>'
                '<path class="sa-ridge" d="M54 23v9M58 23v9M62 23v9M66 23v9"/>'
                + sphere(60, 90, 52, grad)
                + '<path class="sa-band" d="M8 90c0 7 23 12 52 12s52-5 52-12" fill="none"/>' + dots
                + (f'<text class="sa-mono" x="60" y="{86 if len(mono) < 3 else 84}" text-anchor="middle">{mono}</text>' if mono else
                   f'<path class="sa-m" d="{_star5(60, 72, 14)}"/>'))


def baubles(seed: int = 3) -> str:
    """A row of baubles hanging from the top of a band at different lengths; each swings on its hook."""
    rnd = _rng(seed)
    out = []
    for k, x in enumerate((70, 190, 330, 470, 610, 750, 890, 1030, 1150)):
        length = 30 + rnd() * 90
        r = 22 + rnd() * 16
        grad = ("st-gs", "st-gsm", "st-gs2")[k % 3]
        out.append(f'<g transform="translate({x} 0)"><g class="sa-swing" style="--d:{4 + rnd() * 3:.1f}s;--w:{-rnd() * 4:.1f}s">'
                   f'<path class="sa-str" d="M0 0v{length:.0f}"/><rect class="sa-m" x="-6" y="{length - 2:.0f}" width="12" height="8" rx="1.6"/>'
                   + sphere(0, length + 6 + r, r, grad) + '</g></g>')
    return _svg("sa-baubles", "0 0 1220 260", "".join(out)).replace('viewBox="0 0 1220 260"', 'viewBox="0 0 1220 260" preserveAspectRatio="xMidYMin slice"')


def lights(n: int = 22) -> str:
    """Fairy lights strung across the top of a band, glowing one after another."""
    wire = "M-10 20" + "".join(f"Q{60 + k * 110} {70 if k % 2 == 0 else 46} {110 + k * 110} 24" for k in range(12))
    bulbs = []
    for k in range(n):
        t = (k + .5) / n
        x = -10 + t * 1330
        seg = (x - 0) / 110
        y = 24 + 34 * math.sin(math.pi * (seg % 1)) * (1 if int(seg) % 2 == 0 else .62)
        bulbs.append(f'<g class="sa-bulb sa-bulb--{k % 3}" style="--i:{k}" transform="translate({x:.0f} {y + 4:.0f}) rotate({(k % 5 - 2) * 9})">'
                     f'<rect x="-3" y="-2" width="6" height="6" rx="1.4" class="sa-m"/><ellipse cy="12" rx="6" ry="9.5"/></g>')
    return _svg("sa-lights", "0 0 1320 90", f'<path class="sa-wire" d="{wire}"/>' + "".join(bulbs)).replace(
        'viewBox="0 0 1320 90"', 'viewBox="0 0 1320 90" preserveAspectRatio="xMidYMin slice"')


GIFT = _svg("sa-gift", "0 0 120 120",
            '<ellipse class="sa-shadow" cx="60" cy="112" rx="44" ry="5"/>'
            '<rect class="sa-a" x="18" y="52" width="84" height="58" rx="6"/><rect class="sa-a2" x="12" y="38" width="96" height="20" rx="5"/>'
            '<rect class="sa-m" x="52" y="38" width="16" height="72"/><rect class="sa-shade" x="18" y="58" width="84" height="5"/>'
            '<path class="sa-m" d="M60 38C52 20 30 14 28 26c-2 10 16 14 32 12Zm0 0c8-18 30-24 32-12 2 10-16 14-32 12Z"/>'
            '<path class="sa-shade2" d="M60 38c-6-10-18-16-24-14 8 2 16 8 24 14Zm0 0c6-10 18-16 24-14-8 2-16 8-24 14Z"/>'
            '<circle class="sa-m" cx="60" cy="38" r="6"/>'
            '<rect class="sa-hi" x="24" y="64" width="6" height="38" rx="3"/><rect class="sa-hi" x="18" y="41" width="40" height="4" rx="2"/>')

HOLLY = _svg("sa-holly", "0 0 120 90",
             '<path class="sa-leaf" d="M58 52C48 40 30 36 12 40c4 4 2 8 6 10-4 2-2 6 2 8-2 3 2 6 6 6 2 4 8 4 10 2 10 2 18-4 22-14Z"/>'
             '<path class="sa-leaf" d="M62 52c10-12 28-16 46-12-4 4-2 8-6 10 4 2 2 6-2 8 2 3-2 6-6 6-2 4-8 4-10 2-10 2-18-4-22-14Z"/>'
             '<path class="sa-vein" d="M58 52C44 48 30 46 16 44M62 52c14-4 28-6 42-8" fill="none"/>'
             + sphere(52, 56, 9) + sphere(68, 56, 9) + sphere(60, 44, 9))

STAR = _svg("sa-star", "0 0 100 100",
            f'<path class="sa-m" d="{_star5(50, 52, 44)}"/>'
            + "".join(f'<path class="sa-facet" d="M50 52L{50 + 44 * math.cos(-math.pi / 2 + k * 2 * math.pi / 5):.1f} '
                      f'{52 + 44 * math.sin(-math.pi / 2 + k * 2 * math.pi / 5):.1f}L{50 + 19.8 * math.cos(-math.pi / 2 + (k + .5) * 2 * math.pi / 5):.1f} '
                      f'{52 + 19.8 * math.sin(-math.pi / 2 + (k + .5) * 2 * math.pi / 5):.1f}Z"/>' for k in range(5))
            + '<path class="sa-hi2" d="M36 34 46 30" stroke-width="3" stroke-linecap="round"/>')


# --- matcha ------------------------------------------------------------------------------------------------
WHISK = _svg("sa-whisk", "0 0 80 150",
             '<rect class="sa-bamboo" x="31" y="4" width="18" height="62" rx="7"/><path class="sa-node" d="M31 24h18M31 46h18"/>'
             + "".join(f'<path class="sa-tine" d="M{36 + k * .6:.1f} 64C{40 - (k - 4.5) * 7:.1f} 92 {40 - (k - 4.5) * 9.2:.1f} 122 {40 - (k - 4.5) * 4.6:.1f} 144"/>'
                       for k in range(10))
             + '<ellipse class="sa-band2" cx="40" cy="66" rx="10" ry="3.4"/><rect class="sa-hi" x="35" y="9" width="3.2" height="52" rx="1.6"/>')


def bubbles(count: int = 16, seed: int = 9, cls: str = "sa-bubbles") -> str:
    """Glassy bubbles that drift up through a band."""
    rnd = _rng(seed)
    out = []
    for k in range(count):
        r = 5 + rnd() * 24
        out.append(f'<i style="--x:{rnd() * 100:.0f}%;--y:{rnd() * 100:.0f}%;--s:{r * 2:.0f}px;--d:{9 + rnd() * 10:.1f}s;--w:{-rnd() * 18:.1f}s;--o:{.35 + rnd() * .5:.2f}"></i>')
    return f'<div class="{cls}" aria-hidden="true">{"".join(out)}</div>'


def steam(cls: str = "sa-steam") -> str:
    return _svg(cls, "0 0 60 80", "".join(f'<path style="--i:{k}" d="M{14 + k * 16} 76c-10-12 10-22 0-36s10-22 0-36" fill="none"/>' for k in range(3)))


# --- ribbon ------------------------------------------------------------------------------------------------
def ribbons() -> str:
    """Satin ribbons that flow across a band, lit along one edge."""
    paths = ["M-40 60C160 10 260 150 460 90S760 -10 960 60 1180 160 1300 90",
             "M-40 190C200 140 300 250 520 200S820 110 1000 170 1220 240 1300 210",
             "M-40 120C140 170 330 60 560 120S880 230 1080 120 1260 70 1300 80"]
    out = "".join(f'<g class="sa-rib sa-rib--{k}"><path class="sa-rib__b" d="{d}"/><path class="sa-rib__h" d="{d}"/></g>' for k, d in enumerate(paths))
    return _svg("sa-ribbons", "0 0 1260 260", out).replace('viewBox="0 0 1260 260"', 'viewBox="0 0 1260 260" preserveAspectRatio="xMidYMid slice"')


def pearls(n: int = 19, cls: str = "sa-pearls") -> str:
    """A strand of pearls on a gentle curve."""
    out = ['<path class="sa-thread" d="M6 14Q150 96 294 14" fill="none"/>']
    for k in range(n):
        t = k / (n - 1)
        x = 6 + 288 * t
        y = 14 + 82 * 2 * t * (1 - t)
        r = 7.4 - 2.6 * abs(t - .5)
        out.append(sphere(x, y, r, "st-gp", "sa-pearl"))
    return _svg(cls, "0 0 300 70", "".join(out))


def pearl_wreath(mono: str = "", cls: str = "sa-wreath") -> str:
    mono = esc("".join(c for c in mono if c.strip())[:3])
    out = ['<circle class="sa-plate" cx="60" cy="60" r="44"/><circle class="sa-plate2" cx="60" cy="60" r="38"/>']
    for k in range(30):
        a = 2 * math.pi * k / 30
        out.append(sphere(60 + 51 * math.cos(a), 60 + 51 * math.sin(a), 5.6 if k % 2 else 4.6, "st-gp", "sa-pearl"))
    if mono:
        out.append(f'<text class="sa-mono" x="60" y="{70 if len(mono) < 3 else 68}" text-anchor="middle">{mono}</text>')
    return _svg(cls, "0 0 120 120", "".join(out))


# --- weave -------------------------------------------------------------------------------------------------
def tassel(cls: str = "sa-tassel") -> str:
    fringe = "".join(f'<path class="sa-fr sa-fr--{k % 3}" d="M{30 + (k - 9.5) * .9:.1f} 70Q{30 + (k - 9.5) * 1.6:.1f} 110 {30 + (k - 9.5) * 1.9:.1f} 152"/>'
                     for k in range(20))
    return _svg(cls, "0 0 60 160",
                '<path class="sa-cord" d="M30 0v40" fill="none"/>' + fringe
                + sphere(30, 46, 9, "st-gsm", "sa-knot")
                + '<rect class="sa-wrap" x="21" y="60" width="18" height="12" rx="3"/><path class="sa-wrap2" d="M21 64h18M21 68h18"/>')


SPOOL = _svg("sa-spool", "0 0 100 120",
             '<rect class="sa-wood" x="14" y="6" width="72" height="14" rx="5"/><rect class="sa-wood" x="14" y="100" width="72" height="14" rx="5"/>'
             '<rect class="sa-a" x="22" y="20" width="56" height="80"/>'
             + "".join(f'<path class="sa-thr" d="M22 {24 + k * 6}l56 4"/>' for k in range(13))
             + '<path class="sa-thr2" d="M78 64c10 6 14 18 8 30" fill="none"/><rect class="sa-hi" x="27" y="22" width="5" height="76" rx="2.5"/>')


# --- teddy -------------------------------------------------------------------------------------------------
BEAR = _svg("sa-bear", "0 0 140 128",
            '<circle class="sa-fur" cx="30" cy="34" r="22"/><circle class="sa-fur" cx="110" cy="34" r="22"/>'
            '<circle class="sa-furin" cx="30" cy="34" r="12"/><circle class="sa-furin" cx="110" cy="34" r="12"/>'
            '<circle class="sa-fur" cx="70" cy="70" r="52"/>'
            '<ellipse class="sa-hi" cx="48" cy="40" rx="16" ry="9" transform="rotate(-30 48 40)"/>'
            '<ellipse class="sa-muzzle" cx="70" cy="88" rx="25" ry="19"/>'
            '<ellipse class="sa-nose" cx="70" cy="78" rx="9.6" ry="6.6"/><ellipse class="sa-noseglint" cx="67" cy="76" rx="3.4" ry="1.8"/>'
            '<path class="sa-mouth" d="M70 85v6M61 95q9 7 18 0" fill="none"/>'
            '<circle class="sa-eye" cx="50" cy="62" r="5.6"/><circle class="sa-eye" cx="90" cy="62" r="5.6"/>'
            '<circle class="sa-eyeglint" cx="52" cy="60" r="1.8"/><circle class="sa-eyeglint" cx="92" cy="60" r="1.8"/>'
            '<circle class="sa-cheek" cx="40" cy="82" r="8"/><circle class="sa-cheek" cx="100" cy="82" r="8"/>'
            '<path class="sa-a" d="M70 118c-8-8-22-12-26-6s4 14 12 12c6-1 10-4 14-6Zm0 0c8-8 22-12 26-6s-4 14-12 12c-6-1-10-4-14-6Z"/>'
            '<circle class="sa-a2" cx="70" cy="118" r="5"/>')


def balloon(grad: str = "st-gs", cls: str = "sa-balloon") -> str:
    return _svg(cls, "0 0 80 150",
                '<path class="sa-str" d="M40 92c-6 10 6 16 0 26s6 16 0 30" fill="none"/>'
                f'<path class="sa-bl" d="M40 6c19 0 32 14 32 32 0 22-18 40-28 46h-8C26 78 8 60 8 38 8 20 21 6 40 6Z" fill="url(#{grad})"/>'
                '<path class="sa-knotb" d="M35 84h10l2 6H33Z"/>'
                '<ellipse class="sa-hi" cx="26" cy="28" rx="9" ry="14" transform="rotate(24 26 28)"/><circle class="sa-gl" cx="54" cy="54" r="2.4"/>')


BUNCH = _svg("sa-bunch", "0 0 140 150",
             '<path class="sa-str" d="M70 118 38 70M70 118l4-62M70 118l32-52" fill="none"/>'
             + "".join(f'<g transform="translate({x} {y}) rotate({r}) scale(.62)"><path class="sa-bl" d="M0-44c19 0 32 14 32 32 0 22-18 40-28 46h-8C-14 28-32 10-32-12c0-18 13-32 32-32Z" fill="url(#{g})"/>'
                       f'<ellipse class="sa-hi" cx="-14" cy="-22" rx="9" ry="14" transform="rotate(24 -14 -22)"/></g>'
                       for x, y, r, g in ((38, 48, -14, "st-gs2"), (102, 46, 14, "st-gsm"), (72, 32, 0, "st-gs")))
             + '<path class="sa-a" d="M70 120c-6-6-16-9-19-4s3 10 9 9c4-1 7-3 10-5Zm0 0c6-6 16-9 19-4s-3 10-9 9c-4-1-7-3-10-5Z"/>')

MOON = _svg("sa-moon", "0 0 100 100",
            '<path class="sa-m" d="M62 10a40 40 0 1 0 28 58A34 34 0 1 1 62 10Z"/><path class="sa-hi2" d="M30 34c2-8 8-14 16-17" stroke-width="3" stroke-linecap="round" fill="none"/>'
            f'<path class="sa-a" d="{_spark4(78, 26, 7)}"/><path class="sa-b" d="{_spark4(86, 46, 4)}"/>')

RAINBOW = _svg("sa-rainbow", "0 0 140 90",
               "".join(f'<path class="sa-arc sa-arc--{k}" d="M{14 + k * 12} 80a{56 - k * 12} {56 - k * 12} 0 0 1 {112 - k * 24} 0" fill="none"/>' for k in range(4))
               + '<path class="sa-cloud" d="M6 84h34a10 10 0 0 0 0-20 13 13 0 0 0-24-3 9 9 0 0 0-10 9 7 7 0 0 0 0 14Z"/>'
               '<path class="sa-cloud" d="M100 84h34a10 10 0 0 0 0-20 13 13 0 0 0-24-3 9 9 0 0 0-10 9 7 7 0 0 0 0 14Z"/>')


def stars(count: int = 18, seed: int = 5, cls: str = "sa-stars") -> str:
    rnd = _rng(seed)
    out = "".join(f'<i style="--x:{rnd() * 100:.0f}%;--y:{rnd() * 100:.0f}%;--s:{6 + rnd() * 14:.0f}px;--d:{2 + rnd() * 3:.1f}s;--w:{-rnd() * 4:.1f}s"></i>'
                  for _ in range(count))
    return f'<div class="{cls}" aria-hidden="true">{out}</div>'


# --- reveal ------------------------------------------------------------------------------------------------
BOW_TIE = _svg("sa-bowtie", "0 0 200 90",
               '<g class="sa-pinkbow"><path d="M50 44C38 30 18 20 10 28s0 26 14 26c10 0 20-4 26-10Zm0 0c12-14 32-24 40-16s0 26-14 26c-10 0-20-4-26-10Z" fill="url(#st-gs)"/>'
               '<path d="M46 48 34 76l10-3 4 9 6-34ZM54 48l12 28-10-3-4 9-6-34Z" fill="url(#st-gs)" class="sa-tails"/><circle cx="50" cy="44" r="6" class="sa-knotp"/>'
               '<ellipse class="sa-hi" cx="24" cy="34" rx="7" ry="4" transform="rotate(-24 24 34)"/></g>'
               '<text class="sa-or" x="100" y="52" text-anchor="middle">or</text>'
               '<g class="sa-bluetie"><path d="M150 44 118 26c-6-3-12 1-12 8v20c0 7 6 11 12 8Zm0 0 32-18c6-3 12 1 12 8v20c0 7-6 11-12 8Z" fill="url(#st-gs2)"/>'
               '<rect x="142" y="36" width="16" height="16" rx="4" class="sa-knott"/><ellipse class="sa-hi" cx="118" cy="34" rx="6" ry="3.4" transform="rotate(-20 118 34)"/></g>')


def confetti_fall(count: int = 26, seed: int = 13, cls: str = "sa-confetti") -> str:
    rnd = _rng(seed)
    out = "".join(f'<i class="sa-c{k % 4}" style="--x:{rnd() * 100:.0f}%;--y:{rnd() * 100:.0f}%;--r:{rnd() * 360:.0f}deg;--d:{6 + rnd() * 7:.1f}s;--w:{-rnd() * 12:.1f}s;--s:{.6 + rnd() * .8:.2f}"></i>'
                  for k in range(count))
    return f'<div class="{cls}" aria-hidden="true">{out}</div>'


# --- glitter -----------------------------------------------------------------------------------------------
CHROME_STAR = _svg("sa-cstar", "0 0 120 120",
                   f'<path class="sa-m" d="{_spark4(60, 60, 54)}"/>'
                   '<path class="sa-facet" d="M60 6c1.6 12 4 22 9 32L60 60Z"/><path class="sa-facet" d="M114 60c-12 1.6-22 4-32 9L60 60Z"/>'
                   '<path class="sa-facet2" d="M60 114c-1.6-12-4-22-9-32L60 60Z"/><path class="sa-facet2" d="M6 60c12-1.6 22-4 32-9L60 60Z"/>'
                   f'<path class="sa-hi2" d="{_spark4(54, 52, 8)}"/>')


def light_spots(count: int = 26, seed: int = 17) -> str:
    """The mirror ball's reflections, sweeping slowly across a band."""
    rnd = _rng(seed)
    out = "".join(f'<i style="--x:{rnd() * 100:.0f}%;--y:{rnd() * 100:.0f}%;--s:{4 + rnd() * 10:.0f}px;--o:{.4 + rnd() * .6:.2f}"></i>' for _ in range(count))
    return f'<div class="sa-spots" aria-hidden="true"><div class="sa-spots__ring">{out}</div></div>'


# --- cheers ------------------------------------------------------------------------------------------------
def _coupe(x: float, rot: float) -> str:
    side = "l" if rot < 0 else "r"                      # each glass tips toward the other from its foot, for the clink
    return (f'<g class="sa-cp sa-cp--{side}" style="transform-origin:{x}px 102px"><g transform="translate({x} 0) rotate({rot} 0 70)">'
            '<path class="sa-glass" d="M-36 20h72c0 20-16 34-36 34S-36 40-36 20Z"/>'
            '<path class="sa-fizz" d="M-33 28h66c-3 14-16 23-33 23S-30 42-33 28Z"/>'
            '<path class="sa-stem" d="M0 54v44M-18 102c4-3 32-3 36 0" fill="none"/>'
            '<path class="sa-rim" d="M-36 20h72" fill="none"/>'
            '<path class="sa-hi2" d="M-28 26c2 8 8 14 14 17" fill="none" stroke-width="3" stroke-linecap="round"/>'
            '<circle class="sa-bub" cx="-8" cy="38" r="1.8"/><circle class="sa-bub" cx="6" cy="34" r="1.4"/><circle class="sa-bub" cx="14" cy="42" r="1.2"/></g></g>')


COUPES = _svg("sa-coupes", "0 0 180 130",
              _coupe(56, -16) + _coupe(124, 16)
              + '<g class="sa-splash">' + "".join(f'<circle class="sa-drop" cx="{90 + 22 * math.cos(a):.1f}" cy="{14 + 16 * math.sin(a):.1f}" r="{2.6 - k * .3:.1f}"/>'
                                               for k, a in enumerate((-2.6, -2.1, -1.6, -1.05, -.55)))
              + f'<path class="sa-m" d="{_spark4(90, 6, 6)}"/></g>')


def fireworks(seed: int = 23, tile: bool = False) -> str:
    """Firework bursts that open and fade in turn: a wide strip for a band or the sky, or a square for a tile."""
    rnd = _rng(seed)
    bursts = (((70, 74, 46), (150, 150, 34), (162, 58, 26)) if tile else
              ((180, 70, 60), (560, 50, 80), (920, 90, 56), (1140, 40, 44), (380, 140, 40)))
    out = []
    for k, (x, y, r) in enumerate(bursts):
        rays = "".join(f'<path d="M{x + r * .28 * math.cos(a):.1f} {y + r * .28 * math.sin(a):.1f}L{x + r * math.cos(a):.1f} {y + r * math.sin(a):.1f}"/>'
                       f'<circle cx="{x + r * 1.1 * math.cos(a):.1f}" cy="{y + r * 1.1 * math.sin(a):.1f}" r="2"/>'
                       for a in (2 * math.pi * j / 16 for j in range(16)))
        out.append(f'<g class="sa-fw sa-fw--{k % 3}" style="--d:{3.6 + rnd() * 1.6:.1f}s;--w:{-rnd() * 4:.1f}s;transform-origin:{x}px {y}px">{rays}</g>')
    box = "0 0 220 220" if tile else "0 0 1260 220"
    return _svg("sa-fireworks" + (" sa-fireworks--tile" if tile else ""), box, "".join(out)).replace(
        f'viewBox="{box}"', f'viewBox="{box}" preserveAspectRatio="xMidYMin {"meet" if tile else "slice"}"')


def ticket(mono: str = "", cls: str = "sa-ticket") -> str:
    mono = esc("".join(c for c in mono if c.strip())[:3])
    return _svg(cls, "0 0 160 96",
                '<path class="sa-m" d="M8 8h144v26a12 12 0 0 0 0 24v30H8V58a12 12 0 0 0 0-24Z"/>'
                '<path class="sa-perf" d="M112 12v72" fill="none"/>'
                '<rect class="sa-tline" x="16" y="16" width="128" height="64" rx="3" fill="none"/>'
                '<text class="sa-admit" x="62" y="40" text-anchor="middle">ADMIT ONE</text>'
                + (f'<text class="sa-mono" x="62" y="70" text-anchor="middle">{mono}</text>' if mono else "")
                + f'<path class="sa-a" d="{_spark4(132, 48, 9)}"/>'
                '<path class="sa-hi2" d="M14 14h60" stroke-width="2.4" stroke-linecap="round"/>')


# --- memorial ----------------------------------------------------------------------------------------------
def laurel(cls: str = "sa-laurel") -> str:
    """Two olive branches meeting in a wreath, drawn as fine line art that draws itself in."""
    leaves = []
    for side in (-1, 1):
        for k in range(8):
            t = .1 + k * .11
            a = math.pi * (.55 + .4 * t) if side < 0 else math.pi * (.45 - .4 * t)
            x, y = 70 + 56 * math.cos(a), 30 + 56 * math.sin(a)
            ang = math.degrees(a) + (90 if side < 0 else -90) + side * 30
            leaves.append(f'<path class="sa-olive" pathLength="1" transform="translate({x:.1f} {y:.1f}) rotate({ang:.0f})" d="M0 0c4-6 12-8 18-6-3 6-11 9-18 6Z"/>')
    return _svg(cls, "0 0 140 100",
                '<path class="sa-branch" pathLength="1" d="M22 50a56 56 0 0 0 48 36M118 50a56 56 0 0 1-48 36" fill="none"/>' + "".join(leaves)
                + '<circle class="sa-berry" cx="70" cy="88" r="3"/>')


LILY = _svg("sa-lily", "0 0 100 140",
            '<path class="sa-stemm" pathLength="1" d="M50 136V74" fill="none"/>'
            '<path class="sa-leafm" pathLength="1" d="M50 118c-10-12-24-14-32-8 8 10 22 12 32 8Zm0-16c10-12 24-14 32-8-8 10-22 12-32 8Z"/>'
            '<path class="sa-pet" pathLength="1" d="M50 74C34 70 18 52 16 28c14 6 26 18 34 34Z"/><path class="sa-pet" pathLength="1" d="M50 74c16-4 32-22 34-46-14 6-26 18-34 34Z"/>'
            '<path class="sa-pet2" pathLength="1" d="M50 72c-10-14-12-36 0-58 12 22 10 44 0 58Z"/>'
            '<path class="sa-stam" d="M46 40l-3-10M54 40l3-10M50 38V26" fill="none"/>')

DOVE = _svg("sa-dove", "0 0 140 100",
            '<path class="sa-wing2" d="M80 47C78 30 72 15 62 3c-4 13-3 27 4 43Z"/>'
            '<path class="sa-body" d="M16 58l-12-9 4 11-6 7 13-3c13 8 30 12 48 11 22-1 38-7 48-15 6-4 10-8 10-13 0-6-5-10-11-9-6 1-10 6-14 8-14 6-30 6-46 6-14 0-24 2-34 6Z"/>'
            '<path class="sa-wing" d="M72 50C67 34 50 17 14 7q8 10 14 15-4 0-8 1 9 5 16 9-4 1-7 3 10 3 17 8-3 1-5 3 10 2 17 7Z"/>'
            '<circle class="sa-eye2" cx="117" cy="44" r="1.6"/><path class="sa-beak" d="M124 44l8 2.6-8 2.6Z"/>'
            '<path class="sa-twig" d="M127 46.6c3 6 5 12 5 19" fill="none"/>'
            '<path class="sa-olive2" d="M130 55c4-2 8-1 9 2-4 1-8 1-9-2Zm1 7c-4-1-7 1-8 4 4 0 7-1 8-4Z"/>')
