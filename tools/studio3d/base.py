"""Shared pieces for the hero artwork: the registry, lights for light and dark pages, and materials."""
from kit import *
from palettes import P as PALETTES
import json, sys, time, traceback

HERO = {}


def hero(name, size, samples=44):
    def deco(f):
        HERO[name] = (f, size, samples)
        return f
    return deco


METALS = {"gold": ("#FFC65C", .13), "rose": ("#F7B098", .14), "silver": ("#E8EAF0", .1), "chrome": ("#F4F5FA", .05),
          "champagne": ("#F0D6A4", .15), "softgold": ("#E3C48C", .2)}


def metal(p, rough=None, name=None):
    c, r = METALS[name or p.get("metal", "gold")]
    return mat("M", c, rough=r if rough is None else rough, metal=1.0)


def light(tone="light", power=1.0):
    if tone == "light":
        world("#FFFFFF", "#8C7C70", .9, "#DDD3CA")
        studio(power=.6 * power)
    elif tone == "dark":
        world("#E6E8F2", "#08070C", .62, "#4A4754")
        studio(power=.85 * power)
    elif tone == "warm":
        world("#FFF3E2", "#4A3526", .7, "#CDB79F")
        studio(key="#FFE2BE", fill="#FFEFE0", power=.68 * power)


def stripe_mat(c1, c2, n=6, twist=.0, uv=False, duty=.5, **k):
    """Candy stripes: round the axis (object space), or along a tube (uv=True: n turns from end to end)."""
    m = mat("stripe", c1, **dict(dict(rough=.2, coat=1.0, coat_rough=.03), **k))
    nt = m.node_tree
    N = nt.nodes.new
    tc = N("ShaderNodeTexCoord")
    sp = N("ShaderNodeSeparateXYZ")

    def math_(op, a, b=None):
        q = N("ShaderNodeMath")
        q.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                nt.links.new(v, q.inputs[i])
        return q.outputs[0]
    if uv:
        nt.links.new(tc.outputs["UV"], sp.inputs[0])
        t = math_("ADD", math_("MULTIPLY", sp.outputs["X"], n), sp.outputs["Y"])
    else:
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        ang = math_("DIVIDE", math_("ARCTAN2", sp.outputs["Y"], sp.outputs["X"]), 2 * math.pi)
        t = math_("ADD", math_("MULTIPLY", ang, n), math_("MULTIPLY", sp.outputs["Z"], twist * n))
    f = math_("FRACT", math_("ADD", t, 50))
    g = math_("GREATER_THAN", f, duty)
    mx = N("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(g, mx.inputs["Factor"])
    mx.inputs["A"].default_value = srgb(c1)
    mx.inputs["B"].default_value = srgb(c2)
    nt.links.new(mx.outputs["Result"], bsdf(m).inputs["Base Color"])
    return m


def tube(path, r, m=None, sides=28, caps=True, taper=None):
    """A tube along a 3D path with UVs (u along, v round), for stripes."""
    P_ = np.array(path, float)
    n = len(P_)
    T = np.gradient(P_, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 1, 0.0]) if abs(T[0][1]) < .9 else np.array([1.0, 0, 0])
    U = np.cross(T[0], up)
    U /= np.linalg.norm(U)
    V, uv, F = [], [], []
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
    L /= L[-1]
    for i in range(n):
        U = U - T[i] * (U @ T[i])
        U /= np.linalg.norm(U)
        W = np.cross(T[i], U)
        rr = r * (taper(L[i]) if taper else 1)
        for j in range(sides + 1):
            a = 2 * math.pi * j / sides
            V.append(P_[i] + (U * math.cos(a) + W * math.sin(a)) * rr)
            uv.append((L[i], j / sides))
    for i in range(n - 1):
        for j in range(sides):
            a = i * (sides + 1) + j
            F.append((a, a + 1, a + sides + 2, a + sides + 1))
    o = mesh("tube", [tuple(v) for v in V], F, m)
    lay = o.data.uv_layers.new(name="UVMap")
    idx = np.empty(len(o.data.loops), int)
    o.data.loops.foreach_get("vertex_index", idx)
    lay.data.foreach_set("uv", np.array(uv, np.float32)[idx].ravel())
    if caps:
        for e, s in ((0, -1), (-1, 1)):
            rr = r * (taper(0 if e == 0 else 1) if taper else 1)
            c_ = sphere(rr, m, seg=sides, rings=14, loc=tuple(P_[e]))
            c_.parent = o
    return o


def spline(pts, n=120):
    """Catmull-Rom through points."""
    Q = [np.array(p, float) for p in pts]
    Q = [2 * Q[0] - Q[1]] + Q + [2 * Q[-1] - Q[-2]]
    out = []
    segs = len(Q) - 3
    for i in range(n + 1):
        u = i / n * segs
        k = min(int(u), segs - 1)
        t = u - k
        a, b, c, d = Q[k:k + 4]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def latex(color, trans=.0):
    """Balloon rubber: glossy, a little light passing through."""
    return mat("latex", color, rough=.16, coat=1.0, coat_rough=.02, sss=.4, sss_scale=.35, trans=trans, ior=1.25, spec=.6)


def balloon(m, loc=(0, 0, 0), s=1.0, rot=(0, 0, 0), string=None, metal_m=None, seg=128):
    prof = []
    for i in range(61):
        a = math.radians(-90 + 180 * i / 60)
        r, z = math.cos(a) * .84, math.sin(a) * .98
        if z < 0:
            t = abs(z) / .98
            r *= 1 - .2 * t ** 2.6
            z *= 1.1
        prof.append((max(r, 0), z))
    b = [lathe(prof, m, seg=seg), lathe([(0, -1.05), (.045, -1.07), (.1, -1.15), (.115, -1.19), (.08, -1.19), (0, -1.12)], m, seg=40)]
    if string:
        b.append(curve([(0, 0, -1.15), (.06, 0, -1.15 - .25 * string), (-.05, 0, -1.15 - .55 * string), (.03, 0, -1.15 - string)], .011, metal_m or m))
    return group(b, loc=loc, rot=rot, scale=s)


NOFIT = {"hide", "hide2", "cloth", "band", "panel", "threads", "wave", "pine", "bear", "strand", "map", "pampas", "sky"}


def cloud_points(objs=None):
    """Every visible vertex and hair point in world space (thinned), for fitting the camera."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in (objs or sc.objects):
        if o.hide_render or not o.visible_camera or o.type not in ("MESH", "CURVE", "CURVES"):
            continue
        e = o.evaluated_get(dg)
        if o.type == "CURVES":
            a = e.data.attributes["position"].data
            q = np.empty(len(a) * 3, np.float32)
            a.foreach_get("vector", q)
        else:
            me = e.to_mesh()
            q = np.empty(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", q)
            e.to_mesh_clear()
        q = q.reshape(-1, 3)
        if not len(q):
            continue
        q = q[:: max(1, len(q) // 20000)]
        M = np.array(o.matrix_world)
        out.append(q @ M[:3, :3].T + M[:3, 3])
    return np.concatenate(out)


def autofit(margin=.035):
    """Move the lens so the whole object fills the frame, never cut off."""
    sc = bpy.context.scene
    cam = sc.camera
    if cam.data.type == "ORTHO":
        return
    P_ = cloud_points()
    V = np.array(cam.matrix_world.inverted())
    q = P_ @ V[:3, :3].T + V[:3, 3]
    x, y = q[:, 0] / -q[:, 2], q[:, 1] / -q[:, 2]
    x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.max()
    a = sc.render.resolution_x / sc.render.resolution_y
    hw, hh = (x1 - x0) / 2 * (1 + 2 * margin), (y1 - y0) / 2 * (1 + 2 * margin)
    f = 18 / (max(hw, hh * a) if a >= 1 else max(hh, hw / a))
    cam.data.sensor_width = 36
    cam.data.lens = f
    cam.data.shift_x = (x0 + x1) / 2 * f / 36
    cam.data.shift_y = (y0 + y1) / 2 * f / 36


def render(design, pal, names=None, out="out/h", scale=1.0, samples=None):
    p = dict(PALETTES[design][pal], design=design, pal=pal)
    os.makedirs(out, exist_ok=True)
    for n in names:
        f, size, smp = HERO[n]
        try:
            neutral((max(8, int(size[0] * scale)), max(8, int(size[1] * scale))), samples or smp)
            t = time.time()
            layers = f(p)
            if n not in NOFIT:
                autofit()
            if layers:                                   # one scene, several see-through layers in the same frame
                every = [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE", "CURVES")]
                for ln, objs in layers.items():
                    keep = set(objs)
                    for o in every:
                        o.visible_camera = o in keep
                    shoot(f"{out}/{n}_{ln}.png")
            else:
                shoot(f"{out}/{n}.png")
            print(f"   {design}/{pal}/{n} total {time.time() - t:.1f}s", flush=True)
        except Exception:
            traceback.print_exc()
            print("FAILED", design, pal, n, flush=True)


def main():
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("target")               # design:palette
    a.add_argument("names")
    a.add_argument("out")
    a.add_argument("--scale", type=float, default=1.0)
    a.add_argument("--samples", type=int, default=None)
    a.add_argument("--threads", type=int, default=0)
    q = a.parse_args()
    if q.threads:
        global neutral
        _n = neutral

        def neutral(*x, **k):
            sc = _n(*x, **k)
            sc.render.threads_mode = "FIXED"
            sc.render.threads = q.threads
            return sc
        globals()["neutral"] = neutral
    d, pal = q.target.split(":")
    render(d, pal, q.names.split(","), q.out, q.scale, q.samples)
