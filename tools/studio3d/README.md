# The 3D art of the templates

Every picture in `static/img/studio/` (baubles, bows, beadwork, balloons, icons, the little town in the venue section) is modelled
in code and rendered with [Blender](https://www.blender.org/) as a Python module. Nothing here runs on the website; it is only needed to
make or change art. The renders are our own work, so they carry no licence but ours.

| File | What it holds |
| --- | --- |
| `palettes.py` | the colours of every design and palette. Start here for a new colour |
| `icons.py` | the 28 icons, one function each (`i_cal`, `i_rings`, ...) |
| `art_party.py`, `art_culture.py` | the large pictures, one function each (`@hero("bauble1", size)`) |
| `beads.json` | each culture's band and panel, bead by bead (numbers 1-6 are that culture's colours `m`) |
| `kit.py`, `base.py` | materials, lights, camera, and helpers to model with |
| `jobs.py` | the queue that renders everything that is missing |
| `pack.py` | trims, sizes and compresses the renders into `static/img/studio/` and writes its `manifest.json` |

```bash
cd tools/studio3d
python3 -m venv venv && venv/bin/pip install bpy numpy scipy pillow     # bpy needs the Python version its page names
venv/bin/python jobs.py 0 1 festive                                     # or no arguments for everything (hours on one core)
venv/bin/python pack.py renders
```

One picture on its own: `venv/bin/python art_party.py festive:frost bauble2 renders/festive/frost`, or the icons of a palette through
`jobs.py`. The foil numbers of Glitter are drawn from the font Baloo 2 (Google Fonts, SIL Open Font License): put `Baloo2.ttf` in
`fonts/` first. Heritage's emblems and the meaning of its colours are described, with sources, in `app/eventsite/cultures.py`.

After a change, `python3 -m unittest tests.test_studio` checks that every palette has all its pictures, and `node tools/posters.js`
takes the pictures on the template cards again.
