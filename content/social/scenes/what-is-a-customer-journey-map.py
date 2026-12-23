from set3d import *
WORLD = "orchid"
MOVE = {1: 99, 2: 99, 3: 2.0, 4: 1.4, 5: 1.6}

def k1(t): return 0 if t is None else round(t * 15) % 12  # dripping repeats every .8 seconds

def bucket(m, loc, s=1):
    g = group(loc, scale=s); lathe([(0, 0), (.6, 0), (.63, .03), (.86, 1.15), (.92, 1.17), (.92, 1.23), (.82, 1.23), (.58, .08), (0, .08)], m, parent=g)
    tube([(-.88, 0, 1.1), (-.8, -.7, .85), (0, -1.02, .74), (.8, -.7, .85), (.88, 0, 1.1)], .025, chrome(), parent=g); lathe([(0, .95), (.8, .95)], mat("#BFE0E8", .03, coat=1), parent=g); return g

def k2(t): return 45 if t is None else min(round(t * 15), 62)  # the ride ends at the top and stays there

def s1(t=None):
    studio(WORLD, 5.7, 2.25)
    t = k1(t) / 15; wob = .5 * (-1) ** round(t * 15); g = group((-.1, 1.2, 3.15), (0, 7 + wob, 0))
    box((4.1, 1.1, 1.25), mat(CREAM, .35), r=.16, parent=g); box((3.6, .1, .3), mat("#3B352F", .6), (0, -.54, -.33), r=.02, parent=g)
    for i in range(3): box((3.5, .16, .035), mat(CREAM, .4), (0, -.6, -.43 + i * .1), (35, 0, 0), r=.01, parent=g)
    for i in range(14): box((.16, .03, .035), mat("#CDBFA9"), (-1.65 + i * .255, -.55, .42), r=.01, parent=g)
    words("x  x", .42, mat(INK), (1.25, -.56, .14), parent=g); ball(.045, mat(ORANGE, .4, glow=2), (-1.7, -.56, .1), parent=g)
    bucket(gloss(ORANGE), (.95, -.3, 0)); T = t; W = mat("#CFE9F0", .02, coat=1)
    for i, (x, sp) in enumerate(((.8, 0), (1.05, .55), (-1.0, .3), (-.75, .8))):
        u = (T * 1.25 + sp) % 1; z = 2.35 - 2.3 * u * u; lim = .95 if x > 0 else .05
        if z > lim: lathe([(.085 * math.sin(a * pi / 12) * (1 if a < 7 else (12 - a) / 6 + .0), -.085 * math.cos(a * pi / 12) + (0 if a < 7 else (a - 6) * .02)) for a in range(13)], W, (x, .3, z), sharp=180, seg=24)
    lathe([(0, .012), (.62, .012), (.68, .002)], mat("#D9B8BE", .02, coat=1), (-.9, .2, 0)).scale = (1.25, .8, 1)

def curve(P, n=90):
    out = []
    for i in range(n + 1):
        u = i / n * (len(P) - 1); k = min(int(u), len(P) - 2); f = u - k; e = (1 - math.cos(f * pi)) / 2; out.append((P[k][0] + (P[k + 1][0] - P[k][0]) * f, P[k][1] + (P[k + 1][1] - P[k][1]) * e))
    return out

def s2(t=None):
    studio(WORLD, 6.6, 2.3, 7)
    P = [(-3.6, 1.55), (-2.55, 1.75), (-1.35, 2.35), (0, .42), (1.4, 1.65), (2.6, 3.1), (3.7, 3.35)]; C = curve(P); r = gloss(INK)
    for y in (-.3, .3): tube([(x, y, z) for x, z in C[::3]], .05, r)
    tube([(x, 0, z - .16) for x, z in C[::3]], .07, r)
    for i in range(0, 91, 2): tube([(C[i][0], -.3, C[i][1]), (C[i][0], 0, C[i][1] - .16), (C[i][0], .3, C[i][1])], .022, r, smooth=False)
    for i in range(3, 91, 7):
        x, z = C[i]
        if z > .7: [tube([(x, y * .3, z - .1), (x, y * .62, 0)], .032, mat(CREAM, .5), smooth=False) for y in (-1, 1)]
    q = 45 if t is None else max(4, min(88, 4 + 41 * ease(t / 1.5) if t < 2.5 else 45 + 43 * min(1, (t - 2.5) / 1.6) ** 2)); a, b = int(q), min(90, int(q) + 1); f = q - a
    x, z = C[a][0] * (1 - f) + C[b][0] * f, C[a][1] * (1 - f) + C[b][1] * f; sl = math.degrees(math.atan2(C[min(90, a + 2)][1] - C[max(0, a - 2)][1], C[min(90, a + 2)][0] - C[max(0, a - 2)][0]))
    g = group((x, 0, z + .08), (0, -sl, 0)); box((1.05, .74, .36), gloss(ORANGE), (0, 0, .22), r=.12, parent=g); box((.1, .7, .42), gloss(ORANGE), (-.45, 0, .5), r=.04, parent=g); ball(.21, matte(WHITE), (.02, 0, .68), parent=g)
    for s in (-1, 1): ball(.026, mat(INK), (.02 + s * .07, -.2, .71), parent=g)
    tube([(-.05, -.205, .6), (.02, -.21, .63 if t is None or q < 60 else .57), (.09, -.205, .6)], .012, mat(INK), parent=g)
    for i, (x, z, w, tx) in enumerate(((-2.45, 2.5, 1.05, "It's hot"), (-1.25, 3.1, 1.5, "Who's good?"), (0, 1.72, 1.35, "Voicemail"), (1.05, 2.45, 1.25, "Waiting..."), (2.3, 3.75, 1.35, "Fixed!"))):
        lo = i == 2; box((w, .06, .4), gloss(INK) if lo else paper(WHITE), (x, -.35, z), r=.05); words(tx, .23, mat(WHITE if lo else INK), (x, -.39, z))
        if not lo: tube([(x, -.32, z - .2), (x, -.32, z - .75)], .02, r, smooth=False)

def s3(t=None):
    studio(WORLD, 5.6, 1.5, 38, dist=24)
    n, w, D = 6, .8, 2.9; m = paper(WHITE); u = ease(1 if t is None else .25 + t / .7); a = 90 - 74 * u if t is not None else 14; a = min(a, 86) if t is not None else 14
    X = [(i - n / 2) * w * math.cos(rad(a)) for i in range(n + 1)]; Z = [(i % 2) * w * math.sin(rad(a)) + .03 for i in range(n + 1)]
    for i in range(n): o = mesh([(X[i], -D / 2, Z[i]), (X[i + 1], -D / 2, Z[i + 1]), (X[i + 1], D / 2, Z[i + 1]), (X[i], D / 2, Z[i])], [(0, 1, 2, 3)], m)
    def on(x, y):
        k = min(n - 1, max(0, int((x / (w * math.cos(rad(a))) + n / 2)))); f = x / (w * math.cos(rad(a))) + n / 2 - k; return (x, y, Z[k] + (Z[k + 1] - Z[k]) * f + .02)
    if u > .98:
        for y0, k, wd in ((-.9, .3, .035), (.55, -.25, .05), (1.1, .15, .025)): tube([on(-2.3 + .1 * i, y0 + k * math.sin(i * .16)) for i in range(47)], wd, mat("#D8CCBB", .8), smooth=False)
        for x0 in (-1.5, .35, 1.6): tube([on(x0 + .1 * math.sin(i * .3), -1.4 + .1 * i) for i in range(29)], .03, mat("#D8CCBB", .8), smooth=False)
        pts = [on(-2 + .04 * i, -.55 + .62 * math.sin(i * .062) + .007 * i) for i in range(98)]; v = len(pts) if t is None else int(len(pts) * ease((t - .6) / 1.1))
        for i in range(0, max(0, v - 2), 5): tube(pts[i:i + 4], .045, gloss(ORANGE), smooth=False)
        for i in (0, 34, 66):
            if v > i: cyl(.11, .05, gloss(INK), pts[i], b=.01)
        p = pop(t, 1.65, .3)
        if p > .01: x, y, z = pts[-1]; g = group((x, y, z + (1 - p) * 1.5)); lathe([(0, 0), (.05, .12), (.3, .62), (.36, .82), (.33, 1.0), (.2, 1.14), (0, 1.18)], gloss(ORANGE), parent=g, sharp=180); ball(.15, gloss(WHITE), (0, -.24, .86), parent=g)

def s4(t=None):
    studio(WORLD, 5.8, 2.2, 7)
    for x, v, c, lab in ((-1.35, .82, CREAM, "Made one"), (1.35, .47, ORANGE, "Used it well")):
        H, r = 2.9, .82; k = v * ease(1 if t is None else (t - .15) / 1.2)
        lathe([(0, 0), (r, 0), (r + .03, .03), (r + .1, H + .14), (r + .04, H + .14), (r - .04, .12), (0, .12)], glass(), (x, .3, 0)); q = .13 + k * H; rr = lambda z: r - .045 + .08 * (z - .12) / H
        lathe([(0, .125), (rr(.125), .125), (rr(q), q), (0, q)], mat("#EADBC4" if c == CREAM else ORANGE, .15, coat=.5), (x, .3, 0)); words(f"{round(100 * k)}%", .66, mat(INK), (x, -.66, .13 + v * H * .5), depth=.03); place(lab, (x, -1.25, 0), 2.0, .48, .25)
        tube([(x + .15, .3, .3), (x + .62, .45, H + .95)], .06, gloss(INK), smooth=False)

def s5(t=None):
    studio(WORLD, 5.8, 2.3)
    b = 0; q = ease(1 if t is None else (t - .35) / 1.1)
    for i, (x, y, z, s) in enumerate(((-1.75, .8, 2.75, .62), (-.75, 1.3, 3.15, .6), (.2, .9, 2.6, .62))):
        g = group((x, y, z + b * (1 + .4 * i))); lathe([(s * .95 * math.sin(a * pi / 24), -s * 1.15 * math.cos(a * pi / 24) * (1.12 if a < 12 else 1)) for a in range(25)], gloss(CREAM), parent=g, sharp=180); lathe([(0, .1), (.03, .08), (.09, 0), (0, 0)], gloss(CREAM), (0, 0, -s * 1.36), parent=g)
        tube([(x, y, z - s * 1.3 + b), (x + .08, y, z - s * 1.3 - .7), (x + (-.75 - x) * .5, y - .3, .9), (-.75, .6, .12)], .012, mat(INK))
    box((.55, .55, .3), gloss(INK), (-.75, .6, .15), r=.05); d = .75
    g = group((1.55, -.6, 0), (0, 0, -20)); o = ball(.72, gloss(ORANGE), (0, 0, .72 - .36 * q), (1 + .12 * q, 1, 1 - .45 * q), parent=g); lathe([(0, .1), (.03, .09), (.09, 0), (0, 0)], gloss(ORANGE), (.77 + .09 * q, 0, .6 - .36 * q), (0, 80, 0), parent=g)
    for s in (-1, 1): box((.2, .03, .04), mat(INK), (s * .24, -.69 + .025 * q, .92 - .48 * q), (12, s * -18, 0), r=.01, parent=g)
    tube([(-.16, -.71, .62 - .4 * q), (0, -.722, .68 - .4 * q), (.16, -.71, .62 - .4 * q)], .02, mat(INK), parent=g); tube([(.86 + .09 * q, 0, .58 - .36 * q), (1.25, -.25, .03), (1.0, -.7, .02), (.4, -1.0, .02), (-.2, -.95, .02), (-.5, -1.25, .02)], .014, mat(INK), parent=g)
