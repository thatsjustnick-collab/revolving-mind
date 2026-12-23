from set3d import *
WORLD = "lilac"
MOVE = {1: 2.7, 2: 1.6, 3: 3.6, 4: 1.9, 5: 2.1, 6: 1.7}

def k1(t): return 0 if t is None or not (.12 < t < .74 or .86 < t < 1.48 or 1.95 < t < 2.57) else 1 - 2 * (int(t * 15) % 2)

def desk_phone(g, body, keys, shake=0):
    b = group((0, 0, 0), (0, 0, 0), parent=g)
    v = [(-1.45, -1.05, 0), (1.45, -1.05, 0), (1.45, 1.0, 0), (-1.45, 1.0, 0), (-1.3, -1.0, .32), (1.3, -1.0, .32), (1.1, .75, 1.3), (-1.1, .75, 1.3), (1.1, .95, 1.3), (-1.1, .95, 1.3)]
    bevel(mesh(v, [(3, 2, 1, 0), (0, 1, 5, 4), (4, 5, 6, 7), (7, 6, 8, 9), (1, 2, 8, 6, 5), (0, 4, 7, 9, 3), (2, 3, 9, 8)], body, parent=b), .1)
    f = group((0, -.2, .77), (29.2, 0, 0), parent=b)
    for i, k in enumerate("123456789*0#"):
        x, y = (i % 3 - 1) * .4, .32 - (i // 3) * .33; box((.31, .25, .1), keys, (x, y - .08, .06), r=.05, parent=f); words(k, .17, mat(INK), (x, y - .08, .112), (0, 0, 0), parent=f)
    for s in (-1, 1): box((.3, .42, .5), body, (s * .72, .8, 1.35), r=.09, parent=b)
    h = handset(body, (0, .8, 1.86), (0, shake, 0), 1.12, b); return b

def s1(t=None):
    studio(WORLD, 5.7, 2.3, 10, light="evening")
    a = 4 * k1(t); g = group((-.75, -.4, 0), (0, 0, 14 + a * .3)); desk_phone(g, gloss(ORANGE), mat(WHITE, .4), a)
    tube([(-1.45 + .16 * i / 6 * 0 - .012 * i + .13 * math.cos(i * 1.05), -.2 - .016 * i, .3 + .11 * math.sin(i * 1.05) - .0 * i) for i in range(1)] + [(-1.4 - .1 * k / 8 + .12 * math.cos(k * pi / 4), .3 - .035 * k, .16 + .11 * math.sin(k * pi / 4) + .0) for k in range(58)], .028, gloss(ORANGE), parent=g)
    c = group((2.05, 4.4, 2.75), scale=.95); lathe([(0, 0), (.8, 0), (.86, .04), (.86, .2), (.78, .2), (.76, .1), (0, .1)], gloss(INK), rot=(90, 0, 0), parent=c); lathe([(0, .11), (.76, .11)], matte(WHITE), rot=(90, 0, 0), parent=c)
    for i in range(12): box((.035, .02, .12 if i % 3 == 0 else .06), mat(INK), (.64 * math.sin(i * pi / 6), -.125, .64 * math.cos(i * pi / 6)), (0, i * 30, 0), r=0, parent=c)
    for ang, L, w in ((200, .36, .06), (240, .55, .04)): box((w, .02, L), mat(INK), (L / 2 * math.sin(rad(ang)), -.15, L / 2 * math.cos(rad(ang))), (0, ang, 0), r=0, parent=c)
    cyl(.05, .05, gloss(ORANGE), (0, -.14, 0), (90, 0, 0), parent=c)

def s2(t=None):
    studio(WORLD, 7.1, .55, 50, dist=26)
    hot = {3, 8, 12, 17, 21, 26, 30, 34, 39, 42, 47, 55, 58, 63, 66, 71, 79, 84, 90}; assert len(hot) == 19
    o, w = gloss(ORANGE), gloss(CREAM); src = {}
    for k, m in ((1, o), (0, w)): src[k] = [c for c in handset(m, (0, 0, -50), scale=.2, lod=0).children]
    order = sorted(hot)
    for i in range(100):
        x, y = (i % 10 - 4.5) * .58, 2.05 - (i // 10) * .62; h = i in hot
        if t is None: up = .28 if h else 0
        else: h = h and t > .3 + .05 * order.index(i); up = .28 * pop(t, .3 + .05 * order.index(i), .25) if h else 0
        g = group((x, y, .09 + up), (0, 0, 28), .2)
        for c in src[int(h)]:
            q = c.copy(); bpy.context.scene.collection.objects.link(q); q.parent = g

def s3(t=None):
    studio(WORLD, 6, 2.35)
    L = [("Hi, how can I help?", 0), ("My water heater just died!", 1), ("Is water leaking right now?", 0), ("YES", 1), ("Getting you the on-call tech.", 0)]; z = 3.95
    for i, (x, me) in enumerate(L):
        two = "\n" in x; h = 1.0 if two else .62; w = max(1.0, max(map(len, x.split("\n"))) * .158 + .55); z -= h / 2; p = pop(t, .14 + .62 * (i + 1) - .1, .28); c = ORANGE if me else CREAM
        if p > .01:
            g = group(((2.75 - w / 2) if me else (-2.75 + w / 2), -.12 * i, z), scale=p); box((w, .34, h), gloss(c), r=.17, parent=g)
            s = 1 if me else -1; mesh([(s * (w / 2 - .5), -.1, -h / 2 + .04), (s * (w / 2 - .2), -.1, -h / 2 + .04), (s * (w / 2 - .12), 0, -h / 2 - .2), (s * (w / 2 - .5), .1, -h / 2 + .04), (s * (w / 2 - .2), .1, -h / 2 + .04)], [(0, 1, 2), (3, 2, 4), (0, 2, 3), (1, 4, 2)], gloss(c), parent=g)
            words(x, .285, mat(INK), (0, -.176, 0), parent=g, gap=1.05)
        z -= h / 2 + .15

def s4(t=None):
    studio(WORLD, 6, 2.35)
    S = ["Writes it down", "Acts", "Checks the facts", "Works it out", "Listens"]; R = [(0, 3), (.16, -4), (-.12, 5), (.1, -3), (-.06, 4)]; h = .7
    for i, x in enumerate(S):
        d = drop(t, .05 + .34 * i)
        if d < 50:
            g = group((R[i][0], 0, h * (i + .5) + d), (0, 0, R[i][1])); c = ORANGE if i == 4 else CREAM
            box((3.5, 1.1, h - .012), gloss(c) if i == 4 else mat("#EADCC6", .55), r=.07, parent=g); words(x, .32, mat(INK), (.22, -.556, 0), parent=g); lathe([(0, 0), (.21, 0), (.21, .02), (0, .02)], mat(INK), (-1.4, -.548, 0), (90, 0, 0), parent=g); words(str(5 - i), .23, mat(WHITE), (-1.4, -.575, 0), parent=g)

def s5(t=None):
    studio(WORLD, 6, 2.1)
    for i, (k, x) in enumerate((("2", -2.15), ("+", -1.25), ("2", -.4), ("=", .52))):
        d = drop(t, .05 + .2 * i)
        if d < 50: words(k, 1.45, gloss(CREAM), (x, 0, .56 + d), depth=.2, round_=.03)
    d = drop(t, 1.0)
    if d < 50: words("5", 2.6, gloss(ORANGE), (1.75, -.1, .97 + d), depth=.32, round_=.04)
    p = pop(t, 1.7, .3)
    if p > .01:
        g = group((2.2, -.62, .72), (0, 10, 0), .95 * p)
        for a, s in ((-14, -.15), (14, .15)): box((.22, .03, .85), gloss(INK), (s, .02, -.55), (0, -a, 0), r=.01, parent=g)
        for i in range(18): box((.17, .05, .2), gloss(INK), (.4 * math.sin(i * pi / 9), 0, .4 * math.cos(i * pi / 9)), (0, i * 20, 0), r=.03, parent=g)
        cyl(.36, .1, gloss(WHITE), (0, .02, 0), (90, 0, 0), parent=g); words("1st", .3, mat(INK), (0, -.085, 0), parent=g)

def s6(t=None):
    studio(WORLD, 5.6, 1.85, 16)
    for i, (x, w, c) in enumerate(((-1.3, "Voicemail", INK), (1.3, "AI", ORANGE))):
        q = 0 if t is None else .16 * max(0, 1 - abs((t - .6 - .7 * i) / .18)); g = group((x, 0, 0)); box((2.2, 1.9, .7), mat(CREAM, .4), (0, 0, .35), r=.12, parent=g); lathe([(0, .7), (.86, .7), (.86, .78), (.78, .8), (.78, .7)], chrome(), parent=g)
        lathe([(0, .7), (.72, .7), (.72, 1.05), (.7, 1.13), (.6, 1.24), (.35, 1.33), (0, 1.36)], gloss(c), (0, 0, -q), parent=g, sharp=80); words(w, .34, mat(INK), (0, -.956, .33), parent=g)
