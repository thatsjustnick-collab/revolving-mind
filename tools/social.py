#!/usr/bin/env python3
"""Social kit for one blog post: staged 3D pictures with a short headline on top.

  python3 tools/social.py <slug> <out-folder> --draft    # quick small preview sheet of every slide (about 1 minute)
  python3 tools/social.py <slug> <out-folder> --no-reel  # finished stills: carousel, LinkedIn PDF, Story, captions (6 to 8 minutes)
  python3 tools/social.py <slug> <out-folder>            # everything, including the Reel with sound (add 10 to 15 minutes)

Needs: pip install bpy soundfile numpy opencv-python-headless pyyaml pillow, plus Playwright and ffmpeg.
Words come from content/social/<slug>.yaml, pictures from content/social/scenes/<slug>.py. See SOCIAL.md.
Finished pictures are kept in <out-folder>/.work, so running again only redoes what changed. Exits 1 if words don't fit.
"""
import base64, hashlib, html, importlib.util, json, re, subprocess, sys
from pathlib import Path
import cv2, numpy as np, yaml
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import set3d, sound

ROOT = Path(__file__).resolve().parent.parent; F = ROOT / "src/brand/fonts"; W, FEED, TALL, FPS = 1080, 1350, 1920, 30
BAND = (.25, .8125)  # the strip of the Reel frame where things move
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
FACE = "".join(f"@font-face{{font-family:{n};font-weight:{w};src:url(data:font/woff2;base64,{b64(F / f)}) format('woff2')}}" for n, w, f in [("Sora", 600, "sora-latin-600-normal.woff2"), ("Jak", 600, "plus-jakarta-sans-latin-600-normal.woff2")])
CSS = FACE + """*{box-sizing:border-box;margin:0}html,body{background:transparent}body{width:1080px;position:relative;overflow:hidden;font:600 38px/1.35 Jak;color:var(--c)}
.t{position:absolute;left:72px;right:72px;top:var(--top)}h1{font:600 var(--h)/1.02 Sora;letter-spacing:-.045em;text-wrap:balance}
.t p{margin-top:24px;max-width:880px;text-wrap:balance}.f{position:absolute;left:72px;right:72px;bottom:var(--bot);display:flex;justify-content:space-between;align-items:flex-end;gap:40px;font-size:26px;line-height:1.3;white-space:nowrap}.f img{height:52px;flex:none}"""

def words_html(s, mode, dark, last_line=None):
    c, o = ("#F9F1E6", "rmm-logo-white") if dark else ("#191614", "rmm-logo"); svg = re.sub("#0A1530", "#191614", (ROOT / f"src/brand/svg/{o}.svg").read_text(), flags=re.I)
    top, bot = {"feed": (74, 58), "story": (270, 330), "reel": (262, 335)}[mode]; r = last_line if last_line is not None else f"Source: {s['source']}" if s.get("source") else s.get("corner", "")
    e = lambda x: html.escape(str(x or ""), quote=False)
    return f'<!doctype html><meta charset="utf-8"><style>{CSS} body{{--c:{c};--top:{top}px;--bot:{bot}px;--h:{s.get("size", 92)}px;height:{FEED if mode == "feed" else TALL}px}}</style><div class="t"><h1>{e(s["title"])}</h1>{"<p>" + e(s["sub"]) + "</p>" if s.get("sub") else ""}</div><div class="f"><img src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}"><span>{e(r)}</span></div>'

def level(wav):
    """One fixed gain to about -14 LUFS plus a peak limiter, so the quiet opening and the drop keep their contrast."""
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return f"volume={-14 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1]):.2f}dB,aresample=176400,alimiter=limit=0.8:attack=3:release=60:level=false,aresample=44100"

def main():
    slug, out = sys.argv[1], Path(sys.argv[2]); work = out / ".work"; work.mkdir(parents=True, exist_ok=True)
    d = yaml.safe_load((ROOT / f"content/social/{slug}.yaml").read_text()); S = d["slides"]; n = len(S); bad = []
    if "\u2014" in json.dumps(d, ensure_ascii=False): bad.append("the file contains an em-dash")
    src = ROOT / f"content/social/scenes/{slug}.py"; sp = importlib.util.spec_from_file_location("scene", src); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); code = src.read_text(); lib = Path(set3d.__file__).read_text()
    head = re.split(r"(?m)^def s1\(", code)[0] + "".join(re.findall(r"(?ms)^def (?!s\d)\w+\(.*?(?=^def |\Z)", code))
    def picture(i, t, kind):
        """The rendered image for slide i at second t (None is the finished pose). Reused if nothing changed."""
        body = re.search(rf"(?ms)^def s{i}\(.*?(?=^def |\Z)", code)[0]; q = None
        if t is not None:
            if t >= M.MOVE[i]: t = None
            else: q = getattr(M, f"k{i}")(t) if hasattr(M, f"k{i}") else round(t * 15)
        if kind == "band" and t is None: return None
        f = work / f"{i}-{kind}-{q}-{hashlib.md5((lib + head + body).encode()).hexdigest()[:8]}.png"
        if not f.exists():
            set3d.fresh(); getattr(M, f"s{i}")(t); tmp = work / "tmp.png"
            if kind == "full": set3d.shoot(tmp, W, TALL, 32)
            elif kind == "draft": set3d.shoot(tmp, 432, 540, 8, draft=1)
            else: set3d.shoot(tmp, 720, 1280, 8, BAND, 1)
            tmp.rename(f)
        return f
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": FEED})
        def lay(s, mode, limit, last=None):
            """Words as a see-through layer. Shrinks the headline until it clears the picture (limit is in feed pixels)."""
            s = dict(s); H = FEED if mode == "feed" else TALL; pg.set_viewport_size({"width": W, "height": H}); lim = limit + (0 if mode == "feed" else 285)
            while True:
                pg.set_content(words_html(s, mode, M.WORLD == "plum", last)); pg.evaluate("document.fonts.ready")
                if pg.evaluate("document.querySelector('.t').getBoundingClientRect().bottom") <= lim: break
                s["size"] = s.get("size", 92) - 4
                if s["size"] < 60: bad.append(f"'{s['title']}' runs into the picture ({mode})"); break
            return cv2.imdecode(np.frombuffer(pg.screenshot(omit_background=True, type="png"), np.uint8), cv2.IMREAD_UNCHANGED)
        def over(img, L, a=1.0, dy=0):
            if dy: L = np.roll(L, dy, 0)
            ys = np.where(L[..., 3].any(1))[0]; y0, y1 = ys[0], ys[-1] + 1; m = cv2.merge([L[y0:y1, :, 3]] * 3); m = cv2.convertScaleAbs(m, alpha=a) if a < 1 else m
            r = img[y0:y1]; img[y0:y1] = cv2.add(cv2.multiply(r, 255 - m, scale=1 / 255), cv2.multiply(L[y0:y1, :, :3], m, scale=1 / 255)); return img
        lim = lambda s: s.get("clear", 430)
        if "--draft" in sys.argv:
            T = [cv2.resize(over(cv2.resize(cv2.imread(str(picture(i + 1, None, "draft"))), (W, FEED), interpolation=cv2.INTER_CUBIC), lay(s, "feed", lim(s))), (540, 675), interpolation=cv2.INTER_AREA) for i, s in enumerate(S)]
            T += [np.zeros_like(T[0])] * (-n % 3); cv2.imwrite(str(out / "draft.jpg"), np.vstack([np.hstack(T[k:k + 3]) for k in range(0, len(T), 3)])); [print(" -", x) for x in bad]; print("Draft:", out / "draft.jpg"); return
        base = [cv2.imread(str(picture(i + 1, None, "full"))) for i in range(n)]; crop = lambda im: im[285:285 + FEED].copy(); shots = []
        for i, s in enumerate(S): f = out / f"{slug}-carousel-{i+1}.png"; cv2.imwrite(str(f), over(crop(base[i]), lay(s, "feed", lim(s)))); shots.append(f)
        last = Image.fromarray(cv2.cvtColor(over(crop(base[-1]), lay(S[-1], "feed", lim(S[-1]), "Full guide: link in this post")), cv2.COLOR_BGR2RGB))
        ims = [Image.open(f).convert("RGB") for f in shots[:-1]] + [last]; ims[0].save(out / f"{slug}-linkedin.pdf", save_all=True, append_images=ims[1:], resolution=150, quality=92)
        cv2.imwrite(str(out / f"{slug}-story.png"), over(base[0].copy(), lay(dict(S[0], sub=d.get("story_line")), "story", lim(S[0]), "")))
        cv2.imwrite(str(out / f"{slug}-reel-cover.jpg"), over(base[0].copy(), lay(S[0], "reel", lim(S[0]), "")), [cv2.IMWRITE_JPEG_QUALITY, 93])
        if "--no-reel" not in sys.argv and not bad:
            mood = d.get("music", "bright"); half = 120 / sound.MOODS[mood][0]  # scenes change on the beat
            dur = [max(1, round(float(s.get("seconds", 3.4)) / half)) * half for s in S]; marks = [round(sum(dur[:i]) * FPS) for i in range(n + 1)]
            LY = [lay(s, "reel", lim(s), "" if s.get("corner") == "Swipe" else None) for s in S]; wav = work / "sound.wav"
            sound.make(wav, [{"kind": {"count": "bars", "chat": "chat"}.get(s.get("fx"), "list"), "start": sum(dur[:i]), "dur": dur[i], "events": s.get("hits", []) if i else [], "sound": s.get("sound", "")} for i, s in enumerate(S)], mood)
            for i in range(n):  # film every pose first, so a stopped run can pick up where it left off
                for q in range(marks[i + 1] - marks[i]): picture(i + 1, int(q / 2) / 15, "band")
                print(f"filmed scene {i+1} of {n}", flush=True)
            v = out / f"{slug}-reel.mp4"; y0, y1 = round(BAND[0] * TALL), round(BAND[1] * TALL)
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{TALL}", "-r", str(FPS), "-i", "-", "-i", str(wav), "-af", level(wav), "-ar", "44100", "-shortest", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(v)], stdin=subprocess.PIPE)
            mem = {}; soft = np.ones((y1 - y0, W), np.float32); soft[:110] = np.linspace(0, 1, 110, dtype=np.float32)[:, None]; soft[-90:] = np.linspace(1, 0, 90, dtype=np.float32)[:, None]
            def shot(i, q):
                """Frame q of scene i without words: the filmed pose on the finished picture, with a slow camera move (in, then out)."""
                f = picture(i + 1, int(q / 2) / 15, "band"); N = marks[i + 1] - marks[i]
                if (i, f) not in mem:
                    if len(mem) > 14: mem.clear()
                    im = base[i].copy()
                    if f: im[y0:y1] = cv2.blendLinear(cv2.resize(cv2.imread(str(f)), (W, y1 - y0), interpolation=cv2.INTER_CUBIC), im[y0:y1].copy(), soft, 1 - soft)
                    mem[(i, f)] = im
                u = min(1, q / N); z = 1 + .045 * (u if i % 2 == 0 else 1 - u); return cv2.warpAffine(mem[(i, f)], np.float32([[z, 0, W / 2 * (1 - z)], [0, z, 1150 * (1 - z)]]), (W, TALL), flags=cv2.INTER_LINEAR)
            PAN = 9
            for i in range(n):
                for q in range(marks[i + 1] - marks[i]):
                    fr = shot(i, q)
                    if i and q < PAN:  # the camera whips sideways to the next set
                        x = lambda k: 1 - (1 - k / PAN) ** 3; a, v2 = x(q + 1), x(q + 1) - x(q); off = int(W * a); wide = np.hstack([shot(i - 1, marks[i] - marks[i - 1] - 1), fr])
                        fr = cv2.blur(wide, (max(1, int(W * v2 * .5)), 1))[:, off:off + W].copy()
                    e = 1 if i == 0 else 1 - (1 - max(0, min(1, (q - 3) / 8))) ** 3
                    if e > 0: fr = over(fr, LY[i], e, int(46 * (1 - e)))
                    ff.stdin.write(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB).tobytes())
            ff.stdin.close(); ff.wait()
        b.close()
    c = d["captions"]; alt = "\n".join(f"{i+1}. {s['alt']}" for i, s in enumerate(S))
    (out / f"{slug}-captions.md").write_text(f"# {d['name']}\n\n## Instagram carousel\n\n{c['instagram']}\n\n## Reel\n\n{c['reel']}\n\n## LinkedIn (attach the PDF)\n\n{c['linkedin']}\n\n## Facebook\n\n{c['facebook']}\n\n## Story\n\nAdd a link sticker: https://revolvingmindmedia.com/blog/{slug}\n\n## Alt text for each slide\n\n{alt}\n")
    if bad: print("CHECK FAILED"); [print(" -", x) for x in bad]; sys.exit(1)
    print("Social kit ready:", slug, n, "slides")

if __name__ == "__main__": main()
