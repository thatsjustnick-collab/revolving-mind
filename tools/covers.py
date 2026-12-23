#!/usr/bin/env python3
"""Profile picture and cover images for social profiles. python3 tools/covers.py <out-folder> [--draft]"""
import base64, importlib.util, re, sys
from pathlib import Path
import cv2, numpy as np
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
from set3d import *
import set3d, social
R0 = Path(__file__).resolve().parent.parent; mark = (R0 / "src/brand/svg/rmm-mark.svg").read_text()
PATHS = [[tuple(map(float, p)) for p in re.findall(r"(-?[\d.]+) (-?[\d.]+)", d)] for d in re.findall(r'<path d="([^"]+)"', mark)]

def arrow3d(loc, size, rot=(0, 0, 0), m=None):
    """The logo's circular arrow as a standing sculpture, size = its height."""
    g = group(loc, rot, size / 83); 
    for pts in PATHS:
        c = bpy.data.curves.new("a", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = 9; c.bevel_depth = 1.6; c.offset = -1.4; c.bevel_resolution = 4
        s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
        for p, (x, y) in zip(s.points, pts): p.co = (x, -y + 38.6, 0, 1)
        s.use_cyclic_u = True; add(bpy.data.objects.new("a", c), m or gloss(ORANGE), (0, 0, 0), (90, 0, 0), parent=g)
    return g

def scene(slug):
    s = importlib.util.spec_from_file_location("x" + slug[:9].replace("-", "") + slug[-4:].replace("-", ""), R0 / f"content/social/scenes/{slug}.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
PH, PL = scene("how-ai-receptionists-work"), scene("how-ai-assistants-decide-which-businesses-to-mention")

def phone(x, y, s, r):
    PH.desk_phone(group((x, y, 0), (0, 0, r), s), gloss(CREAM), mat(WHITE, .4))

def monitor(x, y, s, r):
    g = group((x, y, 0), (0, 0, r), s); box((3.5, .2, 2.2), gloss(INK), (0, 0, 1.75), r=.1, parent=g); box((3.25, .02, 1.95), mat("#2B2724", .25), (0, -.105, 1.76), r=.01, parent=g); box((.5, .18, .7), gloss(INK), (0, .15, .35), r=.05, parent=g); box((1.4, .9, .08), gloss(INK), (0, .1, .04), r=.03, parent=g)
    for a, nx, nz, rr, c in (("Call\nDana", -1.05, 2.2, -6, ORANGE), ("Quote\nsent", -.2, 2.25, 4, CREAM), ("Friday", .7, 2.15, -5, CREAM), ("Say\nthanks", -.65, 1.35, 5, CREAM), ("Follow\nup", .3, 1.38, -4, CREAM), ("Done!", 1.12, 1.4, 7, CREAM)): note(a, (nx, -.13, nz), (0, rr, 0), .78, c, .12, .24, g)

def gumball(x, y, s):
    g = group((x, y, 0), scale=s); b = gloss(CREAM); R = random.Random(8)
    lathe([(0, 0), (.95, 0), (1.0, .05), (.95, .14), (.62, .3), (.6, 1.0), (.85, 1.15), (.9, 1.3), (.75, 1.42), (0, 1.42)], b, parent=g, sharp=60)
    lathe([(1.12 * math.sin(a * pi / 40), 2.4 - 1.12 * math.cos(a * pi / 40)) for a in range(6, 37)], glass(), parent=g, sharp=180); lathe([(0, 3.42), (.42, 3.42), (.45, 3.47), (.4, 3.58), (.15, 3.66), (.12, 3.8), (0, 3.84)], b, parent=g, sharp=85); k = 0
    cols = [gloss(ORANGE), gloss(CREAM), gloss(INK), gloss(CREAM), gloss("#8C78C9")]
    for la in range(7):
        z = 1.52 + la * .25; q = math.sqrt(max(0, 1.05 ** 2 - (z - 2.4) ** 2)) - .165
        for ring in range(4):
            rr = q - ring * .33
            if rr > .1 or ring == 0:
                n = max(1, int(2 * pi * rr / .345))
                for i in range(n): ball(.165, cols[(k * 7 + k // 5) % 5], (rr * math.cos(2 * pi * (i + la * .5) / n), rr * math.sin(2 * pi * (i + la * .5) / n), z), parent=g, seg=20); k += 1
    box((.62, .2, .5), chrome(), (0, -.62, .72), r=.05, parent=g); cyl(.14, .16, gloss(INK), (0, -.72, .8), (90, 0, 0), parent=g)

def shopball(x, y, s, r=-18):
    o = group((x, y, 0), scale=s); lathe([(0, 0), (1.05, 0), (1.1, .06), (1.0, .2), (.72, .32), (.68, .5), (.86, .66), (.8, .72), (0, .6)], gloss(INK), sharp=60, parent=o); ball(1.35, glass(), (0, 0, 1.88), seg=96, parent=o)
    g = group((0, 0, 1.25), (0, 0, r), .62, o); box((1.7, 1.1, 1.25), mat(CREAM, .6), (0, 0, .62), r=.03, parent=g); box((1.8, 1.2, .12), mat("#6A55A8", .5), (0, 0, 1.28), r=.03, parent=g); box((.42, .05, .8), gloss(ORANGE), (.5, -.55, .42), r=.02, parent=g); box((.85, .05, .5), mat("#FFE2A8", .3, glow=1.6), (-.3, -.55, .55), r=.02, parent=g)
    for i in range(8): box((.2125, .42, .04), mat(ORANGE if i % 2 else WHITE, .5), (-.745 + i * .2125, -.72, .98), (24, 0, 0), r=.005, parent=g)

def plunger(x, y, s): PL.plunger((x, y, 0), gloss(CREAM), mat("#C98F55", .5), s)

# name, pixels, frame width, height of the frame centre, scene, text box (left, top, width in % of the image), alignment, headline size in px
H = "Your brand is our business."; S = "AI-powered, full-service marketing agency"; U = "revolvingmindmedia.com"
COVERS = {
 "Facebook cover": (2553, 945, 15.4, 2.55, lambda: (gumball(-6.35, .6, .72), monitor(-3.55, .3, .84, 10), arrow3d((0, -.1, 0), 2.75, (0, 0, -6)), phone(2.9, -.35, .78, 12), shopball(5.4, .1, .74), plunger(6.9, .2, .82)), (17, 8, 66), "center", 118),
 "LinkedIn company cover": (4536, 768, 23.6, 1.72, lambda: (monitor(1.9, .3, .92, 10), arrow3d((5.0, -.1, 0), 2.95, (0, 0, -6)), phone(7.75, -.35, .76, 12), shopball(10.2, .1, .8)), (20, 20, 36), "left", 170),
 "LinkedIn personal cover": (3168, 792, 18.6, 2.0, lambda: (monitor(3.1, .3, .8, 10), arrow3d((5.75, -.1, 0), 2.65, (0, 0, -6)), phone(8.05, -.4, .64, 12)), (27, 18, 33), "left", 124),
}

def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); draft = "--draft" in sys.argv; only = [a for a in sys.argv[2:] if a[0] != "-"]
    logo = re.sub("#0A1530", "#191614", (R0 / "src/brand/svg/rmm-logo.svg").read_text(), flags=re.I); uri = lambda s: "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1080})
        xs, ys = zip(*(q for P in PATHS for q in P)); r = max(math.hypot(x, y) for x, y in zip(xs, ys)); k = 1080 * .5 * .64 / 38.55; cy = 540 + 2.2 * k  # nudged down so the arrowhead balances inside the circle
        ds = "".join(f'<path d="M{" L".join(f"{x} {y}" for x, y in P)} Z" fill="#F26A21" stroke="#F26A21" stroke-width=".5" stroke-linejoin="round"/>' for P in PATHS)
        pg.set_content(f'<style>*{{margin:0}}body{{background:#0A1530}}</style><svg width="1080" height="1080"><g transform="translate(540 {cy}) scale({k})">{ds}</g></svg>'); pg.screenshot(path=str(out / "Instagram profile picture.png"))
        for name, (w, h, fw, look, build, (l, t, bw), al, fs) in COVERS.items():
            if only and name not in only: continue
            fresh(); studio("lilac", fw, look, 7, dist=40); build(); z = .3 if draft else 1; f = out / ".cover.png"; shoot(f, int(w * z), int(h * z), 10 if draft else 40, draft=1 if draft else False)
            img = cv2.resize(cv2.imread(str(f)), (w, h), interpolation=cv2.INTER_CUBIC); pg.set_viewport_size({"width": w, "height": h})
            pg.set_content(f"""<style>{social.FACE}*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}.t{{position:absolute;left:{l}%;top:{t}%;width:{bw}%;text-align:{al};color:#191614}}h1{{font:600 {fs}px/1.0 Sora;letter-spacing:-.045em;text-wrap:balance}}p{{font:600 {fs*.36:.0f}px/1.3 Jak;margin-top:{fs*.24:.0f}px}}</style><div class=t><h1>{H}</h1><p>{S if al == "center" else S + "<br>" + U}</p></div>"""); pg.evaluate("document.fonts.ready")
            L = cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED).astype(np.float32); a = L[..., 3:] / 255; img = (img * (1 - a) + L[..., :3] * a).astype(np.uint8)
            cv2.imwrite(str(out / f"{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 92]); print(name, w, h, (out / f"{name}.jpg").stat().st_size // 1024, "KB")
        b.close()
if __name__ == "__main__": main()
