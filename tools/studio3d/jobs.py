"""The render queue: every picture of every palette.

    python jobs.py                       everything that is missing in renders/
    python jobs.py 0 3                   the first of three workers (start one per processor core: 0 3, 1 3, 2 3)
    python jobs.py 0 1 festive,glitter   only these designs

Finished pictures are skipped, so it can be stopped and started again; delete a PNG to make it anew.
"""
import json
import os
import subprocess
import sys
import time

from palettes import P

OUT = "renders"
PARTY = {"festive": "bauble1,bauble2,bauble3,bauble4,canes,pine,gift,bow", "matcha": "latte,pball,whisk,berry,bubble,bow", "ribbon": "bow,wave,curl,pearls,pearl",
         "cheers": "toast,bottle,coupe,cork", "reveal": "qmark,bunch_a,bunch_b,balloon_a,balloon_b", "teddy": "bear,cloud,moon,balloon_a,balloon_w",
         "glitter": "disco,foilstar," + ",".join("foil_" + c for c in "0123456789ohbayprtdI")}
CULTURE = {"heritage": "medal,strand,band,panel,emblem", "nguni": "hide,hide2,seal,rings,pampas,baskets", "weave": "threads,cloth,tassel,seal", "memorial": "candles,flame,lilies,sprig,petal1"}
SHARED = {"matcha": {"bubble"}, "ribbon": {"pearl", "pearls"}, "cheers": {"cork"}, "nguni": {"pampas", "rings"}, "memorial": {"flame", "lilies", "sprig", "petal1"}}   # the same in every palette
LAST = {"bear": "bear_bow"}                                               # a job that makes several pictures: the last of them
GRAINY = {"latte", "bauble4", "bubble"}                                   # glass needs more samples


def queue():
    """(script, design, palette, picture, folder, file that shows it is done): the palette a design opens with first."""
    for first in (True, False):
        for kind in ("art", "map", "icons"):
            for d, pals in P.items():
                for i, pal in enumerate(pals):
                    if (i == 0) != first:
                        continue
                    o = f"{OUT}/{d}/{pal}"
                    if kind == "art":
                        src, names = ("art_party.py", PARTY[d]) if d in PARTY else ("art_culture.py", CULTURE[d])
                        for n in names.split(","):
                            if not i or n not in SHARED.get(d, ()):
                                yield src, d, pal, n, o, LAST.get(n, n)
                    elif kind == "map":
                        yield "art_culture.py", d, pal, "map", o, "map"
                    else:
                        yield "icons.py", d, pal, "", o + "/icons", "plane"


def command(src, d, pal, name, o):
    if src == "icons.py":
        style = {k: v for k, v in P[d][pal].items() if k in ("a", "b", "metal", "w", "finish")}
        return [sys.executable, src, json.dumps(style), o]
    return [sys.executable, src, f"{d}:{pal}", name, o, "--scale", "1", "--samples", "120" if name in GRAINY else "26", "--threads", "1"]


if __name__ == "__main__":
    only = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    for src, d, pal, name, o, done in queue():
        if (only and d not in only) or os.path.exists(f"{o}/{done}.png"):
            continue
        os.makedirs(o, exist_ok=True)
        try:
            os.close(os.open(f"{o}/.{done}.lock", os.O_CREAT | os.O_EXCL))           # one worker per picture
        except FileExistsError:
            continue
        a = time.time()
        r = subprocess.run(command(src, d, pal, name, o), capture_output=True, text=True)
        os.remove(f"{o}/.{done}.lock")
        print(f"{time.time() - a:5.0f}s {d} {pal} {name or 'icons'}{'' if os.path.exists(f'{o}/{done}.png') else '  FAILED: ' + (r.stdout + r.stderr)[-600:]}", flush=True)
