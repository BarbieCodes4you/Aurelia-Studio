"""Art for Heritage (beadwork and emblems), Nguni, Weave and Memorial, and the little town every venue section shows."""
from base import *
from icons import lily, petal

# --- BEADWORK ---------------------------------------------------------------------------------------------
BEAD = torus_arrays(.30, .22, 14, 9)


def bead_mats(p):
    return [mat(f"m{k + 1}", c, rough=.18, coat=1, coat_rough=.03, sss=.12, sss_scale=.03) for k, c in enumerate(p["m"])]


def put_beads(items, mats, s=1.0):
    """items: (pos, hole direction, outward, colour index 0-5, scale)."""
    by = {}
    for pos, hole, outw, c, k in items:
        by.setdefault(c, []).append(frame(pos, hole, outw, (s * k, s * k, s * k)))
    return [merged(BEAD, np.array(x), mats[c], name=f"beads{c}") for c, x in by.items()]


# rings of the medallion, from the centre out: (rings, kind, colours 1-6, repeats)
MEDAL = {
    "ndebele": [(1, "s", 5), (1, "s", 6), (6, "step", (1, 6), 12), (1, "s", 5), (2, "alt", (2, 3), 24), (1, "s", 5), (5, "step-", (3, 6), 12), (1, "s", 5), (2, "s", 4), (1, "s", 5)],
    "zulu": [(1, "s", 5), (1, "s", 6), (6, "tri", (1, 6), 12), (1, "s", 5), (2, "alt", (2, 5), 30), (1, "s", 5), (7, "dia", (2, 3, 6), 12), (1, "s", 5), (1, "s", 1)],
    "xhosa": [(1, "s", 5), (2, "s", 6), (2, "s", 3), (1, "s", 6), (1, "s", 5), (2, "alt", (6, 3), 30), (1, "s", 5), (3, "s", 1), (1, "s", 5), (2, "s", 6), (1, "s", 5), (2, "alt", (6, 4), 36), (1, "s", 5), (1, "s", 3)],
    "pedi": [(1, "s", 5), (3, "s", 1), (1, "s", 6), (3, "s", 3), (1, "s", 6), (1, "s", 2), (5, "tri", (4, 6), 16), (1, "s", 2), (2, "s", 3), (1, "s", 6), (2, "s", 1)],
    "venda": [(1, "s", 5), (1, "s", 1), (1, "s", 2), (1, "s", 4), (1, "s", 3), (1, "s", 5), (6, "tri", (6, 5), 14), (1, "s", 5), (4, "tri", (2, 1), 20), (1, "s", 5), (1, "s", 3), (1, "s", 4), (1, "s", 1), (1, "s", 5)],
    "tsonga": [(1, "s", 5), (5, "pleat", (1, 2, 3, 4, 5, 6), 24), (1, "s", 6), (6, "pleat", (2, 3, 4, 5, 6, 1), 30), (1, "s", 6), (5, "pleat", (3, 4, 5, 6, 1, 2), 36), (1, "s", 5), (1, "s", 1)],
    "swati": [(1, "s", 5), (1, "s", 6), (3, "s", 1), (7, "dia", (1, 6, 1), 10), (1, "s", 1), (1, "s", 5), (1, "s", 6), (1, "s", 2), (3, "alt", (1, 6), 40), (1, "s", 5), (1, "s", 1)],
    "classic": [(1, "s", 5), (6, "tri", (1, 6), 14), (1, "s", 3), (1, "s", 5), (7, "dia", (3, 2, 6), 14), (1, "s", 5), (2, "s", 1), (1, "s", 6), (1, "s", 5)],
}


def culture_of(p):
    return p["pal"] if p["pal"] in MEDAL else "classic"


def ring_colour(kind, cols, k, j, n, a):
    if kind == "s":
        return cols
    f = (a * k / (2 * math.pi)) % 1
    s = abs(f - .5) * 2
    t = (j + .5) / n
    if kind == "alt":
        return cols[int(a * k / (2 * math.pi)) % len(cols)]
    if kind == "pleat":
        return cols[int(a * k / (2 * math.pi) + .18 * j) % len(cols)]
    if kind == "tri":
        return cols[0] if s < 1 - t else cols[1]
    if kind == "step":
        return cols[0] if s < 1 - math.floor(t * 4) / 4 - .05 else cols[1]
    if kind == "step-":
        return cols[0] if s < math.floor(t * 4) / 4 + .22 else cols[1]
    if kind == "dia":
        d = s + abs(2 * t - 1)
        return cols[0] if d < .42 else cols[1] if d < .95 else cols[2]


def medallion(p, r0=.33, r1=1.0, dome=.10, fringe=True, arc=(0, 2 * math.pi), cone=0.0):
    spec = MEDAL[culture_of(p)]
    N = sum(x[0] for x in spec)
    dr = (r1 - r0) / N
    rng = np.random.default_rng(1)
    items = []
    j = 0
    for row in spec:
        n, kind, cols = row[:3]
        k = row[3] if len(row) > 3 else 1
        for q in range(n):
            r = r0 + (j + .5) * dr
            cnt = max(8, int(round(2 * math.pi * r / (dr * .80))))
            for i in range(cnt):
                a = 2 * math.pi * (i + .5 * (j % 2)) / cnt
                if not arc[0] <= a <= arc[1]:
                    continue
                c = ring_colour(kind, cols, k, q, n, a) - 1
                rr = r + rng.normal() * dr * .05
                y = -dome * (1 - ((r - r0) / (r1 - r0)) ** 2) - cone * (r1 - r)
                items.append(((rr * math.cos(a), y + rng.normal() * .003, rr * math.sin(a)), (-math.sin(a), rng.normal() * .06, math.cos(a)), (0, -1, 0), c, 1 + rng.normal() * .03))
            j += 1
    if fringe:
        seq = [x[2] if x[1] == "s" else x[2][0] for x in spec[::-1]][:6]
        kf = 72
        for i in range(kf):
            a = 2 * math.pi * i / kf
            if not arc[0] <= a <= arc[1]:
                continue
            m_ = 4 + (i % 2) * 2
            for q in range(m_):
                r = r1 + dr * (.55 + q * .92)
                end = q == m_ - 1
                items.append(((r * math.cos(a), .01 + .004 * q, r * math.sin(a)), (math.cos(a), 0, math.sin(a)), (0, -1, 0), (seq[(i // 2) % len(seq)] if end else (6 if p["m"][5] != p["w"] or q % 2 else 5)) - 1, 1.55 if end else .95))
    return items, dr


@hero("medal", (1120, 1120), 40)
def medal(p):
    light()
    M = bead_mats(p)
    items, dr = medallion(p)
    put_beads(items, M, dr * 1.0)
    cyl(1.0, .03, mat("back", p["m"][4], rough=.7), rot=(90, 0, 0), loc=(0, .05, 0))
    G = metal(p)
    cyl(.32, .06, mat("en", p["m"][4], rough=.22, coat=1), bevel=.02, rot=(90, 0, 0), loc=(0, -.10, 0))
    torus(.315, .022, G, rot=(90, 0, 0), loc=(0, -.13, 0))
    torus(.265, .006, G, rot=(90, 0, 0), loc=(0, -.135, 0))
    camera((0, -8, .5), (0, 0, 0), lens=36 * 8 / 2.52)


@hero("strand", (560, 1400), 40)
def strand(p):
    """Strings of beads hanging from the top of the page."""
    light()
    M = bead_mats(p)
    G = metal(p)
    rng = np.random.default_rng(3)
    spec = [x[2] if x[1] == "s" else x[2][0] for x in MEDAL[culture_of(p)]]
    items = []
    for i, (x, L) in enumerate(((-1.05, 3.2), (-.62, 4.6), (-.15, 5.5), (.32, 4.1), (.74, 5.0), (1.12, 2.7))):
        y = -.1 * (i % 2)
        z = 2.9
        k = i * 3
        while z > 2.9 - L:
            c = spec[(k // 5) % len(spec)] - 1
            if k % 15 == 14:
                sphere(.115, G if (k // 15) % 2 else M[spec[(i + k // 15) % len(spec)] - 1], seg=32, rings=18, loc=(x, y, z - .07))
                z -= .245
            else:
                items.append(((x + rng.normal() * .004, y, z), (0, 0, 1), (0, -1, 0), c if k % 5 else 5, 1.0))
                z -= .088
            k += 1
        lathe([(0, .12), (.03, .12), (.05, .04), (.12, -.14), (.13, -.17), (0, -.15)], G, seg=40, loc=(x, y, z - .06))
        sphere(.06, M[spec[i % len(spec)] - 1], seg=24, rings=14, loc=(x, y, z - .26))
    put_beads(items, M, .115)
    camera((0, -14, 0), (0, 0, 0), lens=36 * 14 / 5.8)


def bead_sheet(p, grid, px=16, reps=(1, 1)):
    """Loom-woven beads as a seamless tile. grid: rows of colour indexes (1-6)."""
    light()
    M = bead_mats(p)
    R, C = len(grid), len(grid[0])
    W, H = C * reps[0], R * reps[1]
    rng = np.random.default_rng(2)
    jit = rng.normal(size=(H, W, 4))
    items = []
    for r in range(-2, H + 2):
        for c in range(-2, W + 2):
            j = jit[r % H, c % W]
            items.append(((c + .5 - W / 2 + j[0] * .03, j[1] * .03, H / 2 - r - .5 + j[2] * .03), (1, j[3] * .05, j[2] * .05), (0, -1, 0), grid[r % R][c % C] - 1, 1 + j[1] * .03))
    put_beads(items, M, 1.16)
    bpy.ops.mesh.primitive_plane_add(size=W * 4, location=(0, .25, 0), rotation=(math.pi / 2, 0, 0))
    put(bpy.context.object, mat("thread", p["m"][4], rough=.8))
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = W * px, H * px
    sc.render.film_transparent = False
    for o in list(bpy.context.scene.objects):                      # flat, even light so the tile repeats without a seam
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    k = max(W, H)
    area((-k * .9, -k * 1.3, k * 1.3), size=k * 2.2, power=k * k * 26, color="#FFF6EA")
    area((k * 1.2, -k * 1.4, -k * .2), size=k * 2.0, power=k * k * 7, color="#DDE6FF")
    camera((0, -30, 0), (0, 0, 0), ortho=max(W, H))


def sheet_hero(kind):
    def f(p):
        g = json.load(open("beads.json"))[culture_of(p)][kind]
        reps = (max(1, round(36 / len(g[0]))), 1) if kind == "band" else (max(1, round(30 / len(g[0]))), max(1, round(30 / len(g))))
        bead_sheet(p, g, px=16, reps=reps)
    return f


HERO["band"] = (sheet_hero("band"), (100, 100), 40)
HERO["panel"] = (sheet_hero("panel"), (100, 100), 40)


def bead_rows(items, rad, z0, rows, cols, size, n=None, tilt=0.0):
    """Rows of beads round a cone: rad(z) radius; cols(row, t) -> colour."""
    for r in range(rows):
        z = z0 + r * size
        R = rad(z)
        cnt = int(round(2 * math.pi * R / (size * .84)))
        for i in range(cnt):
            a = 2 * math.pi * i / cnt
            items.append(((R * math.cos(a), R * math.sin(a), z), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0), cols(r, i / cnt) - 1, 1))


@hero("emblem", (820, 720), 48)
def emblem(p):
    light("warm")
    M = bead_mats(p)
    G = metal(p)
    k = culture_of(p)
    rng = np.random.default_rng(1)
    o = []
    if k == "zulu":                                                # isicholo: the wide flared hat of a married woman
        prof = spline([(.56, 0, -.62), (.56, 0, -.42), (.66, 0, -.16), (.9, 0, .14), (1.2, 0, .36), (1.34, 0, .44), (1.32, 0, .52), (1.0, 0, .58), (.5, 0, .62), (.02, 0, .63)], 120)
        base = lathe([(max(q[0], 0), q[2]) for q in prof], mat("felt", "#8E1F1A", rough=.9), seg=160)
        pts, n = [], 1700
        for i in range(n):
            a = 2 * math.pi * i / n + rng.normal() * .002
            q = prof[::5]
            off = .016 + .006 * rng.random()
            T = np.gradient(q, axis=0)
            N_ = np.stack([T[:, 2], 0 * T[:, 0], -T[:, 0]], 1)
            N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
            w = q + N_ * off
            pts.append(np.stack([w[:, 0] * math.cos(a), w[:, 0] * math.sin(a), w[:, 2]], 1))
        A = np.array(pts)
        c = np.clip(lin("#B32A20") * (1 + .18 * rng.normal(size=(n, 1))), 0, 1)
        o += [base, hairs(A, np.full(A.shape[:2], .0032), c, hair_mat(rough=.7, sheen=.5))]
        it = []
        bead_rows(it, lambda z: .585, -.60, 9, lambda r, t: 5 if r in (0, 8) else 6 if r in (1, 7) else (ring_colour("dia", (2, 3, 6), 16, r - 2, 5, t * 2 * math.pi)), .052)
        o += put_beads(it, M, .060)
        group(o, rot=(20, 0, 0), loc=(0, 0, .06))
        camera((0, -9, .5), (0, 0, 0), lens=94)
    elif k == "ndebele":                                           # isigolwani: beaded hoops worn at the neck
        it = []
        seqs = [(1, 6, 1, 2), (3, 6, 3, 2), (4, 6, 4, 1), (2, 5, 2, 3), (1, 6, 1, 4)]
        for h, z in enumerate((-.66, -.33, 0, .33, .66)):
            R, r = 1.0 + .03 * math.sin(h * 2.1), .17
            o.append(torus(R, r * .9, mat("core", "#111111", rough=.7), loc=(0, 0, z)))
            na, nb = 118, 17
            for i in range(na):
                a = 2 * math.pi * i / na
                seg = int(i / na * 12)
                for j in range(nb):
                    b = 2 * math.pi * (j + .5 * (i % 2)) / nb
                    n_ = np.array([math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b)])
                    c = 5 if (i % 10) in (0, 9) else seqs[h][seg % 4]
                    it.append((np.array([R * math.cos(a), R * math.sin(a), z]) + n_ * r, (-math.sin(b) * math.cos(a), -math.sin(b) * math.sin(a), math.cos(b)), n_, c - 1, 1))
        o += put_beads(it, M, .070)
        group(o, rot=(24, -9, 20))
        camera((0, -9, .4), (0, 0, 0), lens=88)
    elif k == "xhosa":                                             # umbhaco: an ochre cape edged in black braid, under a wide beaded collar
        def R_(t):
            return .36 + 1.0 * t ** .80

        def surf(t, a, off=0.0, fold=1.0):
            f = fold * .10 * max(0.0, (t - .36) / .64) ** 1.15
            r = R_(t) + off + f * math.cos(12 * a + .7 * math.sin(2 * a))
            return np.array([r * math.cos(a), r * math.sin(a), .80 - 1.62 * t ** 1.10 - .25 * f * math.cos(12 * a + .7 * math.sin(2 * a))])
        V, F, S, T = [], [], 300, 64
        for i in range(T + 1):
            V += [surf(i / T, 2 * math.pi * s / S) for s in range(S)]
        for i in range(T):
            F += [(i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s) for s in range(S)]
        cloth_m = mat("umbhaco", "#D0702C", rough=.86, sheen=.55)
        bump(cloth_m, scale=150, strength=.25, distance=.006)
        cape = mesh("cape", V, F, cloth_m)
        cape.modifiers.new("s", "SOLIDIFY").thickness = .03
        o.append(cape)
        braid = mat("braid", "#0E0C0B", rough=.55, sheen=.3)
        for t, r in ((.675, .013), (.71, .013), (.745, .013), (.805, .022), (.865, .013), (.90, .013), (.935, .013), (.995, .025)):
            path = []
            for s in range(361):
                a = 2 * math.pi * s / 360
                N_ = np.cross(surf(t, a + .004) - surf(t, a - .004), surf(t - .004, a) - surf(t + .004, a))
                path.append(surf(t, a) + N_ / np.linalg.norm(N_) * math.copysign(.031 + r * .45, N_[0] * math.cos(a) + N_[1] * math.sin(a)))
            o.append(tube(np.array(path), r, braid, sides=10, caps=False))
        rings, it, sz, t = [row for row in MEDAL["xhosa"] for _ in range(row[0])][:21], [], .046, .015
        for j, row in enumerate(rings):                            # the collar, row by row down from the neck
            q = .5 * (surf(t + .004, 0, .05, 0) - surf(t - .004, 0, .05, 0))
            step = np.linalg.norm(q) / .004
            n_ = np.array([-q[2], q[0]]) / np.linalg.norm(q)
            n_ = n_ if n_[0] > 0 else -n_
            R = R_(t) + .05
            cnt = int(round(2 * math.pi * R / (sz * .84)))
            for i in range(cnt):
                a = 2 * math.pi * (i + .5 * (j % 2)) / cnt
                c = ring_colour(row[1], row[2], row[3] if len(row) > 3 else 1, 0, row[0], a)
                it.append((surf(t, a, .05, 0), (-math.sin(a), math.cos(a), 0), (n_[0] * math.cos(a), n_[0] * math.sin(a), n_[1]), c - 1, 1))
            t += sz * .98 / step
        for i in range(84):                                        # and its fringe
            a = 2 * math.pi * i / 84
            tt = t + .004
            for q in range(5 + (i % 2) * 2):
                P0 = surf(tt, a, .055, .7)
                end = q == 4 + (i % 2) * 2
                it.append((P0, (0, 0, 1), (math.cos(a), math.sin(a), 0), ((3, 1, 6, 4)[(i // 2) % 4] if end else 6 if q % 2 else 5) - 1, 1.5 if end else .95))
                tt += .021
        o += put_beads(it, M, sz)
        group(o, rot=(17, 0, 8), loc=(0, 0, .04))
        camera((0, -9, .9), (0, 0, 0), lens=36 * 9 / 3.0)
    elif k == "pedi":                                              # a rosette of pleated ribbon with beads at its heart
        def frill(R0, R1, n, amp, y, c, ph=0):
            V, F, S = [], [], n * 10
            for i in range(9):
                t = i / 8
                for s in range(S):
                    a = 2 * math.pi * s / S
                    w = math.sin(n * a + ph)
                    V.append(((R0 + (R1 - R0) * t) * math.cos(a), y - amp * (.35 + .65 * t) * w - .10 * math.sin(t * math.pi / 2), (R0 + (R1 - R0) * t) * math.sin(a)))
            for i in range(8):
                for s in range(S):
                    F.append((i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s))
            q = mesh("frill", V, F, satin(c, rough=.32))
            q.modifiers.new("s", "SOLIDIFY").thickness = .012
            return q
        o += [frill(.3, 1.12, 30, .05, .10, p["m"][0]), frill(.26, .88, 26, .045, -.03, p["m"][1], 1), frill(.2, .64, 22, .04, -.15, p["m"][2], 2), frill(.1, .42, 16, .03, -.25, p["m"][5], 1)]
        for s, c in ((-1, 0), (1, 2)):
            o.append(strip(bez((s * .12, .16, -.3), (s * .3, .1, -.8), (s * .42, .3, -1.1), (s * .62, .1, -1.55), 30), .42, satin(p["m"][c]), thick=.014, normal=lambda i, t: (1, .4 * math.sin(3 * t), 0)))
        it = []
        for r_, c, z in ((.24, 4, -.34), (.18, 1, -.37), (.12, 2, -.39), (.06, 1, -.40)):
            n = int(2 * math.pi * r_ / .052)
            for i in range(n):
                a = 2 * math.pi * i / n
                it.append(((r_ * math.cos(a), z, r_ * math.sin(a)), (-math.sin(a), 0, math.cos(a)), (0, -1, 0), c - 1, 1))
        o += put_beads(it, M, .062) + [sphere(.05, G, loc=(0, -.42, 0))]
        group(o, rot=(2, 0, -8), loc=(0, 0, .2), scale=.94)
        camera((0, -9, .5), (0, 0, 0), lens=92)
    elif k == "venda":                                             # the ngoma
        wood = mat("wood", "#8A4B22", rough=.45, coat=.5, coat_rough=.25)
        bump(wood, 6, .25, .03, kind="noise")
        prof = spline([(1.1, 0, .52), (1.12, 0, .3), (1.04, 0, -.1), (.84, 0, -.5), (.5, 0, -.78), (.36, 0, -.84)], 80)
        o.append(lathe([(0, .5)] + [(q[0], q[2]) for q in prof] + [(0, -.84)], wood, seg=128))
        o.append(lathe([(0, .60), (.9, .595), (1.1, .57), (1.14, .5), (1.13, .34), (1.125, .32)], mat("skin", "#E9D6B4", rough=.6, sss=.3, sss_scale=.1), seg=128))
        for c, r_, x, y in (("#4A2A17", .3, .34, .2), ("#4A2A17", .2, -.42, -.28), ("#4A2A17", .13, .1, -.55)):
            o.append(inflate([(q[0] + .05 * math.sin(q[1] * 9), q[1]) for q in circle_pts(r_, 40)], h=.012, m=mat("patch", c, rough=.7), res=50, loc=(x, y, .602), rot=(-90, 0, 0)))
        for i in range(22):
            a = 2 * math.pi * i / 22
            o.append(cyl(.035, .16, mat("peg", "#5A2F16", rough=.5), seg=20, bevel=.01, loc=(1.15 * math.cos(a), 1.15 * math.sin(a), .36), rot=(0, 68, math.degrees(a))))
        n = 20
        for i in range(n):
            for up in (0, 1):
                a = 2 * math.pi * (i + .5 * up) / n
                def at(z, da):
                    R = np.interp(z, prof[::-1, 2], prof[::-1, 0]) + .012
                    return (R * math.cos(a + da), R * math.sin(a + da), z)
                h_ = math.pi / n * .9
                z0, z1 = (.14, -.2) if up else (-.2, .14)
                tri = mesh("tri", [at(z0, -h_), at(z0, h_), at(z1, 0), at((z0 + z1) / 2, 0)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], M[(5, 1, 0, 2, 3)[(i + up * 2) % 5]], smooth_=False)
                tri.modifiers.new("s", "SOLIDIFY").thickness = .03
                o.append(tri)
        for z in (.19, -.25):
            o.append(torus(np.interp(z, prof[::-1, 2], prof[::-1, 0]) + .008, .024, M[4], loc=(0, 0, z)))
        o.append(tube(spline([(.3, -1.2, .75), (1.0, -.6, .92), (1.7, .1, 1.1)], 20), .035, mat("stick", "#C79A62", rough=.5), sides=16))
        o.append(sphere(.13, mat("head", "#EADBC0", rough=.8), loc=(.28, -1.22, .745)))
        group(o, rot=(24, 0, 0), loc=(-.06, 0, .05), scale=.92)
        camera((0, -9, .6), (0, 0, 0), lens=92)
    elif k == "tsonga":                                            # the xibelani, layer over gathered layer
        for t, c in enumerate((4, 3, 2, 1, 0, 1, 2, 3)):
            z1 = -.92 + .2 * t
            R1 = 1.36 - .10 * t
            n, V, F, S = 54, [], [], 54 * 8
            for i in range(7):
                u = i / 6
                for s in range(S):
                    a = 2 * math.pi * s / S
                    R = (.50 + (R1 - .50) * u ** .7) + (.035 + .035 * u) * math.sin(n * a + t) + .03 * u * math.sin(7 * a + t)
                    V.append((R * math.cos(a), R * .86 * math.sin(a), .62 + (z1 - .62) * u))
            for i in range(6):
                for s in range(S):
                    F.append((i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s))
            q = mesh("tier", V, F, mat("cloth", p["m"][c], rough=.55, sheen=.6))
            q.modifiers.new("s", "SOLIDIFY").thickness = .014
            o.append(q)
        it = []
        bead_rows(it, lambda z: .58, .56, 6, lambda r, t: 5 if r in (0, 5) else ring_colour("pleat", (1, 2, 3, 4, 5, 6), 24, r, 6, t * 2 * math.pi), .052)
        o += put_beads(it, M, .060)
        group(o, rot=(14, 0, 12), loc=(0, 0, .1), scale=.9)
        camera((0, -9, .5), (0, 0, 0), lens=90)
    elif k == "swati":                                             # the shield and spears
        out = circle_pts(1.0, 90)
        sh = inflate([(x * .62, z * 1.08) for x, z in out], h=.16, m=mat("hide", "#2A1B12", rough=.8), res=150, back=.4)
        sh.rotation_euler = (0, 0, 0)

        def col(P):
            n = noise3(P, 1.5, 11, 3) + .5 * (P[:, 0] > 0) - .2
            return np.where((n > .02)[:, None], lin("#2B1A10"), lin("#F7EFE0"))
        o += [sh, fur(sh, 60000, .07, col, comb=(0, 0, -1), lay=2.0, curl=.2, clump=.2, radius=.0032, seed=4)]
        for z in np.linspace(-.72, .72, 7):
            o.append(box(.12, .05, .05, mat("lace", "#F3E6CE", rough=.7), bevel=.02, loc=(0, -.19 + .08 * abs(z), z)))
        stick = mat("stick", "#8A5A2E", rough=.45, coat=.5)
        o.append(capsule((0, .12, -1.35), (0, .12, 1.3), .035, stick))
        steel = mat("steel", "#E6E8EE", rough=.18, metal=1)
        for s in (-1, 1):
            a, b = np.array([s * 1.15, .25, -1.05]), np.array([-s * 1.02, .25, 1.0])
            o.append(capsule(tuple(a), tuple(b), .028, stick))
            d = (b - a) / np.linalg.norm(b - a)
            ang = math.degrees(math.atan2(d[0], d[2]))
            o.append(inflate([(0, .46), (.075, .2), (.05, 0), (-.05, 0), (-.075, .2)], h=.03, m=steel, res=70, loc=tuple(b), rot=(0, ang, 0)))
            o.append(torus(.036, .014, G, loc=tuple(b), rot=(0, ang, 0)))
        red = np.array([[0, .1, 1.3]])
        n = 500
        th, ph = rng.random(n) * 2 * math.pi, rng.random(n)
        pts = np.zeros((n, 6, 3))
        for j in range(6):
            t = j / 5
            pts[:, j] = np.stack([.16 * t * np.cos(th) * ph, .1 + .16 * t * np.sin(th) * ph, np.full(n, 1.34 - .42 * t ** 1.2 + .06 * math.sin(t * 3))], 1)
        o.append(hairs(pts, np.full((n, 6), .005), np.tile(lin(p["m"][0]), (n, 1)), hair_mat(rough=.5)))
        o.append(sphere(.07, G, loc=(0, .1, 1.36)))
        group(o, rot=(0, 0, -14), scale=.9, loc=(0, 0, -.03))
        camera((0, -9, .4), (0, 0, 0), lens=88)
    else:                                                           # a clay beer pot with a string of beads
        clay = mat("clay", p["m"][0], rough=.55, coat=.25, coat_rough=.3)
        bump(clay, 9, .15, .02)
        prof = spline([(.5, 0, -1.0), (.86, 0, -.66), (1.06, 0, -.1), (.92, 0, .44), (.58, 0, .74), (.52, 0, .84), (.6, 0, .94)], 90)
        o.append(lathe([(0, -1.0)] + [(q[0], q[2]) for q in prof] + [(.54, .94), (.46, .84), (.5, .7), (0, .6)], clay, seg=128))
        it = []
        bead_rows(it, lambda z: np.interp(z, prof[:, 2], prof[:, 0]) + .03, -.06, 9, lambda r, t: 5 if r in (0, 8) else 6 if r in (1, 7) else ring_colour("dia", (3, 2, 6), 18, r - 2, 5, t * 2 * math.pi), .062)
        o += put_beads(it, M, .072)
        group(o, rot=(16, 0, 0), loc=(0, 0, .04))
        camera((0, -9, .6), (0, 0, 0), lens=92)


# --- TRADITIONAL WEDDING -----------------------------------------------------------------------------------------
def hide_cols(p, seed=4, thr=.06):
    base, a, b = (lin(c) for c in p["hide"])

    def col(P):
        n = noise3(P, .55, seed, 3) + .35 * noise3(P, 1.6, seed + 5, 2)
        edge = n + .10 * noise3(P, 14, 3, 2)
        dk = np.clip(.5 + 1.2 * noise3(P, 1.3, 21, 2), 0, 1)[:, None]
        c = np.where((edge > thr)[:, None], a * (1 - dk * .55) + b * dk * .55, base)
        sp = noise3(P, 5.5, 33, 2)
        return np.where(((sp > .6) & (edge > thr - .42) & (edge < thr))[:, None], a, c)
    return col


def hide_plane(p, w, h, seed, n, thr=.06):
    world("#FFFFFF", "#8A7868", .75)
    area((-3, -2.4, 4), (0, 0, 0), size=1.8, power=360, color="#FFEBD2")
    area((3.4, 1, 3), size=3, power=130, color="#E6ECFF")
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=1)
    g = bpy.context.object
    g.scale = (w * 1.16, h * 1.2, 1)
    bpy.ops.object.transform_apply(scale=True)
    put(g, mat("skin", p["hide"][1], rough=.9))
    fur(g, n, .15, hide_cols(p, seed, thr), comb=(.25, -1, -.15), lay=2.3, curl=.28, clump=.25, radius=.0032, frizz=.14, seed=5)
    bpy.context.scene.render.film_transparent = False
    camera((0, -.5, 9), (0, 0, 0), lens=36 * 9 / max(w, h))


@hero("hide", (1400, 1000), 36)
def hide(p):
    hide_plane(p, 4.9, 3.5, 4, 290000)


@hero("hide2", (1200, 760), 36)
def hide2(p):
    hide_plane(p, 4.4, 2.8, 15, 230000, .16)


@hero("seal", (460, 460), 48)
def seal(p):
    """A blank wax seal, for the monogram."""
    light("light", 1.15)
    c = {"gold": "#FFC862", "rose": "#E79C84", "silver": "#D5DAE4", "softgold": "#DCB877"}[p["metal"]]
    m = mat("wax", c, rough=.27, metal=.86, coat=.4, coat_rough=.15)
    bump(m, 5, .12, .03)
    V, F, R, S = [], [], 90, 200
    rng = np.random.default_rng(7)
    ph = rng.random(6) * 6.28
    for i in range(R + 1):
        t = i / R
        for s in range(S):
            a = 2 * math.pi * s / S
            edge = 1 + .035 * math.sin(3 * a + ph[0]) + .03 * math.sin(5 * a + ph[1]) + .018 * math.sin(9 * a + ph[2]) + .012 * math.sin(14 * a + ph[3])
            r = t * (1 + (edge - 1) * t ** 6)
            z = .15 + .02 * math.sin(4 * a + 1) * t
            if t < .70:
                z = .06
            elif t < .74:
                z = .06 + (z - .06) * (t - .70) / .04
            rr = max(0, (t - .80) / .20)
            z = z * math.sqrt(max(0, 1 - rr ** 2.6)) if rr > 0 else z
            for q, w_ in ((.655, .018), (.60, .010)):
                z += .028 * math.exp(-((t - q) / w_) ** 2)
            V.append((r * math.cos(a), -z, r * math.sin(a)))
    for i in range(R):
        for s in range(S):
            F.append((i * S + s, i * S + (s + 1) % S, (i + 1) * S + (s + 1) % S, (i + 1) * S + s))
    o = mesh("seal", V, F, m)
    o.data.flip_normals() if False else None
    group([o], rot=(6, 0, 4))
    camera((0, -9, 1.0), (0, 0, 0), lens=36 * 9 / 2.24)


@hero("rings", (900, 760), 64)
def rings(p):
    light("light", 1.1)
    from icons import i_rings
    G = metal(p, .08)
    i_rings({"M": G})
    camera((0, -9, 1.9), (0, 0, .12), lens=112)


@hero("pampas", (900, 1300), 36)
def pampas(p):
    light("warm", 1.15)
    rng = np.random.default_rng(8)
    stem = mat("stem", "#C2A577", rough=.6)
    allp, allc, allr = [], [], []
    for s, (x1, z1, L, w) in enumerate(((-1.7, 1.9, 2.7, .62), (-.62, 2.75, 3.2, .70), (.55, 2.35, 3.0, .68), (1.65, 1.35, 2.5, .58), (-1.15, .75, 2.1, .48), (.35, .95, 2.2, .50))):
        b = np.array([rng.normal() * .10, (s % 3) * .30 - .3, -3.4])
        tip = np.array([x1, b[1] + .1, z1])
        S = spline([b, b * .5 + tip * .28 + np.array([0, 0, -.1]), b * .18 + tip * .68 + np.array([-.16 * x1, 0, .18]), tip + np.array([.12 * x1, 0, 0])], 160)
        tube(S, .024, stem, sides=10, taper=lambda t: 1.2 - .8 * t)
        ln = np.linalg.norm(np.diff(S, axis=0), axis=1).sum()
        i0 = int(160 * (1 - L / ln))
        nsp, nh, k = 230, 78, 6
        for q in range(nsp):
            u = q / nsp
            i = min(158, int(i0 + (159 - i0) * u))
            T = S[i + 1] - S[i]
            T /= np.linalg.norm(T)
            a = q * 2.399 + rng.normal() * .3
            e1 = np.cross(T, [0, 1, 0])
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(T, e1)
            out = e1 * math.cos(a) + e2 * math.sin(a) * .7
            full = (math.sin(math.pi * min(1, u * .93 + .09)) ** .55) * (1 - .45 * u)
            H = w * (1.0 + .3 * rng.normal()) * full * 1.25 + .05
            t = np.linspace(0, 1, 14)[:, None]
            spray = S[i] + (T * (1.25 * t - .25 * t * t) + out * (.62 * t) + np.array([.16 * np.sign(x1), 0, -.62]) * t ** 2.3) * H      # out, up and over
            g = rng.random()
            c = lin("#F6EAD2") * (1 - g) + lin("#DDC196") * g
            v = rng.random(nh) * 12.4
            j = v.astype(int)
            B = spray[j] + (spray[j + 1] - spray[j]) * (v - j)[:, None]
            D = spray[j + 1] - spray[j]
            D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
            r = rng.normal(size=(nh, 3))
            r /= np.linalg.norm(r, axis=1, keepdims=True)
            hl = (.16 + .14 * rng.random(nh))[:, None] * (.5 + .5 * full)
            pts = np.zeros((nh, k, 3))
            for m_ in range(k):
                f = m_ / (k - 1)
                pts[:, m_] = B + (D * .95 + r * .42) * hl * f + np.array([0, 0, -.10]) * hl * f * f
            allp.append(pts)
            allr.append(np.tile(np.linspace(.0036, .0010, k), (nh, 1)))
            allc.append(np.clip(np.tile(c, (nh, 1)) * (1 + .10 * rng.normal(size=(nh, 1))), 0, 1))
    hairs(np.concatenate(allp), np.concatenate(allr), np.concatenate(allc), hair_mat(rough=.5, sheen=.7))
    camera((0, -14, .2), (0, 0, -.05), lens=36 * 14 / 7.0)


@hero("baskets", (900, 820), 40)
def baskets(p):
    """Coiled grass baskets, as they hang on a wall: every stitch is there."""
    light("warm", 1.0)
    pal = ["#E9CF9F", "#2B1B12", p["a"], "#C98F4E"]
    ms = [mat(f"g{k}", c, rough=.6, sheen=.3) for k, c in enumerate(pal)]
    cap_ = []
    V, F = [], []
    seg, sides = 5, 8
    for i in range(seg + 1):                                       # a little stitch: a short fat capsule
        t = i / seg
        r = .5 * math.sin(math.pi * (.08 + .84 * t)) ** .5
        for j in range(sides):
            a = 2 * math.pi * j / sides
            V.append((r * math.cos(a), r * .7 * math.sin(a), t - .5))
    for i in range(seg):
        for j in range(sides):
            F.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))

    def basket(cx, cz, R, design, y=0, tilt=0):
        coil = .062
        by = {0: [], 1: [], 2: [], 3: []}
        N = int(R / coil)
        for k in range(N):
            r = (k + .6) * coil
            n = max(7, int(2 * math.pi * r / .034))
            t = (k + .5) / N
            yy = -.38 * R * (t ** 2.2)                            # a shallow bowl, its rim towards us
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (k % 2)) / n
                c = design(t, a)
                pos = (cx + r * math.cos(a), y + yy, cz + r * math.sin(a))
                by[c].append(frame(pos, (math.cos(a) + .28 * -math.sin(a), -.25 * t, math.sin(a) + .28 * math.cos(a)), (0, -1, 0), (.046, .05, coil * 1.16)))
        for c, x in by.items():
            if x:
                merged((V, F), np.array(x), ms[c])
        torus(R + .01, .045, ms[0], rot=(90, 0, 0), loc=(cx, y - .38 * R, cz))

    def d1(t, a):
        s = abs(((a * 8 / (2 * math.pi)) % 1) - .5) * 2
        if .30 < t < .62:
            return 1 if s < (t - .30) / .32 else 0
        if .68 < t < .76:
            return 2
        if .8 < t < .96:
            return 1 if s > (t - .8) / .16 else 3
        return 1 if t < .1 else 0

    def d2(t, a):
        s = abs(((a * 6 / (2 * math.pi)) % 1) - .5) * 2
        d = s + abs(2 * (t - .58) / .5)
        return 2 if d < .5 else 1 if d < .85 else (3 if t < .16 or t > .92 else 0)

    def d3(t, a):
        f = (a * 5 / (2 * math.pi) + t * 1.1) % 1
        return 1 if f < .26 else 3 if f < .5 else 0
    basket(-.62, .22, 1.18, d1, 0)
    basket(.98, .78, .74, d2, -.12)
    basket(.82, -.82, .56, d3, -.2)
    camera((0, -11, .5), (.06, 0, .08), lens=36 * 11 / 3.9)


# --- WEAVE --------------------------------------------------------------------------------------------------------------
def yarn(path, r, m, ply=3, twist=26, sides=8):
    P_ = np.array(path, float)
    T = np.gradient(P_, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    U = np.cross(T, [0, 1, 0.02])
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    W = np.cross(T, U)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))])
    out = []
    for k in range(ply):
        a = L * twist * .22 / r * .1 + 2 * math.pi * k / ply
        q = P_ + (U * np.cos(a)[:, None] + W * np.sin(a)[:, None]) * r * .52
        out.append(q)
    n = len(P_)
    A = np.array(out)
    return A, r * .62


@hero("threads", (1900, 900), 40)
def threads(p):
    """A landscape of spun yarn, strand over strand."""
    light("light", 1.1)
    cols = p["yarn"]
    order = [0, 4, 0, 1, 1, 2, 1, 2, 2, 5, 2, 3, 3, 5, 3, 3, 2, 3, 2, 1, 2, 1, 1, 4, 1, 0, 0, 4]
    N = 46
    by = {}
    for i in range(N):
        v = i / (N - 1)
        x = np.linspace(-8, 8, 420)
        z = 1.25 - 2.7 * v + .62 * np.sin(x * .62 + v * 2.6) * (1 - .3 * v) + .22 * np.sin(x * 1.35 - v * 4.5)
        y = .9 * np.cos(x * .5 + v * 3.4) - 1.1 * v
        c = order[int(v * (len(order) - 1))]
        A, r = yarn(np.stack([x, y, z], 1), .088, None, twist=30)
        by.setdefault(c, []).append((A, r))
    for c, L in by.items():
        A = np.concatenate([a for a, _ in L])
        R = np.full(A.shape[:2], L[0][1])
        o = hairs(A, R, None, mat("wool", cols[c], rough=.75, sheen=.8, sheen_tint="#FFFFFF"))
    rng = np.random.default_rng(2)                                 # fuzz
    for c, L in by.items():
        A = np.concatenate([a for a, _ in L])
        n = 9000
        i, j = rng.integers(0, len(A), n), rng.integers(1, A.shape[1] - 1, n)
        P0 = A[i, j]
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        t = (A[i, j + 1] - A[i, j - 1]) * 1.6
        pts = np.stack([P0, P0 + d * .07 + t * .5, P0 + d * .1 + t * 1.3], 1)
        hairs(pts, np.tile(np.array([.0022, .0018, .0008]), (n, 1)), None, mat("fz", cols[c], rough=.8, sheen=.5))
    camera((0, -13, 1.2), (0, 0, -.06), lens=50)


@hero("cloth", (1120, 840), 40)
def cloth(p):
    """Tapestry weave: fat weft stitches over a fine warp, in chevrons."""
    light("light", 1.0)
    cols = [mat(f"y{k}", c, rough=.8, sheen=.8) for k, c in enumerate(p["yarn"])]
    for m in cols:
        bump(m, 60, .5, .02)
    W, H = 56, 42
    seq = [0, 0, 1, 1, 1, 2, 2, 5, 3, 3, 2, 2, 1, 1, 4, 4]
    V, F, seg, sides = [], [], 8, 10
    for i in range(seg + 1):
        t = i / seg
        r = .5 * math.sin(math.pi * (.04 + .92 * t)) ** .42
        for j in range(sides):
            a = 2 * math.pi * j / sides
            V.append((r * math.cos(a), r * math.sin(a), t - .5))
    for i in range(seg):
        for j in range(sides):
            F.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
    rng = np.random.default_rng(3)
    by = {}
    for r in range(-1, H + 1):
        for c in range(-1, W + 1):
            d = abs(((c + .5) % 14) - 7) * 1.0
            k = seq[int(r + d) % len(seq)]
            x, z = c + .5 - W / 2 + (.5 if r % 2 else 0), H / 2 - r - .5
            by.setdefault(k, []).append(frame((x, rng.normal() * .03, z), (1, rng.normal() * .04, rng.normal() * .05), (0, -1, 0), (.86, 1.0, 1.12)))
    for k, x in by.items():
        merged((V, F), np.array(x), cols[k])
    bpy.ops.mesh.primitive_plane_add(size=W * 2, location=(0, .2, 0), rotation=(math.pi / 2, 0, 0))
    put(bpy.context.object, mat("warp", p["yarn"][4], rough=.9))
    for o in list(bpy.context.scene.objects):
        if o.type == "LIGHT":
            bpy.data.objects.remove(o)
    area((-50, -60, 60), size=60, power=W * W * 62, color="#FFF3E4")
    area((60, -70, -10), size=60, power=W * W * 16, color="#E4EAFF")
    bpy.context.scene.render.film_transparent = False
    camera((0, -80, 0), (0, 0, 0), ortho=W)


@hero("tassel", (420, 1100), 40)
def tassel(p):
    light("light", 1.05)
    rng = np.random.default_rng(6)
    M = metal(p)
    n = 900
    th = rng.random(n) * 2 * math.pi
    rr = rng.random(n) ** .5
    pts = np.zeros((n, 12, 3))
    for j in range(12):
        t = j / 11
        R = .20 + .16 * math.sin(min(1, t * 2.2) * math.pi / 2) + .05 * t
        w = .02 * np.sin(t * 9 + th * 5) * t
        pts[:, j] = np.stack([R * rr * np.cos(th) + w, R * rr * np.sin(th), .78 - 2.75 * t * (1 + .03 * np.sin(th * 7)) + 0 * th], 1)
    ci = (((th / (2 * math.pi)) * 9).astype(int)) % 4
    C = np.array([lin(p["yarn"][k]) for k in (1, 3, 0, 2)])[ci]
    o = [hairs(pts, np.tile(np.linspace(.020, .015, 12), (n, 1)), C, hair_mat(rough=.6, sheen=.7))]
    o += [lathe([(0, 1.28), (.14, 1.27), (.24, 1.16), (.27, 1.0), (.24, .84), (.2, .76), (0, .76)], mat("head", p["yarn"][1], rough=.7, sheen=.7), seg=72)]
    for k in range(7):
        o.append(torus(.225 + .008 * math.sin(k), .024, M if k in (0, 6) else mat("wrap", p["yarn"][4], rough=.6, sheen=.5), loc=(0, 0, .84 - .036 * k)))
    o.append(tube(spline([(0, 0, 1.24), (.02, 0, 1.9), (0, 0, 2.7)], 60), .03, mat("cord", p["yarn"][1], rough=.7, sheen=.6), sides=14))
    group(o, loc=(0, 0, -.06))
    camera((0, -12, .1), (0, 0, 0), lens=36 * 12 / 4.5)


# --- MEMORIAL -------------------------------------------------------------------------------------------------------------
@hero("candles", (900, 1080), 72)
def candles(p):
    dark = p["pal"] == "midnight"
    world("#FFF8EE", "#8D8074" if not dark else "#3A3632", .62, "#D8CCBE" if not dark else "#8E8478")
    studio(key="#FFE6C4", fill="#F4F1FF", power=.42)
    M = metal(p)
    for x, y, h, r in ((0, 0, 2.1, .44), (-.92, -.25, 1.35, .40), (.86, -.4, .86, .38)):
        wax = mat("wax", "#FFF8EA", rough=.42, coat=.25, coat_rough=.3, sss=.9, sss_radius=(1, .62, .36), sss_scale=.34)
        nt = wax.node_tree                                          # the glow of the flame in the wax, strongest at the top
        N = nt.nodes.new
        tc, sp, mr, rp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
        mr.inputs["From Min"].default_value = h - 1.0
        mr.inputs["From Max"].default_value = h
        rp.color_ramp.elements[0].color = (0, 0, 0, 1)
        rp.color_ramp.elements[1].color = srgb("#FFB65C")
        e = rp.color_ramp.elements.new(.55)
        e.color = srgb("#5A2B0C")
        nt.links.new(mr.outputs[0], rp.inputs[0])
        nt.links.new(rp.outputs[0], bsdf(wax).inputs["Emission Color"])
        bsdf(wax).inputs["Emission Strength"].default_value = .85
        prof = [(0, 0), (r, 0), (r + .01, .05), (r, h * .5), (r, h - .06), (r - .03, h), (r - .10, h - .02), (r - .2, h - .09), (0, h - .11)]
        o = [lathe(prof, wax, seg=128), tube(spline([(0, 0, h - .12), (.01, 0, h), (.03, 0, h + .1)], 12), .018, mat("wick", "#2A201A", rough=.9), sides=10)]
        o.append(lathe([(0, -.03), (r + .2, -.03), (r + .26, .03), (r + .24, .06), (r + .06, .02), (0, .02)], M, seg=128))
        group(o, loc=(x, y, -1.35))
        d = bpy.data.lights.new("fl", "POINT")
        d.energy = 26
        d.color = srgb("#FFB45E")[:3]
        d.shadow_soft_size = .07
        l = link(bpy.data.objects.new("fl", d))
        l.location = (x, y, -1.35 + h + .28)
    camera((0, -11, 1.3), (0, 0, .12), lens=36 * 11 / 3.9)


@hero("flame", (260, 420), 96)
def flame(p):
    world("#000000", "#000000", 0)
    m = bpy.data.materials.new("flame")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    out, mix, tr, em, tc, sp, mr, rp, lw, ml = (N(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB", "ShaderNodeLayerWeight", "ShaderNodeMapRange"))
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = -1
    mr.inputs["From Max"].default_value = 1.6
    cr = rp.color_ramp
    cr.elements[0].color, cr.elements[1].color = srgb("#4E7BFF"), srgb("#FF8A2A")
    for q, c in ((.16, "#FFA23C"), (.34, "#FFD56E"), (.58, "#FFF0B4")):
        cr.elements.new(q).color = srgb(c)
    nt.links.new(mr.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs[0])
    em.inputs[1].default_value = 1.15
    lw.inputs["Blend"].default_value = .55
    nt.links.new(lw.outputs["Facing"], ml.inputs["Value"])
    ml.inputs["From Min"].default_value = .25
    ml.inputs["From Max"].default_value = .98
    ml.inputs["To Min"].default_value = .96
    ml.inputs["To Max"].default_value = 0
    nt.links.new(ml.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    s = spline([(0, 0, -1), (.28, 0, -.92), (.5, 0, -.5), (.5, 0, -.05), (.34, 0, .5), (.15, 0, 1.05), (.04, 0, 1.45), (0, 0, 1.6)], 120)
    lathe([(max(q[0], 0), q[2]) for q in s], m, seg=96)
    camera((0, -10, .3), (0, 0, .3), lens=36 * 10 / 3.0)


def bouquet(p, flowers, leaves, buds, seed=1):
    light("light", 1.0)
    white = mat("petal", "#FFFFFF", rough=.42, coat=.2, coat_rough=.3, sss=.55, sss_radius=(1, .95, .8), sss_scale=.12)
    M = {"W": white, "M": mat("anther", "#C98A3A", rough=.7), "N": mat("st", "#9DB36A", rough=.45)}
    gr = mat("leaf", "#5F8354", rough=.42, coat=.35, coat_rough=.3, sss=.15)
    for loc, rot, s in flowers:
        group(lily(M, L=1.16), loc=loc, rot=rot, scale=s)
    for loc, rot, L, w in leaves:
        q = petal(L, w, .5, gr, cup=.22)
        q.location = loc
        q.rotation_euler = [math.radians(a) for a in rot]
    for a, b in buds:
        S = spline([a, tuple((np.array(a) + np.array(b)) / 2 + np.array([.05, 0, .12])), b], 30)
        tube(S, .024, M["N"], sides=10)
        d = np.array(b) - S[-4]
        ang = math.degrees(math.atan2(d[0], d[2]))
        pr = spline([(0, 0, -.06), (.085, 0, .06), (.1, 0, .24), (.05, 0, .46), (0, 0, .54)], 40)
        lathe([(max(q[0], 0), q[2]) for q in pr], mat("bud", "#F1F4E2", rough=.45, sss=.4, sss_scale=.1), seg=40, loc=b, rot=(0, ang, 0))


@hero("lilies", (1100, 1000), 48)
def lilies(p):
    bouquet(p, [((-.25, -.5, .1), (58, 0, 20), .92), ((.95, -.2, .62), (48, 24, -30), .74), ((-1.25, -.1, .72), (50, -22, 60), .7), ((.72, -.3, -.72), (72, 20, 10), .66), ((-1.15, -.25, -.62), (74, -24, 30), .62)],
            [((-.2, .2, -.1), (70, 150, 10), 1.7, .2), ((.1, .2, 0), (64, 30, 0), 1.9, .2), ((0, .3, 0), (80, -55, 0), 1.9, .2), ((0, .3, -.1), (80, 88, 0), 1.6, .18), ((0, .35, .1), (74, -120, 0), 1.9, .2), ((0, .3, 0), (80, 205, 0), 1.7, .2), ((.2, .35, .1), (74, -20, 0), 2.0, .18)],
            [((.1, .1, .5), (.5, .0, 1.62)), ((-.3, .1, .5), (-.55, .05, 1.55)), ((.6, .1, .1), (1.85, .0, .0))])
    camera((0, -11, .5), (.1, 0, .22), lens=36 * 11 / 4.5)


@hero("sprig", (760, 1100), 48)
def sprig(p):
    """A tall stem of lilies, for the side of the page."""
    S = spline([(.9, .2, -2.3), (.35, .2, -1.0), (0, .1, .2), (-.25, .1, 1.4)], 60)
    bouquet(p, [((.05, -.35, -.05), (60, 0, 15), .86), ((-.55, -.2, .95), (52, -24, 50), .66), ((.66, -.2, .78), (52, 26, -30), .62)],
            [((.25, .2, -.7), (76, 30, 0), 1.5, .17), ((.3, .25, -1.0), (76, 160, 0), 1.5, .17), ((.1, .2, -.3), (76, 185, 0), 1.3, .15), ((.5, .2, -1.4), (74, 20, 0), 1.2, .15)],
            [((-.2, .1, 1.2), (-.45, .05, 1.95)), ((-.15, .1, 1.1), (.28, .05, 1.85))])
    tube(S, .034, mat("s", "#7F9C5A", rough=.5), sides=12)
    camera((0, -12, .4), (.05, 0, -.05), lens=36 * 12 / 4.9)


@hero("petal1", (220, 220), 48)
def petal1(p):
    light()
    q = inflate(round_poly([(-1, -.1), (-.45, .42), (.3, .52), (.92, .2), (1, -.12), (.5, -.46), (-.3, -.44)], .32, 10), h=.10, m=mat("petal", "#FFFFFF", rough=.45, coat=.2, sss=.5, sss_scale=.12), res=70, back=.2)
    q.data.transform(Matrix.Rotation(0, 4, "X"))
    for v in q.data.vertices:
        v.co.y += .34 * v.co.x ** 2 + .30 * v.co.z ** 2
    group([q], rot=(-24, 22, -20))
    camera((0, -9, .8), (0, .1, 0), lens=130)


# --- THE MAP: every template's venue section -------------------------------------------------------------------------------------
@hero("map", (1200, 700), 48)
def map_(p):
    dark = p.get("dark")
    light("light", 1.0)
    A, B, M = p["a"], p["b"], metal(p)
    land = mat("land", mix(p["w"], B, .22), rough=.7, coat=.15)
    road = mat("road", "#FFFFFF", rough=.55)
    park = mat("park", "#A9C78F", rough=.8)
    water = mat("water", "#A8D4EE", rough=.08, coat=1)
    wall = [mat("w1", "#FFFFFF", rough=.55, coat=.3), mat("w2", mix(A, "#FFFFFF", .66), rough=.55, coat=.3), mat("w3", mix(B, "#FFFFFF", .45), rough=.55, coat=.3)]
    roof = [mat("r1", A, rough=.35, coat=.7), mat("r2", mix(A, "#FFFFFF", .35), rough=.4, coat=.6), mat("r3", mix(B, "#7A5A40", .12), rough=.4, coat=.6)]
    o = [box(9.4, 5.0, .34, land, bevel=.16, loc=(0, 0, -.17)), box(9.5, 5.1, .1, M, bevel=.04, loc=(0, 0, -.33))]

    def ribbon_(pts, w, m, z):
        S = spline([(x, y, z) for x, y in pts], 120)
        return strip([tuple(q) for q in S], w, m, thick=.03, normal=lambda i, t: tuple(np.cross(np.gradient(S, axis=0)[i], [0, 0, 1])), nw=6)
    o += [ribbon_([(-4.68, -1.35), (-2.4, -1.15), (-.4, -.3), (1.6, .35), (4.68, .15)], .52, road, .02), ribbon_([(-1.35, 2.48), (-1.0, 1.0), (-.25, -.25), (.9, -1.5), (1.2, -2.48)], .40, road, .022),
          ribbon_([(2.1, .42), (2.7, 1.3), (3.0, 2.48)], .30, road, .021), ribbon_([(-4.68, 1.2), (-3.0, .95), (-1.15, 1.25)], .30, road, .021),
          ribbon_([(1.9, -2.49), (2.7, -1.7), (3.7, -1.5), (4.69, -1.0)], .78, water, .012)]
    for k in range(12):
        t = k / 12
        o.append(box(.16, .035, .01, mat("dash", mix(A, "#FFFFFF", .5), rough=.6), bevel=0, loc=(-4.2 + 8.2 * t, np.interp(-4.2 + 8.2 * t, [-4.68, -2.4, -.4, 1.6, 4.68], [-1.35, -1.15, -.3, .35, .15]), .042)))
    for x, y, rx, ry in ((-3.1, 1.82, 1.15, .42), (.55, 1.45, .85, .68), (-2.75, -2.0, .9, .34)):
        o.append(inflate([(x_ * rx, z_ * ry) for x_, z_ in circle_pts(1, 50)], h=.05, m=park, res=70, loc=(x, y, .0), rot=(-90, 0, 0)))
    rng = np.random.default_rng(5)
    tr = [mat("t1", "#7FA866", rough=.6, coat=.2), mat("t2", "#9CC07F", rough=.6, coat=.2), mat("t3", mix(A, "#FFFFFF", .3), rough=.55, coat=.2)]
    trunk = mat("trunk", "#A57B52", rough=.7)

    def tree(x, y, s, m):
        o.append(cyl(.035 * s, .3 * s, trunk, seg=12, loc=(x, y, .15 * s)))
        o.append(sphere(.19 * s, m, seg=28, rings=16, loc=(x, y, .42 * s), scale=(1, 1, 1.2)))
    for (x, y, rx, ry), n in (((-3.1, 1.82, 1.0, .3), 9), ((.55, 1.45, .7, .5), 9), ((-2.75, -2.0, .75, .22), 6)):
        for _ in range(n):
            a, r_ = rng.random() * 6.28, rng.random() ** .5
            tree(x + rx * r_ * math.cos(a), y + ry * r_ * math.sin(a), .8 + .7 * rng.random(), tr[rng.integers(0, 3)])
    for x, y, rz, w, d, h, k in ((-3.9, -.45, 8, .7, .6, .52, 0), (-2.9, -.28, 8, .62, .58, .74, 1), (-1.9, .28, 14, .74, .6, .5, 2), (-3.9, .3, 2, .6, .5, .62, 2), (-.95, -1.55, 20, .78, .62, .6, 1), (-1.85, -1.95, 6, .6, .55, .82, 0), (.15, -2.1, 24, .6, .5, .5, 2),
                                 (1.9, 1.35, -10, .62, .6, .9, 0), (3.72, .88, 4, .74, .6, .6, 1), (3.75, 1.75, 4, .66, .58, .84, 2), (1.1, -.72, 24, .66, .55, .66, 0), (2.3, -.52, 4, .72, .58, .54, 1), (3.5, -.5, 2, .62, .55, .76, 2), (-.1, 2.1, 10, .5, .44, .44, 1)):
        b = [box(w, d, h, wall[k], bevel=.04, loc=(0, 0, h / 2))]
        rf = mesh("roof", [(-w * .56, -d * .58, h), (w * .56, -d * .58, h), (w * .56, d * .58, h), (-w * .56, d * .58, h), (-w * .5, 0, h + .3), (w * .5, 0, h + .3)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)], roof[k], smooth_=False)
        bev(rf, .03, 3)
        b.append(rf)
        win = mat("win", "#FFE7B0", rough=.2, emit="#FFDFA0", emit_strength=.35)
        for i in (-1, 1):
            b.append(box(w * .2, .02, h * .3, win, bevel=.01, loc=(i * w * .24, -d / 2 - .005, h * .55)))
        group(b, loc=(x, y, 0), rot=(0, 0, rz))
    for r_, m_ in ((.52, mat("h1", mix(A, "#FFFFFF", .55), rough=.5)), (.34, mat("h2", "#FFFFFF", rough=.4))):
        o.append(cyl(r_, .05, m_, bevel=.02, loc=(.02, -.12, .05 + .03 * (r_ < .5))))
    camera((0, -13.5, 9.2), (0, -.12, .06), lens=36 * 16.3 / 11.9)


def mix(a, b, t):
    A, B = (np.array([int(x.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]) for x in (a, b))
    return "#" + "".join(f"{int(round(v)):02X}" for v in A + (B - A) * t)


if __name__ == "__main__":
    main()
