#!/usr/bin/env python3
"""Builds the Revolving Mind Media site.

Every price, turnaround, and package lives in PACKAGES below, so a change there
updates the pricing page, services page, home page, search data, and llms.txt together.

  python3 src/build.py site     -> site/   (clean URLs, what Netlify publishes)
  python3 src/build.py preview  -> a flat preview copy with relative .html links

Blog posts live in content/posts/*.md and publish on their `date` (America/Chicago).
A post dated in the future is skipped until a build runs on or after that date.
"""
import json, os, sys, shutil, html, re, datetime
from zoneinfo import ZoneInfo

MODE = sys.argv[1] if len(sys.argv) > 1 else "site"
SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
BRAND = os.path.join(SRC, "brand")
OUT = os.path.join(ROOT, "site") if MODE == "site" else os.environ.get("PREVIEW_OUT", "/home/claude/rmm-preview")
TODAY = datetime.date.fromisoformat(os.environ["BUILD_DATE"]) if os.environ.get("BUILD_DATE") else datetime.datetime.now(ZoneInfo("America/Chicago")).date()
SITE = "https://revolvingmindmedia.com"
EMAIL = "info@revolvingmindmedia.com"
YEAR = 2026

PAGES = {  # key: (slug, nav label)
    "home": ("", "Home"),
    "services": ("services", "Services"),
    "pricing": ("pricing", "Pricing"),
    "process": ("how-it-works", "How it works"),
    "athletes": ("athletes", "Athletes"),
    "investments": ("investments", "Investments"),
    "blog": ("blog", "Blog"),
    "contact": ("contact", "Contact"),
    "terms": ("terms", "Terms of Use"),
    "privacy": ("privacy", "Privacy Policy"),
}
import yaml as _y
SETTINGS = _y.safe_load(open(os.path.join(SRC, "settings.yaml")))
SVC_PAGES = _y.safe_load(open(os.path.join(ROOT, "content", "services.yaml")))
CASES = [c for c in (_y.safe_load(open(f)) for f in sorted(__import__("glob").glob(os.path.join(ROOT, "content", "case-studies", "*.yaml")))) if c and c.get("approved") is True]
_legal = {k: PAGES.pop(k) for k in ("blog", "contact", "terms", "privacy")}
for _s in SVC_PAGES: PAGES["svc-" + _s["id"]] = (_s["slug"], _s["crumb"])
PAGES.update({"planner": ("plan-builder", "Build your plan"), "grader": ("website-grader", "Free website grader"), "portal": ("client-portal-demo", "Client portal demo")})
if CASES: PAGES["work"] = ("work", "Our work")
PAGES.update(_legal)
NAV = ["services", "pricing", "process", "athletes", "investments"]

def L(key, frag=""):
    slug = PAGES[key][0]
    if key == "blog":
        return ("/blog/" if MODE == "site" else "blog.html") + frag
    if MODE == "site":
        return ("/" + slug) + frag
    return ("home.html" if key == "home" else slug + ".html") + frag

def contact(**q):
    from urllib.parse import urlencode
    return L("contact") + ("?" + urlencode(q) if q else "")

def esc(s): return html.escape(str(s), quote=True)
def money(n): return f"${n:,.0f}"

# ---------------------------------------------------------------- packages
# price: number, unit: "" one-time or "/mo", prefix "from" for custom
import re as _re
_vb = _re.search(r'viewBox="([^"]+)"', open(os.path.join(BRAND, "svg/rmm-logo-white.svg")).read()).group(1).split()
LOGO_RATIO = float(_vb[2]) / float(_vb[3])

PACKAGES = {
 "websites": {
  "title": "Websites", "kicker": "One-time build",
  "blurb": "Designed by UX experts, built with AI speed, and connected to your business from day one. You own everything.",
  "items": [
   dict(id="launch-site", name="Launch Site", price=1997, unit="", eta="2 weeks", weeks=(2,2),
        for_="New businesses and anyone replacing a DIY site that isn't working.",
        inc=["Up to 5 pages, custom designed on your brand","Mobile-first UX and fast load times","Local SEO and AI search setup","Contact form delivered to your inbox","Google Business Profile setup","Google Analytics and Search Console","1 round of revisions","30 days of post-launch support"]),
   dict(id="growth-site", name="Growth Site", price=4997, unit="", eta="3–4 weeks", weeks=(3,4), feat=True,
        for_="Service businesses ready to turn their website into a lead machine.",
        inc=["plus:Everything in Launch Site","Up to 12 pages, copy written for you","UX strategy and conversion-focused layouts","CRM setup with lead capture","Online booking and scheduling","Automated email and SMS follow-up","AI chat assistant trained on your business","2 rounds of revisions, 60 days of support"]),
   dict(id="custom-build", name="Custom Build", price=9997, unit="", prefix="from", eta="6–8 weeks", weeks=(6,8),
        for_="Ecommerce, memberships, multi-location brands, and complex integrations.",
        inc=["plus:Everything in Growth Site","UX research and clickable prototype","Ecommerce or membership functionality","Custom integrations and APIs","Multi-location or multi-language","Advanced animation and interactions","Dedicated project lead","90 days of support"]),
  ]},
 "monthly": {
  "title": "Monthly plans", "kicker": "Ongoing management",
  "blurb": "Strategy and execution every month. 3-month minimum, then month-to-month. Cancel anytime after that.",
  "items": [
   dict(id="care", name="Care", price=297, unit="/mo", eta="Starts in 48 hours", weeks=None,
        for_="Keep your site fast, secure, and up to date without thinking about it.",
        inc=["Hosting and security management","Updates, backups, and uptime monitoring","Up to 2 hours of edits each month","Monthly performance report","Priority support by email"]),
   dict(id="growth-plan", name="Growth", price=1497, unit="/mo", eta="Starts in 1 week", weeks=None, feat=True,
        for_="Local and service businesses that want steady leads from search.",
        inc=["plus:Everything in Care","Local SEO and AI search optimization","Google Business Profile management","Review generation and responses","2 SEO articles per month","Monthly email newsletter","Monthly strategy call"]),
   dict(id="full-engine", name="Full Engine", price=3497, unit="/mo", eta="Starts in 2 weeks", weeks=None,
        for_="Brands ready for full digital strategy and execution across every channel.",
        inc=["plus:Everything in Growth","Google and Meta ads management","Social media: 12 posts a month on 2 platforms","Landing pages and A/B testing","Automation and funnel optimization","Live KPI dashboard","Dedicated strategist, calls every 2 weeks"]),
  ],
  "fine": "Ads management covers up to $10,000 a month in ad spend. Ad spend is paid directly to Google and Meta, never marked up."},
 "systems": {
  "title": "Systems & development", "kicker": "Backend, AI, and portals",
  "blurb": "The engine behind your marketing. Built once, built right, and handed over with training.",
  "items": [
   dict(id="crm-automation", name="CRM & Automation Build-out", price=2497, unit="", eta="2–3 weeks", weeks=(2,3),
        for_="Stop losing leads between your website, inbox, and phone.",
        inc=["CRM setup or migration","Pipelines and lead routing","Email and SMS follow-up sequences","Online booking and reminders","Call tracking and reporting dashboard","Team training session"]),
   dict(id="ai-assistant", name="AI Assistant & Receptionist", price=1497, unit="", extra="+ $197/mo", eta="1–2 weeks", weeks=(1,2), feat=True,
        for_="Answer every call and chat 24/7, qualify leads, and book appointments.",
        inc=["Website chat agent trained on your business","AI phone receptionist","Lead qualification and booking","Hand-off to your team by text or email","Monthly tuning and reporting"]),
   dict(id="client-portal", name="Client Portal", price=7500, unit="", prefix="from", eta="6–10 weeks", weeks=(6,10),
        for_="Give clients one secure place for everything they need from you.",
        inc=["Secure client logins on your domain","Documents, files, and e-signatures","Invoices and online payments","Messaging and notifications","Scheduling and project status","UX designed around your workflow"]),
   dict(id="custom-app", name="Custom Web App", price=15000, unit="", prefix="from", eta="8–14 weeks", weeks=(8,14),
        for_="Internal tools, dashboards, and products built around how you work.",
        inc=["Discovery and UX research","Clickable prototype before we build","Custom backend and database","Admin dashboard","Integrations with your existing tools","Launch, training, and 90 days of support"]),
  ]},
 "strategy": {
  "title": "Strategy, UX & brand", "kicker": "Start here or add on",
  "blurb": "Expert thinking before anything gets built, and a brand worth building on.",
  "items": [
   dict(id="journey-roadmap", name="Customer Journey Roadmap", price=997, unit="", eta="1–2 weeks", weeks=(1,2),
        desc="Full audit of your marketing, a map of how strangers become customers, and a 90-day plan. 100% credited toward any build within 60 days."),
   dict(id="ux-audit", name="UX Audit", price=1497, unit="", eta="1–2 weeks", weeks=(1,2),
        desc="Expert review of your site or app with heatmaps, user testing, and a prioritized fix list that lifts conversions."),
   dict(id="brand-identity", name="Brand Identity", price=2497, unit="", eta="2–3 weeks", weeks=(2,3),
        desc="Logo suite, color palette, typography, brand guidelines, and social templates. Everything you need to look established."),
   dict(id="print", name="Print & Collateral", price=197, unit="/piece", prefix="from", eta="3–5 business days", weeks=None,
        desc="Business cards, brochures, signage, and event materials. Designed in-house and delivered printed."),
  ]},
}
ALL = {i["id"]: i for g in PACKAGES.values() for i in g["items"]}

def price_html(i, big=True):
    pre = f'<span class="from">Starting at</span>' if i.get("prefix") == "from" else ""
    unit = f"<small>{esc(i['unit'])}</small>" if i.get("unit") else "<small>one-time</small>"
    extra = f"<small>{esc(i['extra'])}</small>" if i.get("extra") else ""
    return f'<div class="amt">{pre}<b>{money(i["price"])}</b>{unit}{extra}</div>'

def price_text(i):
    s = ("from " if i.get("prefix") == "from" else "") + money(i["price"]) + (i.get("unit") or "")
    if i.get("extra"): s += " " + i["extra"]
    return s

CLOCK = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>'

def mini(i, popular=False):
    """Short price card for the home page."""
    return f'''<a class="mini{' feat' if popular else ''}" href="{L('pricing', '#' + i['id'])}">{'<span class="tag">Most popular</span>' if popular else ''}
  <h3>{esc(i['name'])}</h3>{price_html(i)}<p>{esc(i['for_'])}</p><span class="eta">{CLOCK}{"" if i["eta"].startswith("Starts") else "Turnaround: "}{esc(i['eta'])}</span></a>'''

def card(i):
    tag = '<span class="tag">Most popular</span>' if i.get("feat") else ""
    lis = "".join(f'<li class="plus">{esc(x[5:])}</li>' if x.startswith("plus:") else f"<li>{esc(x)}</li>" for x in i["inc"])
    btn = "btn btn-gold" if i.get("feat") else "btn btn-line"
    return f'''<article class="pc{' feat' if i.get('feat') else ''}" id="{i['id']}">{tag}
  <h3>{esc(i['name'])}</h3>
  {price_html(i)}
  <span class="eta">{CLOCK}{"" if i["eta"].startswith("Starts") else "Turnaround: "}{esc(i['eta'])}</span>
  <p class="for">{esc(i['for_'])}</p>
  <ul class="inc">{lis}</ul>
  <a class="{btn}" href="{esc(contact(package=i['name']))}">Get started</a>
</article>'''

def group(key, cls="", head=True):
    g = PACKAGES[key]
    n = len(g["items"])
    grid = "four" if n == 4 else ""
    fine = f'<p class="fine">{esc(g["fine"])}</p>' if g.get("fine") else ""
    hd = f'''<div class="group-head"><h2><span class="eyebrow h-eye">{esc(g['kicker'])}</span>{esc(g['title'])}</h2><p>{esc(g['blurb'])}</p></div>''' if head else ""
    return f'''{hd}<div class="prices {grid}">{''.join(card(i) for i in g['items'])}</div>{fine}'''

def plist(key):
    g = PACKAGES[key]
    rows = "".join(f'''<div id="{i['id']}"><h3>{esc(i['name'])}</h3><span class="p">{esc(price_text(i))}</span><p class="d">{esc(i['desc'])}</p><p class="t"><i>&#9679;</i> Turnaround: {esc(i['eta'])} &nbsp;·&nbsp; <a href="{esc(contact(package=i['name']))}">Get started</a></p></div>''' for i in g["items"])
    return f'''<div class="group-head"><h2><span class="eyebrow h-eye">{esc(g['kicker'])}</span>{esc(g['title'])}</h2><p>{esc(g['blurb'])}</p></div><div class="plist">{rows}</div>'''

# ---------------------------------------------------------------- brand bits
RING_VB = "-56.6 -56.6 113.2 113.2"
RING = '''<path d="M29.53 -24.78 L30.89 -23.07 L32.14 -21.28 L33.30 -19.43 L34.34 -17.51 L35.28 -15.54 L36.10 -13.52 L36.81 -11.46 L37.40 -9.36 L37.87 -7.22 L38.22 -5.07 L38.44 -2.90 L38.54 -0.72 L38.52 1.46 L38.38 3.64 L38.11 5.81 L37.72 7.96 L37.21 10.08 L36.58 12.17 L35.83 14.22 L34.97 16.22 L34.00 18.18 L32.91 20.07 L31.72 21.90 L30.43 23.66 L29.04 25.35 L27.56 26.95 L25.99 28.47 L24.34 29.89 L22.61 31.22 L20.81 32.45 L18.94 33.58 L17.01 34.60 L15.02 35.50 L12.99 36.30 L10.91 36.97 L8.80 37.53 L6.66 37.97 L4.51 38.29 L2.33 38.48 L0.15 38.55 L-2.03 38.50 L-4.21 38.32 L-6.37 38.02 L-8.51 37.60 L-10.63 37.06 L-12.71 36.40 L-14.75 35.62 L-16.74 34.73 L-18.68 33.72 L-20.56 32.61 L-22.37 31.40 L-24.11 30.08 L-25.77 28.67 L-27.35 27.16 L-28.85 25.57 L-30.25 23.90 L-31.55 22.15 L-32.76 20.33 L-33.85 18.44 L-34.84 16.49 L-35.72 14.50 L-36.48 12.45 L-37.13 10.37 L-37.66 8.25 L-38.06 6.10 L-38.35 3.94 L-38.51 1.76 L-38.55 -0.42 L-38.46 -2.60 L-38.25 -4.77 L-37.92 -6.93 L-37.47 -9.06 L-36.90 -11.17 L-36.20 -13.24 L-35.40 -15.27 L-34.48 -17.25 L-33.44 -19.17 L-32.31 -21.03 L-31.06 -22.83 L-29.72 -24.55 L-28.29 -26.19 L-26.76 -27.75 L-25.14 -29.22 L-23.45 -30.60 L-21.68 -31.88 L-19.84 -33.05 L-17.94 -34.12 L-15.98 -35.08 L-13.97 -35.93 L-11.91 -36.66 L-6.74 -20.75 L-7.91 -20.34 L-9.05 -19.86 L-10.16 -19.32 L-11.23 -18.71 L-12.27 -18.04 L-13.27 -17.32 L-14.23 -16.54 L-15.15 -15.71 L-16.01 -14.83 L-16.82 -13.90 L-17.58 -12.92 L-18.29 -11.91 L-18.93 -10.85 L-19.52 -9.76 L-20.04 -8.64 L-20.49 -7.50 L-20.89 -6.32 L-21.21 -5.13 L-21.47 -3.92 L-21.65 -2.70 L-21.77 -1.47 L-21.82 -0.24 L-21.80 1.00 L-21.71 2.23 L-21.55 3.46 L-21.32 4.67 L-21.02 5.87 L-20.65 7.05 L-20.22 8.21 L-19.72 9.34 L-19.16 10.44 L-18.54 11.51 L-17.86 12.54 L-17.12 13.53 L-16.33 14.48 L-15.48 15.38 L-14.59 16.23 L-13.65 17.03 L-12.66 17.77 L-11.64 18.46 L-10.57 19.09 L-9.47 19.66 L-8.35 20.16 L-7.19 20.60 L-6.01 20.98 L-4.82 21.28 L-3.61 21.52 L-2.38 21.69 L-1.15 21.79 L0.08 21.82 L1.32 21.78 L2.55 21.67 L3.77 21.49 L4.98 21.25 L6.18 20.93 L7.35 20.55 L8.50 20.10 L9.63 19.58 L10.72 19.01 L11.78 18.37 L12.80 17.67 L13.78 16.92 L14.71 16.11 L15.60 15.26 L16.44 14.35 L17.23 13.39 L17.96 12.40 L18.63 11.36 L19.24 10.29 L19.80 9.18 L20.28 8.05 L20.71 6.89 L21.06 5.71 L21.35 4.50 L21.57 3.29 L21.72 2.06 L21.81 0.83 L21.82 -0.41 L21.76 -1.64 L21.63 -2.87 L21.44 -4.09 L21.17 -5.30 L20.84 -6.49 L20.44 -7.65 L19.97 -8.80 L19.44 -9.91 L18.85 -11.00 L18.19 -12.05 L17.48 -13.06 L16.72 -14.03 Z" fill="#F26A21"/><path d="M-14.39 -44.30 L7.38 -34.14 L-4.26 -13.12 Z" fill="#F26A21"/>'''
def mark(s=38, cls="mark", color="#F26A21"):
    """The revolving O from the logo, inline."""
    return f'<svg class="{cls}" width="{s}" height="{s}" viewBox="{RING_VB}" aria-hidden="true">' + RING.replace("#F26A21", color) + '</svg>'

def asset(name):
    return name if MODE == "preview" else "/" + name

def logo_img(variant="white", h=34):
    w = round(h * LOGO_RATIO)
    return f'<img class="logo-img" src="{asset("rmm-logo-" + variant + ".svg")}" alt="Revolving Mind Media" width="{w}" height="{h}">'

def nav(cur):
    AC = ' aria-current="page"'
    items = "".join(f'<li><a href="{L(k)}"{AC if k == cur else ""}>{PAGES[k][1]}</a></li>' for k in NAV)
    return f'''<header class="nav">
  <div class="wrap">
    <a class="logo" href="{L('home')}" aria-label="Revolving Mind Media home">{logo_img("white", 42)}</a>
    <ul id="menu">{items}<li class="mob-cta"><a href="{L('contact')}">Book a free strategy call</a></li></ul>
    <a class="btn btn-gold" href="{L('contact')}">Book a free call</a>
    <button class="menu-btn" type="button" aria-controls="menu" aria-expanded="false">Menu</button>
  </div>
</header>'''

def footer():
    return f'''<footer>
  <div class="wrap">
    <div class="foot-grid">
      <div><a class="logo" href="{L('home')}" aria-label="Revolving Mind Media home">{logo_img("white", 46)}</a>
        <p>AI-powered, full-service boutique marketing agency. Based in Dallas, Texas. Working with clients across the country.</p></div>
      <div><h4>Agency</h4><ul><li><a href="{L('services')}">Services</a></li><li><a href="{L('pricing')}">Pricing</a></li><li><a href="{L('process')}">How it works</a></li>{f'<li><a href="{L("work")}">Our work</a></li>' if CASES else ''}<li><a href="{L('blog')}">Blog</a></li><li><a href="{L('contact')}">Contact</a></li></ul></div>
      <div><h4>Free tools</h4><ul><li><a href="{L('grader')}">Website grader</a></li><li><a href="{L('planner')}">Build your plan</a></li><li><a href="{L('portal')}">Client portal demo</a></li></ul></div>
      <div><h4>Beyond the agency</h4><ul><li><a href="{L('athletes')}">Athlete marketing</a></li><li><a href="{L('investments')}">Revolving Mind Investments</a></li></ul></div>
      <div><h4>Get in touch</h4><ul><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a target="_blank" rel="noopener" href="https://www.linkedin.com/company/2510429">LinkedIn</a></li><li><a target="_blank" rel="noopener" href="https://www.instagram.com/revolvingmindmedia">Instagram</a></li><li><a target="_blank" rel="noopener" href="https://www.facebook.com/revolvingmindmedia">Facebook</a></li></ul></div>
    </div>
    <div class="legal"><span>© {YEAR} Revolving Mind Media · Dallas, Texas</span><span><a href="{L('terms')}">Terms of Use</a> · <a href="{L('privacy')}">Privacy Policy</a></span></div>
  </div>
</footer>'''

def cta_band(h="Let's build your <em>engine.</em>", p="Book a free 30-minute strategy call. You'll leave with a clear plan and a fixed price, whether you hire us or not."):
    return f'''<section class="cta-band"><div class="wrap">
  <div><h2>{h}</h2></div>
  <div><p>{p}</p><div class="ctas"><a class="btn btn-gold" href="{L('contact')}">Book a free strategy call <span aria-hidden="true">→</span></a><a class="btn btn-ghost" href="{L('pricing')}">See pricing</a></div></div>
</div></section>'''

def page_hero(crumb, eyebrow, h1, lede, ctas=""):
    cr = f'<p class="crumbs"><a href="{L("home")}">Home</a><span>/</span>{esc(crumb)}</p>' if crumb else ""
    return f'''<section class="page-hero">{mark(420, "ghost-mark", "#FFFFFF")}<div class="wrap">{cr}
  <h1><span class="eyebrow h-eye" style="color:#9BA8C9">{esc(eyebrow)}</span>{h1}</h1>
  <p class="lede">{lede}</p>{f'<div class="ctas">{ctas}</div>' if ctas else ''}
</div></section>'''

def faq(items, title, eyebrow="Questions we get"):
    d = "".join(f'<details{" open" if n == 0 else ""}><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for n, (q, a) in enumerate(items))
    return f'''<section class="faq"><div class="wrap" style="padding-top:96px"><div><h2><span class="eyebrow h-eye">{esc(eyebrow)}</span>{esc(title)}</h2></div><div>{d}</div></div></section>'''

def faq_ld(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

# ---------------------------------------------------------------- shared content
DIY_ROWS = [
  ("Up-front cost", "$0 to $50 a month in tools", "Fixed price, websites from $1,997"),
  ("Your time", "Dozens of hours learning, prompting, and fixing", "About 3 hours of yours: a kickoff call and reviews"),
  ("Strategy", "Generic templates and best guesses", "Customer journey mapped to your market and goals"),
  ("User experience", "Looks fine. Converts unknown.", "Designed by UX experts to turn visitors into customers"),
  ("Backend", "You connect the CRM, forms, booking, and tracking yourself", "Built, tested, and connected on day one"),
  ("Search and AI visibility", "Basic, if you know what to set up", "Schema, local SEO, and AI search setup included"),
  ("When something breaks", "You figure it out", "We fix it"),
  ("Accountability", "You", "Us. Fixed price and fixed timeline."),
]
def diy_section(n=99):
    rows = "".join(f'<tr><td class="k">{esc(a)}</td><td class="them">{esc(b)}</td><td class="us">{esc(c)}</td></tr>' for a, b, c in DIY_ROWS[:n])
    return f'''<section class="sec" id="diy"><div class="wrap"><div class="diy">
  <div class="copy-col"><h2><span class="eyebrow h-eye">The honest answer</span>Can't I just do this <em>with AI?</em></h2>
    <p>You can. AI can build a decent-looking website in an afternoon. So can every one of your competitors.</p>
    <p>We use AI every day too. It's why our prices are a fraction of a traditional agency's and why we move in weeks instead of months.</p>
    <p>What AI can't do is know your market, design an experience that actually converts, connect every system behind it, and be accountable when something breaks. That's the part we do. You get expert judgment at AI speed.</p></div>
  <div class="vs-wrap"><table class="vs"><thead><tr><th></th><th>Do it yourself with AI</th><th class="us">Revolving Mind Media</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></div></section>'''

STEPS = [
  ("Free strategy call", "30 minutes", "We learn your business, your goals, and what's in the way. No pitch deck, no pressure.",
   ["Review your current site, ads, and systems","Identify the biggest gaps in your customer journey","Recommend the right package, or tell you if you don't need us"]),
  ("Fixed-price proposal", "Within 2 business days", "A clear scope, a fixed price, and a real launch date. No hourly billing and no surprise invoices.",
   ["Exactly what's included and what isn't","Your timeline with milestone dates","Sign and pay the deposit online"]),
  ("Kickoff & discovery", "Week 1", "A 60-minute kickoff, a short questionnaire, and access to your accounts. Then we get to work.",
   ["Brand, audience, and competitor research","UX plan and site map","Shared project board so you always know where things stand"]),
  ("Design & build", "Weeks 1 to 8, by package", "Our UX and design team leads, AI speeds up the production, and you review real progress every week.",
   ["Weekly progress updates","Designs and builds you can click through","Revision rounds built into every package"]),
  ("Launch", "On the date we promised", "We test everything on every device, launch, and train your team on what we built.",
   ["Full QA on mobile, tablet, and desktop","Analytics and tracking verified","Walkthrough video and training session"]),
  ("Grow", "Every month after", "On a monthly plan, we keep improving: more traffic, more leads, better conversion, and clear reports.",
   ["Monthly reporting in plain English","Ongoing optimization and new content","Strategy calls to plan what's next"]),
]

TESTIMONIALS = '''<section class="proof"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">Results</span>In our clients' words.</h2></div></div>
  <div class="quotes">
    <figure class="quote" style="margin:0"><blockquote>We built a worldwide brand over 40 years, but we needed a digital refresh. RMM helped us reach more demographics than we ever thought our product would.</blockquote><figcaption class="who"><span class="av">TS</span><div><b>Tish &amp; Snooky</b><span>Owners, Manic Panic</span></div></figcaption></figure>
    <figure class="quote" style="margin:0"><blockquote>In a niche industry, a versatile agency with creative thinking and firm execution is hard to find. They build great plans and adjust on the fly.</blockquote><figcaption class="who"><span class="av">KJ</span><div><b>Kyle Jones</b><span>Owner, iCRYO</span></div></figcaption></figure>
    <figure class="quote" style="margin:0"><blockquote>Available day or night. My company quadrupled its social media following within the first six months.</blockquote><figcaption class="who"><span class="av">PJ</span><div><b>Phil Jacobs</b><span>Owner, UnboxBoardom</span></div></figcaption></figure>
    <figure class="quote" style="margin:0;grid-column:1 / -1"><blockquote>They got me on more podcasts than I knew existed. I went from one local interview to a portfolio of press I'm proud to show.</blockquote><figcaption class="who"><span class="av">TW</span><div><b>Taylor White</b><span>Artist</span></div></figcaption></figure>
  </div>
  <div class="press"><span class="eyebrow">As featured in</span><span class="p">Forbes</span><span class="p serif">The Dallas Morning News</span><span class="p">FOX 4</span><span class="p">NBC</span></div>
</div></section>'''

SERVICES = [
 dict(id="websites", name="Website design & development", from_="launch-site",
      sum="Fast, mobile-first websites designed around how your customers actually decide. Built for Google, AI search, and conversion, and connected to your CRM and booking from launch.",
      dl=["Custom design on your brand","UX strategy and site map","Copywriting","Local SEO and AI search setup","Speed and accessibility","Analytics and conversion tracking","Ecommerce and memberships","Hosting and care plans"],
      ideal="Businesses with no site, a dated site, or a DIY site that isn't bringing in leads."),
 dict(id="ux", name="UX & UI design", from_="ux-audit",
      sum="User experience is where marketing wins or loses. Our UX team researches how your customers think, designs the path they take, and tests it before anything ships.",
      dl=["UX audits and heatmaps","User research and interviews","Customer journey mapping","Wireframes and site maps","Clickable prototypes","Usability testing","Conversion rate optimization","Design systems"],
      ideal="Teams whose site or app gets traffic but not enough customers."),
 dict(id="backend", name="Backend & marketing automation", from_="crm-automation",
      sum="The plumbing behind your marketing. We set up the CRM, automate follow-up, route every lead, and give you a dashboard that shows what's working.",
      dl=["CRM setup and migration","Lead capture and routing","Email and SMS automation","Online booking and reminders","Call tracking","Reporting dashboards","Integrations and Zapier","Team training"],
      ideal="Businesses losing leads between the website, inbox, and phone."),
 dict(id="portals", name="Client portals & web apps", from_="client-portal",
      sum="Secure, branded portals and custom tools that make you easier to work with. Designed around your workflow and built to grow with you.",
      dl=["Client logins on your domain","Documents and e-signatures","Invoices and payments","Messaging and notifications","Scheduling and status tracking","Admin dashboards","Custom databases","API integrations"],
      ideal="Professional services, agencies, healthcare, real estate, and any business that manages ongoing client work."),
 dict(id="ai", name="AI systems", from_="ai-assistant",
      sum="Put AI to work in your business, not just in your marketing. Assistants that answer, qualify, and book around the clock, plus content and search built for the AI era.",
      dl=["AI website chat agent","AI phone receptionist","Lead qualification and booking","AI search optimization (ChatGPT, Google AI)","AI-assisted content production","Workflow automation","Custom GPTs for your team","Monthly tuning"],
      ideal="Businesses that miss calls, answer the same questions all day, or want to show up in AI answers."),
 dict(id="strategy", name="Digital strategy & customer journey", from_="journey-roadmap",
      sum="Before we build anything, we map how strangers become customers and where your journey leaks. Then we execute the plan, end to end.",
      dl=["Marketing audit","Competitor analysis","Customer journey map","Channel and budget plan","90-day roadmap","KPI framework","Quarterly planning","Full execution"],
      ideal="Owners who know marketing should be working harder and want a clear plan."),
 dict(id="growth", name="Digital ads, SEO & social", from_="growth-plan",
      sum="Monthly management across search, ads, social, email, and reviews, run by certified partners and reported in plain English.",
      dl=["Google and Meta ads","Microsoft Advertising","Local SEO","Google Business Profile","Review management","Social media management","Email newsletters","Landing pages and A/B tests"],
      ideal="Businesses ready for steady, measurable growth every month."),
 dict(id="brand", name="Brand building & design", from_="brand-identity",
      sum="Positioning, identity, and design that make you look like the established choice, across your website, social, and everything you print.",
      dl=["Brand strategy and positioning","Logo suite","Color and typography","Brand guidelines","Social templates","Pitch decks and presentations","Packaging","Signage"],
      ideal="New brands, rebrands, and businesses that have outgrown their look."),
 dict(id="print", name="Collateral design & printing", from_="print",
      sum="Business cards, brochures, signage, and event materials designed in-house and delivered printed, so your print and digital brand match.",
      dl=["Business cards","Brochures and one-pagers","Signage and banners","Event materials","Direct mail","Packaging and labels"],
      ideal="Anyone who meets customers in person."),
]

def from_label(pid):
    i = ALL[pid]
    return price_text(i).replace("from ", "")

# ---------------------------------------------------------------- page bodies
HOME_FAQ = [
 ("What does Revolving Mind Media do?", "Revolving Mind Media is an AI-powered, full-service boutique marketing agency in Dallas, Texas. We build websites, backend systems, client portals, and AI assistants, design user experiences and brands, and run ongoing digital strategy, ads, SEO, and social for businesses across the country."),
 ("How much does a website cost?", "Websites start at $1,997 for a Launch Site delivered in 2 weeks. A Growth Site with copywriting, CRM, booking, and an AI chat assistant is $4,997 in 3 to 4 weeks. Custom builds start at $9,997."),
 ("Why hire you instead of building it myself with AI?", "AI can make a decent-looking site, and we use it every day to keep our prices low. What it can't do is know your market, design an experience that converts, connect your CRM, booking, and tracking, and be accountable when something breaks. That's what you're paying us for."),
 ("Do you only work with Dallas businesses?", "No. We're based in Dallas, Texas and work with clients across the country, in person in Dallas–Fort Worth and remotely everywhere else."),
 ("Do I own my website and accounts?", "Yes. You own your website, domain, content, and every account we set up. If you ever leave, everything goes with you."),
]

def home():
    sg = "".join(f'''<a href="{L('svc-' + s['id'])}"><h3>{esc(s['name'])}</h3><p>{esc(s['sum'].split('. ')[0].rstrip('.'))}.</p><span class="from">From {esc(from_label(s['from_']))} <span aria-hidden="true">→</span></span></a>''' for s in SERVICES)
    minis = mini(ALL["launch-site"]) + mini(ALL["growth-site"], True) + mini(ALL["growth-plan"]) + mini(ALL["ai-assistant"])
    return f'''
<section class="hero" id="top">
  <div class="wrap">
    <div>
      <h1><span class="eyebrow" style="display:block;color:#9BA8C9;font-weight:700;margin-bottom:22px;letter-spacing:.14em">AI-powered marketing agency · Dallas, Texas</span>Your brand is <em>our business.</em></h1>
      <p class="lede">A full-service boutique agency of UX, design, and marketing experts who use AI to move faster and charge less. Websites, backend systems, client portals, ads, and brand, with clear prices and real timelines.</p>
      <div class="ctas">
        <a class="btn btn-gold" href="{L('pricing')}">See pricing <span aria-hidden="true">→</span></a>
        <a class="btn btn-ghost" href="{L('contact')}">Book a free strategy call</a>
      </div>
      <div class="meta">
        <div><b>From {money(ALL['launch-site']['price'])}</b>Websites, fixed price</div>
        <div><b>2 weeks</b>Fastest launch</div>
        <div><b>Month-to-month</b>After 3 months</div>
      </div>
    </div>
    <div class="ring" aria-hidden="true">
      <svg viewBox="0 0 400 400">
        <defs><path id="c1" d="M200,200 m-170,0 a170,170 0 1,1 340,0 a170,170 0 1,1 -340,0"/><path id="c2" d="M200,200 m-118,0 a118,118 0 1,1 236,0 a118,118 0 1,1 -236,0"/></defs>
        <circle cx="200" cy="200" r="190" fill="none" stroke="#24386E"/>
        <circle cx="200" cy="200" r="140" fill="none" stroke="#24386E" stroke-dasharray="2 6"/>
        <g class="spin"><text font-family="Plus Jakarta Sans, Helvetica Neue, Arial, sans-serif" font-weight="700" font-size="15" letter-spacing="5" fill="#F26A21"><textPath href="#c1">WEBSITES ✦ UX ✦ AI SYSTEMS ✦ CLIENT PORTALS ✦ ADS ✦ BRAND ✦ </textPath></text></g>
        <g class="spin-rev"><text font-family="Plus Jakarta Sans, Helvetica Neue, Arial, sans-serif" font-weight="700" font-size="12" letter-spacing="4" fill="#7C9BFF"><textPath href="#c2">ATTRACT · CONVERT · RETAIN · SYSTEMIZE · ATTRACT · CONVERT · RETAIN · </textPath></text></g>
        <circle cx="200" cy="200" r="76" fill="#0F1E42" stroke="#3B6CFF" stroke-width="1.5"/>
      </svg>
      <div class="ring-core">{mark(96, "core")}</div>
    </div>
  </div>
</section>
<section class="try" id="try"><div class="wrap">
  <div class="sec-head"><div><h2>Don't take our word for it. Try it.</h2></div><p>We build these for clients. Ours are open, so see how they feel before you talk to anyone.</p></div>
  <div class="try-grid">
    <form class="try-main" id="qg" action="{L('grader')}" method="GET" novalidate>
      <h3>How good is your website?</h3>
      <p>Get a free score for speed, Google, and AI search, with the first things to fix.</p>
      <div class="ask"><label class="sr" for="qg-url">Your website address</label><input id="qg-url" name="url" inputmode="url" autocomplete="url" autocapitalize="none" spellcheck="false" placeholder="yourbusiness.com"><button class="btn btn-gold" type="submit">Get my score</button></div>
      <div class="dials" aria-hidden="true"><em>Sample score</em><span style="--v:82"><b></b>Speed</span><span style="--v:64"><b></b>Google</span><span style="--v:41"><b></b>AI search</span></div>
    </form>
    <button class="try-card" type="button" data-chat="Which package is right for me?"><h3>Ask our assistant</h3><p>Prices, timelines, or which package fits. It answers right away.</p><span class="bubble you">How much is a website?</span><span class="bubble">From $1,997, live in about 2 weeks.</span><span class="go">Start a chat <i aria-hidden="true">→</i></span></button>
    <a class="try-card" href="{L('planner')}"><h3>Build your plan</h3><p>Answer a few questions and see your package, price, and timeline.</p><span class="tl-mini" aria-hidden="true"><i style="width:35%"></i><i style="width:62%"></i><i style="width:88%"></i></span><span class="go">See my price <i aria-hidden="true">→</i></span></a>
    <a class="try-card wide" href="{L('portal')}"><div><h3>Click through a client portal</h3><p>Approve a design, check an invoice, and send a message in a working demo.</p><span class="go">Open the demo <i aria-hidden="true">→</i></span></div><span class="pt-mini" aria-hidden="true"><i></i><b></b><b></b><b></b></span></a>
  </div>
</div></section>

<section class="band brand" id="services">
  <div class="wrap">
    <div class="sec-head">
      <div><h2><span class="eyebrow h-eye">Full-service marketing agency</span>Everything you need, under one roof.</h2></div>
      <p style="color:var(--band-soft)">From the first impression to the client portal they log into, we design, build, and run every piece of your customer journey.</p>
    </div>
    <div class="sgrid">{sg}</div>
    <div class="partners"><span class="lbl">Partner programs</span><span>Google Partner</span><span>Meta Marketing Partner</span><span>Microsoft Advertising</span></div>
  </div>
</section>

<section class="story" id="why">
  <div class="wrap">
    <h2><span class="eyebrow h-eye">Why Revolving Mind</span>We market like owners, because <em>we are owners.</em></h2>
    <div class="prose">
      <p>Revolving Mind started with entrepreneurs who were tired of agencies that sold beautiful campaigns and left the business behind them broken.</p>
      <p>We had built companies ourselves. We knew a great ad means nothing if the lead lands in an inbox nobody checks. So we built the agency we wished we could have hired: one that starts with the experience and the back end, then makes the brand impossible to ignore.</p>
    </div>
    <div class="why">
      <div><b>Experts, not templates</b><span>UX designers, developers, and marketers lead every project.</span></div>
      <div><b>AI speed, fair prices</b><span>AI does the heavy lifting on production, so you get weeks instead of months.</span></div>
      <div><b>The engine comes first</b><span>CRM, automation, and tracking are built before the ad spend.</span></div>
      <div><b>One team, no handoffs</b><span>Strategy, build, design, ads, and print with one point of contact.</span></div>
    </div>
  </div>
</section>

<section class="sec" id="pricing-preview"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">Up-front pricing</span>Clear prices. Real timelines.</h2></div><p>No hourly billing and no surprise invoices. Every price is on our <a href="{L('pricing')}">pricing page</a>.</p></div>
  <div class="minis">{minis}</div>
</div></section>

{TESTIMONIALS}

{diy_section(5)}

<section class="practices"><div class="wrap">
  <div class="sec-head"><h2>Beyond the agency.</h2><p>The same team that markets brands also builds athletes' careers and invests in small businesses.</p></div>
  <div class="ledger two">
    <a href="{L('athletes')}"><h3>Athlete marketing &amp; endorsements</h3><p>Personal branding, NIL and endorsement deals, media training, and appearances for high school, college, and pro athletes.</p><span class="go">Explore athlete marketing <i>→</i></span></a>
    <a href="{L('investments')}"><h3>Revolving Mind Investments</h3><p>Long-term investments in quality small businesses, with the full agency bench behind every founder.</p><span class="go">Explore investments <i>→</i></span></a>
  </div>
</div></section>

{faq(HOME_FAQ, "Working with an AI marketing agency")}
{cta_band()}
'''

def services():
    jump = "".join(f'<a href="#{s["id"]}">{esc(s["name"])}</a>' for s in SERVICES)
    rows = ""
    for s in SERVICES:
        i = ALL[s["from_"]]
        dl = "".join(f"<li>{esc(x)}</li>" for x in s["dl"])
        rows += f'''<article class="svd" id="{s['id']}">
  <div><h2>{esc(s['name'])}</h2><p class="sum">{esc(s['sum'])}</p>
    <div class="meta"><span class="pr">From {esc(from_label(s['from_']))}</span><span class="tm">Turnaround: {esc(i['eta'])}</span></div>
    <a class="go" href="{L('svc-' + s['id'])}">More about {esc(PAGES['svc-' + s['id']][1][:1].lower() + PAGES['svc-' + s['id']][1][1:] if not PAGES['svc-' + s['id']][1][:2].isupper() else PAGES['svc-' + s['id']][1])} <span aria-hidden="true">→</span></a></div>
  <div class="side"><p class="eyebrow">What's included</p><ul class="dl">{dl}</ul><p class="ideal"><b>Ideal for:</b> {esc(s['ideal'])}</p></div>
</article>'''
    return page_hero("Services", "Full-service marketing agency", "Experts in every part of <em>your growth.</em>",
        "UX, design, development, AI, and marketing under one roof. Pick a single service or let us run the whole engine.",
        f'<a class="btn btn-gold" href="{L("pricing")}">See pricing <span aria-hidden="true">→</span></a><a class="btn btn-ghost" href="{L("contact")}">Book a free strategy call</a>'
    ).replace('</div></section>', f'<div class="jump">{jump}</div></div></section>', 1) + f'''
<section class="sec"><div class="wrap">{rows}</div></section>
{cta_band("Not sure where to <em>start?</em>", "Most clients start with a free strategy call or a Customer Journey Roadmap, which is credited toward any build.")}
'''

PRICING_FAQ = [
 ("Are these prices really fixed?", "Yes. You get a fixed-price proposal before any work starts. The only time a price changes is if you ask us to add something outside the agreed scope, and we'll quote that before doing it."),
 ("How do payments work?", "Projects are 50% to start and 50% at launch. Client portals and custom web apps are billed in three milestones. Monthly plans are billed at the start of each month."),
 ("Is there a contract for monthly plans?", "Monthly plans have a 3-month minimum so there's time to see results. After that they're month-to-month, and you can cancel with 30 days' notice."),
 ("Is ad spend included?", "No. Full Engine includes management of up to $10,000 a month in ad spend. You pay Google and Meta directly, and we never mark it up."),
 ("Can I save by combining a website and a monthly plan?", "Yes. Pair any website with a Growth or Full Engine plan and take 10% off the website."),
 ("Why are your prices lower than other agencies?", "We use AI to handle repetitive production work, so our experts spend their time on strategy, UX, and quality. You get the same senior thinking at a lower price and a faster timeline."),
 ("What if I already have a website?", "We can improve it instead of rebuilding. Start with a UX Audit or a Customer Journey Roadmap and we'll tell you honestly whether it's worth keeping."),
 ("Do I own what you build?", "Yes. You own your website, domain, content, designs, and every account we set up."),
]

def pricing():
    every = '''<div class="every">
  <div><b>Fixed price</b><span>Agreed before we start. No hourly billing.</span></div>
  <div><b>Real timeline</b><span>A launch date in writing, with weekly updates.</span></div>
  <div><b>You own it all</b><span>Site, domain, content, and every account.</span></div>
  <div><b>Expert-led</b><span>UX and marketing experts on every project.</span></div>
</div>'''
    return page_hero("Pricing", "Pricing & packages", "Clear prices. <em>Real timelines.</em>",
        "Fixed prices you can plan around, published up front. Expert UX, design, and marketing, delivered at AI speed.",
        f'<a class="btn btn-gold" href="#websites">Websites</a><a class="btn btn-ghost" href="#monthly">Monthly plans</a><a class="btn btn-ghost" href="#systems">Systems &amp; development</a><a class="btn btn-ghost" href="#strategy">Strategy, UX &amp; brand</a>'
    ) + f'''
<section class="sec tight"><div class="wrap">{every}
<a class="strip" href="{L('planner')}"><span><b>Not sure which one fits?</b> Answer a few questions and see your package, price, and timeline.</span><span class="btn btn-gold">Build your plan <span aria-hidden="true">→</span></span></a></div></section>
<section class="sec" id="websites"><div class="wrap">{group('websites')}<p class="fine">Pair any website with a Growth or Full Engine plan and take 10% off the website.</p></div></section>
<section class="band sec" id="monthly"><div class="wrap">{group('monthly')}</div></section>
<section class="sec" id="systems"><div class="wrap">{group('systems')}</div></section>
<section class="sec" id="strategy"><div class="wrap">{plist('strategy')}</div></section>
{diy_section()}
{faq(PRICING_FAQ, "Pricing questions", "Fine print, in plain English")}
{cta_band("Get a fixed quote in <em>2 business days.</em>")}
'''

def process():
    li = ""
    for n, (t, w, d, pts) in enumerate(STEPS):
        ul = "".join(f"<li>{esc(x)}</li>" for x in pts)
        li += f'<li><span class="n">{n+1}</span><div><h3>{esc(t)}</h3><span class="when">{esc(w)}</span></div><div><p>{esc(d)}</p><ul>{ul}</ul></div></li>'
    rows = ""
    mx = 14
    for pid in ["launch-site", "growth-site", "custom-build", "crm-automation", "ai-assistant", "client-portal", "custom-app", "journey-roadmap", "ux-audit", "brand-identity"]:
        i = ALL[pid]; a, b = i["weeks"]
        rows += f'<tr><td><a href="{L("pricing", "#" + pid)}">{esc(i["name"])}</a></td><td class="num">{esc(i["eta"])}</td><td class="num">{esc(price_text(i))}</td><td><span class="bar" role="img" aria-label="{a} to {b} weeks"><i style="left:0;width:{a/mx*100:.1f}%"></i><i class="r" style="left:{a/mx*100:.1f}%;width:{(b-a)/mx*100:.1f}%"></i></span></td></tr>'
    promise = '''<div class="promise">
  <div><b>A fixed price, in writing</b><span>You know the full cost before we start. Changes are quoted before we do them.</span></div>
  <div><b>A launch date, in writing</b><span>Every proposal includes milestone dates, and we report progress weekly.</span></div>
  <div><b>Everything is yours</b><span>Your site, domain, content, designs, and accounts belong to you from day one.</span></div>
</div>'''
    need = '''<div class="sidebox" style="margin-top:0"><p class="eyebrow">What we need from you</p><ol>
  <li><b>A 60-minute kickoff call</b> so we understand your business</li>
  <li><b>A short questionnaire</b>, about 15 minutes</li>
  <li><b>Logins</b> for your domain, existing site, and tools</li>
  <li><b>Quick reviews</b> each week, usually 15 minutes</li>
</ol><p style="margin-top:14px;color:var(--fg-soft)">That's about 3 hours of your time for most website projects.</p></div>'''
    return page_hero("How it works", "Our process", "From first call to launch <em>in weeks.</em>",
        "A simple, fixed process designed by people who've run businesses. You always know the price, the timeline, and what happens next.",
        f'<a class="btn btn-gold" href="{L("contact")}">Book a free strategy call <span aria-hidden="true">→</span></a>'
    ) + f'''
<section class="sec"><div class="wrap"><ol class="steps">{li}</ol></div></section>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">Estimated turnaround</span>How long each project takes.</h2></div><p>Timelines start at kickoff, once we have your questionnaire and logins. Monthly plans start within 2 weeks.</p></div>
  <div class="tl-wrap"><table class="tl"><thead><tr><th>Package</th><th>Turnaround</th><th>Price</th><th>Weeks 1 to 14</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>
<section class="sec"><div class="wrap" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:40px;align-items:start">
  <div><h2 style="font-size:clamp(32px,4vw,50px);font-weight:800"><span class="eyebrow h-eye">Your part</span>We do the heavy lifting.</h2><p class="lede-soft" style="margin-top:16px">You know your business best. We need a little of your time up front, then we take it from there.</p></div>
  {need}
</div></section>
<section class="band sec"><div class="wrap"><div class="sec-head"><div><h2><span class="eyebrow h-eye">Our promises</span>No surprises.</h2></div></div>{promise}</div></section>
{cta_band()}
'''

def athletes():
    return page_hero("Athletes", "Athlete marketing & endorsements", "Build a brand bigger than <em>your game.</em>",
        "From high school to college to the pros, playing is only part of the job. We build the brand, bring the deals, and set up the career that keeps going when the playing days are over.",
        f'<a class="btn btn-gold" href="{esc(contact(type="Athlete"))}">Talk to our athlete team <span aria-hidden="true">→</span></a>'
    ) + f'''
<section class="athletes"><div class="wrap">
  <div class="intro">
    <h2><span class="eyebrow h-eye">How we work with athletes</span>Brand. Deals. <span>Career.</span></h2>
    <p>Your name, image, and likeness are a business. We run it like one, with the same strategy, design, and marketing team that builds brands for companies.</p>
    <div class="path">
      <div><b>Build the brand</b><span>Identity, logo, voice, and a real relationship with fans.</span></div>
      <div><b>Land the deals</b><span>We pitch you to brands and media and keep endorsements coming.</span></div>
      <div><b>Build the career</b><span>Speaking, philanthropy, and business that outlast the jersey.</span></div>
    </div>
  </div>
  <div class="deal">
    <div class="deal-top"><b>The athlete roster package</b><span class="chip">NIL · Pro · Post-career</span></div>
    <div class="svc">
      <div><h4>Branding</h4><p>Logos, identity, and the story fans buy into.</p></div>
      <div><h4>Endorsements</h4><p>Deal sourcing and negotiation with multiple brands.</p></div>
      <div><h4>Media relations</h4><p>Booked appearances, plus training so you're ready.</p></div>
      <div><h4>Social media</h4><p>Messaging, content calendars, and daily management.</p></div>
      <div><h4>Appearances</h4><p>Speaking engagements to red carpets.</p></div>
      <div><h4>Philanthropy</h4><p>Foundations, charity events, and community work.</p></div>
      <div><h4>Career building</h4><p>Opportunities that keep paying off the field.</p></div>
      <div><h4>Concierge</h4><p>Travel and city logistics, handled.</p></div>
      <div><h4>Crisis management</h4><p>Fast, calm response when it counts.</p></div>
      <div><h4>Strategy &amp; execution</h4><p>We don't just advise. We see it through.</p></div>
    </div>
  </div>
</div></section>
<section class="band sec"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">Who we work with</span>Every level of the game.</h2></div></div>
  <div class="promise">
    <div><b>High school &amp; college</b><span>NIL strategy, brand building, and deals that fit the rules, with families and compliance in the loop.</span></div>
    <div><b>Professional athletes</b><span>Endorsements, media, social, and appearances managed so you can focus on performance.</span></div>
    <div><b>Post-career</b><span>Speaking, business ventures, and foundations that turn your name into a lasting platform.</span></div>
  </div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">Getting started</span>How it works for athletes.</h2></div><p>Every athlete plan is built around your level, sport, and goals. We'll talk through fit and terms on the first call.</p></div>
  <ol class="steps-row">
    <li><span class="n">1</span><b>Intro call</b><span>We learn your goals, your story, and where you are in your career.</span></li>
    <li><span class="n">2</span><b>Brand plan</b><span>A clear plan for your brand, audience, and the partners that fit.</span></li>
    <li><span class="n">3</span><b>Build &amp; pitch</b><span>We build your brand assets and start pitching you to brands and media.</span></li>
    <li><span class="n">4</span><b>Manage &amp; grow</b><span>We manage deals, content, and appearances as your career grows.</span></li>
  </ol>
</div></section>
{cta_band("Ready to build your <em>brand?</em>", "Tell us about your sport, your level, and your goals. Our athlete team will reach out within one business day.").replace(L('contact')+'"', esc(contact(type='Athlete'))+'"')}
'''

def investments():
    return page_hero("Investments", "Revolving Mind Investments", "We put our money where our <em>mouth is.</em>",
        "Revolving Mind Investments is the small business investment arm of Revolving Mind. We make long-term investments in quality businesses and partner with founders and managers to grow the brand.",
        f'<a class="btn btn-gold" href="{esc(contact(type="Investment"))}">Share an opportunity <span aria-hidden="true">→</span></a>'
    ) + f'''
<section class="band invest"><div class="wrap">
  <div class="invest-grid">
    <div><h2><span class="eyebrow h-eye">Our approach</span>Capital plus a <em>full bench.</em></h2>
      <div class="body">
        <p>Our team comes from entrepreneurship and management consulting. We believe stable industry economics plus steady process improvement produce exceptional results.</p>
        <p>Our long horizon gives us the runway to apply everything the agency knows. Every portfolio company gets our marketing, UX, development, and operating team behind it from day one.</p>
      </div></div>
    <dl class="terms" style="margin:0">
      <div class="row"><dt>Target size</dt><dd><b>Up to $2M</b><br>in annual earnings</dd></div>
      <div class="row"><dt>Horizon</dt><dd>Long-term partnership with founders and managers</dd></div>
      <div class="row"><dt>Sectors</dt><dd><div class="sectors"><span>Health care</span><span>Food &amp; beverage</span><span>Multifamily</span><span>Consumer beverage</span></div></dd></div>
      <div class="row"><dt>Network</dt><dd>Active in small business private equity and search fund communities</dd></div>
      <div class="row"><dt>Next step</dt><dd><a class="btn btn-gold" href="{esc(contact(type='Investment'))}" style="margin-top:4px">Have an opportunity?</a></dd></div>
    </dl>
  </div>
  <p class="eyebrow" style="margin-top:72px">Every portfolio company gets the bench</p>
  <div class="support" style="margin-top:16px">
    <div><b>Brand &amp; digital</b><span>UX, web development, SEO, and marketing</span></div>
    <div><b>Sales consulting</b><span>Pipeline and partnerships</span></div>
    <div><b>Tax &amp; legal</b><span>Through trusted partners</span></div>
    <div><b>Staffing &amp; recruiting</b><span>Hire the right people faster</span></div>
    <div><b>HR compliance</b><span>Policies and peace of mind</span></div>
    <div><b>Project planning</b><span>Operating cadence that scales</span></div>
  </div>
  <div style="padding-bottom:0"></div>
</div></section>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div><h2><span class="eyebrow h-eye">What we look for</span>Quality businesses with room to grow.</h2></div></div>
  <ol class="steps-row">
    <li><span class="n">1</span><b>Proven demand</b><span>Steady customers, recurring revenue, and a reputation worth protecting.</span></li>
    <li><span class="n">2</span><b>Stable economics</b><span>Industries that hold up through cycles, with healthy margins.</span></li>
    <li><span class="n">3</span><b>Marketing upside</b><span>A business that grows faster with better systems, UX, and brand.</span></li>
    <li><span class="n">4</span><b>Great people</b><span>Founders and managers we want to build with for the long term.</span></li>
  </ol>
</div></section>
{cta_band("Have a business we should <em>know about?</em>", "Founders, brokers, and searchers are all welcome. Share a few details and we'll follow up within one business day.").replace(L('contact')+'"', esc(contact(type='Investment'))+'"')}
'''

INQ = [("Website","Website"),("Monthly marketing","Monthly marketing"),("Backend, portal, or app","Backend, portal, or app"),("AI systems","AI systems"),("UX, brand, or print","UX, brand, or print"),("Not sure yet","Not sure yet"),("Athlete","I'm an athlete"),("Investment","Investment opportunity")]

def contact_page():
    seg = "".join(f'<input type="radio" name="inquiry_type" id="t{n}" value="{esc(v)}"{" checked" if n == 0 else ""}><label for="t{n}">{esc(l)}</label>' for n, (v, l) in enumerate(INQ))
    opts = '<option value="">Not sure yet</option>' + "".join(f'<optgroup label="{esc(PACKAGES[g]["title"])}">' + "".join(f'<option value="{esc(i["name"])}">{esc(i["name"])} ({esc(price_text(i))})</option>' for i in PACKAGES[g]["items"]) + "</optgroup>" for g in PACKAGES)
    action = "/thanks" if MODE == "site" else "thanks.html"
    burl = SETTINGS.get("booking_url") or ""
    if burl:
        emb = burl + ("&" if "?" in burl else "?") + "gv=true" if "calendar.google" in burl else burl
        book = f'''<section class="sec tight" id="book"><div class="wrap"><div class="sec-head"><div><h2>Pick a time.</h2></div><p>Choose a 30-minute slot that works for you. <a href="{esc(burl)}" target="_blank" rel="noopener">Open the calendar in a new tab</a>.</p></div>
<iframe class="cal" src="{esc(emb)}" title="Book a free strategy call" loading="lazy"></iframe></div></section>'''
        when = ""
    else:
        book = ""
        when = '''<fieldset class="when"><legend>When works for a 30-minute call? <span class="opt">(optional)</span></legend><div class="form-row">
      <label for="pd">Day<input id="pd" name="preferred_day" type="date"></label>
      <label for="pt">Time (Central)<select id="pt" name="preferred_time"><option value="">Any time</option><option>Morning, 9 to 12</option><option>Midday, 12 to 2</option><option>Afternoon, 2 to 5</option></select></label>
    </div></fieldset>'''
    return page_hero("Contact", "Book a free strategy call", "What are we <em>building?</em>",
        "Tell us where you are and where you want to go. You'll hear from a real person within one business day, with a fixed-price proposal within 2 business days of our call.") + book + f'''
<section class="contact page"><div class="wrap">
  <div>
    <h2 style="font-size:clamp(30px,3.6vw,44px)"><span class="eyebrow h-eye">What happens next</span>A clear plan, whether you hire us or not.</h2>
    <div class="sidebox"><ol>
      <li><b>We reply within one business day</b> to set up a 30-minute call.</li>
      <li><b>We talk through your goals</b> and what's in the way.</li>
      <li><b>You get a fixed-price proposal</b> within 2 business days.</li>
    </ol></div>
    <div class="direct">
      <div class="copyrow"><a href="mailto:{EMAIL}"><code id="em">{EMAIL}</code></a><button class="copy" type="button" data-copy="em">Copy</button></div>
      <div class="copyrow" style="gap:18px;margin-top:6px"><a target="_blank" rel="noopener" href="https://www.linkedin.com/company/2510429">LinkedIn</a><a target="_blank" rel="noopener" href="https://www.instagram.com/revolvingmindmedia">Instagram</a><a target="_blank" rel="noopener" href="https://www.facebook.com/revolvingmindmedia">Facebook</a></div>
    </div>
  </div>
  <form id="f" name="contact" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="{action}">
    <input type="hidden" name="form-name" value="contact">
    <p hidden><label>Leave this empty <input name="bot-field"></label></p>
    <div><p style="font-size:14px;font-weight:600;margin-bottom:8px">I'm interested in</p><div class="seg" role="radiogroup" aria-label="I'm interested in">{seg}</div></div>
    <div class="form-row">
      <label for="n">Name<input id="n" name="name" autocomplete="name" placeholder="Your name" required></label>
      <label for="e">Email<input id="e" name="email" type="email" autocomplete="email" placeholder="you@company.com" required></label>
    </div>
    <div class="form-row">
      <label for="c">Company <span class="opt">(optional)</span><input id="c" name="company" autocomplete="organization" placeholder="Company name"></label>
      <label for="pk">Package <span class="opt">(optional)</span><select id="pk" name="package">{opts}</select></label>
    </div>
    <label for="m">What's the goal?<textarea id="m" name="message" placeholder="A few lines about where you are and where you want to go"></textarea></label>
    {when}
    <button class="btn btn-gold" type="submit">Send inquiry <span aria-hidden="true">→</span></button>
    <p class="note" id="msg" aria-live="polite">We reply within one business day.</p>
  </form>
</div></section>
'''

# ---------------------------------------------------------------- SEO
SEO = {
 "home": ("AI Marketing Agency in Dallas | Revolving Mind Media",
          "AI-powered, full-service boutique marketing agency in Dallas. Websites from $1,997, UX design, CRM, client portals, AI assistants, ads, and brand.",
          "AI marketing agency Dallas, Dallas marketing agency, full service marketing agency, boutique marketing agency, website design Dallas, UX design agency, marketing automation agency"),
 "services": ("Web Design, UX & AI Services | Revolving Mind Media",
          "Website design, UX, CRM and automation, client portals, AI assistants, ads, SEO, branding, and print from one Dallas agency. See what's included.",
          "website design and development, UX UI design agency, CRM implementation, client portal development, AI receptionist, AI chatbot for business, Google Ads management, brand identity design, print collateral"),
 "pricing": ("Marketing Agency Pricing | Revolving Mind Media",
          "Fixed, up-front prices: websites from $1,997, monthly marketing from $297/mo, CRM build-outs $2,497, client portals from $7,500. Real turnaround times.",
          "marketing agency pricing, website design cost, website packages, monthly marketing packages, SEO pricing Dallas, client portal cost, CRM setup cost, branding package price"),
 "process": ("Our Process & Turnaround Times | Revolving Mind Media",
          "From a free strategy call to launch in weeks. Fixed-price proposals in 2 business days, weekly updates, and estimated turnaround for every package.",
          "marketing agency process, website project timeline, how long does a website take, web design process, agency onboarding"),
 "athletes": ("Athlete Marketing & NIL Deals | Revolving Mind Media",
          "Athlete marketing for high school, college, and pro athletes: personal branding, NIL and endorsement deals, media training, social media, and appearances.",
          "athlete marketing agency, NIL marketing, NIL agency Dallas, athlete endorsements, sports marketing Dallas, athlete personal branding"),
 "investments": ("Small Business Investments | Revolving Mind Investments",
          "Revolving Mind Investments makes long-term investments in quality small businesses with up to $2M in annual earnings, backed by a full marketing team.",
          "small business investment Dallas, small business private equity, search fund, acquire small business, growth capital"),
 "contact": ("Book a Free Strategy Call | Revolving Mind Media",
          "Tell us about your project. We reply within one business day and send a fixed-price proposal within 2 business days. Based in Dallas, serving the US.",
          "contact marketing agency, free marketing consultation, Dallas marketing agency contact, website quote"),
 "blog": ("Marketing Insights & Guides | Revolving Mind Media Blog",
          "Plain-English, educational guides on websites, AI search, automation, CRM, UX, ads, and brand from a Dallas marketing agency. New articles every Monday.",
          "marketing blog, AI search guide, generative engine optimization, small business marketing guides, CRM guide, website guide, Dallas marketing insights"),
 "terms": ("Terms of Use | Revolving Mind Media",
          "The terms that govern use of revolvingmindmedia.com, including our educational-content disclaimer, limitation of liability, and governing law.",
          "terms of use, website terms, disclaimer"),
 "privacy": ("Privacy Policy | Revolving Mind Media",
          "How Revolving Mind Media collects, uses, stores, and protects the information people share through revolvingmindmedia.com, and the choices they have.",
          "privacy policy"),
}

def org():
    return {"@type": ["ProfessionalService", "LocalBusiness"], "@id": f"{SITE}/#agency", "url": f"{SITE}/", "name": "Revolving Mind Media", "alternateName": "Revolving Mind",
            "logo": f"{SITE}/rmm-logo.png", "image": f"{SITE}/og-image.png", "email": EMAIL, "priceRange": "$$",
            "description": "AI-powered, full-service boutique marketing agency in Dallas, Texas: website design and development, UX and UI design, CRM and marketing automation, client portals, AI assistants, digital ads, SEO, branding, and print.",
            "address": {"@type": "PostalAddress", "addressLocality": "Dallas", "addressRegion": "TX", "addressCountry": "US"},
            "areaServed": [{"@type": "City", "name": "Dallas"}, {"@type": "City", "name": "Fort Worth"}, {"@type": "State", "name": "Texas"}, {"@type": "Country", "name": "United States"}],
            "knowsAbout": ["UX design", "Website development", "Marketing automation", "CRM implementation", "Client portal development", "AI assistants", "AI search optimization", "Local SEO", "Google Ads", "Meta advertising", "Brand strategy", "Print collateral", "Athlete marketing", "NIL endorsements"],
            "sameAs": ["https://www.linkedin.com/company/2510429", "https://www.instagram.com/revolvingmindmedia", "https://www.facebook.com/revolvingmindmedia"]}

def offer(i):
    o = {"@type": "Offer", "name": i["name"], "priceCurrency": "USD", "url": f"{SITE}/pricing#{i['id']}",
         "itemOffered": {"@type": "Service", "name": i["name"], "provider": {"@id": f"{SITE}/#agency"}}}
    if i.get("unit") == "/mo":
        o["priceSpecification"] = {"@type": "UnitPriceSpecification", "price": i["price"], "priceCurrency": "USD", "unitCode": "MON", "referenceQuantity": {"@type": "QuantitativeValue", "value": 1, "unitCode": "MON"}}
    elif i.get("prefix") == "from":
        o["priceSpecification"] = {"@type": "PriceSpecification", "minPrice": i["price"], "priceCurrency": "USD"}
    else:
        o["price"] = i["price"]
    return o

def ld(key):
    if key == "blog": return blog_ld(POSTS)
    g = [org(), {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Revolving Mind Media", "publisher": {"@id": f"{SITE}/#agency"}, "inLanguage": "en-US"}]
    url = f"{SITE}/{PAGES[key][0]}"
    if key != "home":
        g.append({"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"}, {"@type": "ListItem", "position": 2, "name": PAGES[key][1], "item": url}]})
    if key in ("home", "pricing"):
        g[0]["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Marketing agency packages", "itemListElement": [offer(i) for i in ALL.values()]}
    if key == "home": g.append(faq_ld(HOME_FAQ))
    if key == "pricing": g.append(faq_ld(PRICING_FAQ))
    if key == "services":
        g.append({"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": n + 1, "item": {"@type": "Service", "name": s["name"], "description": s["sum"], "url": f"{SITE}/{PAGES['svc-' + s['id']][0]}", "provider": {"@id": f"{SITE}/#agency"}, "areaServed": "US"}} for n, s in enumerate(SERVICES)]})
    if key.startswith("svc-"):
        sv = next(x for x in SERVICES if x["id"] == key[4:]); i = ALL[sv["from_"]]
        g.append({"@type": "Service", "@id": f"{url}#service", "name": sv["name"], "description": sv["sum"], "url": url, "provider": {"@id": f"{SITE}/#agency"}, "areaServed": "US", "offers": offer(i)})
        g.append(faq_ld(PAGE_FAQ[key]))
    if key in ("grader", "planner"):
        g.append({"@type": "WebApplication", "name": PAGES[key][1], "url": url, "applicationCategory": "BusinessApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": 0, "priceCurrency": "USD"}, "provider": {"@id": f"{SITE}/#agency"}})
    if key == "investments":
        g.append({"@type": "Organization", "name": "Revolving Mind Investments", "url": url, "parentOrganization": {"@id": f"{SITE}/#agency"}, "description": "Small business investment firm making long-term investments in businesses with up to $2 million in annual earnings."})
    if key == "athletes":
        g.append({"@type": "Service", "name": "Athlete marketing and endorsements", "serviceType": "Athlete marketing, NIL and endorsement deals", "provider": {"@id": f"{SITE}/#agency"}, "url": url, "areaServed": "US"})
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)

def head(key, preview_main=False):
    t, d, kw = SEO[key]
    return head_custom(t, d, kw, f"{SITE}/blog/" if key == "blog" else f"{SITE}/{PAGES[key][0]}", ld(key), preview_main=preview_main,
                       robots="noindex, follow" if key in () else "index, follow, max-image-preview:large")

def head_custom(t, d, kw, url, ld_json, og_image=None, og_alt=None, og_type="website", extra="", preview_main=False, robots="index, follow, max-image-preview:large"):
    og_image = og_image or f"{SITE}/og-image.png"
    og_alt = og_alt or "Revolving Mind Media logo with the headline Your brand is our business."
    css = '<link rel="stylesheet" href="styles.css">' if MODE == "preview" else '<link rel="stylesheet" href="/styles.css">'
    ico = '''<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">'''
    if MODE == "preview": ico = '<link rel="icon" type="image/svg+xml" href="rmm-mark.svg">'
    meta = f'''<title>{esc(t)}</title>
<meta name="description" content="{esc(d)}">
<meta name="keywords" content="{esc(kw)}">
<meta name="robots" content="{robots}">
<meta name="author" content="Revolving Mind Media">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Revolving Mind Media Blog" href="{SITE}/rss.xml">
<meta name="geo.region" content="US-TX">
<meta name="geo.placename" content="Dallas">
{ico}
<meta name="theme-color" content="#0A1530">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Revolving Mind Media">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t)}">
<meta property="og:description" content="{esc(d)}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:secure_url" content="{og_image}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(og_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(t)}">
<meta name="twitter:description" content="{esc(d)}">
<meta name="twitter:image" content="{og_image}">
<meta name="twitter:image:alt" content="{esc(og_alt)}">
{extra}
<script type="application/ld+json">{ld_json}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
{css}'''
    if preview_main:
        return f'<meta name="claude:viewport-fit-sides" content="cover">\n<meta name="claude:search" content="Preview of the Revolving Mind Media agency website: home page with a website grader, assistant, plan builder, and client portal demo, plus services, pricing, blog, and contact pages.">\n{meta}'
    return f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n{meta}\n</head>'

BODIES = {"home": home, "services": services, "pricing": pricing, "process": process, "athletes": athletes, "investments": investments, "contact": contact_page,
          "terms": lambda: terms_page(), "privacy": lambda: privacy_page(), "blog": lambda: blog_index(POSTS)}
POSTS = []

def render(key, preview_main=False):
    body_attr = ' data-preview="1"' if MODE == "preview" else ""
    note = f'<section class="sec tight"><div class="wrap"><p class="page-note">{esc(PAGE_NOTES[key])} See our <a href="{L("terms")}">Terms of Use</a>.</p></div></section>' if key in PAGE_NOTES else ""
    inner = f'{nav(key)}\n<main>{BODIES[key]()}{note}</main>\n{footer()}\n{scripts()}'
    if preview_main:
        # Artifact host supplies the document skeleton, so flag preview mode by script first.
        return f'{head(key, True)}\n{nav(key)}\n<main>{BODIES[key]()}{note}</main>\n{footer()}\n<script>document.body.setAttribute("data-preview","1")</script>\n{scripts()}\n'
    return f'{head(key)}\n<body{body_attr}>\n{inner}\n</body>\n</html>\n'

def thanks():
    t = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Thank You | Revolving Mind Media</title>
<meta name="description" content="Thanks for contacting Revolving Mind Media. We reply within one business day.">
<meta name="robots" content="noindex, follow">
<link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/svg+xml" href="/favicon.svg"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:title" content="Revolving Mind Media"><meta property="og:image" content="https://revolvingmindmedia.com/og-image.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="CSS"></head><body>
NAV
<main><section class="page-hero"><div class="wrap" style="padding-block:110px">
<h1><span class="eyebrow h-eye" style="color:#9BA8C9">Message received</span>Thanks. <em>We're on it.</em></h1>
<p class="lede">A real person reads every inquiry. You'll hear from us within one business day, and a confirmation is on its way to your inbox.</p>
<div class="ctas"><a class="btn btn-gold" href="PRICING">See pricing</a><a class="btn btn-ghost" href="HOME">Back to home</a></div>
</div></section></main>
FOOT
SCRIPTS</body></html>'''
    return (t.replace("CSS", "styles.css" if MODE == "preview" else "/styles.css").replace("SCRIPTS", scripts())
             .replace("NAV", nav(None)).replace("FOOT", footer()).replace("PRICING", L("pricing")).replace("HOME", L("home")))

# ================================================================ BLOG
import markdown as _md, yaml as _yaml
POSTS_DIR = os.path.join(ROOT, "content", "posts")
IMG_DIR = os.path.join(ROOT, "content", "images")
SLUG_TO_KEY = {v[0]: k for k, v in PAGES.items() if v[0]}

def post_url(p, absolute=False):
    if MODE == "site":
        u = f"/blog/{p['slug']}"
        return SITE + u if absolute else u
    return f"blog-{p['slug']}.html"

def post_img(p, name, absolute=False):
    rel = f"images/blog/{p['slug']}/{name}"
    if MODE == "site":
        return f"{SITE}/{rel}" if absolute else "/" + rel
    return rel

def fmt_date(d): return d.strftime("%B %-d, %Y")

def load_posts():
    posts = []
    if not os.path.isdir(POSTS_DIR): return posts
    for fn in sorted(os.listdir(POSTS_DIR)):
        if not fn.endswith(".md"): continue
        raw = open(os.path.join(POSTS_DIR, fn)).read()
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
        if not m: raise SystemExit(f"{fn}: missing front matter")
        meta = _yaml.safe_load(m.group(1)); body = m.group(2)
        for k in ("title", "slug", "date", "category", "description"):
            if not meta.get(k): raise SystemExit(f"{fn}: missing '{k}'")
        meta["date"] = meta["date"] if isinstance(meta["date"], datetime.date) else datetime.date.fromisoformat(str(meta["date"]))
        meta["updated"] = meta.get("updated") or meta["date"]
        if not isinstance(meta["updated"], datetime.date): meta["updated"] = datetime.date.fromisoformat(str(meta["updated"]))
        if meta["date"] > TODAY: continue          # scheduled for a future Monday
        meta["body_md"] = body
        meta["words"] = len(re.findall(r"\w+", body))
        meta["minutes"] = max(3, round(meta["words"] / 225))
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts

def render_body(p):
    h = _md.markdown(p["body_md"], extensions=["extra", "sane_lists", "toc"], extension_configs={"toc": {"permalink": False}})
    # images -> figures with real sizes and captions
    def fig(m):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        name = attrs.get("src", ""); alt = attrs.get("alt", ""); cap = attrs.get("title", "")
        wh = ""
        try:
            from PIL import Image
            w, hh = Image.open(os.path.join(IMG_DIR, p["slug"], name)).size
            wh = f' width="{w // 2}" height="{hh // 2}"'
        except Exception: pass
        c = f"<figcaption>{cap}</figcaption>" if cap else ""
        return f'<figure><img src="{post_img(p, name)}" alt="{alt}" loading="lazy" decoding="async"{wh}>{c}</figure>'
    h = re.sub(r"<p><img ([^>]*?)\s*/?></p>", fig, h)
    # internal links work in both the live site and the preview
    def link(m):
        slug, frag = m.group(1), m.group(2) or ""
        if slug in SLUG_TO_KEY: return f'href="{L(SLUG_TO_KEY[slug], frag)}"'
        return m.group(0)
    h = re.sub(r'href="/([a-z\-]+)(#[a-z0-9\-]+)?"', link, h)
    h = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', h)
    toc = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', h)
    return h, toc

DISCLAIMER = ("This article is for general educational and informational purposes only. It is not legal, financial, tax, investment, "
              "or other professional advice, and reading it does not create a client relationship with Revolving Mind Media. "
              "Information may change after publication. Consult a qualified professional about your specific situation.")

def post_card(p, big=False):
    return f'''<a class="post-card{' big' if big else ''}" href="{post_url(p)}">
  <img src="{post_img(p, 'cover.png')}" alt="{esc(p.get('cover_alt', p['title']))}" loading="lazy" width="600" height="315">
  <div class="pc-body"><span class="pc-meta"><b>{esc(p['category'])}</b> · {fmt_date(p['date'])} · {p['minutes']} min read</span>
  <h3>{esc(p['title'])}</h3><p>{esc(p['description'])}</p><span class="pc-go">Read the article <span aria-hidden="true">→</span></span></div>
</a>'''

def blog_index(posts):
    hero = page_hero("Blog", "Insights & guides", "Plain-English guides to <em>modern marketing.</em>",
                     "Educational articles on websites, AI search, automation, UX, ads, and brand, written by the Revolving Mind Media team. New articles every Monday.")
    if not posts:
        body = '<section class="sec"><div class="wrap"><p class="lede-soft">The first article is on its way. New articles publish every Monday.</p></div></section>'
    else:
        feat = post_card(posts[0], True)
        rest = "".join(post_card(p) for p in posts[1:])
        topics = sorted({q["category"] for q in posts})
        intro = (f'<p class="lede-soft" style="max-width:760px;margin-bottom:36px">The Revolving Mind Media blog explains how modern marketing works, in plain English. '
                 'Each article answers the questions business owners search most often about websites, user experience, CRM and automation, AI systems, '
                 'AI search (sometimes called generative engine optimization), local search, client portals, digital ads, brand identity, print, and athlete marketing. '
                 'Every article cites its sources, opens with key takeaways, and ends with a short FAQ, so the main points are easy to scan or quote. '
                 f'Topics covered so far: {", ".join(topics)}. A new article is published every Monday.</p>')
        body = f'''<section class="sec"><div class="wrap">{intro}{feat}{f'<div class="post-grid-list">{rest}</div>' if rest else ''}
<p class="fine" style="margin-top:40px">Articles are educational and are not professional advice. See our <a href="{L('terms')}">Terms of Use</a>. Follow along with the <a href="{SITE}/rss.xml">RSS feed</a>.</p></div></section>'''
    return hero + body

def blog_ld(posts):
    g = [org(), {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Revolving Mind Media", "publisher": {"@id": f"{SITE}/#agency"}, "inLanguage": "en-US"},
         {"@type": "Blog", "@id": f"{SITE}/blog/#blog", "url": f"{SITE}/blog/", "name": "Revolving Mind Media Blog", "publisher": {"@id": f"{SITE}/#agency"}, "inLanguage": "en-US",
          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": post_url(p, True), "datePublished": p["date"].isoformat()} for p in posts]},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"}, {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"}]}]
    return json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)

def post_page(p, posts):
    body, toc = render_body(p)
    tk = "".join(f"<li>{esc(x)}</li>" for x in p.get("summary", []))
    faqs = p.get("faq", []) or []
    faq_html = "".join(f'<details{" open" if i == 0 else ""}><summary>{esc(f["q"])}</summary><p>{esc(f["a"])}</p></details>' for i, f in enumerate(faqs))
    toc_items = [(i, t) for i, t in toc if i not in ("sources",)]
    if faqs: toc_items.append(("faq", "Frequently asked questions"))
    toc_html = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc_items)
    related = [q for q in posts if q["slug"] != p["slug"]]
    same = [q for q in related if q["category"] == p["category"]]
    related = (same + [q for q in related if q not in same])[:2]
    rel_html = f'''<section class="sec"><div class="wrap"><div class="sec-head"><div><h2><span class="eyebrow h-eye">Keep reading</span>More from the blog</h2></div></div>
<div class="post-grid-list">{''.join(post_card(q) for q in related)}</div></div></section>''' if related else ""
    upd = f' · Updated {fmt_date(p["updated"])}' if p["updated"] != p["date"] else ""
    crumbs = f'<p class="crumbs"><a href="{L("home")}">Home</a><span>/</span><a href="{L("blog")}">Blog</a><span>/</span>{esc(p["category"])}</p>'
    html_ = f'''<section class="page-hero post-hero"><div class="wrap">{crumbs}
  <h1><span class="eyebrow h-eye" style="color:#9BA8C9">{esc(p['category'])}</span>{esc(p['title'])}</h1>
  <p class="lede">{esc(p['description'])}</p>
  <p class="post-meta">By the Revolving Mind Media team · <time datetime="{p['date'].isoformat()}">{fmt_date(p['date'])}</time>{upd} · {p['minutes']} min read</p>
</div></section>
<section class="post"><div class="wrap post-layout">
<article class="prose">
  <figure class="cover"><img src="{post_img(p, 'cover.png')}" alt="{esc(p.get('cover_alt', p['title']))}" width="1200" height="630" fetchpriority="high"></figure>
  {f'<div class="takeaways"><p class="eyebrow">Key takeaways</p><ul>{tk}</ul></div>' if tk else ''}
  {body}
  {f'<section class="post-faq"><h2 id="faq">Frequently asked questions</h2>{faq_html}</section>' if faqs else ''}
  <aside class="disclaimer" aria-label="Disclaimer"><b>Educational content only.</b> {DISCLAIMER} See our <a href="{L('terms')}">Terms of Use</a>.</aside>
</article>
<aside class="toc" aria-label="In this article"><p class="eyebrow">In this article</p><ol>{toc_html}</ol>
  <p class="toc-note">New articles every Monday. <a href="{L('blog')}">See all articles</a></p></aside>
</div></section>
{rel_html}
{cta_band("Have a question about this <em>topic?</em>", "We're always glad to talk it through. Reach out anytime and a real person will reply within one business day.")}'''
    g = [org(), {"@type": "WebSite", "@id": f"{SITE}/#website", "url": f"{SITE}/", "name": "Revolving Mind Media", "publisher": {"@id": f"{SITE}/#agency"}, "inLanguage": "en-US"},
         {"@type": "BlogPosting", "@id": post_url(p, True) + "#article", "headline": p["title"], "description": p["description"],
          "image": post_img(p, "cover.png", True), "datePublished": p["date"].isoformat(), "dateModified": p["updated"].isoformat(),
          "author": {"@type": "Organization", "@id": f"{SITE}/#agency", "name": "Revolving Mind Media", "url": f"{SITE}/"},
          "publisher": {"@id": f"{SITE}/#agency"}, "mainEntityOfPage": post_url(p, True), "articleSection": p["category"],
          "keywords": p.get("keywords", ""), "wordCount": p["words"], "inLanguage": "en-US", "isPartOf": {"@id": f"{SITE}/blog/#blog"},
          "abstract": " ".join(p.get("summary", []))},
         {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"}, {"@type": "ListItem", "position": 2, "name": "Blog", "item": f"{SITE}/blog/"}, {"@type": "ListItem", "position": 3, "name": p["title"], "item": post_url(p, True)}]}]
    if faqs: g.append(faq_ld([(f["q"], f["a"]) for f in faqs]))
    ldj = json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False)
    extra = f'<meta property="article:published_time" content="{p["date"].isoformat()}">\n<meta property="article:modified_time" content="{p["updated"].isoformat()}">\n<meta property="article:section" content="{esc(p["category"])}">'
    full = f'{p["title"]} | Revolving Mind Media'
    hd = head_custom(full if len(full) <= 65 else (f'{p["title"]} | RMM' if len(p["title"]) <= 59 else p["title"]), p["description"], p.get("keywords", ""), post_url(p, True), ldj,
                     og_image=post_img(p, "cover.png", True), og_alt=p.get("cover_alt", p["title"]), og_type="article", extra=extra)
    battr = ' data-preview="1"' if MODE == "preview" else ""
    return f'{hd}\n<body{battr}>\n{nav("blog")}\n<main>{html_}</main>\n{footer()}\n{scripts()}\n</body>\n</html>\n'

def rss(posts):
    items = "".join(f'''<item><title>{esc(p["title"])}</title><link>{post_url(p, True)}</link><guid>{post_url(p, True)}</guid>
<pubDate>{datetime.datetime.combine(p["date"], datetime.time(6, 0), ZoneInfo("America/Chicago")).strftime("%a, %d %b %Y %H:%M:%S %z")}</pubDate>
<category>{esc(p["category"])}</category><description>{esc(p["description"])}</description></item>\n''' for p in posts[:30])
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Revolving Mind Media Blog</title><link>{SITE}/blog/</link>
<description>Educational guides on websites, AI search, automation, UX, ads, and brand.</description><language>en-us</language>
{items}</channel></rss>
'''

# ================================================================ LEGAL
EFFECTIVE = "December 22, 2026"
def legal_page(title, eyebrow, sections):
    secs = "".join(f"<h2>{esc(h)}</h2>" + "".join(f"<p>{x}</p>" for x in paras) for h, paras in sections)
    return page_hero(title, eyebrow, esc(title), f"Effective {EFFECTIVE}.") + f'<section class="sec"><div class="wrap"><article class="prose legal-doc">{secs}</article></div></section>'

def terms_page():
    E = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    return legal_page("Terms of Use", "Legal", [
     ("Agreement to these terms", ["These Terms of Use govern your use of revolvingmindmedia.com and any related pages (the “Site”), operated by Revolving Mind Media (“Revolving Mind Media,” “we,” “us”). By using the Site, you agree to these terms. If you do not agree, please do not use the Site."]),
     ("Educational content only, not professional advice", ["Articles, guides, blog posts, examples, and other content on the Site are provided for general educational and informational purposes only. They are not legal, financial, tax, accounting, investment, medical, or other professional advice, and they are not a substitute for advice from a qualified professional who knows your situation.",
        "Do not act or refrain from acting based on Site content without seeking appropriate professional advice. Information may be incomplete, may not apply to your circumstances, and may change after publication."]),
     ("No client relationship", ["Using the Site, reading our content, or contacting us through the Site does not create a client, agency, fiduciary, or other professional relationship. A client relationship begins only when both parties sign a written agreement for services."]),
     ("Pricing and service descriptions", ["Prices, packages, turnaround times, and service descriptions on the Site are provided for general information and may change at any time without notice. They are not an offer. The scope, price, timeline, and terms of any engagement are set only in a written proposal or agreement signed by both parties. Estimated turnaround times are estimates, not guarantees."]),
     ("No guarantee of results", ["Marketing, search, advertising, and AI visibility outcomes depend on many factors outside our control, including third-party platforms such as Google, Meta, and AI providers. Testimonials and examples on the Site describe individual experiences and are not a guarantee or prediction of results for anyone else."]),
     ("Investments and athlete services", ["Information on the Site about Revolving Mind Investments is general information about our approach. Nothing on the Site is an offer to sell, or a solicitation of an offer to buy, any security or investment interest, and nothing on the Site is investment advice.",
        "Information about athlete marketing and name, image, and likeness (NIL) topics is general information only and is not legal or compliance advice. NIL rules vary by state, association, and school. Athletes and families should consult their school's compliance office and a qualified attorney."]),
     ("Automated tools and demos", ["The Site includes automated tools, such as an AI assistant, a website grader, and a plan builder. Their output is general information, may be incomplete or wrong, and is not professional advice, an offer, or a commitment by Revolving Mind Media. Prices and timelines shown by these tools are estimates until set in a signed written agreement. Use the website grader only for websites you own or have permission to review.", "Demos on the Site use made-up sample data."]),
     ("Third-party links and research", ["The Site may link to or cite third-party websites, studies, and tools. We do not control and are not responsible for third-party content, accuracy, or practices. Citing or linking to a source is not an endorsement."]),
     ("Intellectual property", ["The Site and its content, including text, graphics, logos, and images, are owned by Revolving Mind Media or its licensors and are protected by intellectual property laws. You may share links to our content and quote brief excerpts with attribution and a link back. Any other copying, reproduction, or commercial use requires our written permission."]),
     ("Acceptable use", ["You agree not to misuse the Site, including by attempting to gain unauthorized access, interfering with its operation, submitting false or malicious information through our forms, or using automated means to collect content in violation of applicable law."]),
     ("Disclaimer of warranties", ["The Site and its content are provided “as is” and “as available” without warranties of any kind, express or implied, including warranties of accuracy, completeness, merchantability, fitness for a particular purpose, and non-infringement. We do not warrant that the Site will be uninterrupted, error-free, or free of harmful components."]),
     ("Limitation of liability", ["To the fullest extent permitted by law, Revolving Mind Media and its owners, employees, contractors, and affiliates will not be liable for any indirect, incidental, special, consequential, or punitive damages, or for any loss of profits, revenue, data, or business, arising from or related to your use of the Site or reliance on its content, even if advised of the possibility of such damages. Our total liability for any claim relating to the Site will not exceed one hundred U.S. dollars ($100)."]),
     ("Indemnification", ["You agree to indemnify and hold harmless Revolving Mind Media from claims, losses, and expenses, including reasonable attorneys’ fees, arising from your misuse of the Site or violation of these terms."]),
     ("Governing law", ["These terms are governed by the laws of the State of Texas, without regard to its conflict-of-law rules. Any dispute relating to the Site will be brought in the state or federal courts located in Dallas County, Texas, and you consent to their jurisdiction."]),
     ("Changes to these terms", ["We may update these terms at any time by posting a revised version on this page with a new effective date. Continued use of the Site after changes means you accept the updated terms."]),
     ("Contact", [f"Questions about these terms can be sent to {E}."]),
    ])

def privacy_page():
    E = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'
    return legal_page("Privacy Policy", "Legal", [
     ("Overview", ["This Privacy Policy explains how Revolving Mind Media collects, uses, and shares information through revolvingmindmedia.com (the “Site”)."]),
     ("Information you give us", ["When you use our contact form, we collect the information you submit: your name, email address, and optionally your company, the package you are interested in, a preferred call time, and your message. If you email us directly, we receive your email address and the contents of your message."]),
     ("Website assistant and website grader", ["When you type a question into the website assistant, your messages may be processed by Anthropic, the company that provides the AI model, so it can write a reply. We do not store assistant conversations on our own systems unless you choose to send yours to our team. Please do not share sensitive personal information in the assistant.",
        "When you use the website grader, we receive the web address you enter and read that public page to score it. If you ask for an emailed report, we also receive your email address and may follow up once about it."]),
     ("Information collected automatically", ["Our hosting provider may automatically record basic technical information when you visit, such as your IP address, browser type, pages requested, and the date and time of your visit, for security and operation of the Site. The Site loads fonts from Google Fonts, which means your browser connects to Google’s servers and shares your IP address with Google.",
        *(["We use Google Analytics to understand how visitors use the Site, such as which pages are viewed and which buttons are used. Google Analytics uses cookies and receives your IP address. Advertising features are turned off. We do not load it when your browser sends a Global Privacy Control or Do Not Track signal."] if SETTINGS.get("ga4_id") else ["If we add analytics tools in the future, we will update this policy to describe them."])]),
     ("How we use information", ["We use the information you submit to respond to your inquiry, send you a confirmation of your submission, prepare proposals you request, and operate and improve the Site. We do not sell your personal information, and we do not share it for cross-context behavioral advertising."]),
     ("Service providers", ["We use trusted service providers to run the Site and respond to you, including Netlify (website hosting and form handling), Resend (email delivery), and Anthropic (the AI model behind the website assistant). These providers process information on our behalf and only as needed to provide their services."]),
     ("Cookies", [("The Site uses Google Analytics cookies to measure visits. It does not use advertising cookies. " if SETTINGS.get("ga4_id") else "The Site does not use advertising or tracking cookies. ") + "Third-party services we rely on, such as our hosting provider, may use technical cookies or similar technologies required to deliver the Site securely."]),
     ("Data retention", ["We keep inquiry information for as long as needed to respond to you and manage any resulting relationship, and to meet legal and recordkeeping obligations. You can ask us to delete it at any time."]),
     ("Your choices and rights", [f"You can ask to access, correct, or delete the personal information you have submitted to us, or opt out of future emails, by contacting {E}. Depending on where you live, you may have additional rights under applicable privacy laws, and we will honor requests as those laws require."]),
     ("Security", ["We use reasonable measures to protect information, including encrypted (HTTPS) connections. No method of transmission or storage is completely secure, so we cannot guarantee absolute security."]),
     ("Children", ["The Site is intended for adults and businesses. We do not knowingly collect personal information from children under 13. If you believe a child has submitted information to us, contact us and we will delete it."]),
     ("Changes to this policy", ["We may update this policy by posting a revised version on this page with a new effective date."]),
     ("Contact", [f"Questions or requests about privacy can be sent to {E}."]),
    ])

PAGE_NOTES = {
 "investments": "Information on this page is general information about our approach. It is not an offer to sell or a solicitation of an offer to buy any security, and it is not investment advice.",
 "athletes": "Information on this page is general information about our services. It is not legal or compliance advice. NIL rules vary by state, association, and school; athletes and families should consult their school's compliance office and a qualified attorney.",
 "pricing": "Prices, packages, and turnaround times are for general information and may change without notice. Final scope, price, and timeline are set in a written proposal. Results are not guaranteed.",
}


# ================================================================ TOOLS, DEMOS, AND SERVICE PAGES
def svc_page(sid):
    d = next(x for x in SVC_PAGES if x["id"] == sid); sv = next(x for x in SERVICES if x["id"] == sid); i = ALL[sv["from_"]]
    signs = "".join(f"<li>{esc(x)}</li>" for x in d["signs"])
    steps = "".join(f'<li><span class="n">{n+1}</span><b>{esc(t)}</b><span>{esc(x)}</span></li>' for n, (t, x) in enumerate(d["steps"]))
    dl = "".join(f"<li>{esc(x)}</li>" for x in sv["dl"])
    ids = [x["id"] for x in SVC_PAGES]; k = ids.index(sid)
    others = "".join(f'<a href="{L("svc-" + o)}">{esc(PAGES["svc-" + o][1])}</a>' for o in ids if o != sid)
    posts = [p for p in POSTS if str(p.get("related", "")).split("#")[-1] == sid][:2]
    read = f"""<section class="sec"><div class="wrap"><div class="sec-head"><div><h2>Related reading</h2></div></div><div class="post-grid-list" style="margin-top:0">{''.join(post_card(q) for q in posts)}</div></div></section>""" if posts else ""
    extra = f'<a class="btn btn-ghost" href="{L("portal")}">Try the demo</a>' if d.get("demo") else '<button class="btn btn-ghost" type="button" data-chat="How does an AI assistant work for my business?">Try ours now</button>' if d.get("chat") else f'<a class="btn btn-ghost" href="{L("pricing", "#" + i["id"])}">See pricing</a>'
    return page_hero(d["crumb"], "Services", d["h1"], esc(d["lede"]),
        f'<a class="btn btn-gold" href="{esc(contact(package=i["name"]))}">Book a free strategy call <span aria-hidden="true">→</span></a>{extra}') + f"""
<section class="sec"><div class="wrap svc-why">
  <div><h2>What usually goes wrong</h2><p class="lede-soft">{esc(d["problem"])}</p></div>
  <div class="sidebox" style="margin-top:0"><b class="sb-t">Signs it's time</b><ul class="checks">{signs}</ul></div>
</div></section>
<section class="band sec"><div class="wrap"><div class="sec-head"><div><h2>How we do it</h2></div></div><ol class="steps-row onband">{steps}</ol></div></section>
<section class="sec"><div class="wrap"><div class="svd" style="border-top:0;padding-block:0">
  <div><h2>What's included</h2><p class="sum">Starting point: {esc(i["name"])}. The exact scope is set in a fixed-price proposal before any work starts.</p>
    <div class="meta"><span class="pr">{'From ' if i.get('prefix') == 'from' or sid in ('websites', 'growth') else ''}{esc(price_text(i).replace('from ', ''))}</span><span class="tm">{'' if i['eta'].startswith('Starts') else 'Turnaround: '}{esc(i['eta'])}</span></div>
    <a class="go" href="{L('pricing', '#' + i['id'])}">See full pricing <span aria-hidden="true">→</span></a></div>
  <div class="side"><ul class="dl">{dl}</ul><p class="ideal"><b>Ideal for:</b> {esc(sv['ideal'])}</p></div>
</div></div></section>
{read}
{faq([tuple(x) for x in d["faq"]], "Common questions", "Good to know")}
<section class="sec tight"><div class="wrap"><b class="sb-t">Other services</b><div class="jump onlight">{others}</div></div></section>
{cta_band()}
"""

def planner():
    def opts(name, kind, rows):
        return "".join(f'<label class="opt-card"><input type="{kind}" name="{name}" value="{v}"{" checked" if c else ""}><span><b>{esc(t)}</b><small>{esc(d)}</small></span></label>' for v, t, d, c in rows)
    data = {k: {"n": i["name"], "p": i["price"], "u": i.get("unit", ""), "f": i.get("prefix") == "from", "x": i.get("extra", ""), "e": i["eta"], "w": i.get("weeks"), "g": g} for g, gv in PACKAGES.items() for i in gv["items"] for k in [i["id"]]}
    return page_hero("Build your plan", "Plan builder", "See your plan and price <em>in a minute.</em>",
        "Pick what you need. Your package, price, and timeline update as you go. No email required.") + f"""
<section class="sec plan"><div class="wrap plan-grid">
  <form id="plan" autocomplete="off">
    <fieldset><legend>What do you want to fix? <small>Choose all that apply</small></legend><div class="opts">{opts("need", "checkbox", [
      ("site", "Get a website that works", "New, or replacing one that isn't pulling its weight", True),
      ("found", "Get found online", "Google, maps, and AI answers", False),
      ("follow", "Stop losing leads", "One system for every inquiry and follow-up", False),
      ("answer", "Answer calls and chats 24/7", "An AI receptionist that books and hands off", False),
      ("portal", "Give clients one place to log in", "Files, invoices, messages, and status", False),
      ("brand", "Look more established", "Logo, colors, type, and guidelines", False),
      ("unsure", "I'm not sure yet", "Start with a plan before you build", False)])}</div></fieldset>
    <fieldset id="q-size"><legend>How big is the website?</legend><div class="opts three">{opts("size", "radio", [
      ("small", "Up to 5 pages", "The essentials, done well", True),
      ("mid", "Up to 12 pages", "Copy, CRM, booking, and AI chat included", False),
      ("big", "A store or something complex", "Ecommerce, memberships, or integrations", False)])}</div></fieldset>
    <fieldset><legend>How much help do you want after launch?</legend><div class="opts">{opts("care", "radio", [
      ("none", "None, we'll run it", "You own everything we build", True),
      ("care", "Keep it running", "Hosting, updates, and small edits", False),
      ("growth-plan", "Bring in steady leads", "Search, reviews, articles, and email", False),
      ("full-engine", "Run all of it", "Ads, social, search, and strategy", False)])}</div></fieldset>
  </form>
  <aside class="quote-box" id="quote" aria-live="polite"><h2>Your plan</h2><div id="q-lines"></div><div id="q-tot"></div>
    <a class="btn btn-gold" id="q-go" href="{L('contact')}">Send this to our team <span aria-hidden="true">→</span></a>
    <p class="note">This is an estimate from our published prices, not an offer. Your final scope, price, and timeline are set in a written proposal.</p></aside>
</div></section>
<script type="application/json" id="plan-data">{json.dumps(data, ensure_ascii=False)}</script>
{faq([("Is this the final price?", "It's an estimate built from the same published prices on our pricing page. After a free call you get a fixed-price proposal in writing."), ("How is the timeline worked out?", "Work that can happen side by side does, so the estimate shows the longest piece instead of adding every piece together. Large combinations may take longer, and your proposal will say so."), ("Why did my website price drop?", "Pairing any website with a Growth or Full Engine plan takes 10% off the website.")], "About your estimate", "Good to know")}
"""

def grader():
    thanks_ = "/thanks" if MODE == "site" else "thanks.html"
    return page_hero("Free website grader", "Free tool", "How good is <em>your website?</em>",
        "Enter your address for a free score on speed, Google, and AI search readiness, plus the fixes that matter most.",
        ) .replace('</div></section>', """<form class="ask big" id="grade" novalidate><label class="sr" for="g-url">Your website address</label><input id="g-url" name="url" inputmode="url" autocomplete="url" autocapitalize="none" spellcheck="false" placeholder="yourbusiness.com" required><button class="btn btn-gold" type="submit">Get my score</button></form><p class="ask-note" id="g-msg" role="status">Only check a site you own or have permission to review.</p></div></section>""", 1) + f"""
<section class="sec" id="g-out" hidden><div class="wrap">
  <div class="g-head"><div class="g-score" id="g-score"></div><div><h2 id="g-title" tabindex="-1"></h2><p class="lede-soft" id="g-sum"></p></div></div>
  <div class="g-cats" id="g-cats"></div>
  <div class="g-list" id="g-list"></div>
  <form class="g-mail" id="g-mail" name="grader" method="POST" data-netlify="true" netlify-honeypot="bot-field" action="{thanks_}">
    <input type="hidden" name="form-name" value="grader"><input type="hidden" name="website" id="g-site">
    <p hidden><label>Leave this empty <input name="bot-field"></label></p>
    <div><h3>Keep a copy</h3><p>We'll email the full report with every check and fix. We may follow up once to see if you'd like help.</p></div>
    <div class="ask"><label class="sr" for="g-em">Your email</label><input id="g-em" name="email" type="email" autocomplete="email" placeholder="you@company.com" required><button class="btn btn-gold" type="submit">Email my report</button></div>
    <p class="note" id="g-mmsg" role="status"></p>
  </form>
</div></section>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div><h2>What the grader checks</h2></div><p>It reads one public page the way a browser, Google, and an AI assistant would. Nothing on your site is changed.</p></div>
  <ol class="steps-row three"><li><b>Speed signals</b><span>How fast your server answers, how heavy the page is, and how many scripts it loads.</span></li><li><b>Google search</b><span>Your title, description, headings, phone setup, sitemap, and whether the page can be listed at all.</span></li><li><b>AI search readiness</b><span>Whether assistants like ChatGPT and Claude are allowed in and can understand your business.</span></li></ol>
</div></section>
{faq([("Is the website grader free?", "Yes. You see the score and every check on the page without giving an email. The email copy is optional."), ("Does a high score mean I'll rank first?", "No. The grader checks the basics on one page. Rankings also depend on competition, content, reviews, and links, and nobody can guarantee them."), ("Why couldn't it read my site?", "Some websites block automated visits or need a login. If that happens, we're happy to look at it by hand on a free call.")], "About the grader", "Good to know")}
{cta_band("Want help with the <em>fixes?</em>", "Bring your score to a free 30-minute call. We'll tell you what's worth fixing first, whether you hire us or not.")}
"""

def portal():
    return page_hero("Client portal demo", "Live demo", "Click around a <em>client portal.</em>",
        "This is the kind of portal we build. Approve a design, check an invoice, or send a message. The client and all the details are made up.") + f"""
<section class="sec portal-sec"><div class="wrap">
  <div class="portal" id="portal">
    <div class="p-side"><b class="p-brand">Sample Client Co.</b><div class="p-tabs" role="tablist" aria-label="Portal sections">
      <button role="tab" id="pt-home" aria-controls="p-body" aria-selected="true" data-tab="home">Overview</button><button role="tab" id="pt-files" aria-controls="p-body" aria-selected="false" data-tab="files">Files</button><button role="tab" id="pt-bills" aria-controls="p-body" aria-selected="false" data-tab="bills">Invoices</button><button role="tab" id="pt-chat" aria-controls="p-body" aria-selected="false" data-tab="chat">Messages</button></div></div>
    <div class="p-body" id="p-body" role="tabpanel" aria-labelledby="pt-home" tabindex="0"><noscript>Turn on JavaScript to use the demo.</noscript></div>
  </div>
  <p class="fine">Demo only. Everything here is made-up sample data. Nothing is sent, saved, or charged.</p>
</div></section>
<section class="sec"><div class="wrap">
  <div class="sec-head"><div><h2>What a real one adds</h2></div><p>Every portal is designed around how you already work with clients, so the screens, steps, and wording match your business instead of a template.</p></div>
  <ol class="steps-row three"><li><b>Your brand and domain</b><span>Clients log in at your web address, and it looks like you.</span></li><li><b>Secure logins</b><span>Each client sees only their own files, invoices, and messages.</span></li><li><b>Your tools, connected</b><span>Payments, calendars, e-signatures, and your CRM feed into one place.</span></li></ol>
  <p style="margin-top:32px"><a class="go-link" href="{L('svc-portals')}">More about client portals <span aria-hidden="true">→</span></a></p>
</div></section>
{cta_band("Picture this with <em>your logo.</em>", "Client portals start at " + money(ALL['client-portal']['price']) + " and take " + ALL['client-portal']['eta'] + ". Tell us how you work with clients and we'll sketch it out.")}
"""

def work():
    out = ""
    for c in CASES:
        res = "".join(f"<div><b>{esc(a)}</b><span>{esc(b)}</span></div>" for a, b in c.get("results") or [])
        img = f'<img src="{asset("images/case-studies/" + c["image"])}" alt="{esc(c.get("image_alt", ""))}" loading="lazy">' if c.get("image") else ""
        q = f'<blockquote>{esc(c["quote"])}<cite>{esc(c.get("quote_by", ""))}</cite></blockquote>' if c.get("quote") else ""
        out += f'<article class="case" id="{esc(c["slug"])}">{img}<div><h2>{esc(c["client"])}</h2><p class="lede-soft">{esc(c["summary"])}</p><p>{esc(c["challenge"])}</p><ul class="checks">{"".join(f"<li>{esc(x)}</li>" for x in c.get("work", []))}</ul><div class="case-n">{res}</div>{q}</div></article>'
    return page_hero("Our work", "Our work", "Projects we're <em>proud of.</em>", "What clients needed, what we built, and how it's going.") + f'<section class="sec"><div class="wrap">{out}<p class="fine">Results describe individual projects and are not a guarantee of future results.</p></div></section>{cta_band()}'

for _s in SVC_PAGES: BODIES["svc-" + _s["id"]] = (lambda i=_s["id"]: svc_page(i))
BODIES.update({"planner": planner, "grader": grader, "portal": portal, "work": work})
for _s in SVC_PAGES: SEO["svc-" + _s["id"]] = (_s["title"], _s["description"], _s["keywords"])
SEO.update({
 "planner": ("Marketing Plan & Price Builder | Revolving Mind Media", "Build your marketing plan and see the price and timeline in about a minute. Websites, CRM, AI assistants, client portals, and monthly plans. No email needed.", "marketing cost calculator, website cost calculator, website price estimate, agency pricing calculator"),
 "grader": ("Free Website Grader: Speed, SEO & AI Search | RMM", "Get a free website score for speed, Google search, and AI search readiness, with the first fixes to make. Instant results and no email required to see them.", "website grader, free website audit, SEO checker, AI search checker, website score, GEO audit"),
 "portal": ("Client Portal Demo: Try One Now | Revolving Mind Media", "Try a working client portal demo. Approve a design, review an invoice, and send a message, then see what a custom portal costs and how long it takes.", "client portal demo, client portal example, customer portal software demo, custom client portal"),
 "work": ("Our Work & Case Studies | Revolving Mind Media", "Websites, brands, and systems built by Revolving Mind Media in Dallas, with what each client needed, what we built, and the results they chose to share.", "marketing agency case studies, website design portfolio Dallas"),
})
PAGE_FAQ = {"svc-" + _s["id"]: [tuple(x) for x in _s["faq"]] for _s in SVC_PAGES}

def knowledge():
    """Everything the site assistant may say, built from the same data as the pages."""
    o = ["Agency: Revolving Mind Media, Dallas, Texas. Works with clients across the United States. Email: " + EMAIL + ".", "", "PACKAGES"]
    for g in PACKAGES.values():
        o.append(g["title"] + ":")
        for i in g["items"]:
            o.append(f"- {i['name']}: {price_full(i)}. {'' if i['eta'].startswith('Starts') else 'Turnaround: '}{i['eta']}. {i.get('for_') or i.get('desc')}" + (" Includes: " + "; ".join(x.replace("plus:", "") for x in i["inc"]) + "." if i.get("inc") else ""))
        if g.get("fine"): o.append("  Note: " + g["fine"])
    o += ["", "SERVICES"] + [f"- {x['name']}: {x['sum']} Page: /{PAGES['svc-' + x['id']][0]}" for x in SERVICES]
    o += ["", "PROCESS"] + [f"{n+1}. {t} ({w}): {d}" for n, (t, w, d, _) in enumerate(STEPS)]
    o += ["", "QUESTIONS AND ANSWERS"]
    seen = set()
    for q, a in HOME_FAQ + PRICING_FAQ + [x for v in PAGE_FAQ.values() for x in v]:
        if q not in seen: seen.add(q); o.append(f"Q: {q}\nA: {a}")
    o += ["", "OTHER PAGES", "- /pricing: every price", "- /plan-builder: build a plan and see the price", "- /website-grader: free website score", "- /client-portal-demo: try a sample client portal", "- /contact: book a free 30-minute strategy call",
          "- /athletes: branding, NIL and endorsement deals, media training, and appearances for high school, college, and pro athletes. Terms are discussed on a call.",
          "- /investments: Revolving Mind Investments makes long-term investments in small businesses with up to $2 million in annual earnings. General information only, not an offer or advice."]
    return "\n".join(o)

def price_full(i):
    """Price in words, e.g. "$1,497 one-time + $197/mo"."""
    base = ("from " if i.get("prefix") == "from" else "") + money(i["price"]) + (i.get("unit") or " one-time")
    return base + (" " + i["extra"] if i.get("extra") else "")

def quick_answers():
    """Built-in answers for the assistant when the AI is off or can't be reached."""
    qa = [{"q": q, "a": a} for q, a in HOME_FAQ + PRICING_FAQ + [x for v in PAGE_FAQ.values() for x in v]]
    for i in ALL.values():
        qa.append({"q": f"{i['name']} price cost how much how long", "a": f"{i['name']} is {price_full(i)}. {'' if i['eta'].startswith('Starts') else 'Turnaround: '}{i['eta']}. {i.get('for_') or i.get('desc')}", "k": i["name"]})
    return qa

def scripts():
    base = "" if MODE == "preview" else "/"
    cfg = {"ga": SETTINGS.get("ga4_id") or "", "contact": L("contact"), "planner": L("planner"), "grader": L("grader"), "qa": base + "answers.json", "mark": base + "rmm-mark.svg"}
    chat = f'<script src="{base}chat.js" defer></script>' if SETTINGS.get("chat") else ""
    return f'<script>window.RMM={json.dumps(cfg)}</script><script src="{base}site.js"></script><script src="{base}tools.js" defer></script>{chat}'

def llms():
    out = [f"# Revolving Mind Media", "", "> AI-powered, full-service boutique marketing agency based in Dallas, Texas, working with clients across the United States. UX, design, development, and marketing experts who use AI to move faster and charge less.", "", "## Services"]
    for s in SERVICES: out.append(f"- {s['name']}: {s['sum']} From {from_label(s['from_'])}.")
    out += ["", "## Pricing (fixed, published up front)"]
    for g in PACKAGES.values():
        out.append(f"### {g['title']}")
        for i in g["items"]: out.append(f"- {i['name']}: {price_text(i)}. Turnaround: {i['eta']}.")
        if g.get("fine"): out.append(f"- Note: {g['fine']}")
    out += ["- Monthly plans have a 3-month minimum, then month-to-month.", "- Projects are 50% to start and 50% at launch.", "",
            "## Process", *[f"{n+1}. {t} ({w}): {d}" for n, (t, w, d, _) in enumerate(STEPS)], "",
            "## Athlete marketing", "Personal branding, NIL and endorsement deals, media training, social media, and appearances for high school, college, and professional athletes.", "",
            "## Revolving Mind Investments", "Long-term investments in quality small businesses with up to $2 million in annual earnings, paired with marketing and operating support.", "",
            "## Pages", *[f"- {PAGES[k][1]}: {SITE}/{'blog/' if k == 'blog' else PAGES[k][0]}" for k in PAGES], "",
            "## Latest articles (educational, not professional advice)", *[f"- [{p['title']}]({post_url(p, True)}) ({p['date'].isoformat()}): {p['description']}" for p in POSTS[:20]], "",
            "## Contact", f"- Email: {EMAIL}", f"- Website: {SITE}/", ""]
    return "\n".join(out)

# Date each page's content last changed. Update a page's date whenever its content changes
# (the monthly SEO task does this), so search engines know what is fresh.
PAGE_UPDATED = {"home": "2026-12-22", "services": "2026-12-22", "pricing": "2026-12-22", "process": "2026-12-02",
                "athletes": "2026-12-02", "investments": "2026-12-02", "contact": "2026-12-22",
                "terms": "2026-12-22", "privacy": "2026-12-22"}

AI_CRAWLERS = ["Googlebot", "Bingbot", "Google-Extended", "GPTBot", "OAI-SearchBot", "ChatGPT-User",
               "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User",
               "Applebot", "Applebot-Extended", "DuckDuckBot"]

def robots():
    out = ["# revolvingmindmedia.com: search engines and AI assistants are welcome to read this site.", ""]
    for bot in AI_CRAWLERS:
        out += [f"User-agent: {bot}", "Allow: /", "Disallow: /thanks", ""]
    out += ["User-agent: *", "Allow: /", "Disallow: /thanks", "", f"Sitemap: {SITE}/sitemap.xml", ""]
    return "\n".join(out)

def sitemap():
    pri = {"home": "1.0", "pricing": "0.9", "services": "0.9", "process": "0.7", "contact": "0.7", "athletes": "0.6", "investments": "0.5", "blog": "0.8", "terms": "0.2", "privacy": "0.2", "planner": "0.8", "grader": "0.8", "portal": "0.6", "work": "0.8"}
    latest = POSTS[0]["date"].isoformat() if POSTS else "2026-12-02"
    lm = dict(PAGE_UPDATED, blog=latest)
    urls = "".join(f'  <url>\n    <loc>{SITE}/{"" if k == "home" else "blog/" if k == "blog" else PAGES[k][0]}</loc>\n    <lastmod>{lm.get(k, "2026-12-22")}</lastmod>\n    <priority>{pri.get(k, "0.8")}</priority>\n  </url>\n' for k in PAGES)
    urls += "".join(f'  <url>\n    <loc>{post_url(p, True)}</loc>\n    <lastmod>{p["updated"].isoformat()}</lastmod>\n    <priority>0.7</priority>\n  </url>\n' for p in POSTS)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'

def main():
    os.makedirs(OUT, exist_ok=True)
    css = open(os.path.join(SRC, "base.css")).read() + open(os.path.join(SRC, "extra.css")).read()
    open(os.path.join(OUT, "styles.css"), "w").write(css)
    for n in ("site.js", "tools.js", "chat.js"): shutil.copy(os.path.join(SRC, n), os.path.join(OUT, n))
    json.dump(quick_answers(), open(os.path.join(OUT, "answers.json"), "w"), ensure_ascii=False)
    if MODE == "site":
        open(os.path.join(ROOT, "netlify", "lib", "knowledge.mjs"), "w").write("// Generated by src/build.py from the site's own content. Do not edit.\nexport const KNOWLEDGE = " + json.dumps(knowledge(), ensure_ascii=False) + ";\n")
    if CASES and os.path.isdir(os.path.join(IMG_DIR, "case-studies")): shutil.copytree(os.path.join(IMG_DIR, "case-studies"), os.path.join(OUT, "images", "case-studies"), dirs_exist_ok=True)
    for n in ["rmm-logo-white.svg", "rmm-logo.svg", "rmm-mark.svg"]:
        shutil.copy(os.path.join(BRAND, "svg", n), os.path.join(OUT, n))
    if MODE == "site":
        for n in os.listdir(os.path.join(BRAND, "web")):
            shutil.copy(os.path.join(BRAND, "web", n), os.path.join(OUT, n))
        shutil.copy(os.path.join(BRAND, "png", "rmm-logo.png"), os.path.join(OUT, "rmm-logo.png"))
        for n in os.listdir(os.path.join(SRC, "static")):
            shutil.copy(os.path.join(SRC, "static", n), os.path.join(OUT, n))
    # blog
    POSTS[:] = load_posts()
    for p in POSTS:
        src_dir = os.path.join(IMG_DIR, p["slug"])
        if os.path.isdir(src_dir):
            shutil.copytree(src_dir, os.path.join(OUT, "images", "blog", p["slug"]), dirs_exist_ok=True)
        if MODE == "site":
            os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)
            open(os.path.join(OUT, "blog", p["slug"] + ".html"), "w").write(post_page(p, POSTS))
        else:
            open(os.path.join(OUT, f"blog-{p['slug']}.html"), "w").write(post_page(p, POSTS))
    if MODE == "site":
        open(os.path.join(OUT, "rss.xml"), "w").write(rss(POSTS))
    for k in PAGES:
        if MODE == "site":
            fn = "index.html" if k == "home" else ("blog/index.html" if k == "blog" else PAGES[k][0] + ".html")
            os.makedirs(os.path.dirname(os.path.join(OUT, fn)) or OUT, exist_ok=True)
            open(os.path.join(OUT, fn), "w").write(render(k))
        else:
            open(os.path.join(OUT, "home.html" if k == "home" else PAGES[k][0] + ".html"), "w").write(render(k))
            if k == "home":
                open(os.path.join(OUT, "main.html"), "w").write(render(k, True))
    open(os.path.join(OUT, "thanks.html"), "w").write(thanks())
    if MODE == "site":
        open(os.path.join(OUT, "llms.txt"), "w").write(llms())
        open(os.path.join(OUT, "sitemap.xml"), "w").write(sitemap())
        open(os.path.join(OUT, "robots.txt"), "w").write(robots())
    print("built", MODE, "->", OUT, "| posts live:", [p["slug"] for p in POSTS], "| build date:", TODAY)

if __name__ == "__main__":
    main()
