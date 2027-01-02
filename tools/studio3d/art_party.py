"""Art for Festive, Matcha, Ribbon, Cheers, Reveal, Teddy and Glitter: one function per picture."""
from base import *
from icons import lily, petal, disco_ball


# --- FESTIVE ----------------------------------------------------------------------------------------------
def cap(M, z=1.0, r=.2):
    return [lathe([(0, z + .2), (r * .8, z + .2), (r, z + .17), (r * 1.02, z - .03), (r * 1.12, z - .07), (0, z - .07)], M, seg=40), torus(r * .5, r * .14, M, rot=(90, 0, 0), loc=(0, 0, z + .28))]


def ball_ribbed(m, n=14, amp=.055, r=1.0):
    V, F, S, R = [], [], n * 12, 72
    for i in range(R + 1):
        a = math.pi * i / R
        for s in range(S):
            b = 2 * math.pi * s / S
            rr = r * (1 - amp * math.sin(a) ** .6 * (1 - abs(math.sin(n * b / 2)) ** .7))
            V.append((rr * math.sin(a) * math.cos(b), rr * math.sin(a) * math.sin(b), rr * math.cos(a)))
    for i in range(R):
        for s in range(S):
            F.append((i * S + s, (i + 1) * S + s, (i + 1) * S + (s + 1) % S, i * S + (s + 1) % S))
    return mesh("ribbed", V, F, m)


@hero("bauble1", (560, 680))
def bauble1(p):
    light()
    M = metal(p)
    o = [sphere(1, mat("lac", p["a"], rough=.12, coat=1, coat_rough=.01, metal=.35), seg=128, rings=64)] + cap(M)
    for k in range(18):                                                    # a belt of little gold studs
        a = 2 * math.pi * k / 18
        for z, rr in ((-.16, .04), (.16, .04), (0, .055)):
            R = math.sqrt(1 - z * z)
            o.append(sphere(rr, M, seg=16, rings=10, loc=(R * math.cos(a + z * .8), R * math.sin(a + z * .8), z)))
    for z in (-.27, .27):
        o.append(torus(math.sqrt(1 - z * z), .018, M, loc=(0, 0, z)))
    group(o, rot=(8, 6, 10))
    camera((0, -8, .9), (0, 0, .16), lens=92)


@hero("bauble2", (560, 680))
def bauble2(p):
    light()
    M = metal(p)
    group([ball_ribbed(metal(p, .1), 16)] + cap(M), rot=(8, -6, 0))
    camera((0, -8, .9), (0, 0, .16), lens=92)


@hero("bauble3", (560, 680))
def bauble3(p):
    light()
    M = metal(p)
    s = sphere(1, stripe_mat(p["w"], p["a"], 9, .42, rough=.16), seg=128, rings=64)
    group([s] + cap(M), rot=(12, -14, 0))
    camera((0, -8, .9), (0, 0, .16), lens=92)


@hero("bauble4", (560, 680), 260)
def bauble4(p):
    """Clear glass with gold stars and pearls inside."""
    light()
    M = metal(p)
    o = [sphere(1, thin_glass(body=.05), seg=128, rings=64)] + cap(M)
    rng = np.random.default_rng(3)
    for k in range(34):
        q = rng.normal(size=3)
        q = q / np.linalg.norm(q) * rng.random() ** .33 * .82
        q[2] = -abs(q[2]) * .8 - .02 if k < 26 else q[2] * .5
        if k % 3:
            o.append(sphere(.05 + .06 * rng.random(), pearl("#FFF8EE") if k % 3 == 1 else mat("red", p["a"], rough=.15, coat=1), seg=24, rings=14, loc=tuple(q)))
        else:
            o.append(outline(star_pts(5, .15, .07), depth=.05, bevel=.02, m=M, loc=tuple(q), rot=tuple(rng.random(3) * 360)))
    group(o, rot=(8, 8, 0))
    camera((0, -8, .9), (0, 0, .16), lens=92)


def cane_path(h=2.3, R=.42, n=140):
    pts = [(0, 0, -h / 2 + h * i / 90) for i in range(91)]
    for i in range(1, n - 90):
        a = math.pi * 1.08 * i / (n - 91)
        pts.append((R - R * math.cos(a), 0, h / 2 + R * math.sin(a)))
    return pts


@hero("canes", (760, 900))
def canes(p):
    light()
    m = stripe_mat(p["w"], p["a"], 7, uv=True, duty=.5)
    a = group([tube(cane_path(), .15, m)], rot=(0, -20, 0), loc=(-.28, -.16, -.1))
    b = group([tube(cane_path(), .15, m)], rot=(0, 20, 180), loc=(.28, .16, -.1))
    mb = satin(p["a"] if p["pal"] != "evergreen" else "#C8102E")
    bw = satin_bow(satin(p["b"]), w=.5, size=1)
    group(bw, loc=(0, -.42, -.32), scale=.74, rot=(6, 0, 0))
    camera((0, -9, .6), (0, 0, .12), lens=86)


def pine(path, length=.34, n=2400, seed=1, frost=.0, spread=1.0, subs=6):
    """A fir branch: needles all round a stem and its side shoots."""
    rng = np.random.default_rng(seed)
    main = spline(path, 90)
    stems = [main]
    for k in range(subs):
        i = int(14 + 62 * k / subs)
        t = main[min(i + 2, 90)] - main[i - 2]
        t /= np.linalg.norm(t)
        side = np.cross(t, [0, 1, 0]) * (1 if k % 2 else -1)
        L = np.linalg.norm(main[-1] - main[0]) * (.42 - .05 * k)
        d = t * .8 + side * .75 * spread + np.array([0, -.18 + .36 * rng.random(), 0])
        q = main[i]
        stems.append(spline([q, q + d * L * .5, q + d * L + np.array([0, 0, -.1 * L])], 50))
    pts, cols = [], []
    for s in stems:
        ln = np.linalg.norm(s[-1] - s[0])
        nn = int(n * ln / 3)
        u = rng.random(nn) * (len(s) - 2)
        i = u.astype(int)
        base = s[i] + (s[i + 1] - s[i]) * (u - i)[:, None]
        tan = s[i + 1] - s[i]
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        r = rng.normal(size=(nn, 3))
        r -= tan * (r * tan).sum(1, keepdims=True)
        r /= np.linalg.norm(r, axis=1, keepdims=True)
        d = tan * .75 + r * .8
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        L = length * (.7 + .4 * rng.random(nn)) * (1 - .25 * (u / len(s)))
        tt = np.linspace(0, 1, 4)
        pts.append(base[:, None] + d[:, None] * (L[:, None] * tt)[:, :, None] + tan[:, None] * (.1 * L[:, None] * tt ** 2)[:, :, None])
        g = rng.random(nn)[:, None]
        c = lin("#1E4A2C") * (1 - g) + lin("#4E8A4C") * g
        f = (rng.random(nn) < frost)[:, None]
        cols.append(np.where(f, lin("#EAF4F6"), c))
        tube(s, .022, mat("bark", "#6B4A30", rough=.7), sides=10, taper=lambda t: 1.2 - .7 * t)
    A = np.concatenate(pts)
    hairs(A, np.tile(np.array([.011, .012, .009, .003]), (len(A), 1)), np.concatenate(cols), hair_mat(rough=.4, spec=.5, sheen=.1))


@hero("pine", (1300, 760), 40)
def pine_(p):
    light()
    fr = .6 if p["pal"] == "frost" else .05
    pine([(-3.2, 0, .9), (-1.6, -.1, .35), (.2, 0, .05), (2.3, 0, -.5)], seed=3, frost=fr, n=5200)
    pine([(-3.3, .3, .2), (-2.0, .3, -.45), (-.6, .2, -1.1)], seed=8, frost=fr, n=5200, subs=5)
    pine([(-3.2, .5, 1.5), (-1.8, .5, 1.5), (-.1, .4, 1.25)], seed=12, frost=fr, n=5200, subs=5)
    red = mat("berry", p["a"] if p["pal"] != "frost" else "#C9DCEC", rough=.12, coat=1)
    M = metal(p)
    rng = np.random.default_rng(2)
    for c, q in (((-1.9, -.5, .5), 7), ((-.3, -.45, .15), 5), ((-1.3, -.45, -.55), 5)):
        for _ in range(q):
            sphere(.11 + .03 * rng.random(), red, seg=32, rings=18, loc=tuple(np.array(c) + rng.normal(size=3) * (.2, .1, .17)))
    for loc, s in (((-2.5, -.55, -.1), .3), ((.75, -.5, -.15), .2)):
        sphere(s, M, loc=loc)
    camera((0, -10, .5), (-.35, 0, .1), lens=60)


@hero("gift", (900, 900))
def gift(p):
    light()
    A = mat("wrap", p["a"], rough=.34, coat=.6, coat_rough=.12)
    W = mat("wrap2", p["w"], rough=.4, coat=.5, coat_rough=.15)
    M = metal(p, .2)
    o = [box(1.9, 1.9, 1.35, A, bevel=.05), box(2.04, 2.04, .4, A, bevel=.05, loc=(0, 0, .78)),
         box(.36, 1.92, 1.36, M, bevel=.01), box(1.92, .36, 1.36, M, bevel=.01), box(.36, 2.06, .41, M, bevel=.01, loc=(0, 0, .782)), box(2.06, .36, .41, M, bevel=.01, loc=(0, 0, .782))]
    b = group(satin_bow(satin({"gold": "#E9B857", "silver": "#DDE5EE", "rose": "#F0B7A2"}[p["metal"]], rough=.26), w=.56, droop=.5), loc=(0, -.1, 1.15), scale=.78, rot=(-18, 0, 4))
    g1 = group(o + [b], rot=(0, 0, 28), loc=(-.2, .2, .0))
    o2 = [box(1.1, 1.1, .9, W, bevel=.04), box(.2, 1.12, .91, mat("g", p["b"], rough=.35, coat=.5), bevel=.01), box(1.12, .2, .91, mat("g", p["b"], rough=.35, coat=.5), bevel=.01)]
    b2 = group(satin_bow(satin(p["b"]), w=.5, droop=.35), loc=(0, 0, .55), scale=.5, rot=(-20, 0, 0))
    group(o2 + [b2], rot=(0, 0, -18), loc=(1.5, -1.0, -.22))
    sphere(.34, metal(p, .08), loc=(-.95, -1.55, -.33))
    sphere(.24, mat("r", p["a"], rough=.1, coat=1, metal=.3), loc=(-.35, -1.75, -.43))
    camera((0, -9, 3.6), (.2, 0, .32), lens=72)


@hero("bow", (1000, 860))
def bow(p):
    light()
    c = p.get("satin") or p["a"]
    satin_bow(satin(c, rough=.3), w=.74, seed=2)
    camera((0, -9, .5), (0, 0, -.32), lens=78)


# --- MATCHA ---------------------------------------------------------------------------------------------------
def liquid_mat(stops, noise=.16, **k):
    m = mat("liq", stops[0][1], rough=.25, sss=.35, sss_scale=.15, coat=.3, **k)
    nt = m.node_tree
    N = nt.nodes.new
    tc, sp, nz, ad, ml, rp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeTexNoise"), N("ShaderNodeMath"), N("ShaderNodeMath"), N("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nz.inputs["Scale"].default_value = 2.6
    nz.inputs["Detail"].default_value = 4
    nz.inputs["Distortion"].default_value = 1.4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ml.operation = "MULTIPLY_ADD"
    ml.inputs[1].default_value = noise
    ml.inputs[2].default_value = -noise / 2
    nt.links.new(nz.outputs[0], ml.inputs[0])
    ad.operation = "ADD"
    nt.links.new(sp.outputs["Z"], ad.inputs[0])
    nt.links.new(ml.outputs[0], ad.inputs[1])
    nt.links.new(ad.outputs[0], rp.inputs["Fac"])
    cr = rp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position, cr.elements[0].color = stops[0][0], srgb(stops[0][1])
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], srgb(stops[-1][1])
    for q, c in stops[1:-1]:
        e = cr.elements.new(q)
        e.color = srgb(c)
    nt.links.new(rp.outputs["Color"], bsdf(m).inputs["Base Color"])
    return m


@hero("latte", (760, 1160), 200)
def latte(p):
    light()
    H = 2.6
    r = lambda z: .62 + .16 * (z / H)
    glass_m = thin_glass(body=.045, edge=.9)
    wall = [(0, 0), (r(0) - .05, 0), (r(0), .05)] + [(r(z), z) for z in np.linspace(.1, H, 24)] + [(r(H) - .03, H + .02)] + [(r(z) - .055, z) for z in np.linspace(H, .24, 24)] + [(0, .2)]
    o = [lathe(wall, glass_m, seg=128)]
    top = 2.16
    pink = {"matcha-pink": "#F7A3B8", "strawberry": "#EE6178", "butter": "#F6CF6A"}[p["pal"]]
    lm = liquid_mat([(.14, pink), (.32, pink), (.46, "#FFF8F2"), (.60, "#FFFBF5"), (.74, "#B4CC62"), (1.0, "#86AC3A")], .34)
    liq = lathe([(0, .25)] + [(r(z) - .06, z) for z in np.linspace(.25, top, 40)] + [(0, top)], lm, seg=128)
    liq.data.transform(Matrix.Scale(1 / top, 4, (0, 0, 1)))                      # 0..1 in object space for the ramp
    liq.scale = (1, 1, top)
    o.append(liq)
    ice = mat("ice", "#FFFFFF", rough=.06, trans=.35, ior=1.2, coat=1, sss=.6, sss_scale=.4, emit="#F2FFF0", emit_strength=.12)
    rng = np.random.default_rng(5)
    for q in ((-.3, -.28, 2.2), (.28, -.3, 2.16), (.02, .26, 2.24), (.36, .2, 2.12), (-.36, .22, 2.14)):
        o.append(box(.42, .42, .42, ice, bevel=.09, loc=q, rot=tuple(rng.random(3) * 70 - 35)))
    o.append(tube(spline([(.16, .05, .5), (.3, .1, 1.9), (.48, .16, 3.55)], 60), .068, stripe_mat("#FFFFFF", p["a"], 9, uv=True), sides=24))
    o.append(cyl(.62, .05, thin_glass(body=.3), loc=(0, 0, .03)))
    for _ in range(46):                                                       # cool drops on the glass
        a, z = rng.random() * 2 * math.pi, .3 + 2.0 * rng.random()
        o.append(sphere(.012 + .02 * rng.random(), thin_glass(body=.25), seg=14, rings=8, loc=((r(z) + .004) * math.cos(a), (r(z) + .004) * math.sin(a), z), scale=(1, 1, 1.25)))
    group(o, loc=(0, 0, -1.5), rot=(0, 4, 0))
    camera((0, -9.5, 1.5), (.05, 0, .18), lens=86)


@hero("pball", (820, 820))
def pball(p):
    light()
    V, F, R, S = [], [], 180, 160
    for i in range(R + 1):
        a = math.pi * i / R
        rr = 1 + .0035 * math.cos(a * 40) * math.sin(a) ** 2
        for s in range(S):
            b = 2 * math.pi * s / S
            V.append((rr * math.sin(a) * math.cos(b), rr * math.sin(a) * math.sin(b), rr * math.cos(a)))
    for i in range(R):
        for s in range(S):
            F.append((i * S + s, (i + 1) * S + s, (i + 1) * S + (s + 1) % S, i * S + (s + 1) % S))
    b = mesh("ball", V, F, mat("rub", p["a"], rough=.3, coat=.7, coat_rough=.12, sss=.25, sss_scale=.3))
    group([b], rot=(24, 20, 0))
    camera((0, -8, .6), (0, 0, 0), lens=98)


@hero("whisk", (560, 720))
def whisk(p):
    light("warm")
    rng = np.random.default_rng(1)
    bam = mat("bam", "#E5C88E", rough=.45, coat=.35, coat_rough=.25)
    bump(bam, 30, .15, .01)
    o = [lathe([(0, 1.5), (.25, 1.5), (.28, 1.46), (.27, .62), (.29, .58), (.3, .3), (.33, .12), (0, .12)], bam, seg=72), torus(.285, .018, bam, loc=(0, 0, 1.0))]
    for k in range(3):
        o.append(torus(.325 + .004 * k, .016, mat("thr", p["a"], rough=.6), loc=(0, 0, .14 - .034 * k)))
    n = 110
    pts = []
    for ring, (R0, out, tip) in enumerate(((.33, .62, .40), (.22, .34, .12))):
        for k in range(n if ring == 0 else 70):
            a = 2 * math.pi * k / (n if ring == 0 else 70) + rng.normal() * .012
            prof = [(R0, .1), (R0 + .1 * (1 - ring), -.25), (out, -.75), (out + .04, -1.05), (tip + .1, -1.3), (tip, -1.28)]
            pts.append(spline([(r_ * math.cos(a), r_ * math.sin(a), z + rng.normal() * .008) for r_, z in prof], 17))
    A = np.array(pts)
    R_ = np.tile(np.linspace(.019, .008, 18), (len(A), 1))
    c = lin("#EBD09A") * (1 + .1 * rng.normal(size=(len(A), 1)))
    h = hairs(A, R_, np.clip(c, 0, 1), hair_mat(rough=.4, sheen=.1))
    group(o + [h], rot=(-14, 22, 0), loc=(0, 0, -.1))
    camera((0, -8, 1.0), (0, 0, .02), lens=86)


@hero("berry", (620, 680))
def berry(p):
    light()
    red = mat("red", "#E2263D" if p["pal"] != "butter" else "#E8433A", rough=.16, coat=1, coat_rough=.03, sss=.3, sss_scale=.12)
    prof = [(0, -1.1), (.16, -1.06), (.42, -.78), (.66, -.34), (.8, .1), (.78, .42), (.58, .66), (.28, .72), (0, .68)]
    sm = spline([(r_, 0, z) for r_, z in prof], 90)
    b = lathe([(max(q[0], 0), q[2]) for q in sm], red, seg=160)
    V, T, N = arrays(b)
    tree = None
    seeds = []
    g = (1 + 5 ** .5) / 2
    me = b.data
    n = 130
    dent = []
    for k in range(n):
        z = -1.0 + 1.55 * (k + .5) / n
        a = 2 * math.pi * k / g
        r_ = np.interp(z, sm[:, 2][: np.argmax(sm[:, 2]) + 1], sm[:, 0][: np.argmax(sm[:, 2]) + 1])
        dent.append((r_ * math.cos(a), r_ * math.sin(a), z))
    D = np.array(dent)
    for v in me.vertices:
        q = np.array(v.co)
        d = np.linalg.norm(D - q, axis=1).min()
        nrm = np.array(v.normal)
        v.co = Vector(q - nrm * .045 * math.exp(-(d / .062) ** 2))
    sd = mat("seed", "#F6D774", rough=.35, coat=.6)
    o = [b]
    for q in D:
        nrm = np.array([q[0], q[1], .25 * q[2]])
        nrm /= np.linalg.norm(nrm)
        o.append(sphere(.03, sd, seg=12, rings=8, loc=tuple(q - nrm * .032), scale=(.8, .8, 1.5)))
    gr = mat("leaf", "#7FA23F", rough=.4, coat=.4, sss=.2)
    for k in range(9):
        L = petal(.62, .16, .55, gr)
        L.rotation_euler = (0, math.radians(18), math.radians(40 * k + 8 * (k % 2)))
        L.location = (0, 0, .7)
        o.append(L)
    o.append(tube(spline([(0, 0, .68), (.05, 0, 1.0), (.2, 0, 1.24)], 20), .04, gr, sides=14))
    group(o, rot=(16, 18, 0), loc=(0, 0, .02))
    camera((0, -8, .9), (0, 0, .03), lens=94)


@hero("bubble", (420, 420), 320)
def bubble(p):
    light()
    m = bpy.data.materials.new("soap")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, mix, tr, gl, lw, rp, mr = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeLayerWeight"), N("ShaderNodeValToRGB"), N("ShaderNodeMapRange")
    gl.inputs["Roughness"].default_value = .02
    lw.inputs["Blend"].default_value = .5
    cr = rp.color_ramp
    for q, c in ((.25, "#B8E8FF"), (.42, "#FFC7E4"), (.58, "#FFF0B8"), (.74, "#BFF2D8")):
        e = cr.elements.new(q)
        e.color = srgb(c)
    cr.elements[0].color = srgb("#FFFFFF")
    cr.elements[-1].color = srgb("#E7C9FF")
    nt.links.new(lw.outputs["Facing"], rp.inputs[0])
    nt.links.new(rp.outputs[0], gl.inputs["Color"])
    mr.inputs["From Min"].default_value = .1
    mr.inputs["To Min"].default_value = .05
    mr.inputs["To Max"].default_value = .8
    nt.links.new(lw.outputs["Facing"], mr.inputs["Value"])
    nt.links.new(mr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    sphere(1, m, seg=128, rings=64)
    camera((0, -8, .4), (0, 0, 0), lens=100)


# --- RIBBON -----------------------------------------------------------------------------------------------------
def sweep(path, width, m, twist=0.0, phase=0.0, n=260, wr=.02, thick=.016, base=(0, 1, 0)):
    S = spline(path, n)
    T = np.gradient(S, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.array(base, float)
    nr = []
    for i in range(n + 1):
        U = U - T[i] * (U @ T[i])
        U /= np.linalg.norm(U)
        W = np.cross(T[i], U)
        a = phase + twist * i / n
        nr.append(U * math.cos(a) + W * math.sin(a))
    w = width if callable(width) else (lambda t: width)
    return strip([tuple(q) for q in S], w, m, thick=thick, normal=lambda i, t: tuple(nr[i]),
                 wrinkle=lambda t, v: wr * math.sin(v * 2.2 + t * 26) + wr * .6 * math.sin(v * 4.1 - t * 15), nw=18)


@hero("wave", (1900, 760), 44)
def wave(p):
    light()
    m = satin(p["satin"], rough=.3)
    sweep([(-7.5, .4, .7), (-4.6, -.5, -.5), (-2.3, .2, .65), (-.1, -.6, .2), (2.1, .3, -.75), (4.4, -.4, .1), (7.6, .2, 1.0)], 1.35, m, twist=2 * math.pi * .9, phase=.5, wr=.03)
    camera((0, -12, .6), (0, 0, 0), lens=42)


@hero("curl", (620, 1200), 44)
def curl_(p):
    """A falling tail of ribbon, curling."""
    light()
    m = satin(p["satin"], rough=.3)
    pts = []
    for i in range(26):
        t = i / 25
        a = t * 2 * math.pi * 2.1
        R = .2 + .34 * t
        pts.append((R * math.cos(a) * 1.0, R * math.sin(a), 2.3 - 4.6 * t))
    sweep(pts, .62, m, twist=0, phase=0, wr=.012, base=(0, 0, 1), n=300)
    camera((0, -11, .2), (0, 0, 0), lens=80)


@hero("pearls", (1000, 560))
def pearls(p):
    light()
    m = pearl("#FFF7EE")
    S = spline([(-2.9, .2, .9), (-2.2, 0, -.1), (-1.0, -.2, -.72), (.3, 0, -.5), (1.3, .25, .0), (2.2, .1, .1), (2.9, 0, .8)], 800)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    d = 0
    while d < L[-1]:
        q = S[np.searchsorted(L, d)]
        sphere(.17, m, seg=40, rings=22, loc=tuple(q))
        d += .345
    for q, r_ in (((-1.5, -.5, .42), .26), ((.7, -.6, -.62), .34), ((1.75, -.4, -.72), .18), ((-2.3, -.4, -.8), .2)):
        sphere(r_, m, loc=q)
    camera((0, -10, .9), (0, 0, 0), lens=64)


@hero("pearl", (300, 300))
def pearl_(p):
    light()
    sphere(1, pearl("#FFF7EE"), seg=96, rings=48)
    camera((0, -8, .9), (0, 0, 0), lens=100)


# --- CHEERS -----------------------------------------------------------------------------------------------------------
def coupe_big(p, M, fizz=60, seed=1, lean=0):
    gl_ = thin_glass(body=.05, edge=.95)
    bowl = [(.05, 0), (.22, .03), (.48, .13), (.72, .32), (.82, .54), (.83, .66), (.815, .66), (.795, .54), (.70, .345), (.46, .165), (.2, .065), (0, .05)]
    bs = spline([(a, 0, z) for a, z in bowl], 110)
    stem = [(0, -1.5), (.55, -1.5), (.58, -1.47), (.40, -1.42), (.1, -1.34), (.055, -1.1), (.05, -.6), (.055, -.25), (.085, -.08), (.05, .0), (0, 0)]
    ss = spline([(a, 0, z) for a, z in stem], 110)
    o = [lathe([(max(0, q[0]), q[2]) for q in bs], gl_, seg=128), lathe([(max(0, q[0]), q[2]) for q in ss], gl_, seg=96), torus(.822, .012, M, loc=(0, 0, .66))]
    liq = mat("champ", "#F8C65A", rough=.05, trans=.55, ior=1.12, coat=.6, emit="#F2B33A", emit_strength=.28, alpha=.86)
    ls = spline([(0, 0, .07), (.2, 0, .085), (.45, 0, .18), (.69, 0, .36), (.775, 0, .5)], 50)
    o.append(lathe([(max(0, q[0]), q[2]) for q in ls] + [(0, .5)], liq, seg=128))
    rng = np.random.default_rng(seed)
    bub = mat("bub", "#FFF3CF", rough=.1, coat=1, emit="#FFE9B0", emit_strength=.5)
    for _ in range(fizz):
        a, r_ = rng.random() * 6.283, .72 * rng.random() ** .5
        edge = rng.random() < .6
        if edge:
            r_ = .74 + .02 * rng.random()
        o.append(sphere(.010 + .018 * rng.random(), bub, seg=12, rings=8, loc=(r_ * math.cos(a), r_ * math.sin(a), .5 + .004)))
    return o


@hero("toast", (1100, 1040), 72)
def toast(p):
    light("dark", 1.1)
    M = metal(p)
    a = group(coupe_big(p, M, seed=1), rot=(6, 17, 0), loc=(-.98, 0, .1))
    b = group(coupe_big(p, M, seed=2), rot=(6, -17, 0), loc=(.98, .06, .1))
    rng = np.random.default_rng(4)
    sp = mat("drop", "#FFD77A", rough=.04, trans=.4, ior=1.2, coat=1, emit="#F2B33A", emit_strength=.35)
    for k in range(34):                                                       # a splash where they meet
        t = rng.random()
        x, z = rng.normal() * .34 * (1 + t), .98 + 1.0 * t * rng.random() + .1
        sphere(.018 + .05 * rng.random() ** 2, sp, seg=18, rings=12, loc=(x, -.15 + rng.normal() * .15, z), scale=(1, 1, 1 + .5 * rng.random()))
    camera((0, -9, 2.0), (0, 0, -.05), lens=74)


@hero("coupe", (620, 900), 64)
def coupe_one(p):
    light("dark", 1.1)
    group(coupe_big(p, metal(p), seed=3), rot=(4, 8, 0), loc=(0, 0, .35))
    camera((0, -9, 2.0), (0, 0, 0), lens=92)


@hero("bottle", (560, 1400), 56)
def bottle(p):
    light("dark", 1.1)
    g_ = mat("green", "#0C2A1C" if p["pal"] != "burgundy" else "#200A10", rough=.06, coat=1, coat_rough=.01, spec=.9)
    M = metal(p, .24)
    prof = [(0, -2.5), (.55, -2.5), (.66, -2.42), (.68, -2.2), (.68, -.5), (.64, -.08), (.5, .34), (.33, .72), (.235, 1.05), (.215, 1.7), (.0, 1.72)]
    s = spline([(a, 0, z) for a, z in prof], 200)
    o = [lathe([(max(0, q[0]), q[2]) for q in s], g_, seg=128)]
    foil = mat("foil", METALS[p["metal"]][0], rough=.26, metal=1)
    bump(foil, 9, .5, .05)
    fp = [(.36, .68), (.262, 1.04), (.245, 1.5), (.262, 1.62), (.262, 1.74), (.2, 1.98), (.0, 2.04)]
    fs = spline([(a, 0, z) for a, z in fp], 80)
    o.append(lathe([(max(0, q[0]), q[2]) for q in fs], foil, seg=128))
    o.append(torus(.262, .02, M, loc=(0, 0, 1.56)))
    lab = lathe([(.686, -1.95), (.69, -1.9), (.69, -.86), (.686, -.82)], mat("label", "#FBF3E2", rough=.5), seg=128)
    o += [lab, torus(.69, .008, M, loc=(0, 0, -1.88)), torus(.69, .008, M, loc=(0, 0, -.89)), torus(.69, .004, M, loc=(0, 0, -1.82)), torus(.69, .004, M, loc=(0, 0, -.95))]
    o.append(inflate(round_poly(star_pts(8, .25, .15), .02), h=.03, m=M, res=70, loc=(0, -.695, -1.3)))
    o.append(torus(.3, .008, M, rot=(90, 0, 0), loc=(0, -.68, -1.3)))
    group(o, rot=(0, 7, 0), loc=(0, 0, .22))
    camera((0, -13, 1.0), (0, 0, .05), lens=88)


@hero("cork", (260, 300))
def cork(p):
    light("warm")
    c = mat("cork", "#D9B583", rough=.8)
    bump(c, 16, .5, .04)
    o = [lathe([(0, -.9), (.36, -.9), (.4, -.84), (.4, .1), (.46, .2), (.62, .3), (.66, .5), (.6, .78), (.3, .92), (0, .94)], c, seg=72), torus(.56, .025, metal(p), loc=(0, 0, .28))]
    for k in range(4):
        a = math.radians(45 + 90 * k)
        o.append(curve([(.58 * math.cos(a), .58 * math.sin(a), .28), (.5 * math.cos(a), .5 * math.sin(a), .82), (0, 0, .98)], .02, metal(p)))
    group(o, rot=(0, 24, 0))
    camera((0, -8, 1.2), (0, 0, 0), lens=86)


# --- REVEAL and GLITTER ---------------------------------------------------------------------------------------------------
FONT = "fonts/Baloo2.ttf"


def foil_mat(color, rough=.06):
    m = mat("foil", color, rough=rough, metal=1)
    return m


def foil_glyph(ch, m, size=2.6, h=.44, font=FONT, crease=.03, res=210):
    outer, holes = glyph(ch, font, size)
    objs = []
    for k, poly in enumerate(outer):
        o = inflate(poly, h=h if k == 0 else h * .8, m=m, res=res if k == 0 else 90, holes=holes if k == 0 else (), power=.44)
        V = np.empty(len(o.data.vertices) * 3)
        o.data.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        # creases: short folds running in from the seam, as on a real foil balloon
        from scipy.spatial import cKDTree
        B, S_ = [], []
        off = 0
        for ring_ in (poly, *(holes if k == 0 else ())):
            R_ = np.array(list(ring_) + [ring_[0]], float)
            L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R_, axis=0), axis=1))])
            q = np.linspace(0, L_[-1], 1400, endpoint=False)
            B.append(np.stack([np.interp(q, L_, R_[:, 0]), np.interp(q, L_, R_[:, 1])], 1))
            turns = max(6, round(L_[-1] / (.155 * size / 3)))
            S_.append(off + q / L_[-1] * turns * 2 * math.pi / 1.9)
            off += 40
        B, S_ = np.concatenate(B), np.concatenate(S_)
        d, i = cKDTree(B).query(V[:, [0, 2]])
        s = S_[i]
        f = np.exp(-(d / (.10 * size / 2.6)) ** 2)
        k_ = crease * f * np.sin(s * 1.9) * (.75 + .25 * np.sin(s * .41 + 1))
        V[:, 1] *= (1 + k_ * 6)
        V[:, 1] += .012 * noise3(V, 2.4, 5, 2)
        o.data.vertices.foreach_set("co", V.ravel())
        o.data.update()
        objs.append(o)
    P2 = np.array(outer[0])
    c = (P2.min(0) + P2.max(0)) / 2
    for o in objs:
        o.location = (-c[0], 0, -c[1])
    return objs, (P2.max(0) - P2.min(0))


def foil_light(hi, lo, left="#FFFFFF", right="#DDE6FF", power=1.0):
    world(hi, lo, .95, mix_hex(hi, lo, .55))
    area((-3.4, -3.0, 3.6), size=2.2, power=420 * power, color=left)
    area((4.0, -1.6, 1.4), size=.8, size_y=4.5, power=300 * power, color=right)
    area((-4.2, .4, -.4), size=.5, size_y=4.5, power=150 * power, color=left)
    area((1.0, 3.8, 3.0), size=3.0, power=260 * power, color="#FFFFFF")
    area((0, -2.6, -3.4), size=3.0, power=90 * power, color=right)


def mix_hex(a, b, t):
    A, B = (np.array([int(x.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]) for x in (a, b))
    return "#" + "".join(f"{int(round(v)):02X}" for v in A + (B - A) * t)


@hero("qmark", (820, 1120), 56)
def qmark(p):
    """A chrome question mark lit pink from one side and blue from the other."""
    world("#FFFFFF", mix_hex(p["b"], "#1B1F3A", .35), .8, mix_hex(p["a"], p["b"], .5))
    area((-3.6, -2.6, 1.6), size=2.4, size_y=5, power=560, color=p["a"])
    area((3.6, -2.6, 1.2), size=2.4, size_y=5, power=560, color=p["b"])
    area((0, -3.4, 4.6), size=1.8, power=330)
    area((0, 4.0, 2.6), size=3.0, power=260)
    o, (w, hh) = foil_glyph("?", foil_mat("#F6F4FA", .07), size=4.0, h=.52, crease=.03)
    group(o, rot=(0, 0, -10))
    bpy.context.scene.cycles.glossy_bounces = 2
    camera((0, -12, .3), (0, 0, 0), lens=90)


def cluster(p, cols, seed=1, M=None):
    rng = np.random.default_rng(seed)
    spots = [(0, 0, .55, 1.0), (-.95, .25, .15, .86), (.98, .3, .1, .88), (-.5, .55, 1.45, .8), (.56, .6, 1.5, .84), (.0, -.55, -.55, .74), (-1.35, .7, 1.05, .66), (1.42, .8, 1.05, .68)]
    for k, (x, y, z, s) in enumerate(spots):
        balloon(latex(cols[k % len(cols)]), loc=(x, y, z), s=s, rot=(rng.normal() * 6, x * 9, 0))
        foot = Vector((x + math.sin(math.radians(x * 9)) * -1.15 * s, y, z - 1.15 * s))
        curve([tuple(foot), (x * .45 + .05, y * .5, -1.6), (x * .1, 0, -2.5), (0, 0, -3.1)], .010, M)


@hero("bunch_a", (860, 1180), 48)
def bunch_a(p):
    light()
    a = p["a"]
    cluster(p, [a, mix_hex(a, "#FFFFFF", .42), mix_hex(a, "#FFFFFF", .7), a, mix_hex(a, "#FFFFFF", .25), mix_hex(a, "#FFFFFF", .55)], 1, metal(p))
    camera((0, -13, .6), (0, 0, -.25), lens=82)


@hero("bunch_b", (860, 1180), 48)
def bunch_b(p):
    light()
    b = p["b"]
    cluster(p, [b, mix_hex(b, "#FFFFFF", .7), mix_hex(b, "#FFFFFF", .42), mix_hex(b, "#FFFFFF", .25), b, mix_hex(b, "#FFFFFF", .55)], 2, metal(p))
    camera((0, -13, .6), (0, 0, -.25), lens=82)


for key, col in (("balloon_a", "a"), ("balloon_b", "b"), ("balloon_w", "c")):
    @hero(key, (480, 700))
    def one(p, col=col):
        light()
        c = p.get(col) or p["w"]
        balloon(latex(c), loc=(0, 0, .42), rot=(4, 6, 0), string=.9, metal_m=metal(p))
        camera((0, -9, .7), (0, 0, 0), lens=84)


@hero("disco", (720, 760), 40)
def disco(p):
    light("dark", 1.0)
    world("#F8F8FF", "#4A4660", .8, "#8A889C")
    M = metal(p)
    col = {"silver": "#F4F5FA", "gold": "#FFD684", "pink": "#FFD3E6"}[p["pal"]]
    o = disco8(M, col) + [cyl(.15, .17, M, bevel=.03, loc=(0, 0, 1.05)), torus(.08, .022, M, rot=(90, 0, 0), loc=(0, 0, 1.18))]
    group(o, rot=(10, 0, p.get("turn", 0)))
    sparkle(p)
    camera((0, -8, .8), (0, 0, .08), lens=100)


def sparkle(p, n=150, seed=4):
    rng = np.random.default_rng(seed)
    cols = ["#FFFFFF", "#FFFFFF", p["a"] if p["pal"] != "gold" else "#FFDFA6", "#CFE0FF", "#FFE9C4"]
    ms = [mat("lt%d" % k, c, emit=c, emit_strength=16) for k, c in enumerate(cols)]
    for k in range(n):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        o = sphere(.10 + .28 * rng.random() ** 2, ms[k % len(ms)], seg=12, rings=8, loc=tuple(d * (7 + 3 * rng.random())))
        o.visible_camera = o.visible_diffuse = o.visible_shadow = False


def disco8(M, col, r=1.0, rows=30, fold=8):
    """A mirror ball whose tiles repeat every 45 degrees, so a few frames make an endless turn."""
    import random
    V, F = [], []
    for i in range(rows):
        th = math.pi * (i + .5) / rows
        n = max(fold, int(round(2 * rows * math.sin(th) / fold)) * fold)
        rnd = random.Random(i * 31 + 7)
        tilt = [(rnd.uniform(-.11, .11), rnd.uniform(-.11, .11)) for _ in range(n // fold)]
        for k in range(n):
            ph = 2 * math.pi * k / n
            N = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            U = Vector((-math.sin(ph), math.cos(ph), 0))
            W = N.cross(U)
            a, b = tilt[k % (n // fold)]
            N2 = (N + U * a + W * b).normalized()
            U2 = (U - N2 * U.dot(N2)).normalized()
            W2 = N2.cross(U2)
            hu, hw = r * math.pi * math.sin(th) / n * .92, r * math.pi / rows / 2 * .92
            c = N * r
            q = len(V)
            for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(tuple(c + U2 * su * hu + W2 * sw * hw))
            F.append((q, q + 1, q + 2, q + 3))
    t = mesh("tiles", V, F, mat("mirror", col, rough=.025, metal=1), smooth_=False)
    s = t.modifiers.new("solid", "SOLIDIFY")
    s.thickness = .02
    return [t, sphere(r * .975, mat("core", "#1B1A22", rough=.5))]


def foil_char(ch):
    def f(p):
        foil_light("#FFFFFF" if p["pal"] != "gold" else "#FFF3DC", p["foil_low"], left="#FFFFFF", right=p["a"] if p["pal"] != "gold" else "#FFD9A0")
        o, (w, h) = foil_glyph(ch, foil_mat(p["foil"], .07), size=3.0, h=.42)
        group(o, rot=(0, 0, -7))
        bpy.context.scene.cycles.glossy_bounces = 2
        camera((0, -12, .35), (0, 0, 0), lens=90)
    return f


for ch in "0123456789":
    HERO["foil_" + ch] = (foil_char(ch), (420, 560), 48)
for ch in "ohbaypartyIdo":
    HERO["foil_" + ch] = (foil_char(ch), (420, 560), 48)


@hero("foilstar", (620, 620), 48)
def foilstar(p):
    foil_light("#FFFFFF" if p["pal"] != "gold" else "#FFF3DC", p.get("foil_low", "#15141C"), right=p["a"])
    o = inflate(round_poly(star_pts(5, 1.2, .62), .2), h=.5, m=foil_mat(p.get("foil", "#FFCB6B")), res=200, power=.46)
    group([o], rot=(0, 0, -14))
    camera((0, -9, .4), (0, 0, .05), lens=100)


# --- TEDDY ------------------------------------------------------------------------------------------------------------------
def kids(objs):
    """The objects and everything parented below them."""
    out, todo = [], list(objs)
    while todo:
        o = todo.pop()
        out.append(o)
        todo += list(o.children)
    return out


@hero("bear", (760, 940), 36)
def bear(p):
    """A plush bear in layers (body, waving arm, head, face, eyes, bow) that the page moves separately."""
    light("light", 1.12)
    skin = mat("skin", "#D8AE7C", rough=.9)
    honey, cream = "#DDB07A", "#FBEFD9"
    head = [sphere(1.0, skin, scale=(1.16, 1.0, 1.0))]
    ears = [sphere(.40, skin, loc=(s * .90, .06, .74), scale=(1, .5, 1)) for s in (-1, 1)]
    inn = [sphere(.24, skin, loc=(s * .90, -.13, .74), scale=(1, .4, 1)) for s in (-1, 1)]
    K = dict(lay=.3, curl=.7, clump=.5, radius=.0046, frizz=.3)
    H = head + ears + inn + [fur(head[0], 76000, .10, honey, seed=2, **K)]
    H += [fur(e, 9500, .10, honey, seed=5 + k, **K) for k, e in enumerate(ears)]
    H += [fur(e, 5000, .05, "#F6CDB8", lay=.3, curl=.6, clump=.4, radius=.004, seed=30 + k) for k, e in enumerate(inn)]
    hg = group(H)
    muz = sphere(.46, mat("mz", cream, rough=.9), loc=(0, -.82, -.27), scale=(1.18, .72, .82))
    F = [muz, fur(muz, 21000, .06, cream, lay=.3, curl=.6, clump=.4, radius=.004, frizz=.3, seed=20)]
    blk = mat("eye", "#17100C", rough=.05, coat=1)
    wht = mat("glint", "#FFFFFF", rough=.3, emit="#FFFFFF", emit_strength=1.2)
    for s in (-1, 1):
        c = sphere(.17, skin, loc=(s * .74, -.80, -.20), scale=(1, .35, .8))
        F += [c, fur(c, 2800, .05, "#F5AFA8", lay=.3, curl=.5, radius=.004, seed=40 + s)]
    F += [sphere(.17, mat("nose", "#4A2C22", rough=.25, coat=1), loc=(0, -1.19, -.10), scale=(1.25, .68, .82)),
          curve([(0, -1.22, -.20), (0, -1.22, -.34)], r=.02, m=blk, bez=False),
          curve([(-.2, -1.12, -.36), (-.1, -1.21, -.45), (0, -1.22, -.35), (.1, -1.21, -.45), (.2, -1.12, -.36)], r=.02, m=blk)]
    E_ = []
    for s in (-1, 1):
        E_ += [sphere(.165, blk, loc=(s * .44, -.97, .12)), sphere(.045, wht, loc=(s * .44 - .05, -1.12, .19), seg=20, rings=12), sphere(.02, wht, loc=(s * .44 + .05, -1.125, .07), seg=16, rings=10)]
    body_ = sphere(1.0, skin, loc=(0, .2, -1.70), scale=(1.0, .88, 1.02))
    left = sphere(.40, skin, loc=(-1.0, -.35, -1.5), scale=(.78, .85, 1.35), rot=(18, 30, 0))
    legs = [sphere(.52, skin, loc=(s * .80, -.85, -2.40), scale=(.95, 1.15, .95)) for s in (-1, 1)]
    B = [body_, left] + legs + [fur(body_, 52000, .11, honey, seed=50, **K), fur(left, 14000, .10, honey, seed=60, **K)]
    B += [fur(a, 15000, .10, honey, seed=70 + k, **K) for k, a in enumerate(legs)]
    for s in (-1, 1):
        q = sphere(.36, skin, loc=(s * .84, -1.32, -2.37), scale=(.9, .32, .9))
        B += [q, fur(q, 7000, .05, cream, lay=.2, curl=.5, radius=.004, seed=80 + s)]
    q = sphere(.62, skin, loc=(0, -.56, -1.84), scale=(1, .4, 1.05))
    B += [q, fur(q, 16000, .06, cream, lay=.3, curl=.5, radius=.004, seed=90)]
    arm = sphere(.40, skin, loc=(1.22, -.18, -1.06), scale=(.76, .82, 1.42), rot=(6, 52, 0))       # raised, to wave
    pad = sphere(.24, skin, loc=(1.58, -.46, -.80), scale=(1, .4, 1), rot=(0, 52, 0))
    A_ = [arm, fur(arm, 15000, .10, honey, seed=61, **K), pad, fur(pad, 4500, .045, cream, lay=.2, curl=.5, radius=.004, seed=62)]
    bw = group(satin_bow(satin(p["a"], rough=.32), w=.58, droop=.55), loc=(0, -1.06, -1.04), scale=.60, rot=(-6, 0, 0))
    camera((0, -14, .5), (.16, 0, -.90), lens=36 * 14 / 4.62)
    return {"body": B, "arm": A_, "head": H, "face": F, "eyes": E_, "bow": kids([bw])}


@hero("cloud", (900, 520), 40)
def cloud(p):
    world("#FFFFFF", mix_hex(p["a"], "#FFFFFF", .35), 1.0, "#F4F6FA")
    area((-3, -3, 5), size=3, power=520, color="#FFF6EA")
    area((3, 3, 2), size=3, power=240, color=mix_hex(p["a"], "#FFFFFF", .5))
    rng = np.random.default_rng(6)
    balls = [((-1.9, 0, -.25), .62), ((-1.1, .1, .1), .86), ((-.1, 0, .38), 1.05), ((.95, .1, .12), .9), ((1.85, 0, -.22), .66), ((0, -.35, -.25), .8), ((-.95, -.3, -.3), .6), ((.95, -.3, -.3), .62)]
    for _ in range(60):
        b = balls[rng.integers(0, 5)]
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        d[2] = abs(d[2]) * .9
        balls.append((tuple(np.array(b[0]) + d * b[1] * .86), b[1] * (.2 + .22 * rng.random())))
    for c, r_ in balls:
        sphere(r_, None, seg=32, rings=20, loc=c)
    for o in bpy.context.scene.objects:
        o.select_set(o.type == "MESH")
    bpy.context.view_layer.objects.active = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
    bpy.ops.object.join()
    o = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r_ = o.modifiers.new("re", "REMESH")
    r_.mode = "VOXEL"
    r_.voxel_size = .045
    s = o.modifiers.new("sm", "SMOOTH")
    s.factor = .6
    s.iterations = 9
    tx = bpy.data.textures.new("n", "CLOUDS")
    tx.noise_scale = .32
    d = o.modifiers.new("d", "DISPLACE")
    d.texture = tx
    d.strength = .07
    put(o, mat("cl", "#FFFFFF", rough=.95, sss=.35, sss_radius=(1, 1, 1), sss_scale=.25))
    camera((0, -9, .6), (0, 0, .28), lens=56)


@hero("moon", (620, 620))
def moon(p):
    light()
    pts = []
    for i in range(60):
        a = math.radians(50 + 260 * i / 59)
        pts.append((1.05 * math.cos(a), 1.05 * math.sin(a)))
    for i in range(50):
        a = math.radians(298 - 236 * i / 49)
        pts.append((.42 + .78 * math.cos(a), .06 + .78 * math.sin(a)))
    c = mat("moon", "#F6D58C", rough=.3, coat=.8, coat_rough=.1, sss=.3, sss_scale=.2)
    o = inflate(round_poly(pts, .05, 3), h=.34, m=c, res=190)
    M = metal(p)
    s1 = inflate(round_poly(star_pts(5, .3, .15), .05), h=.13, m=mat("st", p["a"], rough=.25, coat=1), res=90, loc=(.62, -.1, .46))
    group([o, s1], rot=(4, 0, -16), loc=(.12, 0, 0))
    camera((0, -8, .5), (0, 0, 0), lens=96)


if __name__ == "__main__":
    main()
