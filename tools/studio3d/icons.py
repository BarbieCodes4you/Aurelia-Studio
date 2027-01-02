"""The icon set, as little 3D objects. Each function builds one icon from the materials of a template."""
from kit import *
import json

PX = 224


def flame_mat(lo=.42, hi=1.2):
    """A flame: orange at the foot, butter yellow in its body, orange again at the tip."""
    m = mat("F", "#FFB23E", rough=.35, coat=.6)
    nt = m.node_tree
    N = nt.nodes.new
    tc, sp, mr, rp = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ"), N("ShaderNodeMapRange"), N("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
    cr = rp.color_ramp
    cr.elements[0].color, cr.elements[1].color = srgb("#FF7A1A"), srgb("#FF8A1F")
    for q, k in ((.3, "#FFC23A"), (.55, "#FFE27A"), (.78, "#FFB433")):
        cr.elements.new(q).color = srgb(k)
    nt.links.new(mr.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], bsdf(m).inputs["Base Color"])
    nt.links.new(rp.outputs[0], bsdf(m).inputs["Emission Color"])
    bsdf(m).inputs["Emission Strength"].default_value = .75
    return m


def mats(s):
    """s: {a, b, metal, w, d, finish}"""
    f = s.get("finish", "lacquer")
    kw = {"lacquer": dict(rough=.3, coat=1.0, coat_rough=.04),
          "jelly": dict(rough=.16, trans=.45, ior=1.3, coat=1.0, coat_rough=.02, sss=.35, sss_scale=.25),
          "satin": dict(rough=.4, sheen=.5, aniso=.4, coat=.3, coat_rough=.25),
          "clay": dict(rough=.62, sss=.25, sss_scale=.12, sheen=.25, coat=.12, coat_rough=.4),
          "enamel": dict(rough=.2, coat=1.0, coat_rough=.02),
          "leather": dict(rough=.42, coat=.5, coat_rough=.3),
          "porcelain": dict(rough=.3, coat=.8, coat_rough=.12, sss=.3, sss_scale=.1),
          "holo": dict(rough=.1, metal=1.0, film=430, film_ior=1.7)}[f]
    metal = {"gold": ("#FFC65C", .14), "rose": ("#F7B098", .15), "silver": ("#E8EAF0", .12), "chrome": ("#F4F5FA", .05),
             "champagne": ("#F0D6A4", .16), "copper": ("#E58F5C", .18), "softgold": ("#DDBE86", .26)}[s.get("metal", "gold")]
    M = {"A": mat("A", s["a"], **kw), "B": mat("B", s["b"], **kw), "M": mat("M", metal[0], rough=metal[1], metal=1.0),
         "W": mat("W", s.get("w", "#FFF9F0"), rough=.32, coat=.8, coat_rough=.1, sss=.2, sss_scale=.08),
         "D": mat("D", s.get("d", "#2A2420"), rough=.25, coat=1),
         "G": mat("G", s.get("g", "#FFFFFF"), rough=.02, trans=1.0, ior=1.3),
         "L": mat("L", s.get("l", "#F7C76A"), rough=.05, trans=.85, ior=1.33),
         "F": flame_mat(),
         "N": mat("N", "#6E8F4E", rough=.45, coat=.3)}
    return M


def i_cal(M):
    o = [box(1.72, .46, 1.56, M["W"], bevel=.17, loc=(0, 0, -.1)), box(1.76, .5, .5, M["A"], bevel=.17, loc=(0, 0, .52))]
    for x in (-.44, .44):
        o.append(capsule((x, 0, .58), (x, 0, 1.0), .085, M["M"]))
    for r, z in enumerate((.02, -.34, -.66)):
        for c, x in enumerate((-.5, -.17, .17, .5)):
            if (r, c) in ((1, 2), (1, 3), (2, 2), (2, 3)):
                continue
            o.append(sphere(.07, M["M"] if (r + c) % 3 == 0 else M["B"], seg=24, rings=12, loc=(x, -.24, z), scale=(1, .45, 1)))
    o.append(inflate(heart_pts(.33), h=.14, m=M["A"], res=70, loc=(.34, -.25, -.48)))
    return o, (4, 0, -24)


def i_clock(M):
    o = [cyl(1.0, .46, M["A"], bevel=.16, rot=(90, 0, 0)), cyl(.78, .1, M["W"], bevel=.04, rot=(90, 0, 0), loc=(0, -.22, 0)),
         torus(.8, .05, M["M"], rot=(90, 0, 0), loc=(0, -.245, 0))]
    for k in range(12):
        a = math.radians(30 * k)
        big = k % 3 == 0
        o.append(sphere(.055 if big else .03, M["M"], seg=20, rings=10, loc=(.62 * math.sin(a), -.28, .62 * math.cos(a)), scale=(1, .6, 1)))
    o += [capsule((0, -.31, 0), (0, -.31, .44), .045, M["D"]), capsule((0, -.34, 0), (.3, -.34, .16), .045, M["D"]), sphere(.085, M["M"], loc=(0, -.35, 0))]
    o += [cyl(.14, .2, M["M"], bevel=.04, loc=(0, 0, 1.1)), torus(.15, .04, M["M"], rot=(90, 0, 0), loc=(0, 0, 1.3))]
    return o, (6, 0, -26)


def i_pin(M):
    prof = [(0, -1.22)]
    R = .82
    for i in range(1, 15):                                     # the taper into the ball
        t = i / 14
        prof.append((R * math.sin(t * math.radians(62)) * (t ** .45), -1.22 + t * (1.22 + .28 - R * math.cos(math.radians(118 - 62)) + .13)))
    for i in range(0, 33):
        a = math.radians(-28 + 118 * i / 32)
        prof.append((R * math.cos(a) if i < 32 else 0, .36 + R * math.sin(a)))
    o = [lathe(prof, M["A"], seg=96), cyl(.43, .22, M["W"], bevel=.08, rot=(90, 0, 0), loc=(0, -.72, .38)),
         torus(.43, .05, M["M"], rot=(90, 0, 0), loc=(0, -.78, .38)), inflate(heart_pts(.245), h=.10, m=M["A"], res=70, loc=(0, -.83, .40))]
    o += [torus(.46, .035, M["M"], loc=(0, 0, -1.2)), torus(.78, .022, M["M"], loc=(0, 0, -1.22))]
    return o, (4, 0, -20)


def i_rings(M, scale=1.0):
    def band(R, r, m):
        prof = [(R + r * math.cos(a) * .9, r * 1.55 * math.sin(a)) for a in [2 * math.pi * i / 28 for i in range(29)]]
        return lathe(prof, m, seg=160)
    a = band(.78, .11, M["M"])
    a.rotation_euler = (math.radians(86), 0, math.radians(16))
    a.location = (-.44, .0, -.2)
    b = band(.78, .11, M["M"])
    b.rotation_euler = (math.radians(74), math.radians(22), math.radians(-42))
    b.location = (.42, .02, -.12)
    dia = mat("dia", "#FFFFFF", rough=0, trans=1, ior=2.2)
    top = Vector((-.44, 0, -.2)) + Vector((0, 0, .9))
    d = diamond(dia, .3, loc=(top.x, top.y, top.z + .22), rot=(10, 0, 10))
    o = [a, b, d]
    for k in range(4):
        ang = math.radians(45 + 90 * k)
        o.append(capsule((top.x + .1 * math.cos(ang), top.y + .1 * math.sin(ang), top.z - .03), (top.x + .25 * math.cos(ang), top.y + .25 * math.sin(ang), top.z + .25), .028, M["M"]))
    return o, (0, 0, 0)


def coupe(M):
    """A champagne coupe: clear bowl, golden wine, metal rim."""
    gl_ = thin_glass(body=.10, edge=1.0)
    bowl = [(.05, 0), (.24, .03), (.50, .14), (.72, .33), (.80, .54), (.805, .62), (.77, .62), (.755, .54), (.68, .36), (.47, .19), (.22, .09), (0, .07)]
    wine = mat("wine", "#F6BE4C", rough=.08, coat=1, trans=.25, ior=1.2, sss=.3, sss_scale=.2, emit="#F0A92E", emit_strength=.22)
    o = [lathe(bowl, gl_, seg=96), torus(.79, .032, M["M"], loc=(0, 0, .62)),
         lathe([(0, .10), (.22, .12), (.47, .22), (.665, .39), (.72, .50), (.70, .515), (0, .515)], wine, seg=96),
         lathe([(0, -1.14), (.50, -1.14), (.53, -1.10), (.34, -1.05), (.10, -.98), (.055, -.8), (.055, -.2), (.1, -.03), (.12, .03), (0, .05)], M["M"], seg=96)]
    for x, y, r in ((-.3, -.2, .05), (.1, -.35, .035), (.3, .1, .05), (-.05, .15, .04)):
        o.append(sphere(r, M["W"], seg=20, rings=12, loc=(x, y, .53)))
    return o


def i_glass(M):
    g1 = group(coupe(M), rot=(0, 20, 0), loc=(-.62, 0, .0), scale=1.02)
    g2 = group(coupe(M), rot=(0, -20, 0), loc=(.62, .1, .0), scale=1.02)
    o = [g1, g2]
    for x, z, r in ((-.1, 1.0, .075), (.16, 1.18, .055), (.0, 1.36, .04), (-.32, 1.22, .045), (.36, 1.02, .04)):
        o.append(sphere(r, M["M"], loc=(x, -.1, z)))
    return o, (10, 0, -8)


def i_cloche(M):
    dome = [(1.0, -.28), (1.02, -.22)] + [(.98 * math.cos(math.radians(a)), -.2 + .92 * math.sin(math.radians(a))) for a in range(0, 91, 5)]
    o = [lathe(dome, M["M"], seg=128), sphere(.13, M["M"], loc=(0, 0, .86)), cyl(.06, .14, M["M"], loc=(0, 0, .74)),
         lathe([(0, -.44), (.9, -.44), (1.26, -.33), (1.28, -.27), (1.22, -.27), (.9, -.36), (0, -.36)], M["A"], seg=128), torus(1.0, .035, M["M"], loc=(0, 0, -.27))]
    return o, (16, 0, 0)


def i_dress(M):
    seg, V, F = 220, [], []
    prof = [(.34, .62), (.31, .42), (.27, .2), (.25, .06), (.34, -.14), (.5, -.44), (.68, -.78), (.84, -1.08), (.9, -1.2)]
    for i, (r, z) in enumerate(prof):
        p = max(0, (i - 3) / 5)
        for s in range(seg):
            a = 2 * math.pi * s / seg
            rr = r * (1 + .11 * p * math.cos(13 * a) + .03 * p * math.cos(29 * a + 1))
            zz = z + (.10 * math.cos(a * 2) * 0 if i else .09 * abs(math.sin(a)) ** 2)
            V.append((rr * math.cos(a), rr * .62 * math.sin(a), zz))
    for i in range(len(prof) - 1):
        for s in range(seg):
            t = (s + 1) % seg
            F.append((i * seg + s, i * seg + t, (i + 1) * seg + t, (i + 1) * seg + s))
    d = mesh("dress", V, F, M["A"])
    sm = d.modifiers.new("solid", "SOLIDIFY")
    sm.thickness = .03
    subdiv(d, 1)
    o = [d, lathe([(.255, .1), (.285, .08), (.285, -.02), (.255, -.05)], M["M"], seg=64, scale=(1, .66, 1))]
    o += [curve([(-.2, -.1, .62), (-.24, -.02, .84), (-.16, .06, .98)], .022, M["A"]), curve([(.2, -.1, .62), (.24, -.02, .84), (.16, .06, .98)], .022, M["A"])]
    o += [curve([(-.66, 0, .72), (-.4, 0, .9), (0, 0, 1.04), (.4, 0, .9), (.66, 0, .72)], .045, M["M"]),
          curve([(0, 0, 1.02), (0, 0, 1.16), (.1, 0, 1.24), (.14, 0, 1.36), (.02, 0, 1.46), (-.1, 0, 1.38)], .032, M["M"])]
    return [group(o, scale=.9, loc=(0, 0, -.06))], (4, 0, -18)


def i_mail(M):
    o = [box(1.96, .2, 1.34, M["W"], bevel=.09)]
    flap = round_poly([(-.95, .62), (.95, .62), (.0, -.2)], .12)
    o.append(outline(flap, depth=.1, bevel=.04, m=M["B"], loc=(0, -.13, 0)))
    for s in (-1, 1):
        o.append(capsule((s * .9, -.1, -.58), (s * .2, -.1, -.02), .014, M["M"]))
    o.append(cyl(.27, .12, M["A"], bevel=.05, rot=(90, 0, 0), loc=(0, -.2, -.1)))
    o.append(inflate(heart_pts(.17), h=.06, m=M["M"], res=60, loc=(0, -.265, -.1)))
    return o, (8, 0, -24)


def i_seat(M):
    o = [box(1.02, .94, .2, M["A"], bevel=.1, loc=(0, 0, -.16)), box(1.06, .98, .06, M["M"], bevel=.03, loc=(0, 0, -.3))]
    for x in (-.46, .46):
        o.append(capsule((x, -.42, -.3), (x * 1.06, -.46, -1.18), .05, M["M"]))
        o.append(curve([(x, .42, -1.18), (x, .42, -.2), (x, .5, .5), (x * .96, .54, 1.0)], .05, M["M"]))
    o.append(curve([(-.45, .54, 1.0), (-.25, .56, 1.18), (0, .57, 1.24), (.25, .56, 1.18), (.45, .54, 1.0)], .05, M["M"]))
    o.append(capsule((-.45, .48, .3), (.45, .48, .3), .035, M["M"]))
    for x in (-.22, 0, .22):
        o.append(capsule((x, .48, .3), (x, .56, 1.16 if x else 1.22), .03, M["M"]))
    o.append(capsule((-.47, -.43, -.78), (.47, -.43, -.78), .03, M["M"]))
    return [group(o, scale=.92)], (10, 0, -30)


def i_camera(M):
    o = [box(1.9, .6, 1.2, M["A"], bevel=.2, loc=(0, 0, -.1)), box(.72, .46, .3, M["A"], bevel=.1, loc=(-.02, 0, .56)),
         cyl(.5, .3, M["M"], bevel=.06, rot=(90, 0, 0), loc=(0, -.4, -.1)), cyl(.41, .34, M["D"], bevel=.05, rot=(90, 0, 0), loc=(0, -.42, -.1))]
    lens = mat("lens", "#3D4C8C", rough=.02, coat=1, film=520, film_ior=1.9, metal=.5)
    o += [sphere(.34, lens, loc=(0, -.5, -.1), scale=(1, .42, 1)), torus(.36, .025, M["M"], rot=(90, 0, 0), loc=(0, -.6, -.1))]
    o += [cyl(.13, .14, M["M"], bevel=.03, loc=(.62, 0, .56)), box(.34, .1, .18, M["W"], bevel=.05, loc=(.64, -.3, .28)), box(1.92, .62, .1, M["M"], bevel=.03, loc=(0, 0, -.52))]
    return o, (10, 0, -26)


def i_key(M):
    k = [torus(.34, .1, M["M"], rot=(90, 0, 0), loc=(0, 0, .72)), torus(.15, .055, M["M"], rot=(90, 0, 0), loc=(0, 0, .72)), cyl(.085, 1.5, M["M"], loc=(0, 0, -.35)),
         cyl(.14, .1, M["M"], bevel=.03, loc=(0, 0, .3)), cyl(.12, .07, M["M"], bevel=.02, loc=(0, 0, .16)),
         box(.36, .1, .17, M["M"], bevel=.03, loc=(.2, 0, -.94)), box(.28, .1, .14, M["M"], bevel=.03, loc=(.16, 0, -.64))]
    g = group(k, rot=(0, -24, 0), loc=(.34, -.1, .12))
    tag = [outline(round_poly([(-.44, -.72), (.44, -.72), (.44, .34), (.2, .62), (-.2, .62), (-.44, .34)], .14), depth=.16, bevel=.06, m=M["A"], holes=[circle_pts(.09, 24, 0, .4)]),
           torus(.1, .03, M["M"], rot=(90, 0, 0), loc=(0, -.08, .4)), inflate(heart_pts(.24), h=.08, m=M["W"], res=60, loc=(0, -.09, -.2))]
    t = group(tag, rot=(0, 20, 0), loc=(-.52, .12, -.2))
    return [g, t, curve([(-.42, .1, .2), (-.36, .0, .6), (-.08, -.04, .78), (.0, -.02, .9)], .03, M["M"])], (4, 0, -12)


def loops(m, s=1.0, r=.13):
    """A simple gift bow: two rounded loops and a knot."""
    out = []
    for d in (-1, 1):
        p = [(0, 0, 0), (d * .3 * s, -.05, .36 * s), (d * .68 * s, -.02, .44 * s), (d * .78 * s, .02, .16 * s), (d * .42 * s, .03, .0), (0, .02, 0)]
        out.append(curve(p, r=.02, m=m, flat=r, closed=False))
    return out + [sphere(.12 * s, m, scale=(1, 1.15, .9), loc=(0, 0, .04))]


def i_gift(M):
    o = [box(1.5, 1.5, 1.12, M["A"], bevel=.1, loc=(0, 0, -.42)), box(1.66, 1.66, .36, M["A"], bevel=.1, loc=(0, 0, .26)),
         box(.3, 1.53, 1.13, M["M"], bevel=.02, loc=(0, 0, -.42)), box(1.53, .3, 1.13, M["M"], bevel=.02, loc=(0, 0, -.42)),
         box(.3, 1.69, .37, M["M"], bevel=.02, loc=(0, 0, .262)), box(1.69, .3, .37, M["M"], bevel=.02, loc=(0, 0, .262))]
    b = group(loops(M["M"], 1.05, .15), loc=(0, 0, .46), rot=(0, 0, 12))
    return [group(o + [b], scale=.88, loc=(0, 0, .0))], (20, 0, -32)


def bubble(w, h, side=1):
    p = rrect(w, h, min(w, h) * .42, 12)
    tail = [(side * w * .30, -h / 2), (side * w * .44, -h / 2 - .32), (side * w * .08, -h / 2)]
    # splice the tail into the lower edge
    pts = [q for q in p if not (q[1] <= -h / 2 + 1e-6 and min(tail[0][0], tail[2][0]) < q[0] < max(tail[0][0], tail[2][0]))]
    low = [i for i, q in enumerate(pts) if abs(q[1] + h / 2) < 1e-6]
    i = low[len(low) // 2 - 1] if low else len(pts) - 1
    t = tail if side < 0 else list(reversed(tail))
    return pts[:i + 1] + t + pts[i + 1:]


def i_chat(M):
    o = [inflate(bubble(1.5, 1.1, 1), h=.3, m=M["B"], res=130, loc=(.34, .34, .4), power=.35),
         inflate(bubble(1.72, 1.24, -1), h=.34, m=M["A"], res=150, loc=(-.2, -.12, -.16), power=.35),
         inflate(heart_pts(.4), h=.17, m=M["W"], res=80, loc=(-.2, -.46, -.18))]
    return o, (6, 0, -16)


def i_music(M):
    o = [capsule((-.52, 0, -.6), (-.52, 0, .7), .075, M["M"]), capsule((.62, 0, -.44), (.62, 0, .92), .075, M["M"]),
         outline(round_poly([(-.6, .44), (.7, .68), (.7, 1.02), (-.6, .78)], .07), depth=.26, bevel=.09, m=M["A"])]
    for x, z in ((-.78, -.66), (.36, -.5)):
        o.append(sphere(.38, M["A"], loc=(x, 0, z), scale=(1.0, .74, .76), rot=(0, -20, 0)))
    return [group(o, loc=(.04, 0, -.1), scale=1.02)], (6, 0, -22)


def i_mic(M):
    head = sphere(.5, M["M"], seg=40, rings=24, loc=(0, 0, .74))
    w = head.modifiers.new("wire", "WIREFRAME")
    w.thickness = .035
    inner = sphere(.46, M["D"], loc=(0, 0, .74))
    o = [head, inner, torus(.5, .07, M["M"], loc=(0, 0, .6)), lathe([(.4, .42), (.44, .34), (.36, -.2), (.26, -1.2), (.2, -1.28), (0, -1.28)], M["A"], seg=72),
         torus(.4, .045, M["M"], loc=(0, 0, .36)), torus(.285, .03, M["M"], loc=(0, 0, -.95)), sphere(.06, M["W"], loc=(0, -.37, .02))]
    return [group(o, rot=(0, 34, 0), scale=.96, loc=(-.02, 0, .06))], (4, 0, -10)


def i_star(M):
    o = [inflate(round_poly(star_pts(5, 1.1, .54), .17), h=.4, m=M["M"], res=170), inflate(round_poly(star_pts(5, .42, .21), .07), h=.16, m=M["A"], res=90, loc=(.86, -.3, -.74), rot=(0, 18, 0)),
         inflate(round_poly(star_pts(5, .28, .14), .05), h=.11, m=M["B"], res=70, loc=(-.92, -.3, .78), rot=(0, -14, 0))]
    return o, (6, 0, -20)


def spark_pts(R=1.0, k=2.6, n=120):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        r = R / (abs(c) ** (2 / k) + abs(s) ** (2 / k)) ** (k / 2)
        out.append((r * c, r * s))
    return out


def i_spark(M):
    o = [inflate(spark_pts(1.12, 3.1), h=.34, m=M["A"], res=180), inflate(spark_pts(.46, 3.1), h=.15, m=M["M"], res=90, loc=(.82, -.2, .74)),
         sphere(.12, M["M"], loc=(-.72, -.2, -.66)), sphere(.08, M["B"], loc=(.66, -.2, -.72))]
    return o, (6, 0, -20)


def i_candle(M):
    wax = [(0, -.9), (.42, -.9), (.44, -.86), (.44, .28), (.4, .36), (.34, .33), (.2, .25), (0, .24)]
    fl = lathe([(max(q[0], 0), q[2]) for q in [Vector(v) for v in bez((0, 0, .40), (.34, 0, .46), (.24, 0, .84), (0, 0, 1.24), 30)]], M["F"], seg=48)
    o = [lathe(wax, M["W"], seg=96), capsule((0, 0, .22), (0, 0, .46), .02, M["D"]), fl,
         lathe([(0, -1.04), (.62, -1.04), (.74, -.92), (.72, -.84), (.56, -.88), (0, -.88)], M["M"], seg=96), torus(.445, .03, M["M"], loc=(0, 0, -.3))]
    for a, z in ((200, -.02), (250, .08), (300, -.1)):
        r = math.radians(a)
        o.append(capsule((.44 * math.cos(r), .44 * math.sin(r), .28), (.45 * math.cos(r), .45 * math.sin(r), z), .06, M["W"]))
    return o, (10, 0, 0)


def petal(L=1.1, W=.42, curl=.55, m=None, n=22, w=12, cup=.16, tip=1.0):
    """One lily petal along +X, curling back at the tip, with a soft central ridge."""
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        wid = W * math.sin(math.pi * min(1, t * .94 + .06)) ** .75 * (1 - .15 * t)
        x = L * (math.sin(t * 1.45) / math.sin(1.45))
        z = .46 * L * math.sin(t * math.pi * .58) - curl * t ** 3.2 * L
        for j in range(w + 1):
            v = j / w * 2 - 1
            ru = .03 * math.sin(t * 9 + v * 2) * abs(v)
            V.append((x, v * wid, z + cup * (v * v) * wid * 2 + ru - .03 * math.exp(-(v * 5) ** 2)))
    for i in range(n):
        for j in range(w):
            a = i * (w + 1) + j
            F.append((a, a + 1, a + w + 2, a + w + 1))
    o = mesh("petal", V, F, m)
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = .014
    subdiv(o, 1)
    return o


def lily(M, petals=6, L=1.1):
    out = []
    for k in range(petals):
        p = petal(L * (1 if k % 2 == 0 else .94), .25 if k % 2 == 0 else .31, .5, M["W"])
        p.rotation_euler = (0, math.radians(-16), math.radians(360 / petals * k + (k % 2) * 4))
        out.append(p)
    for k in range(6):
        a = math.radians(60 * k + 28)
        e = (.42 * math.cos(a), .42 * math.sin(a), .66)
        out.append(curve([(0, 0, .02), (.16 * math.cos(a), .16 * math.sin(a), .4), e], .014, M["N"]))
        an = sphere(.06, M["M"], loc=e, scale=(1.5, .6, .6), rot=(0, 20, math.degrees(a) + 80))
        out.append(an)
    out.append(curve([(0, 0, 0), (.02, .02, .4), (.0, .03, .8)], .024, M["N"]))
    out.append(sphere(.05, M["N"], loc=(0, .03, .82)))
    return out


def i_lily(M):
    f = group(lily(M, L=1.16), rot=(50, 0, 14), loc=(0, -.1, .1), scale=1.02)
    return [f, curve([(0, .1, .0), (.05, .2, -.5), (-.1, .2, -1.2)], .05, M["N"])], (0, 0, 0)


def i_cup(M):
    cupp = [(0, -.5), (.34, -.5), (.4, -.46), (.6, -.2), (.74, .16), (.78, .46), (.74, .46), (.7, .18), (.56, -.15), (.36, -.4), (0, -.42)]
    o = [lathe(cupp, M["W"], seg=120), torus(.76, .02, M["M"], loc=(0, 0, .46)), lathe([(0, .3), (.72, .3), (.72, .26), (0, .2)], M["A"], seg=96),
         curve([(.7, 0, .28), (1.02, 0, .3), (1.12, 0, .04), (.94, 0, -.16), (.6, 0, -.16)], .07, M["W"]),
         lathe([(0, -.62), (.7, -.62), (1.08, -.5), (1.1, -.45), (.7, -.54), (0, -.54)], M["M"], seg=128)]
    o.append(inflate(heart_pts(.26), h=.02, m=M["W"], res=60, loc=(0, 0, .305), rot=(-90, 0, 20)))
    return [group(o, loc=(-.08, 0, .08))], (24, 0, 24)


def i_book(M):
    o = []
    for s in (-1, 1):
        V, F, n = [], [], 24
        for i in range(n + 1):
            t = i / n
            x = s * t * 1.12
            z = .2 * math.sin(math.pi * (t ** .6)) * (1 - .35 * t) + .02
            for y in (-.78, .78):
                V.append((x, y, z))
            for y in (.78, -.78):
                V.append((x, y, -.12))
        for i in range(n):
            a, b = 4 * i, 4 * (i + 1)
            for j in range(4):
                q = (a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j)
                F.append(q if s > 0 else q[::-1])
        F += [tuple(range(4))[::s], tuple(4 * n + j for j in range(4))[::-s]]
        o.append(mesh("pages", V, F, M["W"]))
        for k in range(4):
            o.append(curve([(s * (.2 + 0 * k), .5 - .3 * k, .235), (s * .55, .5 - .3 * k, .235), (s * .95, .5 - .3 * k, .14)], .012, M["B"]))
    o.append(box(2.42, 1.72, .1, M["A"], bevel=.05, loc=(0, 0, -.18)))
    o.append(box(.16, .02, .7, M["M"], bevel=0, loc=(.3, -.84, -.3)))
    o.append(curve([(.3, .7, .24), (.3, 0, .25), (.3, -.79, .24), (.3, -.86, .0)], .008, M["M"], flat=.07))
    return [group(o, rot=(34, 0, 0), scale=.94)], (14, 0, -24)


def balloon_obj(M, key="A", string=True):
    prof = []
    for i in range(41):
        a = math.radians(-90 + 180 * i / 40)
        r = math.cos(a) * .84
        z = math.sin(a) * .98
        if z < 0:
            r *= 1 - .18 * (abs(z) / .98) ** 2.4
            z *= 1.08
        prof.append((max(r, 0), z + .28))
    o = [lathe(prof, M[key], seg=96), lathe([(0, -.74), (.05, -.76), (.12, -.88), (.1, -.9), (0, -.84)], M[key], seg=32)]
    if string:
        o.append(curve([(0, 0, -.86), (.1, 0, -1.05), (-.08, .0, -1.22), (.06, 0, -1.42)], .016, M["M"]))
    return o


def i_balloon(M):
    b = group(balloon_obj(M, "B"), loc=(.52, .5, -.08), rot=(0, 14, 0), scale=.72)
    a = group(balloon_obj(M, "A"), loc=(-.16, 0, .12), rot=(0, -6, 0), scale=.98)
    return [b, a], (4, 0, -8)


def disco_ball(M, r=1.0, tile=None):
    """A mirror ball: real flat tiles, each turned a hair differently, so they flash."""
    import random
    rnd = random.Random(7)
    V, F = [], []
    rows = 22
    for i in range(rows):
        th = math.pi * (i + .5) / rows
        n = max(4, int(round(2 * rows * math.sin(th))))
        for k in range(n):
            ph = 2 * math.pi * k / n
            N = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            U = Vector((-math.sin(ph), math.cos(ph), 0))
            W = N.cross(U)
            N2 = (N + U * rnd.uniform(-.05, .05) + W * rnd.uniform(-.05, .05)).normalized()
            U2 = (U - N2 * U.dot(N2)).normalized()
            W2 = N2.cross(U2)
            hu = r * math.pi * math.sin(th) / n * .91
            hw = r * math.pi / rows / 2 * .91
            c = N * r
            b = len(V)
            for su, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                V.append(tuple(c + U2 * su * hu + W2 * sw * hw))
            F.append((b, b + 1, b + 2, b + 3))
    t = mesh("tiles", V, F, tile or M["M"], smooth_=False)
    s = t.modifiers.new("solid", "SOLIDIFY")
    s.thickness = .03
    core = sphere(r * .965, M["D"])
    return [t, core]


def i_disco(M):
    ch = mat("mirror", "#F6F7FB", rough=.02, metal=1, film=s_film, film_ior=1.6) if (s_film := 0) else mat("mirror", "#F6F7FB", rough=.03, metal=1)
    o = disco_ball(M, .98, ch) + [cyl(.14, .16, M["M"], bevel=.03, loc=(0, 0, 1.04)), torus(.08, .025, M["M"], rot=(90, 0, 0), loc=(0, 0, 1.18))]
    return [group(o, loc=(0, 0, -.1))], (14, 0, 9)


def i_ball(M):
    """A ridged pilates ball in its ring."""
    V, F, R, S = [], [], 110, 96
    for i in range(R + 1):
        a = math.pi * i / R
        rr = .86 * (1 + .006 * math.cos(a * 30) * math.sin(a) ** 2)
        for s in range(S):
            b = 2 * math.pi * s / S
            V.append((rr * math.sin(a) * math.cos(b), rr * math.sin(a) * math.sin(b), rr * math.cos(a)))
    for i in range(R):
        for s in range(S):
            F.append((i * S + s, (i + 1) * S + s, (i + 1) * S + (s + 1) % S, i * S + (s + 1) % S))
    b = group([mesh("ball", V, F, M["A"])], rot=(20, 18, 0), loc=(-.1, 0, .05))
    r = [torus(1.0, .075, M["B"])]
    for s in (-1, 1):
        r.append(box(.17, .42, .24, M["M"], bevel=.06, loc=(s * 1.02, 0, 0)))
    return [b, group(r, rot=(62, 24, 0), loc=(.0, -.05, -.02), scale=1.08)], (4, 0, 0)


def i_car(M):
    prof = round_poly([(-1.16, -.42), (1.16, -.42), (1.2, -.05), (.98, .12), (.62, .18), (.36, .62), (-.5, .62), (-.82, .2), (-1.14, .1)], .2)
    o = [outline(prof, depth=.98, bevel=.16, m=M["A"])]
    o.append(outline(round_poly([(-.66, .2), (-.42, .5), (.28, .5), (.48, .2)], .08), depth=1.0, bevel=.02, m=M["D"]))
    o.append(box(.06, 1.02, .34, M["A"], bevel=.02, loc=(-.08, 0, .34)))
    for x in (-.64, .64):
        for y in (-.46, .46):
            o += [cyl(.27, .2, M["D"], bevel=.06, rot=(90, 0, 0), loc=(x, y, -.42)), cyl(.14, .23, M["M"], bevel=.03, rot=(90, 0, 0), loc=(x, y, -.42))]
    o += [sphere(.1, M["W"], loc=(1.13, -.3, -.06), scale=(.6, 1, 1)), sphere(.1, M["W"], loc=(1.13, .3, -.06), scale=(.6, 1, 1)), box(.1, .9, .09, M["M"], bevel=.03, loc=(1.17, 0, -.3)),
          box(.3, .02, .05, M["M"], bevel=.01, loc=(-.2, -.5, .0))]
    return [group(o, scale=.98, loc=(0, 0, .06))], (12, 0, 34)


def i_route(M):
    def board(d):
        p = round_poly([(-.74, -.2), (.5, -.2), (.82, .0), (.5, .2), (-.74, .2)], .07)
        return [(x * d, z) for x, z in p][::d]
    o = [capsule((0, .1, -1.15), (0, .1, 1.08), .075, M["M"]), sphere(.13, M["M"], loc=(0, .1, 1.16)),
         outline(board(1), depth=.2, bevel=.06, m=M["A"], loc=(.1, -.06, .62), rot=(0, -4, 0)), outline(board(-1), depth=.2, bevel=.06, m=M["B"], loc=(-.1, -.06, .06), rot=(0, 5, 0)),
         lathe([(0, -1.24), (.5, -1.24), (.54, -1.18), (.3, -1.08), (0, -1.06)], M["M"], seg=72)]
    o += [sphere(.05, M["W"], loc=(-.42, -.18, .6)), sphere(.05, M["W"], loc=(.42, -.18, .09))]
    return o, (8, 0, -20)


def i_heart(M):
    return [inflate(heart_pts(1.12), h=.52, m=M["A"], res=190), inflate(heart_pts(.34), h=.17, m=M["M"], res=80, loc=(.84, -.35, .8), rot=(0, 16, 0))], (4, 0, -22)


def i_plane(M):
    """A folded paper plane: a reply on its way."""
    V = [(1.25, 0, .5), (-1.0, -.95, .28), (-.72, -.14, .16), (-.62, .0, -.46), (-.72, .14, .16), (-1.0, .95, .28)]
    F = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    V = [(x * 1.08, y * 1.12, z * 1.1) for x, y, z in V]
    o = mesh("plane", V, F, M["A"], smooth_=False)
    s = o.modifiers.new("solid", "SOLIDIFY")
    s.thickness = .07
    bev(o, .012, 2)
    u = mesh("under", [(1.1, 0, .44), (-.7, -.12, .12), (-.6, 0, -.44)], [(0, 1, 2)], M["W"], smooth_=False)
    u.modifiers.new("solid", "SOLIDIFY").thickness = .08
    tr = [sphere(.075 - .012 * k, M["M"], loc=(-1.1 - .2 * k, -.1, -.5 - .14 * k - .04 * k * k)) for k in range(3)]
    return [group([o, u] + tr, rot=(38, -24, -14), scale=1.0, loc=(.1, 0, .05))], (0, 0, 0)


ICONS = {n[2:]: f for n, f in list(globals().items()) if n.startswith("i_")}
ORDER = ["cal", "clock", "pin", "rings", "glass", "cloche", "dress", "mail", "seat", "camera", "key", "gift", "chat", "music",
         "mic", "star", "spark", "candle", "lily", "cup", "book", "balloon", "disco", "ball", "car", "route", "heart", "plane"]


def render_icon(name, style, path, px=PX, samples=40):
    reset((px, px), samples=samples, view="Khronos PBR Neutral", look="None")
    bpy.context.scene.cycles.film_transparent_glass = False
    world("#FFFFFF", "#7C6F66", .9, "#D9CFC6")
    studio(power=.62)
    M = mats(style)
    objs, rot = ICONS[name](M)
    group([o for o in objs], rot=rot)
    camera((0, -9, 2.3), (0, 0, .0), lens=108)
    shoot(path)


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    style = json.loads(a[0])
    out = a[1]
    names = a[2].split(",") if len(a) > 2 else ORDER
    os.makedirs(out, exist_ok=True)
    for n in names:
        try:
            render_icon(n, style, f"{out}/{n}.png")
        except Exception as e:
            import traceback
            traceback.print_exc()
            print("FAILED", n, e)
