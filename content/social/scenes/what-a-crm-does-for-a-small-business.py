from set3d import *
WORLD = "pistachio"
MOVE = {1: 2.4, 2: 1.8, 3: 1.2, 4: 2.2, 5: 1.6, 6: .6}  # seconds of movement in each scene
NOTES = [("Call\nDana??", -1.45, 2.95, -7, ORANGE), ("she called\ntwice", -.62, 3.12, 4, CREAM), ("Quote\nMike", .3, 2.98, -4, CREAM), ("which\nMike?", 1.12, 3.1, 8, CREAM), ("ask Sam", 1.72, 2.55, -6, CREAM),
         ("Sam's\nout", .82, 2.32, 5, CREAM), ("555-01..?", -1.75, 2.15, 6, CREAM), ("follow\nup!!", -.95, 2.2, -5, CREAM), ("with\nwho", -.12, 2.12, 6, CREAM), ("Tues?", .72, 1.72, -8, CREAM), ("or Thurs", -.6, 1.45, -3, CREAM),
         ("which\ninvoice", 1.72, 1.62, 7, CREAM), ("URGENT", -1.62, 1.4, -9, CREAM), ("(ignore)", .55, 1.02, 3, CREAM)]

def k1(t): return step(t, 14, .3, .15)

def s1(t=None):
    studio(WORLD, 5.9, 2.35)
    box((4.3, .22, 2.7), gloss(INK), (0, 0, 2.2), r=.12); box((4.0, .02, 2.35), mat("#2B2724", .25), (0, -.115, 2.22), r=.01)
    box((.6, .2, .9), gloss(INK), (0, .2, .5), r=.06); box((1.8, 1.0, .09), gloss(INK), (0, .1, .045), r=.04)
    for i, (a, x, z, r, c) in enumerate(NOTES[:k1(t)]): note(a, (x, -.14 - .006 * i, z), (0, r, 0), .82, c, .16, .235)
    box((2.7, .85, .1), matte(CREAM), (-.25, -1.9, .06), (3, 0, 0), .05)
    for r in range(4):
        for k in range(12): box((.18, .15, .07), matte(WHITE), (-1.44 + k * .216, -2.19 + r * .19, .135 + r * .01), (3, 0, 0), .03)
    lathe([(0, .02), (.3, .02), (.34, .06), (.34, .72), (.3, .72), (.3, .1), (0, .1)], gloss(WHITE), (1.85, -1.75, 0)); tube([(.33, 0, .58), (.58, 0, .52), (.58, 0, .24), (.33, 0, .18)], .045, gloss(WHITE), loc=(1.85, -1.75, 0)); cyl(.3, .02, mat("#3A2114", .15), (1.85, -1.75, .6), b=.005)

def s2(t=None):
    studio(WORLD, 6, 2.35)
    W = ["Call\nDana??", "which\nMike?", "ask Sam", "URGENT", "Tues?", "555-01..?", "with\nwho", "or Thurs", "she called\ntwice", "follow\nup!!", "Sam's\nout"]; R = random.Random(4)
    for i in range(34):
        lay = i // 9; a = R.uniform(0, 6.28); q = R.uniform(.1, 1) * (1.05 - .24 * lay); d = drop(t, .05 + .035 * i)
        if d < 50: note(W[i % 11] if i in (1, 5, 12, 22, 33) else "", (-1.5 + q * math.cos(a), -.5 + .75 * q * math.sin(a), .12 + .3 * lay + R.uniform(0, .12) + d), (R.uniform(-75, -35), R.uniform(-22, 22), R.uniform(-40, 40)), .82, CREAM, .2, .23)
    p = ease(1 if t is None else (t - 1.3) / .45)
    if p > 0:
        g = group((1.3 + (1 - p) * 4, -.3, 0), (0, 0, -7)); box((2.5, .75, .2), gloss(INK), (0, 0, .1), r=.06, parent=g)
        c = group((0, 0, .15), (-8, 0, 0), parent=g); box((2.3, .05, 2.5), paper(WHITE), (0, 0, 1.25), r=.02, parent=c); box((.85, .05, .3), gloss(ORANGE), (-.7, 0, 2.6), r=.04, parent=c)
        words("Dana", .42, mat(INK), (-.98, -.03, 2.08), align="LEFT", parent=c)
        for i, x in enumerate(("Called Tuesday", "Quote sent Wed", "Follow up Friday")):
            words(x, .215, mat(INK), (-.68, -.03, 1.5 - i * .44), align="LEFT", parent=c); lathe([(0, 0), (.09, 0), (.09, .02), (0, .02)], mat(ORANGE if i == 2 else INK, .6), (-.9, -.025, 1.5 - i * .44), (90, 0, 0), parent=c)

def s3(t=None):
    studio(WORLD, 6, 2.35)
    for x, n, lab, big, c in ((-1.35, 26, "Large companies", "65%", CREAM), (1.35, 10, "Small companies", "25%", ORANGE)):
        k = n if t is None else int(n * ease((t - .1) / 1.1)); h = .125
        for i in range(k): R = random.Random(i + n); box((1.5, 1.5, h - .008), paper(c), (x + R.uniform(-.05, .05), .3 + R.uniform(-.05, .05), h * (i + .5)), (0, 0, R.uniform(-5, 5)), .006)
        if k: words(big, .66, mat(INK, .6), (x, -.3, h * k + .29), depth=.07)
        place(lab, (x, -1.35, 0), 2.35, .5, .235)

def s4(t=None):
    studio(WORLD, 6, 2.35, 11)
    box((3.7, 1.7, 3.85), matte(CREAM), (0, .6, 1.95), r=.07)
    for i, q in enumerate(("Who are they?", "What's happened?", "What's open now?", "What's next?")):
        z = 3.38 - i * .935; o = [.0, 0, 0, .95][i] if t is None else (.55 * max(0, 1 - abs((t - .35 - .5 * i) / .35)) if i < 3 else .95 * ease((t - 1.75) / .4)); y = -.27 - o; c = ORANGE if i == 3 else CREAM
        box((3.46, .1, .86), gloss(c) if i == 3 else mat(CREAM, .4), (0, y, z), r=.04); tube([(-.45, 0, 0), (-.45, -.16, 0), (.45, -.16, 0), (.45, 0, 0)], .035, chrome(), smooth=False, loc=(0, y - .04, z - .27))
        words(q, .3, mat(INK), (0, y - .055, z + .1))
        if o > .02:
            for s in (-1, 1): box((.04, o + .1, .6), mat(CREAM, .5), (s * 1.62, y + o / 2, z), r=.01)
            box((3.2, o + .1, .04), mat("#CFC4B2", .6), (0, y + o / 2, z - .3), r=.01)
            for j in range(int(o / .1)): box((3.0, .02, .62), paper(WHITE if j % 3 else ORANGE), (0, y + .12 + j * .1, z + .1), r=.01)

def s5(t=None):
    studio(WORLD, 5.2, 2.05)
    d = drop(t, .35, 1.6, .3); a = 0 if t is None or t < .65 else 6 * math.sin((t - .65) * 14) * max(0, 1 - (t - .65) / .9)
    lathe([(0, 0), (.72, 0), (.78, .05), (.86, 1.75), (.8, 1.75), (.72, .16), (0, .16)], glass(), (-.7, 0, 0))
    g = group((-.28, 0, .2 + d), (0, -17 + a, 0)); box((.17, .13, 2.75), gloss(ORANGE), (0, 0, 1.38), r=.06, parent=g); box((.23, .12, .72), gloss(ORANGE), (0, 0, 2.85), r=.06, parent=g)
    for i in range(7):
        for j in range(2): cyl(.034, .24, mat(WHITE, .6), (-.1, -.03 + .06 * j, 2.6 + i * .082), (0, -90, 0), .01, g)
    tubepack(gloss(WHITE), gloss(INK), (.75, -.75, .27), (0, 0, 16), .85)

def s6(t=None):
    studio(WORLD, 4.6, 2.0, 4)
    box((4.2, .16, 2.3), mat("#C79B66", .9, grain=.5), (0, .3, 1.35), r=.03)
    for s in (-1, 1): box((4.5, .24, .16), matte(CREAM), (0, .28, 1.35 + s * 1.2), r=.03); box((.16, .22, 2.3), matte(CREAM), (s * 2.17, .28, 1.35), r=.03)
    p = pop(t, .3, .25); note("Call\nDana", (0, .1 - (1 - p) * 2, 1.35), (0, -4 + (1 - p) * 30, 0), 1.6, ORANGE, .1, .5)
    ball(.11, gloss(INK), (0, -.02 - (1 - p) * 2, 1.98), (1, .6, 1))
