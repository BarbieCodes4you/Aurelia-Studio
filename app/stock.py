"""Stock photos for the marketing pages and the template samples.

Drop a photo into static/img/stock/ under one of these names and it is used automatically; until then
the line drawings and colour washes stay. Sample gallery photos go in static/img/stock/gallery/<slot>/.

Sizes (full HD, JPEG): template and occasion photos 1920 x 1280 (3:2, the shape the templates show);
home page tiles tile-<occasion>.jpg 1080 x 1440 (3:4 portrait). Keep the people in the middle.
Every photo is licensed for commercial use; record its source in CREDITS below.
"""
from __future__ import annotations

from pathlib import Path

from . import config
from .web import asset

DIR = Path(__file__).resolve().parent.parent / "static" / "img" / "stock"

SLOTS = {
    "weddings": "Couple at a South African wedding (home page tile, wedding template samples)",
    "traditional": "Traditional or lobola celebration (traditional template samples)",
    "baby": "Baby shower or new parents (home page tile, baby template samples)",
    "parties": "Birthday or dinner party (home page tile, party template samples)",
    "other": "Graduation, family gathering or corporate event (home page tile, other samples)",
}

# Each template can also have its own main photo, static/img/stock/tpl-<template>.jpg (e.g. tpl-festive.jpg),
# shown on the template's main occasion (the first it is listed under). tpl-<template>-<occasion>.jpg covers
# another occasion (e.g. tpl-festive-other.jpg for a year-end function). Elsewhere the occasion's photo is used,
# so the picture always matches the sample's names. Memorial never borrows another occasion's photo.
TEMPLATES = ("festive", "matcha", "heritage", "nguni", "ribbon", "weave", "teddy", "reveal", "glitter", "cheers", "memorial")

# A Heritage cultural edition can have its own photo too: tpl-heritage-<culture>.jpg (e.g. tpl-heritage-zulu.jpg).

# Where each photo came from. All are from Pexels, free for commercial use under the Pexels licence
# (https://www.pexels.com/license/): no attribution needed, but don't suggest the people endorse us.
# Cropped and colour-matched (a light, warm grade shared by all of them) for the site.
_PX = "Pexels, https://www.pexels.com/photo/{}/"
CREDITS: dict = {
    "weddings": _PX.format(9551796) + " (couple at a wooden wedding swing)",
    "tile-weddings": _PX.format(9551796),
    "baby": _PX.format(29944518) + " (mother-to-be in white, studio)",
    "tile-baby": _PX.format(29944518),
    "parties": _PX.format(7180857) + " (friends and family round a birthday cake)",
    "tile-parties": _PX.format(7180857),
    "other": _PX.format(33927716) + " (graduate with a bouquet of pink roses)",
    "tile-other": _PX.format(33927716),
    "tpl-festive": _PX.format(5727909) + " (family in matching Christmas pyjamas)",
    "tpl-festive-other": _PX.format(6405769) + " (year-end party, champagne and confetti)",
    "tpl-matcha": _PX.format(25596683) + " (pilates on a reformer in a light studio)",
    "tpl-nguni": _PX.format(30333025) + " (Zulu maidens dancing in beadwork)",
    "tpl-heritage-zulu": _PX.format(30333078) + " (young woman in Zulu beadwork)",
    "tpl-ribbon": _PX.format(23625971) + " (bride and groom under the veil)",
    "tpl-weave": _PX.format(6685151) + " (Indian wedding couple with garlands)",
    "tpl-teddy": _PX.format(38258862) + " (cream baby shower with teddy bears)",
    "tpl-reveal": _PX.format(32119351) + " (outdoor gender reveal, \"Girl or Boy\" box)",
    "tpl-glitter": _PX.format(28785347) + " (21st birthday, gold balloons)",
    "tpl-cheers": _PX.format(3171837) + " (champagne toast with gold confetti)",
}


def url(slot: str) -> str:
    """Web path of the photo for `slot`, or "" when none has been added yet."""
    for ext in ("jpg", "jpeg", "webp", "png"):
        if (DIR / f"{slot}.{ext}").is_file():
            return f"/static/img/stock/{slot}.{ext}"
    return ""


def poster(slug: str, group: str) -> str:
    """The picture of a template's opening for this occasion (`tools/posters.js` takes them), or ""."""
    f = f"img/posters/{slug}-{group}.webp"
    return asset(f) if (config.STATIC_DIR / f).is_file() else ""


def gallery(slot: str) -> list[str]:
    """Web paths of the sample gallery photos for `slot` (static/img/stock/gallery/<slot>/), sorted by name."""
    folder = DIR / "gallery" / slot
    if not folder.is_dir():
        return []
    return [f"/static/img/stock/gallery/{slot}/{f.name}" for f in sorted(folder.iterdir())
            if f.suffix.lower() in (".jpg", ".jpeg", ".webp", ".png")]
