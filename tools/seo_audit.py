#!/usr/bin/env python3
"""SEO and GEO audit of the built site. Run after `python3 src/build.py site`.

  python3 tools/seo_audit.py                 # print the report
  python3 tools/seo_audit.py --out FILE.md   # also save it

ERRORS break search or AI visibility and must be fixed before pushing (exit code 1).
WARNINGS are worth fixing. NOTES are follow-ups for the monthly report.
"""
import json, re, sys, datetime as dt
from pathlib import Path
from html.parser import HTMLParser
import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DOMAIN = "https://revolvingmindmedia.com"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ClaudeBot", "PerplexityBot", "Google-Extended", "Bingbot", "Googlebot"]
errors, warnings, notes = [], [], []
today = dt.date.today()


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self.imgs, self.h1, self.h2, self._in = [], [], 0, [], None
        self.meta, self.canonical, self.text = {}, None, []

    def handle_starttag(self, tag, a):
        a = dict(a)
        if tag == "a" and a.get("href"): self.links.append(a["href"])
        if tag == "img": self.imgs.append(a)
        if tag == "h1": self.h1 += 1
        if tag == "h2": self._in = "h2"; self.h2.append("")
        if tag == "meta": self.meta[a.get("name") or a.get("property") or ""] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical": self.canonical = a.get("href")
        if tag in ("script", "style"): self._in = "skip"

    def handle_endtag(self, tag):
        if tag in ("h2", "script", "style"): self._in = None

    def handle_data(self, d):
        if self._in == "h2": self.h2[-1] += d
        elif self._in != "skip": self.text.append(d)


def url_to_file(path):
    path = path.split("#")[0].split("?")[0]
    if path in ("", "/"): return SITE / "index.html"
    p = path.lstrip("/")
    if p.endswith("/"): return SITE / p / "index.html"
    cand = SITE / p
    return cand if cand.suffix else SITE / (p + ".html")


def page_url(f):
    rel = f.relative_to(SITE).as_posix()
    if rel == "index.html": return DOMAIN + "/"
    if rel.endswith("/index.html"): return f"{DOMAIN}/{rel[:-10]}"
    return f"{DOMAIN}/{rel[:-5]}"


if not SITE.exists():
    print("Build the site first: python3 src/build.py site"); sys.exit(1)

sitemap = (SITE / "sitemap.xml").read_text() if (SITE / "sitemap.xml").exists() else ""
sitemap_urls = set(re.findall(r"<loc>(.*?)</loc>", sitemap))
pages, titles, descs, inbound = {}, {}, {}, {}

for f in sorted(SITE.rglob("*.html")):
    s = f.read_text(); p = Page(); p.feed(s); rel = f.relative_to(SITE).as_posix()
    noindex = "noindex" in p.meta.get("robots", "")
    pages[rel] = (p, s)
    if noindex:
        if page_url(f) in sitemap_urls: errors.append(f"{rel}: marked noindex but listed in the sitemap")
        continue
    url = page_url(f)
    t = (re.search(r"<title>(.*?)</title>", s, re.S) or [None, ""])[1].strip()
    d = p.meta.get("description", "")
    titles.setdefault(t, []).append(rel); descs.setdefault(d, []).append(rel)
    if not t: errors.append(f"{rel}: missing <title>")
    elif len(t) > 70: warnings.append(f"{rel}: title is {len(t)} characters, Google shows about 60 to 65")
    elif len(t) < 25: warnings.append(f"{rel}: title is only {len(t)} characters")
    if not d: errors.append(f"{rel}: missing meta description")
    elif not 110 <= len(d) <= 165: warnings.append(f"{rel}: description is {len(d)} characters (aim for 140 to 160)")
    if p.canonical != url: errors.append(f"{rel}: canonical is {p.canonical}, expected {url}")
    if url not in sitemap_urls: errors.append(f"{rel}: not in sitemap.xml")
    if p.h1 != 1: errors.append(f"{rel}: has {p.h1} H1 headings (needs exactly 1)")
    for k in ("og:title", "og:description", "og:image", "twitter:card"):
        if not p.meta.get(k): errors.append(f"{rel}: missing {k}")
    og = p.meta.get("og:image", "")
    if og.startswith(DOMAIN) and not url_to_file(og[len(DOMAIN):]).exists(): errors.append(f"{rel}: og:image file not found ({og})")
    for img in p.imgs:
        if "alt" not in img: errors.append(f"{rel}: image without alt text ({img.get('src')})")
    ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    if not ld: errors.append(f"{rel}: no structured data")
    for block in ld:
        try: json.loads(block)
        except Exception as e: errors.append(f"{rel}: invalid structured data ({e})")
    if "—" in s: errors.append(f"{rel}: contains an em-dash")
    words = len(re.findall(r"\w+", " ".join(p.text)))
    if words < 250 and rel not in ("contact.html",): warnings.append(f"{rel}: only about {words} words of text")
    for h in p.links:
        if h.startswith(DOMAIN): h = h[len(DOMAIN):] or "/"
        if h.startswith(("mailto:", "tel:", "http", "#", "javascript:")): continue
        target = url_to_file(h)
        if not target.exists(): errors.append(f"{rel}: broken internal link {h}")
        else: inbound.setdefault(target.relative_to(SITE).as_posix(), set()).add(rel)
    if len(s.encode()) > 250_000: warnings.append(f"{rel}: HTML is {len(s.encode())//1000} KB")

for t, fs in titles.items():
    if t and len(fs) > 1: errors.append(f"duplicate title on {', '.join(fs)}")
for d, fs in descs.items():
    if d and len(fs) > 1: errors.append(f"duplicate description on {', '.join(fs)}")

for img in (SITE / "images").rglob("*.png") if (SITE / "images").exists() else []:
    kb = img.stat().st_size // 1000
    if kb > 600: warnings.append(f"{img.relative_to(SITE)}: image is {kb} KB (slows the page)")

# robots.txt and llms.txt
robots = (SITE / "robots.txt").read_text() if (SITE / "robots.txt").exists() else ""
if not robots: errors.append("robots.txt is missing")
else:
    if f"Sitemap: {DOMAIN}/sitemap.xml" not in robots: errors.append("robots.txt does not point to the sitemap")
    for bot in AI_BOTS:
        m = re.search(rf"User-agent: {bot}\n((?:(?!User-agent).*\n)*)", robots)
        if m and re.search(r"Disallow: /\s*$", m.group(1), re.M): errors.append(f"robots.txt blocks {bot}")
llms = (SITE / "llms.txt").read_text() if (SITE / "llms.txt").exists() else ""
if not llms: errors.append("llms.txt is missing")

# blog posts
posts = []
for f in sorted((ROOT / "content/posts").glob("*.md")):
    meta = yaml.safe_load(f.read_text().split("---")[1]); posts.append(meta)
    slug, rel = meta["slug"], f"blog/{meta['slug']}.html"
    if rel not in pages: continue
    if f"{DOMAIN}/blog/{slug}" not in llms: errors.append(f"llms.txt does not list the post {slug}")
    if f"{DOMAIN}/blog/{slug}" not in (SITE / "rss.xml").read_text(): errors.append(f"rss.xml does not list {slug}")
    s = pages[rel][1]
    for t in ("BlogPosting", "FAQPage", "BreadcrumbList"):
        if f'"{t}"' not in s: errors.append(f"{rel}: missing {t} structured data")
    others = {r for r in inbound.get(rel, set()) if r.startswith("blog/") and r not in ("blog/index.html", rel)}
    if len(posts) > 1 and not others: warnings.append(f"{rel}: no other post links to it (add a natural link from a related post)")
    upd = meta.get("updated") or meta["date"]
    age = (today - (upd if isinstance(upd, dt.date) else dt.date.fromisoformat(str(upd)))).days
    if age > 180: notes.append(f"{rel}: last updated {age} days ago, due for a fact refresh")
    elif age > 90: notes.append(f"{rel}: last updated {age} days ago, check its statistics are still current")

# freshness of the calendar
cal = yaml.safe_load((ROOT / "content/calendar.yaml").read_text())["posts"]
missed = [c for c in cal if c["status"] == "planned" and dt.date.fromisoformat(str(c["date"])) < today]
if missed: warnings.append(f"{len(missed)} planned blog post(s) are past their date and unpublished: " + ", ".join(f"{c['date']} {c['title']}" for c in missed))
ahead = [c for c in cal if c["status"] == "planned"]
if len(ahead) < 4: notes.append(f"only {len(ahead)} planned topics left in content/calendar.yaml")
live = sorted([p for p in posts if f"blog/{p['slug']}.html" in pages], key=lambda p: str(p["date"]))
if live:
    gap = (today - dt.date.fromisoformat(str(live[-1]["date"]))).days
    if gap > 8: warnings.append(f"newest blog post is {gap} days old (the plan is one per week)")

lines = [f"# SEO and GEO audit: {today.isoformat()}", "",
         f"Pages checked: {sum(1 for r,(p,s) in pages.items() if 'noindex' not in p.meta.get('robots',''))} indexable, {len(live)} live blog posts, {len(sitemap_urls)} sitemap URLs.", ""]
for name, items in (("Errors (must fix)", errors), ("Warnings (should fix)", warnings), ("Notes", notes)):
    lines.append(f"## {name}: {len(items)}")
    lines += [f"- {i}" for i in items] or ["- None"]
    lines.append("")
report = "\n".join(lines)
print(report)
if "--out" in sys.argv:
    out = Path(sys.argv[sys.argv.index("--out") + 1]); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(report)
sys.exit(1 if errors else 0)
