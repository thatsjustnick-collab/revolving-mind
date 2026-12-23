from set3d import *
WORLD = "plum"
MOVE = {1: 2.4, 2: 1.5, 3: 1.6, 4: 2.3, 5: 2.0}

def plunger(loc, cup, stick, s=1, rot=(0, 0, 0)):
    g = group(loc, rot, s); lathe([(.4, 0), (.6, 0), (.64, .05), (.62, .16), (.56, .22), (.55, .34), (.46, .5), (.26, .62), (.16, .66), (.15, .8), (0, .8)], cup, parent=g, sharp=60, seg=48); cyl(.085, 1.75, stick, (0, 0, .75), b=.06, parent=g); return g

def s1(t=None):
    studio(WORLD, 6.2, 1.95, 19, light="stage")
    hot = [(1, 1), (0, 3), (2, 4)]; w = mat("#C98F55", .5)
    for r in range(4):
        for k in range(6 + (r % 2)):
            x = (k - (5 + r % 2) / 2) * 1.22; y = -1.6 + r * 1.35; h = (r, k) in hot
            i = hot.index((r, k)) if h else 0; j = 0 if t is None or not h else .75 * math.sin(pi * max(0, min(1, (t - 1.44 - .18 * i) / .3))); lit = h and (t is None or t > 1.44 + .18 * i)
            plunger((x, y, j), gloss(ORANGE) if lit else mat("#BDAFA9", .6), w, .92)

def pipe(x, H, m, lab, num):
    if H > .05: lathe([(.42, 0), (.52, 0), (.52, .16), (.42, .18), (.42, max(.2, H - .3)), (.52, max(.21, H - .28)), (.52, H), (.4, H), (.4, H - .5 if H > .7 else .05), (0, H - .5 if H > .7 else .05)], m, (x, .2, 0))
    words(num, .5, gloss(CREAM), (x, .1, H + .34), depth=.06); place(lab, (x, -1.25, 0), 1.72, .66, .2)

def s2(t=None):
    studio(WORLD, 6.3, 2.35, 8, light="stage")
    for i, (x, v, m, l) in enumerate(((-1.95, 42, gloss(ORANGE), "Business\nwebsites"), (0, 28.6, gloss(CREAM), "Google\nBusiness Profile"), (1.95, 9.5, gloss("#C98F55"), "Yelp"))):
        k = ease(1 if t is None else (t - .15 - .12 * i) / 1.0); n = v * k; pipe(x, 3.15 * n / 42 + .0, m, l, (f"{n:.0f}%" if v == 42 else f"{n:.1f}%"))

def s3(t=None):
    studio(WORLD, 6, 2.0, 12, light="stage"); w = mat("#C98F55", .5)
    cyl(2.75, .3, mat("#5C2747", .4), b=.04); cyl(2.4, .3, gloss(CREAM), (0, 0, .3), b=.04)
    for i, x in enumerate((-1.62, -.54, .54, 1.62)):
        d = drop(t, .15 + .3 * i)
        if d < 50: plunger((x, -.25 - .35 * (i in (1, 2)), .6 + d), gloss(ORANGE), w, .85)

def s4(t=None):
    studio(WORLD, 6.1, 2.3, 7, light="stage"); T = 9 if t is None else t; R = random.Random(8); shake = 0 if t is None or t > 1.2 else .03 * math.sin(t * 50)
    g = group((shake, .3, 0)); lathe([(0, 0), (.95, 0), (1.0, .05), (.95, .14), (.62, .3), (.6, 1.0), (.85, 1.15), (.9, 1.3), (.75, 1.42), (0, 1.42)], gloss(ORANGE), parent=g, sharp=60)
    lathe([(1.12 * math.sin(a * pi / 40), 2.4 - 1.12 * math.cos(a * pi / 40)) for a in range(6, 37)], glass(), parent=g, sharp=180); lathe([(0, 3.42), (.42, 3.42), (.45, 3.47), (.4, 3.58), (.15, 3.66), (.12, 3.8), (0, 3.84)], gloss(ORANGE), parent=g, sharp=85)
    cols = [gloss(CREAM), gloss("#D9A441"), gloss("#8C4A6E"), gloss(CREAM), gloss("#7FA08C")]; r = .165; pts = []
    for la in range(7):
        z = 1.52 + la * .25; q = math.sqrt(max(0, 1.05 ** 2 - (z - 2.4) ** 2)) - r
        for ring in range(4):
            rr = q - ring * .33
            if rr > .1 or ring == 0:
                n = max(1, int(2 * pi * rr / .345)); pts += [(rr * math.cos(2 * pi * (i + la * .5) / n), rr * math.sin(2 * pi * (i + la * .5) / n), z + R.uniform(-.02, .02)) for i in range(n)]
    for i, p in enumerate(pts): ball(r, cols[(i * 7 + i // 5) % 5] if T > 5 or True else None, p, parent=g, seg=20)
    box((.62, .2, .5), chrome(), (0, -.62, .72), r=.05, parent=g); cyl(.14, .16, gloss(INK), (0, -.72, .8), (90, 0, 0), parent=g); box((.36, .06, .08), gloss(INK), (0, -.9, .8), (0, 0 if t is None else min(t, .8) * 450, 0), r=.03, parent=g)
    for i, (x, y, c) in enumerate(((-.75, -1.15, 0), (-.2, -1.5, 1), (.42, -1.2, 2), (1.0, -1.45, 4))):
        u = 1 if t is None else (t - .9 - .28 * i) / .5
        if u > 0: e = ease(u); ball(.2, cols[c], (x * e, -.6 + (y + .6) * e, .2 + .35 * abs(math.cos(min(1, u) * 1.5 * pi)) * (1 - e)))

def s5(t=None):
    studio(WORLD, 5.3, 2.05, 7, light="stage")
    lathe([(0, 0), (1.05, 0), (1.1, .06), (1.0, .2), (.72, .32), (.68, .5), (.86, .66), (.8, .72), (0, .6)], gloss(ORANGE), sharp=60); ball(1.35, glass(), (0, 0, 1.88), seg=96)
    a = -18 if t is None else -75 + 57 * ease(t / 2); g = group((0, 0, 1.25), (0, 0, a), .62); box((1.7, 1.1, 1.25), mat(CREAM, .6), (0, 0, .62), r=.03, parent=g); box((1.8, 1.2, .12), mat("#5C2747", .5), (0, 0, 1.28), r=.03, parent=g)
    box((.42, .05, .8), gloss(ORANGE), (.5, -.55, .42), r=.02, parent=g); box((.85, .05, .5), mat("#FFE2A8", .3, glow=1.6), (-.3, -.55, .55), r=.02, parent=g)
    for i in range(8): box((.2125, .42, .04), mat(ORANGE if i % 2 else WHITE, .5), (-.745 + i * .2125, -.72, .98), (24, 0, 0), r=.005, parent=g)
    box((.9, .08, .24), gloss(INK), (0, -.58, 1.5), r=.03, parent=g); words("YOU?", .2, mat(WHITE), (0, -.63, 1.5), parent=g)
