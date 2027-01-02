"""A small photo studio in Blender: soft boxes, lacquer, metal, glass, satin; helpers to model and shoot objects."""
import bpy, math, os, sys, time
from mathutils import Vector, Matrix, Euler


def srgb(h):
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


def reset(size=(512, 512), samples=64, transparent=True, exposure=0.0, look="AgX - Medium High Contrast", view="AgX", bounces=8, seed=0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    c = sc.cycles
    c.device = "CPU"
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
        c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception as e:
        print("denoiser", e)
    c.max_bounces = bounces
    c.transparent_max_bounces = 12
    c.transmission_bounces = bounces
    c.glossy_bounces = 6
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 6
    c.seed = seed
    sc.render.film_transparent = transparent
    c.film_transparent_glass = True
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.render.image_settings.color_depth = "8"
    sc.view_settings.view_transform = view
    try:
        sc.view_settings.look = look
    except Exception as e:
        print("look", e)
    sc.view_settings.exposure = exposure
    sc.render.threads_mode = "AUTO"
    return sc


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def active(o):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    return o


def smooth(o, angle=None):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# --- materials -----------------------------------------------------------------------------------------
def mat(name, color="#FFFFFF", rough=0.3, metal=0.0, coat=0.0, coat_rough=0.05, trans=0.0, ior=1.45, sheen=0.0,
        sheen_tint="#FFFFFF", emit=None, emit_strength=0.0, sss=0.0, sss_radius=(1, .5, .3), sss_scale=.1, aniso=0.0,
        film=0.0, film_ior=1.4, spec=0.5, alpha=1.0, diffrough=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")

    def put(k, v):
        if k in b.inputs:
            b.inputs[k].default_value = v
        else:
            print("no input", k)
    put("Base Color", srgb(color) if isinstance(color, str) else color)
    put("Roughness", rough)
    put("Metallic", metal)
    put("IOR", ior)
    put("Coat Weight", coat)
    put("Coat Roughness", coat_rough)
    put("Transmission Weight", trans)
    put("Sheen Weight", sheen)
    put("Sheen Tint", srgb(sheen_tint))
    put("Specular IOR Level", spec)
    put("Anisotropic", aniso)
    put("Alpha", alpha)
    put("Diffuse Roughness", diffrough)
    if sss:
        put("Subsurface Weight", sss)
        put("Subsurface Radius", sss_radius)
        put("Subsurface Scale", sss_scale)
    if film:
        put("Thin Film Thickness", film)
        put("Thin Film IOR", film_ior)
    if emit:
        put("Emission Color", srgb(emit))
        put("Emission Strength", emit_strength)
    m["bsdf"] = b.name
    return m


def bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")


def bump(m, scale=400, strength=.1, distance=.01, detail=3, kind="noise", rough=.6):
    nt = m.node_tree
    b = bsdf(m)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "noise":
        t = nt.nodes.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = detail
        t.inputs["Roughness"].default_value = rough
        out = t.outputs[0]
    else:
        t = nt.nodes.new("ShaderNodeTexVoronoi")
        t.inputs["Scale"].default_value = scale
        out = t.outputs[0]
    nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = distance
    nt.links.new(out, bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


GOLD, ROSE, SILVER = "#F2C063", "#F0A98E", "#E9EBF0"


def gold(rough=.16, color=GOLD, **k):
    return mat("gold", color, rough=rough, metal=1.0, **k)


def chrome(rough=.05, color="#F1F2F6", **k):
    return mat("chrome", color, rough=rough, metal=1.0, **k)


def glass(color="#FFFFFF", rough=0.0, ior=1.45, **k):
    return mat("glass", color, rough=rough, trans=1.0, ior=ior, **k)


def lacquer(color, rough=.28, coat=1.0, **k):
    return mat("lacquer", color, rough=rough, coat=coat, coat_rough=.03, **k)


def pearl(color="#FBF3EA", **k):
    return mat("pearl", color, rough=.22, coat=1.0, coat_rough=.08, sss=.25, sss_scale=.05, film=380, film_ior=1.33, **k)


# --- light --------------------------------------------------------------------------------------------------
def world(top="#FFFFFF", bottom="#8C8890", strength=.55, mid=None):
    """A soft gradient sky: what metal and glass reflect between the soft boxes."""
    w = bpy.data.worlds.new("studio")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mp = nt.nodes.new("ShaderNodeMapRange")
    mp.inputs["From Min"].default_value = -1
    mp.inputs["From Max"].default_value = 1
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = srgb(bottom)
    ramp.color_ramp.elements[1].color = srgb(top)
    ramp.color_ramp.elements[0].position = .25
    ramp.color_ramp.elements[1].position = .85
    if mid:
        e = ramp.color_ramp.elements.new(.5)
        e.color = srgb(mid)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    nt.links.new(mp.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return w


def area(loc, target=(0, 0, 0), size=2.0, size_y=None, power=200, color="#FFFFFF", spread=math.pi, shape=None):
    d = bpy.data.lights.new("area", "AREA")
    d.energy = power
    d.color = srgb(color)[:3]
    d.size = size
    if size_y:
        d.shape = "RECTANGLE"
        d.size_y = size_y
    if shape:
        d.shape = shape
    d.spread = spread
    o = link(bpy.data.objects.new("area", d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False
    return o


def studio(key="#FFF6EA", fill="#DDE6FF", rim="#FFFFFF", power=1.0, kick=None):
    """Key from the upper left, a long strip on the right, a rim behind, a big soft fill overhead."""
    area((-3.2, -3.4, 4.2), size=2.6, power=420 * power, color=key)
    area((4.2, -1.6, 1.6), size=.7, size_y=4.5, power=260 * power, color=fill)
    area((-4.4, .6, .6), size=.5, size_y=4, power=120 * power, color=rim)
    area((1.2, 4.2, 3.0), size=3.0, power=300 * power, color=rim)
    area((0, -.4, 5.2), size=4.0, power=160 * power, color="#FFFFFF")
    if kick:
        area((0, -3.2, -3.0), size=3.4, power=140 * power, color=kick)


def camera(loc=(0, -6, 1.2), target=(0, 0, 0), lens=70, fstop=None, focus=None, ortho=None):
    d = bpy.data.cameras.new("cam")
    d.lens = lens
    if ortho:
        d.type = "ORTHO"
        d.ortho_scale = ortho
    o = link(bpy.data.objects.new("cam", d))
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        d.dof.use_dof = True
        d.dof.aperture_fstop = fstop
        d.dof.focus_distance = focus or (Vector(target) - Vector(loc)).length
    bpy.context.scene.camera = o
    return o


def catcher(z=-1.0, size=12):
    """A floor that only shows shadows (and a faint reflection), so an object sits on any background."""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    o = bpy.context.object
    o.is_shadow_catcher = True
    return o


def shoot(path, quiet=True):
    sc = bpy.context.scene
    sc.render.filepath = path
    t = time.time()
    if quiet:
        fd = os.dup(1)
        null = os.open(os.devnull, os.O_WRONLY)
        os.dup2(null, 1)
    try:
        bpy.ops.render.render(write_still=True)
    finally:
        if quiet:
            os.dup2(fd, 1)
            os.close(null)
            os.close(fd)
    print(f"{os.path.basename(path)} {time.time() - t:.1f}s", flush=True)


# --- modelling ----------------------------------------------------------------------------------------------
def put(o, m=None, loc=None, rot=None, scale=None, smooth_=True):
    if m is not None and o.data and hasattr(o.data, "materials"):
        o.data.materials.clear()
        o.data.materials.append(m)
    if loc is not None:
        o.location = loc
    if rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
    if scale is not None:
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    if smooth_ and o.type == "MESH":
        smooth(o)
    return o


def torus(R=1, r=.1, m=None, seg=128, sides=32, **k):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=sides)
    return put(bpy.context.object, m, **k)


def sphere(r=1, m=None, seg=64, rings=32, **k):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=rings)
    return put(bpy.context.object, m, **k)


def cyl(r=1, h=1, m=None, seg=96, bevel=0.0, bseg=4, r2=None, **k):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=seg)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, vertices=seg)
    o = bpy.context.object
    if bevel:
        bev(o, bevel, bseg)
    return put(o, m, **k)


def bev(o, w, seg=4, angle=35):
    md = o.modifiers.new("bevel", "BEVEL")
    md.width = w
    md.segments = seg
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(angle)
    md.harden_normals = False
    return o


def box(x=1, y=1, z=1, m=None, bevel=.05, bseg=6, **k):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.scale = (x, y, z)
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        bev(o, bevel, bseg)
    return put(o, m, **k)


def subdiv(o, lv=2):
    md = o.modifiers.new("sub", "SUBSURF")
    md.levels = md.render_levels = lv
    return o


def mesh(name, verts, faces, m=None, **k):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    o = link(bpy.data.objects.new(name, me))
    active(o)
    return put(o, m, **k)


def lathe(profile, m=None, seg=128, **k):
    """Spin a list of (radius, z) points round Z."""
    verts, faces = [], []
    n = len(profile)
    for s in range(seg):
        a = 2 * math.pi * s / seg
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for s in range(seg):
        t = (s + 1) % seg
        for i in range(n - 1):
            faces.append((s * n + i, t * n + i, t * n + i + 1, s * n + i + 1))
    o = mesh("lathe", verts, faces, m, **k)
    weld = o.modifiers.new("weld", "WELD")
    weld.merge_threshold = 1e-5
    return o


def curve(points, r=.03, m=None, closed=False, bez=True, res=24, bevel_res=6, taper=None, flat=None, **k):
    """A tube (or, with `flat`, a ribbon) through points."""
    cu = bpy.data.curves.new("curve", "CURVE")
    cu.dimensions = "3D"
    cu.resolution_u = res
    if flat:
        cu.extrude = flat
        cu.bevel_depth = r
        cu.bevel_resolution = 2
    else:
        cu.bevel_depth = r
        cu.bevel_resolution = bevel_res
    sp = cu.splines.new("BEZIER" if bez else "POLY")
    if bez:
        sp.bezier_points.add(len(points) - 1)
        for bp, p in zip(sp.bezier_points, points):
            bp.co = p[:3]
            bp.handle_left_type = bp.handle_right_type = "AUTO"
            if taper:
                bp.radius = p[3] if len(p) > 3 else 1
    else:
        sp.points.add(len(points) - 1)
        for pt, p in zip(sp.points, points):
            pt.co = (*p[:3], 1)
            if len(p) > 3:
                pt.radius = p[3]
    sp.use_cyclic_u = closed
    cu.use_fill_caps = True
    o = link(bpy.data.objects.new("curve", cu))
    return put(o, m, smooth_=False, **k)


def outline(points, depth=.2, bevel=.05, m=None, holes=(), bseg=6, **k):
    """A flat shape (2D points in x,z) given thickness and rounded edges: icons cut from a slab."""
    cu = bpy.data.curves.new("shape", "CURVE")
    cu.dimensions = "2D"
    cu.fill_mode = "BOTH"
    cu.resolution_u = 24
    cu.extrude = max(0, depth / 2 - bevel)
    cu.bevel_depth = bevel
    cu.bevel_resolution = bseg
    cu.offset = -bevel
    for pts in (points, *holes):
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        for pt, p in zip(sp.points, pts):
            pt.co = (p[0], p[1], 0, 1)
        sp.use_cyclic_u = True
    o = link(bpy.data.objects.new("shape", cu))
    put(o, m, smooth_=False, **k)
    o.rotation_euler = (math.radians(90) + o.rotation_euler.x, o.rotation_euler.y, o.rotation_euler.z)
    return o


def heart_pts(s=1.0, n=90):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        out.append((s * .0625 * 16 * math.sin(t) ** 3, s * .0625 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) + s * .14))
    return out


def star_pts(n=5, r1=1, r2=.5, rot=90):
    return [((r1 if i % 2 == 0 else r2) * math.cos(math.radians(rot + 180 * i / n)),
             (r1 if i % 2 == 0 else r2) * math.sin(math.radians(rot + 180 * i / n))) for i in range(2 * n)]


def puffy(points, depth=.5, m=None, holes=(), voxel=.03, smooth_it=18, inflate=1.0, **k):
    """A shape inflated like a cushion or a foil balloon: voxel remesh of a slab, smoothed."""
    o = outline(points, depth=depth, bevel=min(.12, depth * .45), holes=holes)
    active(o)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.object
    r = o.modifiers.new("remesh", "REMESH")
    r.mode = "VOXEL"
    r.voxel_size = voxel
    r.use_smooth_shade = True
    s = o.modifiers.new("smooth", "SMOOTH")
    s.iterations = smooth_it
    s.factor = .6
    subdiv(o, 1)
    return put(o, m, **k)


def group(objs, name="g", loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    e = link(bpy.data.objects.new(name, None))
    bpy.context.view_layer.update()
    for o in objs:
        if o.parent is None:
            o.parent = e
    e.location = loc
    e.rotation_euler = [math.radians(a) for a in rot]
    e.scale = (scale,) * 3
    return e


def diamond(m=None, s=1.0, **k):
    """A round brilliant: table, crown, girdle, pavilion (flat faces, so it sparkles)."""
    v, f = [], []
    n = 16
    rings = [(0.53, .32, 0), (.82, .2, .5), (1.0, .03, 0), (1.0, -.03, 0), (.55, -.42, .5)]
    for r, z, off in rings:
        for i in range(n):
            a = 2 * math.pi * (i + off) / n
            v.append((s * r * math.cos(a), s * r * math.sin(a), s * z))
    f.append(tuple(range(n)))
    for k_ in range(len(rings) - 1):
        for i in range(n):
            a, b = k_ * n + i, k_ * n + (i + 1) % n
            c, d = (k_ + 1) * n + i, (k_ + 1) * n + (i + 1) % n
            f += [(a, c, b), (b, c, d)]
    tip = len(v)
    v.append((0, 0, -s * .82))
    b0 = (len(rings) - 1) * n
    for i in range(n):
        f.append((b0 + i, tip, b0 + (i + 1) % n))
    o = mesh("diamond", v, f, m, smooth_=False, **k)
    return o


# --- inflated shapes ---------------------------------------------------------------------------------------
def inflate(points, h=.35, m=None, res=150, holes=(), back=1.0, power=.5, name="puff", **k):
    """A 2D outline (x, z) blown up like a cushion: height from Poisson's equation, so it swells evenly."""
    import numpy as np
    from PIL import Image, ImageDraw
    P = np.array(points, float)
    lo, hi = P.min(0), P.max(0)
    step = (hi - lo).max() / res
    pad = 3
    nx, nz = int((hi[0] - lo[0]) / step) + 2 * pad + 1, int((hi[1] - lo[1]) / step) + 2 * pad + 1
    SS = 4
    im = Image.new("L", (nx * SS, nz * SS), 0)
    dr = ImageDraw.Draw(im)
    px = lambda Q: [(((x - lo[0]) / step + pad) * SS, ((z - lo[1]) / step + pad) * SS) for x, z in Q]
    dr.polygon(px(points), fill=255)
    for hh in holes:
        dr.polygon(px(hh), fill=0)
    mask = np.array(im)[::SS, ::SS] > 127                      # [iz, ix]
    u = np.zeros(mask.shape)
    # over-relaxed red-black sweeps
    zi, xi = np.indices(mask.shape)
    red = ((zi + xi) % 2 == 0) & mask
    blk = ((zi + xi) % 2 == 1) & mask
    w = 2 / (1 + math.sin(math.pi / max(mask.shape)))
    for _ in range(int(2.2 * max(mask.shape))):
        for sel in (red, blk):
            nb = np.zeros_like(u)
            nb[1:-1, 1:-1] = (u[:-2, 1:-1] + u[2:, 1:-1] + u[1:-1, :-2] + u[1:-1, 2:] + 1) / 4
            u[sel] += w * (nb[sel] - u[sel])
    u = np.clip(u, 0, None)
    z = (u / u.max()) ** power * h
    segs = []
    for Q in (points, *holes):
        Q = np.array(Q, float)
        segs.append((Q, np.roll(Q, -1, 0)))
    A = np.concatenate([s[0] for s in segs])
    B = np.concatenate([s[1] for s in segs])
    verts, idx_f, idx_b = [], -np.ones(mask.shape, int), -np.ones(mask.shape, int)
    near = np.zeros_like(mask)
    for dz in (-1, 0, 1):
        for dx in (-1, 0, 1):
            near |= np.roll(np.roll(mask, dz, 0), dx, 1)
    rim = near & ~mask
    for iz, ix in zip(*np.nonzero(near)):
        x, y = lo[0] + (ix - pad) * step, lo[1] + (iz - pad) * step
        if rim[iz, ix]:
            p = np.array([x, y])
            ab = B - A
            t = np.clip(((p - A) * ab).sum(1) / np.maximum((ab ** 2).sum(1), 1e-12), 0, 1)
            q = A + ab * t[:, None]
            d = ((q - p) ** 2).sum(1)
            x, y = q[d.argmin()]
            idx_f[iz, ix] = idx_b[iz, ix] = len(verts)
            verts.append((x, 0, y))
        else:
            idx_f[iz, ix] = len(verts)
            verts.append((x, -z[iz, ix], y))
            idx_b[iz, ix] = len(verts)
            verts.append((x, z[iz, ix] * back, y))
    faces = []
    for iz in range(mask.shape[0] - 1):
        for ix in range(mask.shape[1] - 1):
            c = [(iz, ix), (iz, ix + 1), (iz + 1, ix + 1), (iz + 1, ix)]
            if not any(mask[p] for p in c) or any(idx_f[p] < 0 for p in c):
                continue
            faces.append([int(idx_f[p]) for p in c])
            faces.append([int(idx_b[p]) for p in reversed(c)])
    o = mesh(name, verts, faces, m, **k)
    wd = o.modifiers.new("weld", "WELD")
    wd.merge_threshold = step * .2
    s = o.modifiers.new("smooth", "LAPLACIANSMOOTH")
    s.iterations = 2
    s.lambda_factor = .4
    return o


def rrect(w, h, r, n=10, cx=0, cz=0):
    out = []
    for qx, qz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + qx * (w / 2 - r) + r * math.cos(a), cz + qz * (h / 2 - r) + r * math.sin(a)))
    return out


def round_poly(pts, r=.08, n=6):
    """Round the corners of a polygon."""
    out = []
    N = len(pts)
    for i in range(N):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % N])
        a, b = (p0 - p1), (p2 - p1)
        rr = min(r, a.length * .45, b.length * .45)
        s, e = p1 + a.normalized() * rr, p1 + b.normalized() * rr
        for k in range(n + 1):
            t = k / n
            q = s * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + e * t * t
            out.append((q.x, q.y))
    return out


def circle_pts(r=1, n=64, cx=0, cz=0):
    return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def capsule(a, b, r, m=None):
    return curve([a, b], r=r, m=m, bez=False, bevel_res=10)


def strip(path, widths, m=None, thick=.012, normal=None, wrinkle=None, nw=14, sub=1):
    """A band of cloth along a 3D path. `normal(i, t)` is the direction across the band at each point;
    `wrinkle(t, v)` pushes the surface out, for gathers near a knot."""
    n = len(path)
    P = [Vector(p) for p in path]
    V, F = [], []
    for i, p in enumerate(P):
        t = i / (n - 1)
        tan = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized()
        across = Vector(normal(i, t)) if normal else Vector((0, 1, 0))
        across = (across - tan * across.dot(tan)).normalized()
        out = tan.cross(across)
        w = widths(t) if callable(widths) else widths
        for j in range(nw + 1):
            v = j / nw * 2 - 1
            off = wrinkle(t, v) if wrinkle else 0
            V.append(tuple(p + across * (v * w / 2) + out * off))
    for i in range(n - 1):
        for j in range(nw):
            a = i * (nw + 1) + j
            F.append((a, a + 1, a + nw + 2, a + nw + 1))
    o = mesh("strip", V, F, m)
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = thick
    s.offset = 0
    if sub:
        subdiv(o, sub)
    return o


def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(tuple(sum(c * q[k] for c, q in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), (p0, p1, p2, p3))) for k in range(3)))
    return out


def satin_bow(m, knot=None, w=.62, size=1.0, droop=1.0, fold=7, seed=1, tip=40, tails=True):
    """A hand-tied satin bow: two full loops gathered at the knot, and two tails cut at a slant."""
    objs = []
    rnd = __import__("random").Random(seed)
    for s in (-1, 1):
        # the band leaves the knot, swells out and comes back underneath
        path = (bez((0, .0, .05), (s * .5, 0, .66), (s * 1.5, 0, 1.06), (s * 1.66, 0, .36), 40)[:-1]
                + bez((s * 1.66, 0, .36), (s * 1.76, 0, -.16), (s * .8, 0, -.36), (0, 0, -.05), 40))
        ph = rnd.random() * 6

        def width(t, w=w):
            e = math.sin(math.pi * min(1, max(0, t))) ** .6
            return w * (.36 + 1.25 * e)

        def wr(t, v, ph=ph):
            g = (1 - math.sin(math.pi * t) ** .8)                  # deep gathers at the knot, soft at the outer curve
            return .085 * g * math.sin(v * fold + ph) + .03 * math.sin(v * 2.6 + t * 8 + ph) + .05 * (1 - v * v) * math.sin(math.pi * t)
        lp = strip(path, width, m, thick=.024, normal=lambda i, t, s=s: (.10 * s, 1, 0), wrinkle=wr, nw=34)
        objs.append(group([lp], rot=(tip, s * 4, s * -7), loc=(0, -.02, .02)))
        if not tails:
            continue
        tl = bez((0, .06, -.02), (s * .30, -.20, -.5 * droop), (s * .46, .16, -1.1 * droop), (s * 1.02, -.12, -1.8 * droop), 46)

        def tw(t):
            return w * (.34 + .74 * min(1, t * 1.7))

        def twr(t, v, ph=ph):
            g = max(0, 1 - t * 1.4) ** 1.2
            return .06 * g * math.sin(v * fold + ph) + .045 * math.sin(t * 7 + v * 1.5 + ph) * min(1, t * 2)
        tail = strip(tl, tw, m, thick=.022, normal=lambda i, t, s=s: (1, .55 * math.sin(3.2 * t + s), .1), wrinkle=twr, nw=20)
        me = tail.data
        nn = 21
        last = len(me.vertices) - nn
        for j in range(nn):
            v = j / (nn - 1) * 2 - 1
            for row, kk in ((0, 1.0), (1, .66), (2, .33)):
                me.vertices[last - row * nn + j].co.z += (1 - abs(v)) * .22 * kk
        objs.append(tail)
    V, F, nu, nv = [], [], 60, 22
    for i in range(nu):
        a = 2 * math.pi * i / nu
        for j in range(nv + 1):
            v = j / nv * 2 - 1
            r = .235 + .06 * (1 - v * v) + .016 * math.sin(v * 9 + 1.6 * math.sin(a)) + .01 * math.sin(v * 17 + a)
            V.append((r * 1.0 * math.cos(a), r * 1.15 * math.sin(a) - .04, v * .27 + .01))
    for i in range(nu):
        for j in range(nv):
            a, b = i * (nv + 1) + j, ((i + 1) % nu) * (nv + 1) + j
            F.append((a, b, b + 1, a + 1))
    kn = mesh("knot", V, F, knot or m)
    sm = kn.modifiers.new("solid", "SOLIDIFY")
    sm.thickness = .03
    subdiv(kn, 1)
    objs.append(kn)
    return objs


def satin(color, rough=.34, aniso=.55, sheen=.35, tint=None):
    m = mat("satin", color, rough=rough, sheen=sheen, sheen_tint=tint or "#FFFFFF", aniso=aniso, spec=.75, coat=.25, coat_rough=.28)
    return m


# --- numbers, fur, beads, threads --------------------------------------------------------------------------
import numpy as np


def arrays(o):
    """World-space vertices, triangles and vertex normals of an object with its modifiers applied."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    V = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    T = np.empty(len(me.loop_triangles) * 3, int)
    me.loop_triangles.foreach_get("vertices", T)
    T = T.reshape(-1, 3)
    M = np.array(o.matrix_world)
    V = V @ M[:3, :3].T + M[:3, 3]
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, T[:, k], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    ev.to_mesh_clear()
    return V, T, N


def on_surface(o, n, rng):
    V, T, N = arrays(o)
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
    idx = rng.choice(len(T), n, p=ar / ar.sum())
    u, v = rng.random(n), rng.random(n)
    f = u + v > 1
    u[f], v[f] = 1 - u[f], 1 - v[f]
    w = 1 - u - v
    P = a[idx] * w[:, None] + b[idx] * u[:, None] + c[idx] * v[:, None]
    Nn = N[T[idx, 0]] * w[:, None] + N[T[idx, 1]] * u[:, None] + N[T[idx, 2]] * v[:, None]
    return P, Nn / np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-9)


def noise3(P, scale=1.0, seed=0, octaves=3):
    """Smooth value noise in 3D, about -1..1."""
    out = np.zeros(len(P))
    amp, tot = 1.0, 0
    for o in range(octaves):
        Q = P * scale * 2 ** o + 17.31 * (o + 1) + seed * 3.7
        I = np.floor(Q).astype(np.int64)
        F = Q - I
        F = F * F * (3 - 2 * F)

        def h(i, j, k):
            n = (i * 374761393 + j * 668265263 + k * 2147483647 + (seed + o) * 1274126177) & 0xFFFFFFFF
            n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
            return ((n ^ (n >> 16)) & 0xFFFF) / 32767.5 - 1
        i, j, k = I.T
        x, y, z = F.T
        c = 0
        for di in (0, 1):
            for dj in (0, 1):
                for dk in (0, 1):
                    c = c + h(i + di, j + dj, k + dk) * (x if di else 1 - x) * (y if dj else 1 - y) * (z if dk else 1 - z)
        out += amp * c
        tot += amp
        amp *= .5
    return out / tot * 1.6


def hairs(P, R, C=None, m=None, name="fur"):
    """Curves straight from arrays: P [n, k, 3] points, R [n, k] radii, C [n, 3] linear colours."""
    n, k = P.shape[:2]
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel())
    (cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", R.astype(np.float32).ravel())
    if C is not None:
        a = cu.attributes.new("Col", "FLOAT_COLOR", "CURVE")
        a.data.foreach_set("color", np.concatenate([C, np.ones((n, 1))], 1).astype(np.float32).ravel())
    o = link(bpy.data.objects.new(name, cu))
    if m:
        cu.materials.append(m)
    return o


def hair_mat(rough=.55, spec=.35, sheen=.4, color="#FFFFFF", attr=True, coat=0.0, var=.12):
    m = mat("hair", color, rough=rough, spec=spec, sheen=sheen, coat=coat, coat_rough=.3)
    if attr:
        nt = m.node_tree
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Col"
        nt.links.new(a.outputs["Color"], bsdf(m).inputs["Base Color"])
    return m


def lin(h):
    return np.array(srgb(h)[:3])


def fur(o, n, length, color, m=None, comb=(0, 0, -1), lay=.6, curl=.25, clump=.35, radius=.004, k=5, seed=1, frizz=.15, lvar=.4):
    """Fur on an object. `color` is a hex or a function(points) -> [n,3]; `comb` is the way it lies."""
    rng = np.random.default_rng(seed)
    P, N = on_surface(o, n, rng)
    comb = np.array(comb, float)
    D = N + lay * (comb - N * (N @ comb)[:, None])
    D += curl * np.stack([noise3(P, 7, seed + s, 2) for s in range(3)], 1)
    D += frizz * rng.normal(size=D.shape)
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    L = length * (1 - lvar * rng.random(n))
    if clump:                                                    # tufts: each hair leans to the nearest tuft's tip
        from scipy.spatial import cKDTree
        ci = rng.choice(n, max(8, n // 42), replace=False)
        near = ci[cKDTree(P[ci]).query(P, workers=2)[1]]
    pts = np.zeros((n, k, 3))
    bend = np.stack([noise3(P, 12, seed + 9 + s, 1) for s in range(3)], 1) * length * curl
    for j in range(k):
        t = j / (k - 1)
        q = P + D * (L * t)[:, None] + bend * t * t + comb * (length * lay * .45 * t * t)
        pts[:, j] = q
    if clump:
        tip = pts[near]
        for j in range(1, k):
            t = j / (k - 1)
            w = clump * t ** 1.3
            pts[:, j] = pts[:, j] * (1 - w) + (tip[:, j]) * w
    R = radius * (1 - .82 * np.linspace(0, 1, k) ** 1.6)[None, :] * (.75 + .5 * rng.random(n))[:, None]
    C = np.tile(lin(color), (n, 1)) if isinstance(color, str) else color(P)
    C = np.clip(C * (1 + .16 * rng.normal(size=(n, 1))), 0, 1)
    return hairs(pts, R, C, m or hair_mat())


def merged(base, xf, m=None, name="many", smooth_=True):
    """Many copies of a small mesh as one object. base = (verts, faces quads/tris); xf = [n, 3, 4]."""
    bv, bf = np.array(base[0], float), np.array(base[1], int)
    n = len(xf)
    V = np.einsum("nij,vj->nvi", xf[:, :, :3], bv) + xf[:, None, :, 3]
    F = (bf[None] + (np.arange(n) * len(bv))[:, None, None]).reshape(-1, bf.shape[1])
    me = bpy.data.meshes.new(name)
    V = V.reshape(-1, 3)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.ravel())
    k = bf.shape[1]
    me.loops.add(len(F) * k)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F)) * k)
    me.polygons.foreach_set("use_smooth", np.full(len(F), smooth_))
    me.update(calc_edges=True)
    me.validate()
    o = link(bpy.data.objects.new(name, me))
    if m:
        me.materials.append(m)
    return o


def torus_arrays(R=.5, r=.28, seg=16, sides=10):
    V, F = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(sides):
            b = 2 * math.pi * j / sides
            V.append(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * 1.25 * math.sin(b)))
    for i in range(seg):
        for j in range(sides):
            F.append((i * sides + j, ((i + 1) % seg) * sides + j, ((i + 1) % seg) * sides + (j + 1) % sides, i * sides + (j + 1) % sides))
    return V, F


def frame(loc, zdir, xdir, s=1.0):
    """3x4 transform with local z along zdir."""
    z = np.array(zdir, float)
    z /= np.linalg.norm(z)
    x = np.array(xdir, float)
    x = x - z * (x @ z)
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    s = np.array(s if hasattr(s, "__len__") else (s, s, s), float)
    return np.concatenate([np.stack([x * s[0], y * s[1], z * s[2]], 1), np.array(loc, float)[:, None]], 1)


def thin_glass(tint="#FFFFFF", rough=.02, edge=1.0, body=.06, name="thin"):
    """Clear glass for a see-through render: you see what is behind it, with reflections and darker rims."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = srgb(tint)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = rough
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = .32
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = body
    mr.inputs["To Max"].default_value = edge
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def glyph(ch, font, size=1.0, res=10):
    """A character's outline as polygons: (outer points, [holes]) lists, from a font file."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = ch
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.resolution_u = res
    o = link(bpy.data.objects.new("t", cu))
    active(o)
    bpy.ops.object.convert(target="CURVE")
    o = bpy.context.object
    polys = []
    for sp in o.data.splines:
        pts = []
        if sp.type == "BEZIER":
            bp = sp.bezier_points
            N = len(bp)
            for i in range(N):
                a, b = bp[i], bp[(i + 1) % N]
                for t in range(res):
                    t /= res
                    q = a.co * (1 - t) ** 3 + 3 * a.handle_right * t * (1 - t) ** 2 + 3 * b.handle_left * t * t * (1 - t) + b.co * t ** 3
                    pts.append((q.x, q.y))
        else:
            pts = [(p.co.x, p.co.y) for p in sp.points]
        out = [pts[0]]
        for p in pts[1:]:
            if math.dist(p, out[-1]) > 1e-4:
                out.append(p)
        polys.append(out)
    bpy.data.objects.remove(o)

    def ar(p):
        return .5 * sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
    polys.sort(key=lambda p: -abs(ar(p)))
    outer = [polys[0]] if polys else []
    s0 = ar(polys[0]) > 0
    holes = []
    for p in polys[1:]:
        (outer if (ar(p) > 0) == s0 else holes).append(p)
    return outer, holes


def neutral(size, samples=48, **k):
    sc = reset(size, samples=samples, view="Khronos PBR Neutral", look="None", **k)
    sc.cycles.film_transparent_glass = k.get("glass_alpha", False) if False else False
    return sc
