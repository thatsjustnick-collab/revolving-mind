#!/usr/bin/env python3
"""Social kit for one blog post, made from content/social/<slug>.yaml.

  python3 tools/social.py <slug> <out-folder>            # carousel, LinkedIn PDF, Story, Reel, captions
  python3 tools/social.py <slug> <out-folder> --no-reel  # stills only (fast, for checking the design)

Slide kinds: hook, number, bars, chat, list, compare, journey, say, end. See SOCIAL.md.
Text shrinks to fit. Anything that still doesn't fit is reported and the script exits with code 1.
"""
import base64, html, json, re, subprocess, sys
from pathlib import Path
import yaml
from playwright.sync_api import sync_playwright
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound

ROOT = Path(__file__).resolve().parent.parent
F = ROOT / "src/brand/fonts"
b64 = lambda p: base64.b64encode(p.read_bytes()).decode()
STEP = {"chat": .62, "list": .34, "compare": .4}  # seconds between items appearing in the Reel
MARK = "data:image/svg+xml;base64," + b64(ROOT / "src/brand/svg/rmm-mark.svg")
LOGO = {k: "data:image/svg+xml;base64," + b64(ROOT / f"src/brand/svg/{n}.svg") for k, n in (("light", "rmm-logo-white"), ("dark", "rmm-logo"))}
FACE = "".join(f"@font-face{{font-family:{n};font-weight:{w};src:url(data:font/woff2;base64,{b64(F / f)}) format('woff2')}}" for n, w, f in [
    ("Sora", 700, "sora-latin-700-normal.woff2"), ("Sora", 600, "sora-latin-600-normal.woff2"),
    ("Jak", 600, "plus-jakarta-sans-latin-600-normal.woff2"), ("Jak", 800, "plus-jakarta-sans-latin-800-normal.woff2")])

# background, text, soft text, accent, line, panel
SKIN = {"navy": ("#0A1530", "#FFFFFF", "#B9C5E3", "#F26A21", "#F26A21", "#16295A"),
        "orange": ("#F26A21", "#0A1530", "#0A1530", "#FFFFFF", "#0A1530", "#FF8A4A"),
        "paper": ("#F3F5FA", "#0A1530", "#4B587C", "#D9540F", "#F26A21", "#FFFFFF"),
        "blue": ("#2F5BFF", "#FFFFFF", "#E3EAFF", "#FFD9C4", "#FFFFFF", "#1E43D6")}
ORDER = ["navy", "paper", "orange", "navy", "paper", "blue", "navy", "paper"]

CSS = FACE + """
*{box-sizing:border-box;margin:0}body{background:#000;font-family:Jak,sans-serif;font-weight:600}
.s{position:absolute;inset:0;overflow:hidden;background:var(--bg);color:var(--fg)}
.logo{position:absolute;left:72px;top:var(--top);height:50px}
.box{position:absolute;left:72px;right:72px;top:calc(var(--top) + 104px);bottom:var(--bot);display:flex;flex-direction:column;gap:40px;justify-content:center}
h1{font:700 calc(var(--h,104px)*var(--k,1))/1.04 Sora;letter-spacing:-.035em;text-wrap:balance}h1 em{font-style:normal;color:var(--ac)}
.sub{font-size:calc(42px*var(--k,1));line-height:1.38;color:var(--soft);text-wrap:pretty}.sub b{color:var(--fg);font-weight:800}
.src{font-size:26px;color:var(--soft);line-height:1.35}
.art{flex:1 1 0;min-height:0;display:flex;align-items:center;justify-content:center}.art svg{width:100%;height:100%;overflow:visible}
.num{font:700 calc(330px*var(--k,1))/.88 Sora;letter-spacing:-.06em;color:var(--ac);white-space:nowrap}
.bars{display:grid;gap:34px}.bar p{display:flex;justify-content:space-between;align-items:baseline;gap:20px;font-size:40px;margin-bottom:14px}.bar p b{font:700 64px/1 Sora;letter-spacing:-.04em}
.bar div{height:64px;border-radius:14px;background:var(--pan)}.bar i{display:block;height:100%;border-radius:14px;background:var(--ln)}.bar.low i{background:var(--soft)}
.chat{display:flex;flex-direction:column;gap:24px}.chat p{max-width:84%;padding:26px 36px;border-radius:38px;font-size:calc(41px*var(--k,1));line-height:1.32}
.chat .in{align-self:flex-start;background:var(--pan);border-bottom-left-radius:8px}.chat .out{align-self:flex-end;background:var(--ln);color:var(--bg);border-bottom-right-radius:8px}
.list{display:grid;gap:0}.list div{padding:28px 0;border-top:4px solid var(--ln);display:grid;gap:8px}.list b{font:700 calc(50px*var(--k,1))/1.12 Sora;letter-spacing:-.025em}.list span{font-size:calc(36px*var(--k,1));line-height:1.35;color:var(--soft)}
.cmp{display:grid;grid-template-columns:1fr 1fr;gap:26px}.cmp>div{padding:40px 36px;border-radius:32px;background:var(--pan);display:grid;gap:24px;align-content:start}.cmp>div:last-child{background:var(--ln);color:var(--bg)}
.cmp h2{font:700 48px/1.1 Sora;letter-spacing:-.03em}.cmp p{font-size:calc(37px*var(--k,1));line-height:1.3}
.jr{position:relative;flex:1 1 0;min-height:0;max-height:860px}.jr svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.end{display:grid;gap:44px}.url{font:700 44px/1.25 Sora;letter-spacing:-.02em;padding:30px 40px;border-radius:28px;background:var(--ln);color:var(--btn);justify-self:start}
.track{position:absolute;left:0;bottom:var(--tb);width:100%;height:190px;overflow:visible}
"""

def rich(t): return re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(str(t or ""), quote=False))
def bold(t): return re.sub(r"\*(.+?)\*", r"<b>\1</b>", html.escape(str(t or ""), quote=False))

def journey(pts, H):
    """Emotion curve: pts = [label, note, level 0..1]. Lowest point is marked in the accent colour."""
    n, W, top, bot = len(pts), 936, 100, H - 190
    xy = [(70 + i * (W - 140) / (n - 1), bot - p[2] * (bot - top)) for i, p in enumerate(pts)]
    d = f"M{xy[0][0]:.0f} {xy[0][1]:.0f}" + "".join(f" C{(a[0]+b[0])/2:.0f} {a[1]:.0f} {(a[0]+b[0])/2:.0f} {b[1]:.0f} {b[0]:.0f} {b[1]:.0f}" for a, b in zip(xy, xy[1:]))
    low = min(range(n), key=lambda i: pts[i][2]); o = f'<path class="draw" pathLength="1" d="{d}" fill="none" stroke="var(--ln)" stroke-width="20" stroke-linecap="round"/>'
    for i, (p, (x, y)) in enumerate(zip(pts, xy)):
        big = i == low; anchor = "start" if i == 0 else "end" if i == n - 1 else "middle"; tx = x - 34 if i == 0 else x + 34 if i == n - 1 else x
        ny = y + 88 if big else y - 52
        note = f'<text x="{tx:.0f}" y="{ny:.0f}" text-anchor="{anchor}" font-size="{36 if big else 29}" font-weight="800" fill="var(--{"ac" if big else "fg"})">{html.escape(p[1])}</text>' if p[1] else ""
        o += f'<g class="a" data-o="{i+1}"><circle cx="{x:.0f}" cy="{y:.0f}" r="{34 if big else 22}" fill="{"var(--ac)" if big else "var(--bg)"}" stroke="var(--ln)" stroke-width="10"/>{note}<text x="{tx:.0f}" y="{H-40}" text-anchor="{anchor}" font-size="29" fill="var(--soft)">{html.escape(p[0])}</text></g>'
    return f'<div class="jr"><svg viewBox="0 0 {W} {H}" font-family="Jak" font-weight="600">{o}</svg></div>'

def body(s, tall):
    k = s["kind"]; t = f'<h1 class="a">{rich(s["title"])}</h1>' if s.get("title") else ""
    sub = f'<p class="sub a">{bold(s["sub"])}</p>' if s.get("sub") else ""; src = f'<p class="src a">Source: {html.escape(s["source"])}</p>' if s.get("source") else ""
    if k == "hook": return f'{t}<div class="art a">{s["art"]}</div>{sub}'
    if k == "number": return f'<p class="sub a">{bold(s.get("before",""))}</p><div class="num a" data-count="{html.escape(str(s["number"]))}">{html.escape(str(s["number"]))}</div><p class="sub a" style="--k:1.2">{bold(s["after"])}</p>{src}'
    if k == "bars":
        m = 100 if s.get("unit", "%") == "%" else max(float(r[1]) for r in s["rows"]); hi = s.get("highlight", 0)
        return t + '<div class="bars">' + "".join(f'<div class="bar a{"" if i == hi else " low"}"><p><span>{html.escape(r[0])}</span><b data-count="{r[1]}{s.get("unit","%")}">{r[1]}{s.get("unit","%")}</b></p><div><i data-w="{100*float(r[1])/m:.1f}" style="width:{100*float(r[1])/m:.1f}%"></i></div></div>' for i, r in enumerate(s["rows"])) + f"</div>{sub}{src}"
    if k == "chat": return t + '<div class="chat">' + "".join(f'<p class="a {"out" if w == "caller" else "in"}">{html.escape(x)}</p>' for w, x in s["lines"]) + f"</div>{sub}{src}"
    if k == "list": return t + '<div class="list">' + "".join(f'<div class="a"><b>{html.escape(a)}</b><span>{html.escape(b)}</span></div>' for a, b in s["items"]) + f"</div>{src}"
    if k == "compare": return t + '<div class="cmp">' + "".join(f'<div class="a"><h2>{html.escape(c["name"])}</h2>' + "".join(f"<p>{html.escape(x)}</p>" for x in c["items"]) + "</div>" for c in s["columns"]) + f"</div>{sub}{src}"
    if k == "journey": return t + journey(s["points"], 780 if tall else 600) + sub + src
    if k == "say": return t + (f'<div class="art a">{s["art"]}</div>' if s.get("art") else "") + sub + src
    if k == "end": return f'<div class="end"><img class="a" src="{MARK}" width="190" height="190" alt="">{t}{sub}<div class="url a">{html.escape(s.get("button","Full guide: link in bio"))}</div></div>'
    raise SystemExit(f"Unknown slide kind: {k}")

def track(i, n, last):
    """One wavy line that runs unbroken from the first slide to the last."""
    W = 1080; seg = []
    for x in range(-40, W + 41, 20):
        from math import sin, pi
        seg.append(f"{x} {95 + 52 * sin((x + i * W) / (W * 0.8) * pi):.1f}")
    return f'<svg class="track" viewBox="0 0 {W} 190" preserveAspectRatio="none"><path class="line" pathLength="1" d="M{" L".join(seg)}" fill="none" stroke="var(--ln)" stroke-width="24"/></svg>'

def slide(s, i, n, mode):
    bg, fg, soft, ac, ln, pan = SKIN[s.get("color") or ORDER[i % len(ORDER)]]
    if bg == "#F26A21": ac = "#FFFFFF"
    top, bot, tb = {"feed": (70, 250, 38), "story": (270, 400, 190), "reel": (250, 560, 380)}[mode]
    logo = LOGO["dark" if bg == "#F3F5FA" else "light"]
    if bg in ("#F26A21", "#2F5BFF"): lg = f'<div class="logo" style="font:700 34px/50px Sora;letter-spacing:.01em">REVOLVING MIND MEDIA</div>'
    else: lg = f'<img class="logo" src="{logo}" alt="">'
    big = {"hook": 108, "end": 92, "say": 104}.get(s["kind"], 78)
    return f'<section class="s" id="s{i}" data-step="{STEP.get(s["kind"], .16)}" style="--bg:{bg};--fg:{fg};--soft:{soft};--ac:{ac};--ln:{ln};--pan:{pan};--btn:{"#0A1530" if ln == "#F26A21" else bg};--top:{top}px;--bot:{bot}px;--tb:{tb}px;--h:{big}px">{lg}<div class="box">{body(s, mode != "feed")}</div>{track(i, n, i == n - 1)}</section>'

JS = """
const E=x=>1-Math.pow(1-Math.max(0,Math.min(1,x)),4);
function fit(s){const b=s.querySelector('.box');let k=1;const over=()=>{const r=b.getBoundingClientRect();return b.scrollHeight>b.clientHeight+1||[...b.querySelectorAll('h1,p,b,h2,.num,.url,text')].some(e=>{const q=e.getBoundingClientRect();return q.right>1080-40||q.left<40||q.top<r.top-2||q.bottom>r.bottom+2})};
 const art=s.querySelector('.art');const tight=()=>over()||(art&&art.clientHeight<330);
 while(tight()&&k>.62){k-=.03;s.style.setProperty('--k',k);s.querySelectorAll('.sub').forEach(e=>e.style.removeProperty('--k'))}
 const o=[];if(over())o.push('text does not fit');if(art&&art.clientHeight<330)o.push('no room for the picture');return o}
function at(s,t,dur){const st=+s.dataset.step,a=[...s.querySelectorAll('.a')];a.forEach((e,i)=>{const o=+(e.dataset.o??i),p=E((t-.12-o*st)/.55);e.style.opacity=p;const y=(1-p)*70;e.style.transform=e.tagName==='g'?'translate(0px,'+y*.5+'px)':'translateY('+y+'px)'});
 s.querySelectorAll('[data-count]').forEach(e=>{const m=e.dataset.count.match(/^([^0-9]*)([0-9.]+)(.*)$/);if(!m)return;const h=e.closest('.a'),i=a.indexOf(h),p=E((t-.15-i*.16)/.95),d=(m[2].split('.')[1]||'').length;e.textContent=m[1]+(+m[2]*p).toFixed(d)+m[3]});
 s.querySelectorAll('[data-w]').forEach(e=>{const i=a.indexOf(e.closest('.a'));e.style.width=e.dataset.w*E((t-.2-i*.16)/.9)+'%'});
 s.querySelectorAll('.draw').forEach(e=>{e.style.strokeDasharray='1 1';e.style.strokeDashoffset=1-E((t-.1)/1.5)});
 s.querySelectorAll('.line').forEach(e=>{e.style.strokeDasharray='1 1';e.style.strokeDashoffset=1-Math.min(1,t/(dur-.15))});
 s.querySelectorAll('.art svg').forEach(e=>{e.style.transform='scale('+(1+.035*t/dur)+')'});
 s.querySelectorAll('.ring').forEach(e=>{e.style.transformBox='fill-box';e.style.transformOrigin='center';e.style.transform='rotate('+(t<2?Math.sin(t*34)*7*Math.max(0,1-t/2):0)+'deg)'})}
"""
page_html = lambda inner, h: f'<!doctype html><meta charset="utf-8"><style>{CSS} body{{width:1080px;height:{h}px;position:relative;overflow:hidden}}</style>{inner}<script>{JS}</script>'

def level(wav):
    """One fixed gain to about -14 LUFS plus a peak limiter, so the quiet opening and the drop keep their contrast."""
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    lufs = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
    return f"volume={-14 - lufs:.2f}dB,aresample=176400,alimiter=limit=0.8:attack=3:release=60:level=false,aresample=44100"

def main():
    slug, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    d = yaml.safe_load((ROOT / f"content/social/{slug}.yaml").read_text()); S = d["slides"]; n = len(S); bad = []
    if "\u2014" in json.dumps(d, ensure_ascii=False): bad.append("the file contains an em-dash")
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1350})
        shots = []
        for i, s in enumerate(S):
            pg.set_content(page_html(slide(s, i, n, "feed"), 1350)); pg.evaluate("document.fonts.ready")
            bad += [f"slide {i+1}: {m}" for m in pg.evaluate("fit(document.querySelector('.s'))")]
            f = out / f"{slug}-carousel-{i+1}.png"; pg.screenshot(path=str(f)); shots.append(f)
        pg.set_viewport_size({"width": 1080, "height": 1920})
        pg.set_content(page_html(slide(dict(S[0], sub=d.get("story_line", S[0].get("sub"))), 0, 1, "story"), 1920)); pg.evaluate("document.fonts.ready")
        bad += [f"story: {m}" for m in pg.evaluate("fit(document.querySelector('.s'))")]; pg.screenshot(path=str(out / f"{slug}-story.png"))
        from PIL import Image
        pg.set_viewport_size({"width": 1080, "height": 1350}); pg.set_content(page_html(slide(dict(S[-1], button="Full guide: link in this post"), n - 1, n, "feed"), 1350)); pg.evaluate("document.fonts.ready")
        bad += [f"LinkedIn last slide: {m}" for m in pg.evaluate("fit(document.querySelector('.s'))")]; last = out / ".last.png"; pg.screenshot(path=str(last)); pg.set_viewport_size({"width": 1080, "height": 1920})
        ims = [Image.open(f).convert("RGB") for f in shots[:-1] + [last]]; last.unlink(); ims[0].save(out / f"{slug}-linkedin.pdf", save_all=True, append_images=ims[1:], resolution=150, quality=92)
        if "--no-reel" not in sys.argv and not bad:
            order = d.get("reel") or list(range(1, n + 1)); R = [S[i - 1] for i in order]
            dur = [float(s.get("seconds") or {"hook": 3.0, "end": 3.0, "number": 3.4, "say": 3.2}.get(s["kind"], 4.4)) for s in R]
            mood = d.get("music", "bright"); half = 120 / sound.MOODS[mood][0]  # scenes change on the beat
            dur = [max(1, round(x / half)) * half for x in dur]
            pg.set_content(page_html("".join(slide(s, i, len(R), "reel") for i, s in enumerate(R)), 1920)); pg.evaluate("document.fonts.ready")
            bad += [f"reel scene {i+1}: {m}" for i in range(len(R)) for m in pg.evaluate(f"fit(document.getElementById('s{i}'))")]
            v = out / f"{slug}-reel.mp4"; fps = 30; wav = out / ".sound.wav"; sc = []; at0 = 0
            frames = [round(sum(dur[:i + 1]) * fps) - round(sum(dur[:i]) * fps) for i in range(len(dur))]
            for i, (s, du) in enumerate(zip(R, dur)):
                items = {"chat": "lines", "list": "items", "compare": "columns", "journey": "points", "bars": "rows"}.get(s["kind"]); st = STEP.get(s["kind"], .16)
                ev = [.15 + st] if s["kind"] == "number" else [.15 + st] if s["kind"] == "bars" else [.14 + st * (k + 1) for k in range(len(s[items]))] if items else []
                sc.append({"kind": s["kind"], "start": at0, "dur": du, "events": ev, "sound": s.get("sound", "ding" if i == 0 else "")}); at0 += du
            sound.make(wav, sc, mood)
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-r", str(fps), "-i", "-", "-i", str(wav), "-af", level(wav), "-ar", "44100", "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(v)], stdin=subprocess.PIPE)
            for i, du in enumerate(dur):
                pg.evaluate("i=>document.querySelectorAll('.s').forEach((e,j)=>{e.style.display=j===i||j===i-1?'block':'none';e.style.zIndex=j})", i)
                for q in range(frames[i]):
                    t = q / fps
                    pg.evaluate("([i,t,d])=>{const s=document.getElementById('s'+i);at(s,t,d);s.style.clipPath=i?'inset(0 0 0 '+100*(1-E(t/.45))+'%)':'none';if(i&&t>.5)document.getElementById('s'+(i-1)).style.display='none'}", [i, t, du])
                    ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close(); ff.wait(); wav.unlink()
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.2", "-i", str(v), "-frames:v", "1", str(out / f"{slug}-reel-cover.jpg")], check=True)
        b.close()
    c = d["captions"]; alt = "\n".join(f"{i+1}. {s['alt']}" for i, s in enumerate(S))
    (out / f"{slug}-captions.md").write_text(f"# {d['name']}\n\n## Instagram carousel\n\n{c['instagram']}\n\n## Reel\n\n{c['reel']}\n\n## LinkedIn (attach the PDF)\n\n{c['linkedin']}\n\n## Facebook\n\n{c['facebook']}\n\n## Story\n\nAdd a link sticker: https://revolvingmindmedia.com/blog/{slug}\n\n## Alt text for each slide\n\n{alt}\n")
    if bad: print("CHECK FAILED"); [print(" -", x) for x in bad]; sys.exit(1)
    print("Social kit ready:", slug, n, "slides")

if __name__ == "__main__": main()
