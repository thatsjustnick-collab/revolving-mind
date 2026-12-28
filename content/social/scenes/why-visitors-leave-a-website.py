from set3d import *
WORLD = "mint"
MOVE = {1: 3.4, 2: 3.0, 3: 2.2, 4: 1.9, 5: 2.6, 6: 1.9}

def fat(pts, radii, m, parent=None, poly=False):
    """A tube whose thickness changes along the way (snail bodies, tails, horns)."""
    o = tube(pts, 1, m, smooth=not poly, parent=parent); s = o.data.splines[0]; P = s.points if poly else s.bezier_points
    for p, r in zip(P, radii): p.radius = r
    o.data.bevel_resolution = 10; return o

def snail(g, t):
    b = mat("#E8D6B8", .35, coat=.4); w = 0 if t is None else math.sin(t * 5.2)
    fat([(-1.75 - .07 * w, 0, .05), (-1.0, 0, .17), (-.1, 0, .24), (.75, 0, .25), (1.22 + .05 * w, 0, .55), (1.42 + .07 * w, 0, 1.0), (1.55 + .07 * w, 0, 1.2)], [.03, .17, .25, .27, .25, .27, .2], b, g)
    ball(.2, b, (1.55 + .07 * w, 0, 1.2), (1, 1, .8), parent=g)
    S = []; Q = []; n = 120
    for i in range(n + 1):
        a = i / n * 2 * pi * 2.6; R = .92 * math.exp(-.165 * a); q = -.45 - a; S.append((R * math.cos(q) - .28, -.34 * (1 - R / .92), R * math.sin(q) + 1.22)); Q.append(R * .47)
    fat(S, Q, gloss(ORANGE), g, True)
    for s, dx in ((-1, .3), (1, -.02)):
        x, z = 1.62 + dx + .1 * w, 2.0 - .04 * w; tube([(1.5 + dx * .3, s * .1, 1.2), (1.55 + dx * .6 + .04 * w, s * .15, 1.6), (x, s * .17, z)], .06, b, parent=g)
        ball(.19, gloss(WHITE), (x, s * .17, z + .1), parent=g); ball(.085, gloss(INK), (x + .06, s * .17 - .145, z + .08), parent=g)
        lathe([(.205 * math.cos(a * pi / 24), .205 * math.sin(a * pi / 24)) for a in range(1, 13)], b, (x, s * .17, z + .115), (8, 0, 0), sharp=180, parent=g)  # sleepy eyelid
    tube([(1.5 + .07 * w, -.235, 1.0), (1.6 + .07 * w, -.2, .96), (1.66 + .07 * w, -.13, .98)], .018, mat(INK), parent=g)

def s1(t=None):
    studio(WORLD, 6.1, 2.2, 8)
    u = 1 if t is None else t / 3.4; x = -.42 + .4 * u
    box((5.3, 1.5, 1.3), mat(CREAM, .4), (0, 0, .65), r=.12); box((4.8, .04, .3), mat(INK, .5), (0, -.74, .92), r=.02)
    e = x - 1.78; pc = round(100 * (e + 2.4) / 4.8); box((e + 2.36, .06, .24), gloss(ORANGE), ((e - 2.36) / 2, -.755, .92), r=.025)
    words("Loading...", .42, mat(INK), (-2.38, -.76, .4), align="LEFT"); words(f"{pc}%", .42, mat(INK), (2.38, -.76, .4), align="RIGHT")
    snail(group((x, -.05, 1.3), scale=1.04), t)

def s2(t=None):
    studio(WORLD, 5.9, 2.1, 12)
    u = 1 if t is None else t / 3.0; m = mat(ORANGE, .16, 0, 1); H = 3.0 - .85 * u; R = 1.0 + .95 * ease(u)
    n = 72; v = [(0, 0, .07)]; f = []
    for k, (a, z) in enumerate(((.8, .07), (.93, .055), (.985, .03), (1, 0))):
        for i in range(n): q = 2 * pi * i / n; r = R * a * (1 + .13 * math.sin(3 * q + .6) + .07 * math.sin(5 * q)); v.append((r * math.cos(q) * 1.15, r * math.sin(q) * .8, z + .004))
    f += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]; f += [(1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n) for k in range(3) for i in range(n)]; mesh(v, f, m, loc=(0, -.25, 0), smooth=True)
    g = group((-.1, 0, 0), (0, 6, 0)); K, N = 60, 120; v = []; f = []
    for k in range(K + 1):
        z = -.1 + (H + .1) * k / K; sk = 1 + .5 * math.exp(-max(0, z) / .13); top = min(1, (H - z) / .16); c = math.sqrt(max(0, 1 - (1 - top) ** 2)) * .1 + .9
        if k == K: c = .88
        for i in range(N):
            q = 2 * pi * i / N; cx, sy = math.cos(q), math.sin(q); x = .86 * math.copysign(abs(cx) ** .55, cx); y = .42 * math.copysign(abs(sy) ** .55, sy)
            fade = min(1, max(0, z / .4)) * min(1, max(0, (H - z - .22) / .15)); y *= 1 - fade * .42 * sum(math.exp(-((x - p) / .12) ** 2) for p in (-.34, .34))
            wob = 1 + .03 * math.sin(3 * q + z * 5) * math.exp(-max(0, z) / .7); v.append((x * sk * c * wob, y * sk * c * wob, z))
    f = [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(K) for i in range(N)] + [tuple(K * N + i for i in range(N))]
    o = mesh(v, f, m, smooth=True, parent=g); o.data.set_sharp_from_angle(angle=rad(50))
    box((.5, .13, 1.3), mat("#D9B07C", .7, grain=.2), (0, 0, H + .42), r=.06, parent=g)
    for i, (x, sp, r) in enumerate(((-.62, 0, .085), (0, .45, .1), (.6, .75, .08), (.1, .9, .07))):
        q = (sp + 1.5 * u) % 1; z = (H - .3) * (1 - q * q) + .1; ball(r, m, (x, -.4, z), (1, .7, 1.5), parent=g, seg=24)
    place("Attention span", (1.6, -1.35, 0), 2.1, .55, .24)

FALL = {0, 2, 3, 6, 9, 11, 12, 15, 17, 18, 20, 22, 24}
def s3(t=None):
    studio(WORLD, 6.8, 1.28, 41, dist=26); assert len(FALL) == 13
    for i in range(25):
        c, r = i % 5, i // 5; x, y = (c - 2) * 1.16, 2.1 - r * 1.2; down = i in FALL; k = sorted(FALL).index(i) if down else 0
        if down: u = 1 if t is None else max(0, min(1, (t - .35 - .11 * k) / .36)); a = -88 * u * u + (0 if t is None or u < 1 else 5 * max(0, 1 - abs((t - .35 - .11 * k - .46) / .1)))
        else: a = 0
        lit = not down; g = group((x, y + (.45 if down else 0) * (1 if t is None else u), .045 if down else 0), (a, 0, 0), 1.12)
        box((.6, .1, 1.08), gloss(ORANGE) if lit else mat(CREAM, .35), (0, 0, .54), r=.045, parent=g); box((.5, .02, .92), mat(WHITE if lit else INK, .4), (0, -.048, .54), r=.008, parent=g)
        if lit: tube([(-.13, -.07, .55), (-.03, -.07, .43), (.16, -.07, .7)], .034, mat(INK), smooth=False, parent=g)
        else: words("x  x", .2, mat(WHITE), (0, -.062, .64), parent=g); tube([(-.09, -.062, .36), (0, -.062, .41), (.09, -.062, .36)], .013, mat(WHITE), parent=g)

def glove(g):
    """A boxing glove punching along -x, cuff at +x, thumb toward the camera."""
    o = gloss(ORANGE); v = []; f = []; K, N = 40, 56  # one smooth padded fist: narrow wrist, big rounded knuckles
    for k in range(K + 1):
        a = k / K; x = .82 - 1.62 * a; q = max(0, (a - .45) / .55); w = (.5 + .3 * math.sin(min(1, a / .55) * pi / 2) ** 2) * math.sqrt(max(0, 1 - q ** 3.2)); lift = .1 * math.sin(a * pi)
        v += [(x, w * .9 * math.cos(2 * pi * i / N), lift + w * 1.04 * math.sin(2 * pi * i / N)) for i in range(N)]
    mesh(v, [(k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i) for k in range(K) for i in range(N)], o, smooth=True, parent=g)
    fat([(.5, -.38, -.3), (.15, -.66, -.3), (-.2, -.74, -.2), (-.46, -.7, -.06)], [.2, .25, .25, .21], o, g); ball(.21, o, (-.46, -.7, -.06), parent=g)
    for k in range(3): tube([(.5 - .17 * k, -.55, .42), (.5 - .17 * k, -.42, .62), (.5 - .17 * k, -.1, .8)], .018, gloss(CREAM), parent=g)
    lathe([(0, 0), (.52, 0), (.56, .06), (.58, .62), (.53, .7), (0, .7)], gloss(CREAM), (.74, 0, 0), (0, 90, 0), parent=g); lathe([(.58, .2), (.61, .22), (.61, .42), (.58, .44)], gloss(ORANGE), (.74, 0, 0), (0, 90, 0), parent=g)

def s4(t=None):
    studio(WORLD, 6.1, 2.12, 9)
    A = 42; n = (math.sin(rad(A)), -math.cos(rad(A))); hit = 0 if t is None else t
    def reach(t):  # 0 is pulled back, 1 is touching the screen
        if t is None: return 1
        return .12 if t < .45 else .12 + .88 * ease((t - .45) / .14) if t < .75 else 1 - .8 * ease((t - .75) / .3) if t < 1.2 else .2 + .8 * ease((t - 1.2) / .14)
    def shake(t):
        if t is None: return 0
        return sum(-9 * math.exp(-5 * (t - h)) * abs(math.cos(9 * (t - h))) for h in (.55, 1.3) if t > h) * (1 if t < 1.8 else 0)
    p = group((-1.2, .5, 0), (0, 0, A)); q = group((0, 0, .05), (-7 + shake(t), 0, 0), parent=p); box((2.3, .22, 3.4), gloss(INK), (0, 0, 1.72), r=.2, parent=q); box((2.08, .02, 3.12), mat(WHITE, .5), (0, -.112, 1.72), r=.005, parent=q)
    box((2.08, .02, .42), mat("#D9CDBB", .6), (0, -.12, 3.06), r=.004, parent=q); words("Menu", .16, mat(INK), (-.85, -.135, 3.06), align="LEFT", parent=q)
    for i, w in enumerate((1.7, 1.35)): box((w, .02, .13), mat(INK, .6), (-.85 + w / 2, -.12, 2.66 - i * .23), r=.004, parent=q)
    for r in range(5):
        for c in range(6): box((.2, .05, .085), mat(INK, .5), (-.75 + c * .3, -.125, 2.1 - r * .19), r=.02, parent=q)
    box((1.6, .6, .16), mat("#D9B07C", .7, grain=.2), (0, .1, .08), r=.05, parent=p)
    d = 3.0 - 1.95 * reach(t); g = group((-1.2 + n[0] * d, .5 + n[1] * d, 1.62), (0, 0, A - 90)); glove(g)
    D = 4.35; b = group((-1.2 + n[0] * D, .5 + n[1] * D, 1.62), (0, 0, A - 90)); box((.5, 1.25, 1.25), gloss(INK), (.25, 0, 0), r=.1, parent=b); box((.5, .5, 1.05), gloss(INK), (.25, 0, -1.1), r=.05, parent=b)
    L = D - d - 1.45
    if L > .02: tube([(k / 140 * L + 1.45 - (D - d), .32 * math.cos(k * pi / 14), .32 * math.sin(k * pi / 14)) for k in range(141)], .045, chrome(), smooth=False, parent=b)

def s5(t=None):
    studio(WORLD, 6.1, 2.42, 12)
    o = gloss(ORANGE); box((3.7, 1.7, 1.75), mat(CREAM, .5), (0, .6, .875), r=.05); box((3.95, 1.95, .14), mat("#D9B07C", .6, grain=.15), (0, .6, 1.8), r=.05)
    g = group((0, .55, 1.87)); box((2.7, 1.5, .5), o, (0, 0, .25), r=.08, parent=g); box((2.4, .04, .3), mat("#D9551A", .4), (0, -.75, .27), r=.03, parent=g)
    v = [(-1.25, -.62, .48), (1.25, -.62, .48), (1.25, .65, .48), (-1.25, .65, .48), (-1.2, .1, 1.35), (1.2, .1, 1.35), (1.2, .6, 1.35), (-1.2, .6, 1.35)]
    bevel(mesh(v, [(3, 2, 1, 0), (0, 1, 5, 4), (4, 5, 6, 7), (1, 2, 6, 5), (0, 4, 7, 3), (2, 3, 7, 6)], o, parent=g), .07)
    k = group((0, -.26, .915), (50.4, 0, 0), parent=g)
    for r in range(3):
        for c in range(6): i = r * 6 + c; dn = 0 if t is None or t > 2.4 or int(t * 7.5) * 7 % 18 != i else .05; cyl(.13, .13, gloss(CREAM if (r + c) % 5 else INK), ((c - 2.5) * .36, .3 - r * .33, -dn), b=.04, parent=k)
    box((1.6, .3, .52), o, (0, .3, 1.55), r=.08, parent=g); box((1.4, .02, .36), mat(INK, .3), (0, .14, 1.56), r=.01, parent=g); words("+ FEES", .27, mat("#FFD9A8", .4, glow=1.2), (0, .12, 1.56), parent=g)
    # the receipt: out of the front, down the counter, along the floor
    y0 = -.24; P = [(y0 + .02, 2.16), (y0 - .1, 2.18), (-.5, 2.1), (-.56, 1.95), (-.57, 1.6)] + [(-.57 - .02 * math.sin(i * .5), 1.6 - .1 * i) for i in range(1, 14)] + [(-.62, .16), (-.74, .06), (-.95, .03)] + [(-.95 - .1 * i, .03 + .1 * (1 - math.cos(i * .55))) for i in range(1, 9)]
    D = [0]
    for a, b in zip(P, P[1:]): D.append(D[-1] + math.dist(a, b))
    def at(s):
        i = max(k for k in range(len(D)) if D[k] <= s or k == 0); i = min(i, len(P) - 2); f = (s - D[i]) / (D[i + 1] - D[i]); a, b = P[i], P[i + 1]; return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, math.degrees(math.atan2(b[1] - a[1], -(b[0] - a[0])))
    u = 1 if t is None else min(1, .06 + .94 * t / 2.5); L = D[-1] * .985 * u; n = max(4, int(L / .05)); v = []
    for i in range(n + 1): y, z, _ = at(L * i / n); v += [(-.86, y, z), (.86, y, z)]
    e = mesh(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], paper(WHITE), smooth=True); m = e.modifiers.new("s", "SOLIDIFY"); m.thickness = .008
    LINES = [("Booking fee", "$3"), ("Paper fee", "$2"), ("Button fee", "$1"), ("Click fee", "$2"), ("Shipping fee", "$9"), ("Service fee", "$6"), ("Handling fee", "$5"), ("Fee fee", "$4"), ("Surprise!", "$12")]; full = D[-1] * .985
    for j, x in enumerate(LINES):
        if not x: continue
        a, b = x; s = .78 + .29 * (8 - j) + 0 - full * (1 - u)
        if .5 < s < 2.06:
            y, z, q = at(s); w = group((0, y - .016, z), (180 + q, 0, 0)); c = mat("#C9430E" if j == 8 else INK, .7); T = [words(a, .21, c, (-.74, 0, 0), (0, 0, 0), align="LEFT", parent=w, depth=.002), words(b, .21, c, (.74, 0, 0), (0, 0, 0), align="RIGHT", parent=w, depth=.002)]
            for o_ in T: o_.visible_shadow = False

def flat(loops, m, depth, loc):
    """A flat sheet cut from outlines. The second outline is a hole."""
    c = bpy.data.curves.new("w", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = depth / 2; c.bevel_depth = .012
    for pts in loops:
        s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, pts): p.co = (*q, 0, 1)
    return add(bpy.data.objects.new("w", c), m, loc, (90, 0, 0))

def s6(t=None):
    studio(WORLD, 6.1, 2.25, 8)
    half = [(.13, 2.27), (.36, 2.16), (.55, 2.3), (.82, 2.78), (1.02, 2.7), (.8, 2.02), (.5, 1.72), (.4, 1.2), (.55, .75), (.82, .12), (.46, .08), (.24, .62), (0, .98)]
    head = [(.3 * math.sin(a), 2.6 + .33 * math.cos(a)) for a in [i * 2.65 / 12 for i in range(13)]]; R = random.Random(3)
    r = head + half; man = [(x * 1.03 + 1.12 + R.uniform(-.02, .02), z + R.uniform(-.02, .02) + .03) for x, z in r + [(-x, z) for x, z in reversed(r[1:-1])]]
    W, H = 2.65, 3.45; B = .5; gone = t is None or t > B; wall = [(-W, 0), (W, 0), (W, H), (-W, H)]
    flat([wall] + ([man] if gone else []), mat(CREAM, .75, grain=.1), .34, (0, .5, 0)); box((5.5, .5, .12), mat(WHITE, .6), (0, .5, H + .06), r=.03)
    dx = -1.45; box((1.75, .16, 2.95), mat(WHITE, .5), (dx, .32, 1.47), r=.03); box((1.42, .12, 2.75), gloss(ORANGE), (dx, .24, 1.38), r=.03)
    for z, h in ((2.05, 1.0), (.72, .85)):
        for s in (-1, 1): box((.48, .05, h), mat("#D9551A", .4), (dx + s * .31, .19, z), r=.03)
    ball(.085, chrome(), (dx + .56, .1, 1.35))
    sw = 0 if t is None or t < B else 13 * math.sin((t - B) * 13) * max(0, 1 - (t - B) / 1.3); g = group((dx, .12, 2.42), (0, sw, 0)); tube([(-.28, 0, -.3), (0, 0, 0), (.28, 0, -.3)], .012, mat(INK), smooth=False, parent=g); box((.95, .05, .44), gloss(INK), (0, -.02, -.5), r=.04, parent=g); words("OPEN", .25, mat(WHITE), (0, -.055, -.5), parent=g)
    if gone:
        for i in range(34):
            x1, y1 = 1.12 + R.uniform(-1.3, 1.25), -R.uniform(.05, 1.7); x0, z0 = 1.12 + R.uniform(-.5, .5), R.uniform(.5, 2.7); s = R.uniform(.09, .33); u = 1 if t is None else min(1, (t - B) / R.uniform(.35, .8)); a = [R.uniform(-60, 60) for _ in range(3)]
            z = s * .3 + (z0 - s * .3) * (1 - u * u) + .35 * math.sin(pi * u); box((s, s * R.uniform(.7, 1), s * .6), mat(CREAM, .8), (x0 + (x1 - x0) * u, .4 + (y1 - .4) * u, z), (a[0] * (1 - u) * 4, a[1] * (1 - u) * 4, a[2]), r=.02)
