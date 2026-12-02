#!/usr/bin/env python3
"""Branded blog images for revolvingmindmedia.com.

  python3 tools/images.py cover  <slug> "<title>" "<category>"
  python3 tools/images.py bars   <slug> <name> <spec.json>    # bar chart figure
  python3 tools/images.py steps  <slug> <name> <spec.json>    # numbered process figure

Images are written to content/images/<slug>/<name>.png. They use only the brand fonts and colors in this
repo, so every image is original (no stock photos, no licensing questions).

bars spec:  {"title": "...", "unit": "%", "source": "BrightLocal, 2026", "rows": [["Business websites", 42], ...]}
steps spec: {"title": "...", "steps": [["Short title", "One line of detail"], ...]}
"""
import json, os, sys, html
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "src/brand/fonts"
NAVY, NAVY2, ORANGE, INK, MUTED, PAPER = "#0A1530", "#16295A", "#F26A21", "#0A1530", "#5A6688", "#F3F5FA"

def font_css():
    f = lambda n: (FONTS / n).as_uri()
    return f"""
@font-face{{font-family:Sora;font-weight:600;src:url({f('sora-latin-600-normal.woff2')})}}
@font-face{{font-family:Sora;font-weight:700;src:url({f('sora-latin-700-normal.woff2')})}}
@font-face{{font-family:Jakarta;font-weight:400;src:url({f('plus-jakarta-sans-latin-400-normal.woff2')})}}
@font-face{{font-family:Jakarta;font-weight:600;src:url({f('plus-jakarta-sans-latin-600-normal.woff2')})}}
@font-face{{font-family:Jakarta;font-weight:700;src:url({f('plus-jakarta-sans-latin-700-normal.woff2')})}}
@font-face{{font-family:Jakarta;font-weight:800;src:url({f('plus-jakarta-sans-latin-800-normal.woff2')})}}
*{{margin:0;box-sizing:border-box}}"""

def ring_svg(color=ORANGE, opacity=1):
    svg = (ROOT / "src/brand/svg/rmm-mark.svg").read_text()
    svg = svg.replace("#F26A21", color)
    return svg.replace("<svg ", f'<svg style="opacity:{opacity}" ', 1)

S = 'fill="none" stroke="#FFFFFF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"'
O = 'fill="none" stroke="#F26A21" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"'
MOTIFS = {  # simple line drawings in a 400x400 box, one per topic area
 "ai search": f'<circle cx="170" cy="170" r="95" {S}/><path d="M240 240 L330 330" {S}/><path d="M150 120 l12 30 30 12 -30 12 -12 30 -12 -30 -30 -12 30 -12z" fill="#F26A21"/><path d="M215 175 l7 16 16 7 -16 7 -7 16 -7 -16 -16 -7 16 -7z" fill="#F26A21"/>',
 "ai systems": f'<rect x="40" y="70" width="230" height="140" rx="26" {S}/><path d="M90 210 l-20 50 70 -50" {S}/><rect x="150" y="190" width="210" height="120" rx="26" {O}/><path d="M310 310 l20 45 -65 -45" {O}/><circle cx="215" cy="250" r="9" fill="#F26A21"/><circle cx="255" cy="250" r="9" fill="#F26A21"/><circle cx="295" cy="250" r="9" fill="#F26A21"/>',
 "crm & automation": f'<circle cx="70" cy="200" r="34" {S}/><circle cx="200" cy="110" r="34" {O}/><circle cx="200" cy="290" r="34" {S}/><circle cx="330" cy="200" r="34" {O}/><path d="M100 182 L170 128 M100 218 L170 272 M230 128 L300 182 M230 272 L300 218" {S}/>',
 "websites": f'<rect x="40" y="70" width="320" height="250" rx="22" {S}/><path d="M40 120 H360" {S}/><circle cx="75" cy="95" r="7" fill="#FFFFFF"/><circle cx="100" cy="95" r="7" fill="#FFFFFF"/><rect x="75" y="155" width="150" height="22" rx="11" fill="#F26A21"/><path d="M75 210 H320 M75 245 H280 M75 280 H230" {S}/>',
 "ux & design": f'<rect x="40" y="60" width="200" height="140" rx="18" {S}/><rect x="160" y="200" width="200" height="140" rx="18" {S}/><path d="M250 130 L250 230 L272 208 L290 250 L310 241 L292 200 L322 200 Z" fill="#F26A21"/>',
 "strategy": f'<circle cx="80" cy="320" r="24" {S}/><path d="M104 320 C200 320 120 200 210 200 C300 200 220 90 300 90" {O} stroke-dasharray="1 24"/><circle cx="320" cy="80" r="30" {S}/><path d="M320 80 l0 -60" {S}/>',
 "local search": f'<path d="M200 350 C130 260 90 210 90 160 a110 110 0 0 1 220 0 c0 50 -40 100 -110 190z" {S}/><circle cx="200" cy="160" r="40" {O}/><path d="M80 360 H320" {S}/>',
 "ads & social": f'<path d="M70 170 L250 90 V310 L70 230 Z" {S}/><path d="M70 170 V230" {S}/><path d="M110 245 L135 330" {S}/><path d="M290 160 C320 180 320 220 290 240" {O}/><path d="M320 130 C370 170 370 230 320 270" {O}/>',
 "brand": f'<circle cx="150" cy="150" r="80" {S}/><circle cx="250" cy="150" r="80" {O}/><circle cx="200" cy="240" r="80" {S}/>',
 "print": f'<rect x="90" y="60" width="200" height="270" rx="10" {S}/><rect x="130" y="100" width="200" height="270" rx="10" fill="#0A1530" {O}/><path d="M165 160 H295 M165 200 H295 M165 240 H260" {S}/>',
 "client portals": f'<rect x="80" y="170" width="240" height="180" rx="22" {S}/><path d="M130 170 V120 a70 70 0 0 1 140 0 V170" {S}/><circle cx="200" cy="250" r="22" fill="#F26A21"/><path d="M200 270 V305" {O}/>',
 "athletes": f'<path d="M120 70 L160 50 Q200 80 240 50 L280 70 L340 130 L300 170 L280 150 V350 H120 V150 L100 170 L60 130 Z" {S}/><path d="M200 175 l14 30 33 4 -24 23 6 33 -29 -16 -29 16 6 -33 -24 -23 33 -4z" fill="#F26A21"/>',
}

def motif_for(category):
    c = category.lower()
    for k in MOTIFS:
        if k in c or c in k:
            return MOTIFS[k]
    for k, words in {"ai search": ["seo", "search", "geo"], "ai systems": ["ai", "chat", "receptionist"], "crm & automation": ["crm", "email", "automation", "backend"],
                     "websites": ["web", "site"], "ux & design": ["ux", "ui"], "local search": ["local", "google business"], "ads & social": ["ads", "social", "advert"],
                     "client portals": ["portal", "app"], "athletes": ["athlete", "nil"], "brand": ["brand", "identity"], "print": ["print", "collateral"]}.items():
        if any(w in c for w in words):
            return MOTIFS[k]
    return MOTIFS["strategy"]

def shoot(page_html, out, w, h):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.html"); tmp.write_text(page_html)
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(tmp.as_uri()); pg.wait_for_timeout(300); pg.screenshot(path=str(out)); b.close()
    tmp.unlink()
    print("wrote", out)

def cover(slug, title, category):
    size = 64 if len(title) < 48 else 56 if len(title) < 68 else 48
    logo = (ROOT / "src/brand/svg/rmm-logo-white.svg").as_uri()
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{font_css()}
body{{width:1200px;height:630px;background:{NAVY};position:relative;overflow:hidden;font-family:Jakarta,sans-serif;color:#fff}}
.ring{{position:absolute;left:-120px;bottom:-200px;width:520px;height:520px}} .ring svg{{width:100%;height:100%}}
.panel{{position:absolute;right:56px;top:115px;width:400px;height:400px;border-radius:32px;background:{NAVY2}}}
.panel svg{{width:100%;height:100%}}
.txt{{position:absolute;left:72px;top:72px;width:620px;height:486px;display:flex;flex-direction:column}}
.cat{{font:700 18px Jakarta;letter-spacing:.16em;text-transform:uppercase;color:{ORANGE}}}
h1{{font:600 {size}px/1.12 Sora;letter-spacing:-.02em;margin-top:26px;text-wrap:balance}}
.foot{{margin-top:auto;display:flex;align-items:center;gap:18px;font:600 17px Jakarta;color:#AEB9D6}} .foot img{{height:40px}}
</style></head><body>
<div class="ring">{ring_svg('#FFFFFF', .05)}</div>
<div class="panel"><svg viewBox="0 0 400 400">{motif_for(category)}</svg></div>
<div class="txt"><div class="cat">{html.escape(category)}</div><h1>{html.escape(title)}</h1>
<div class="foot"><img src="{logo}" alt=""><span>revolvingmindmedia.com/blog</span></div></div>
</body></html>"""
    shoot(page, ROOT / f"content/images/{slug}/cover.png", 1200, 630)

def bars(slug, name, spec):
    rows = spec["rows"]; mx = max(v for _, v in rows); unit = spec.get("unit", "")
    items = "".join(f'<div class="row"><div class="lab">{html.escape(str(l))}</div><div class="track"><div class="bar{" hi" if i == 0 else ""}" style="width:{v / mx * 100:.1f}%"></div></div><div class="val">{v:g}{html.escape(unit)}</div></div>' for i, (l, v) in enumerate(rows))
    h = 190 + 64 * len(rows)
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{font_css()}
body{{width:1200px;height:{h}px;background:#fff;font-family:Jakarta,sans-serif;color:{INK};padding:56px 64px}}
h2{{font:600 30px/1.2 Sora;letter-spacing:-.01em;margin-bottom:34px}}
.row{{display:grid;grid-template-columns:300px 1fr 90px;align-items:center;gap:22px;height:64px}}
.lab{{font:600 19px Jakarta}} .track{{height:30px;background:{PAPER};border-radius:8px;overflow:hidden}}
.bar{{height:100%;background:{NAVY};border-radius:8px}} .bar.hi{{background:{ORANGE}}}
.val{{font:700 22px Jakarta;text-align:right;font-variant-numeric:tabular-nums}}
.src{{margin-top:22px;font:400 16px Jakarta;color:{MUTED}}}
</style></head><body><h2>{html.escape(spec['title'])}</h2>{items}<div class="src">Source: {html.escape(spec.get('source', ''))}</div></body></html>"""
    shoot(page, ROOT / f"content/images/{slug}/{name}.png", 1200, h)

def steps(slug, name, spec):
    st = spec["steps"]; n = len(st)
    cols = "".join(f'<div class="st"><div class="n">{i + 1}</div><b>{html.escape(t)}</b><span>{html.escape(d)}</span></div>' for i, (t, d) in enumerate(st))
    page = f"""<!doctype html><html><head><meta charset="utf-8"><style>{font_css()}
body{{width:1200px;height:430px;background:{NAVY};font-family:Jakarta,sans-serif;color:#fff;padding:56px 64px}}
h2{{font:600 30px/1.2 Sora;margin-bottom:44px}}
.grid{{display:grid;grid-template-columns:repeat({n},1fr);gap:0;position:relative}}
.grid:before{{content:"";position:absolute;left:28px;right:28px;top:27px;height:2px;background:#2E4380}}
.st{{position:relative;padding-right:22px}} .n{{width:56px;height:56px;border-radius:50%;background:{NAVY};border:3px solid {ORANGE};color:{ORANGE};display:grid;place-items:center;font:800 22px Jakarta;margin-bottom:22px;position:relative}}
b{{display:block;font:700 21px/1.25 Jakarta;margin-bottom:8px}} span{{font:400 17px/1.45 Jakarta;color:#C7D0E6}}
</style></head><body><h2>{html.escape(spec['title'])}</h2><div class="grid">{cols}</div></body></html>"""
    shoot(page, ROOT / f"content/images/{slug}/{name}.png", 1200, 430)

if __name__ == "__main__":
    kind = sys.argv[1]
    if kind == "cover": cover(sys.argv[2], sys.argv[3], sys.argv[4])
    elif kind == "bars": bars(sys.argv[2], sys.argv[3], json.loads(Path(sys.argv[4]).read_text()))
    elif kind == "steps": steps(sys.argv[2], sys.argv[3], json.loads(Path(sys.argv[4]).read_text()))
    else: sys.exit(__doc__)
