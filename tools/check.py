#!/usr/bin/env python3
"""Pre-publish checks. Exit code 1 blocks the publish.

  python3 tools/check.py            # check the whole built site
  python3 tools/check.py <slug>     # also check one post's rules
"""
import json, re, sys, glob, os
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
errors = []

for f in SITE.rglob("*.html"):
    s = f.read_text()
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try: json.loads(m)
        except Exception as e: errors.append(f"{f.relative_to(ROOT)}: bad structured data ({e})")
    if "—" in s: errors.append(f"{f.relative_to(ROOT)}: contains an em-dash")

if len(sys.argv) > 1:
    slug = sys.argv[1]
    src = list((ROOT / "content/posts").glob(f"*-{slug}.md"))
    if not src: errors.append(f"no post file for {slug}")
    else:
        raw = src[0].read_text()
        meta = yaml.safe_load(raw.split("---")[1]); body = raw.split("---", 2)[2]
        words = len(re.findall(r"\w+", body))
        if not 45 <= len(meta["title"]) <= 75: errors.append(f"title is {len(meta['title'])} characters (45 to 75)")
        if not 120 <= len(meta["description"]) <= 170: errors.append(f"description is {len(meta['description'])} characters (120 to 170)")
        if not 3 <= len(meta.get("summary", [])) <= 5: errors.append("summary needs 3 to 5 takeaways")
        if not 3 <= len(meta.get("faq", [])) <= 5: errors.append("faq needs 3 to 5 questions")
        if not 900 <= words <= 1900: errors.append(f"body is {words} words (900 to 1,900)")
        if "## Sources" not in body or len(re.findall(r"\]\(https?://", body.split("## Sources")[-1])) < 2: errors.append("needs a Sources section with at least 2 links")
        if "—" in raw: errors.append("post contains an em-dash")
        for bad in ["you should", "we recommend", "you must", "contact us today", "call us"]:
            if bad in raw.lower(): errors.append(f"advice or sales phrase found: '{bad}'")
        imgs = re.findall(r"!\[[^\]]+\]\(([^) ]+)", body)
        if not imgs: errors.append("needs at least one figure")
        for name in imgs + ["cover.png"]:
            if not (ROOT / f"content/images/{meta['slug']}/{name}").exists(): errors.append(f"missing image {name}")
        if not (SITE / f"blog/{meta['slug']}.html").exists(): errors.append("post page not built (is the date today or earlier?)")
        if meta["slug"] not in (SITE / "sitemap.xml").read_text(): errors.append("post missing from sitemap")

if errors:
    print("CHECK FAILED"); [print(" -", e) for e in errors]; sys.exit(1)
print("All checks passed")
