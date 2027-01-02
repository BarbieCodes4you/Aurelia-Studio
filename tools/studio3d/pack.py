"""Turn the rendered PNGs into the web art the templates use: trimmed, sized, WebP, with a manifest.

    python tools/studio3d/pack.py <renders folder>

Reads <renders>/<design>/<palette>/*.png and .../icons/*.png, writes static/img/studio/<design>/<palette>/*.webp
(a full size, and a half size `-s` for phones when the picture is big) and static/img/studio/manifest.json with
every picture's width and height, so pages can reserve the space. Needs Pillow and NumPy; only used when art changes.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parents[2] / "static" / "img" / "studio"
WHOLE = {"hide", "hide2", "cloth", "band", "panel"}                       # full-bleed textures: no transparency
LAYERS = "bear_"                                                          # layers of one picture: keep the frame
SIZES = {"hide": 1100, "hide2": 900, "cloth": 820, "wave": 1700, "threads": 1700, "pine": 900, "map": 1000, "medal": 900,
         "gift": 680, "bow": 760, "latte": 620, "toast": 900, "bottle": 480, "pampas": 700, "baskets": 700, "qmark": 620,
         "bunch_a": 640, "bunch_b": 640, "emblem": 700, "lilies": 820, "sprig": 620, "candles": 680, "cloud": 620, "curl": 420,
         "pball": 560, "strand": 460, "tassel": 300, "disco": 600, "pearls": 760}
GLASS = {"bauble4", "latte", "bubble", "coupe", "toast"}                  # see-through: smooth the grain in their transparency
SMALL = {"band", "panel", "cork", "pearl", "petal1", "flame", "bubble"}


def fur(im, name):
    """The bear is rendered in layers, and fur that grows inside a neighbouring part sees no light. On the face that
    black rim is cut away (the head's fur shows there); on the head, body and arm it becomes a deep brown shadow."""
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    lum = a[..., :3].max(-1)
    y, x = np.mgrid[0:h, 0:w] / np.array([h, w])[:, None, None]
    if name == "bear_face":
        rim = (y < .362) & (((x - .458) / .068) ** 2 + ((y - .338) / .038) ** 2 > 1)          # all but the nose
        keep = np.clip((lum - 26) / 40, 0, 1)
        a[..., 3] = np.where(rim, a[..., 3] * keep, a[..., 3])
    elif name in ("bear_head", "bear_body", "bear_arm"):
        grain = np.asarray(Image.fromarray(np.random.default_rng(4).integers(0, 255, (h // 3 + 1, w // 3 + 1), np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        k = np.clip(1 - lum / 46, 0, 1)[..., None]
        a[..., :3] = a[..., :3] * (1 - k) + (np.array([92, 52, 26]) * (.62 + .5 * grain[..., None])) * k
    return Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")


def one(job):
    src, dst, name, icon = job
    im = Image.open(src).convert("RGB" if name in WHOLE else "RGBA")
    if name.startswith(LAYERS):
        im = fur(im, name)
    if name in GLASS:
        im.putalpha(im.getchannel("A").filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.8)))
    if name not in WHOLE and not name.startswith(LAYERS):
        box = im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
        if box:
            im = im.crop(box)
    top = 200 if icon else SIZES.get(name, 520 if not name.startswith(LAYERS) else 640)
    k = min(1, top / max(im.size))
    if k < 1:
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    dst.parent.mkdir(parents=True, exist_ok=True)
    q = 84 if icon else 80
    im.save(dst, "WEBP", quality=q, alpha_quality=88, method=6)
    small = not icon and name not in SMALL and max(im.size) > 420
    if small:
        h = im.resize((max(1, round(im.width * .55)), max(1, round(im.height * .55))), Image.LANCZOS)
        h.save(dst.with_name(dst.stem + "-s.webp"), "WEBP", quality=q - 2, alpha_quality=86, method=6)
    return str(dst.relative_to(OUT).with_suffix("")), [im.width, im.height] + ([round(im.width * .55)] if small else [])


def main(src):
    src = Path(src)
    jobs = []
    for f in sorted(src.glob("*/*/*.png")):
        d, pal = f.parts[-3:-1]
        jobs.append((f, OUT / d / pal / (f.stem + ".webp"), f.stem, False))
    for f in sorted(src.glob("*/*/icons/*.png")):
        d, pal = f.parts[-4:-2]
        jobs.append((f, OUT / d / pal / "i" / (f.stem + ".webp"), f.stem, True))
    todo = [j for j in jobs if not j[1].exists() or j[1].stat().st_mtime < j[0].stat().st_mtime]
    man = OUT / "manifest.json"
    data = json.loads(man.read_text()) if man.exists() else {}
    with ProcessPoolExecutor(2) as ex:
        data.update(ex.map(one, todo, chunksize=4))
    man.parent.mkdir(parents=True, exist_ok=True)
    man.write_text(json.dumps(dict(sorted(data.items())), separators=(",", ":")) + "\n")
    print(f"{len(todo)} pictures packed, {len(data)} in the manifest, "
          f"{sum(f.stat().st_size for f in OUT.rglob('*.webp')) / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
