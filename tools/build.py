#!/usr/bin/env python3
"""Builds the static site into the repo root. Run: python3 tools/build.py"""
import json, os, html
from content import SITE, SERVICES, PICKS, HOW, FOUR, HOME_FAQS, AREAS, JOBS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = SITE["domain"]
PH, TEL = SITE["phone"], "tel:" + SITE["phone_intl"]
EMAIL_WBR = SITE["email"].replace("@", "<wbr>@")
VER = "1"

def esc(s): return html.escape(s, quote=True)
def strip(s):
    import re
    return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")

# ---------- icons ----------
ICONS = {
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "check": '<path d="M20 6 9 17l-5-5"/>',
 "cal": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18"/>',
 "doc": '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"/><path d="M14 3v6h6M8 13h8M8 17h5"/>',
 "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
 "pin": '<path d="M12 22s7-6.1 7-12a7 7 0 0 0-14 0c0 5.9 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/>',
 "fb": '<path d="M15 3h-2.5A4.5 4.5 0 0 0 8 7.5V10H6v4h2v7h4v-7h3l1-4h-4V7.5a.5.5 0 0 1 .5-.5H15z"/>',
 "plus": '<path d="M12 5v14M5 12h14"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
 "close": '<path d="M6 6l12 12M18 6 6 18"/>',
 "chev": '<path d="m6 9 6 6 6-6"/>',
 "camera": '<path d="M4 8h3l2-3h6l2 3h3a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13.5" r="3.5"/>',
 "shield": '<path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/>',
 "home": '<path d="M3 11 12 4l9 7"/><path d="M5 10v10h14V10"/>',
 "tag": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.5"/>',
 "drag": '<path d="m9 7-5 5 5 5M15 7l5 5-5 5"/>',
}
def ic(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

# ---------- common fragments ----------
def btn_quote(label="Get a free quote", job="", cls="btn btn-primary"):
    dj = f' data-job="{job}"' if job else ""
    return f'<a href="/contact/#quote" class="{cls}" data-open="quote"{dj}>{label} {ic("arrow")}</a>'

def btn_callback(cls="btn btn-ghost", label="Request a callback"):
    return f'<a href="/contact/#callback" class="{cls}" data-open="callback">{ic("phone")} {label}</a>'

def call_line(light=False):
    return f'<p class="call-line">Or call Ali on <a href="{TEL}">{PH}</a></p>'

def eyebrow(t): return f'<p class="eyebrow">{t}</p>'

def crumbs(items):
    lis = "".join(f'<li><a href="{u}">{n}</a></li>' if u else f'<li aria-current="page">{n}</li>' for n, u in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'

def img(src, alt, w=800, h=533, cls="", eager=False, sizes=None):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{src}" alt="{esc(alt)}" width="{w}" height="{h}" {load}{c}>'

def header(active):
    svc_links = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]}</a></li>' for s in SERVICES)
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    svc_cur = ' aria-current="page"' if active == "services" else ""
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header" id="top">
  <div class="wrap hdr">
    <a class="brand" href="/" aria-label="Elite Chippy &amp; Maintenance home"><img src="/img/logo.webp" alt="Elite Chippy &amp; Maintenance" width="160" height="65"></a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul class="nav-list">
        <li>{a("/", "Home", "home")}</li>
        <li class="has-sub">
          <a href="/services/"{svc_cur}>Services</a>
          <button class="sub-toggle" aria-expanded="false" aria-controls="sub-services" aria-label="Show services">{ic("chev")}</button>
          <ul class="sub" id="sub-services">{svc_links}<li class="sub-all"><a href="/services/">All services {ic("arrow")}</a></li></ul>
        </li>
        <li>{a("/about/", "About", "about")}</li>
        <li>{a("/service-areas/", "Service Areas", "areas")}</li>
        <li>{a("/contact/", "Contact", "contact")}</li>
      </ul>
      <div class="nav-mobile-cta">{btn_quote()} <a class="btn btn-ghost" href="{TEL}">{ic("phone")} Call {PH}</a></div>
    </nav>
    <div class="hdr-cta">
      <a class="hdr-phone" href="{TEL}">{ic("phone")}<span>{PH}</span></a>
      <a href="/contact/#quote" class="btn btn-primary btn-sm" data-open="quote">Free quote</a>
      <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Open menu">{ic("menu", "i i-open")}{ic("close", "i i-close")}</button>
    </div>
  </div>
</header>'''

def footer():
    svc = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]}</a></li>' for s in SERVICES)
    return f'''<footer class="site-footer">
  <div class="wrap foot">
    <div class="foot-brand">
      <img src="/img/logo.webp" alt="Elite Chippy &amp; Maintenance" width="200" height="81" loading="lazy">
      <p>Quality carpentry, repairs and property maintenance across Melbourne. Residential and commercial.</p>
      <a class="social" href="{SITE["facebook"]}" target="_blank" rel="noopener">{ic("fb")} Elite Chippy &amp; Maintenance on Facebook</a>
    </div>
    <div><h2 class="foot-h">Services</h2><ul>{svc}</ul></div>
    <div><h2 class="foot-h">Elite Chippy</h2><ul>
      <li><a href="/services/">All services</a></li><li><a href="/#before-after">Before and after</a></li>
      <li><a href="/service-areas/">Service areas</a></li><li><a href="/about/">About Ali</a></li>
      <li><a href="/contact/">Contact</a></li><li><a href="/contact/#book">Book a time</a></li></ul></div>
    <div><h2 class="foot-h">Talk to Ali</h2><ul class="foot-contact">
      <li><a href="{TEL}">{ic("phone")} {PH}</a></li>
      <li><a href="mailto:{SITE["email"]}">{ic("mail")} <span>{EMAIL_WBR}</span></a></li>
      <li><span>{ic("pin")} {SITE["area"]}</span></li></ul>
      {btn_quote("Get a free quote")}
      <p><a class="link" href="/contact/#callback" data-open="callback">Ask Ali to call you back</a></p>
    </div>
  </div>
  <div class="wrap foot-base"><p>&copy; <span data-year>2026</span> Elite Chippy &amp; Maintenance</p><p>Carpentry and maintenance, Melbourne</p></div>
</footer>
<div class="mobile-bar" aria-label="Quick contact">
  <a href="{TEL}" class="mb-call">{ic("phone")} Call Ali</a>
  <a href="/contact/#quote" class="mb-quote" data-open="quote">Free quote {ic("arrow")}</a>
</div>'''

def cta_final():
    return f'''<section class="cta-final">
  <div class="wrap center">
    {eyebrow("Free quotes across Melbourne")}
    <h2 class="h-xl">Get a free quote from Ali</h2>
    <p class="lead">Send the job with a few photos, or leave your number and Ali will call you back.</p>
    <div class="btns center">{btn_quote()}{btn_callback("btn btn-ghost-light")}<a class="btn btn-ghost-light" href="/contact/#book">{ic("cal")} Book a time</a></div>
    <p class="call-big">Or call Ali on <a href="{TEL}">{PH}</a></p>
  </div>
</section>'''

def box(title, text, light=False):
    return f'''<div class="box{' box-light' if light else ''}">
  <div><h3 class="h-sm">{title}</h3><p>{text}</p>{call_line()}</div>
  <div class="btns">{btn_quote()}{btn_callback()}</div>
</div>'''

def how_it_works(tone="dark"):
    steps = "".join(f'<li class="step"><span class="step-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(HOW, 1))
    return f'''<section class="sec sec-{tone} how" aria-labelledby="how-h">
  <div class="wrap">
    {eyebrow("How it works")}
    <h2 class="h-lg" id="how-h">Measure twice, cut once</h2>
    <div class="ruler" aria-hidden="true"><div class="ruler-fill"></div></div>
    <ol class="steps">{steps}</ol>
  </div>
</section>'''

def faq_block(title, items, eb="Questions", side_text=None, tone="beige", idp="faq"):
    qs = ""
    for i, (q, a) in enumerate(items):
        qs += f'''<div class="faq-item">
  <h3><button class="faq-q" aria-expanded="false" aria-controls="{idp}-{i}" id="{idp}-q{i}">{q}<span class="faq-ic">{ic("plus")}</span></button></h3>
  <div class="faq-a" id="{idp}-{i}" role="region" aria-labelledby="{idp}-q{i}" hidden><p>{a}</p></div>
</div>'''
    st = f'<p>{side_text}</p>' if side_text else ""
    return f'''<section class="sec sec-{tone}" aria-labelledby="{idp}-h">
  <div class="wrap faq">
    <div class="faq-side">
      {eyebrow(eb)}
      <h2 class="h-lg" id="{idp}-h">{title}</h2>{st}
      <div class="btns col">{btn_callback("btn btn-dark", "Ask Ali on a callback")}{btn_quote(cls="btn btn-outline")}</div>
    </div>
    <div class="faq-list">{qs}</div>
  </div>
</section>'''

def faq_schema(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip(q),
            "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}

def service_cards(numbered=True):
    out = ""
    for i, s in enumerate(SERVICES, 1):
        out += f'''<li><a class="svc-card" href="/{s["slug"]}/">
  {img(s["card"], s["name"] + " in Melbourne", 800, 533)}
  <span class="svc-num">0{i}</span>
  <span class="svc-body"><span class="svc-name">{s["name"]}</span><span class="svc-short">{s["short"]}</span></span>
  <span class="svc-go">{ic("arrow")}</span>
</a></li>'''
    return f'<ul class="svc-grid">{out}</ul>'

def more_services(exclude):
    out = "".join(f'<li><a class="mini-card" href="/{s["slug"]}/">{img(s["card"], "", 120, 80)}<span>{s["name"]}</span>{ic("arrow")}</a></li>'
                  for s in SERVICES if s["slug"] != exclude)
    return f'<ul class="mini-grid">{out}</ul>'

def before_after():
    cards = ""
    for j in JOBS:
        b, a = j["before"], j["after"]
        cards += f'''<figure class="ba-card">
  <div class="ba" style="--pos:50%">
    <img class="ba-after" src="{a[0]}" alt="{esc(a[1])}" width="{j["w"]}" height="{j["h"]}" loading="lazy" decoding="async">
    <div class="ba-before-wrap"><img class="ba-before" src="{b[0]}" alt="{esc(b[1])}" width="{j["w"]}" height="{j["h"]}" loading="lazy" decoding="async"></div>
    <span class="ba-tag ba-tag-b">Before</span><span class="ba-tag ba-tag-a">After</span>
    <span class="ba-line" aria-hidden="true"><span class="ba-knob">{ic("drag")}</span></span>
    <input class="ba-range" type="range" min="0" max="100" value="50" aria-label="Compare before and after: {esc(j["title"])}">
  </div>
  <figcaption><h3 class="h-sm">{j["title"]}</h3><p>{j["text"]}</p>{btn_quote("Quote a job like this", j["key"], "link-arrow")}</figcaption>
</figure>'''
    return f'''<section class="sec sec-light" id="before-after" aria-labelledby="ba-h">
  <div class="wrap">
    <div class="sec-head">
      <div>{eyebrow("From Ali's own photos")}<h2 class="h-lg" id="ba-h">Before and after</h2></div>
      <p>Two jobs from the Elite Chippy &amp; Maintenance Facebook page. Drag the handle to compare.</p>
    </div>
    <div class="ba-grid">{cards}</div>
    {box("Got something that needs fixing?", "Send a photo of it. Ali will tell you what it needs and what it will cost.", True)}
  </div>
</section>'''

def quote_form(fid, preset=""):
    picks = "".join(f'<label class="pick"><input type="radio" name="job" value="{k}" required{" checked" if k == preset else ""}><span class="pick-n">{("0" + str(i)) if k != "other" else "+"}</span><span class="pick-l">{l if k != "other" else "Something else? Describe the job"}</span>{ic("arrow")}</label>'
                    for i, (k, l) in enumerate(PICKS, 1))
    return f'''<form class="qf" id="{fid}" data-form="quote" novalidate enctype="multipart/form-data">
  <input type="hidden" name="form_type" value="Quote request">
  <div class="hp" aria-hidden="true"><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
  <ol class="qf-progress" aria-hidden="true"><li class="on">Job</li><li>Details</li><li>Photos</li><li>You</li></ol>
  <fieldset class="qf-step" data-step="1">
    <legend class="qf-legend">What is the job?</legend>
    <div class="picks">{picks}</div>
  </fieldset>
  <fieldset class="qf-step" data-step="2" hidden>
    <legend class="qf-legend">A few quick questions</legend>
    <div class="qf-questions" data-questions></div>
    <label class="fld"><span>Describe the job <em>(sizes, materials, anything Ali should know)</em></span><textarea name="description" rows="4" required></textarea></label>
    <div class="qf-nav"><button type="button" class="btn btn-outline" data-back>Back</button><button type="button" class="btn btn-primary" data-next>Next {ic("arrow")}</button></div>
  </fieldset>
  <fieldset class="qf-step" data-step="3" hidden>
    <legend class="qf-legend">Add up to 5 photos</legend>
    <p class="qf-help">Photos help Ali quote accurately. They are optional.</p>
    <label class="drop">{ic("camera")}<span><strong>Choose photos</strong> or drag them here</span><span class="small">JPG, PNG or HEIC. Up to 5.</span><input type="file" name="photos_input" accept="image/*" multiple data-photos></label>
    <ul class="thumbs" data-thumbs></ul>
    <div class="qf-nav"><button type="button" class="btn btn-outline" data-back>Back</button><button type="button" class="btn btn-primary" data-next>Next {ic("arrow")}</button></div>
  </fieldset>
  <fieldset class="qf-step" data-step="4" hidden>
    <legend class="qf-legend">Where should Ali send the quote?</legend>
    <div class="row2">
      <label class="fld"><span>Name</span><input name="name" autocomplete="name" required></label>
      <label class="fld"><span>Mobile</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" required pattern="[0-9 +()]{{8,}}"></label>
      <label class="fld"><span>Email <em>(optional)</em></span><input name="email" type="email" autocomplete="email"></label>
      <label class="fld"><span>Suburb</span><input name="suburb" autocomplete="address-level2" required></label>
    </div>
    <fieldset class="chips-fld"><legend>When do you need it done?</legend><div class="chips">
      <label class="chip"><input type="radio" name="timing" value="As soon as possible"><span>As soon as possible</span></label>
      <label class="chip"><input type="radio" name="timing" value="In the next month"><span>In the next month</span></label>
      <label class="chip"><input type="radio" name="timing" value="Flexible" checked><span>I'm flexible</span></label></div></fieldset>
    <div class="qf-nav"><button type="button" class="btn btn-outline" data-back>Back</button><button type="submit" class="btn btn-primary">Send to Ali {ic("arrow")}</button></div>
    <p class="qf-small">Your details only go to Ali. The quote is free.</p>
  </fieldset>
  <div class="form-msg" role="status" aria-live="polite"></div>
</form>'''

def quote_section(title="What is the job?", sid="quote"):
    return f'''<section class="sec sec-dark" id="{sid}" aria-labelledby="{sid}-h">
  <div class="wrap quote-wrap">
    <div class="quote-intro">
      {eyebrow("Free quote · Step 01 starts here")}
      <h2 class="h-lg" id="{sid}-h">{title}</h2>
      <p>Pick one, answer a few quick questions and add a photo or two. It goes straight to Ali, and the quote is free.</p>
      <p class="muted">Rather talk it through? <a class="link" href="/contact/#callback" data-open="callback">Request a callback</a></p>
      <ul class="ticks">{"".join(f"<li>{ic('check')}{t}</li>" for t in ["Free, no-obligation quote", "Up to 5 photos", "Goes straight to Ali"])}</ul>
    </div>
    <div class="card-form">{quote_form(sid + "-form")}</div>
  </div>
</section>'''

def callback_form(fid):
    return f'''<form class="cbf" id="{fid}" data-form="callback" novalidate>
  <input type="hidden" name="form_type" value="Callback request">
  <div class="hp" aria-hidden="true"><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
  <label class="fld"><span>Name</span><input name="name" autocomplete="name" required></label>
  <label class="fld"><span>Mobile</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" required pattern="[0-9 +()]{{8,}}"></label>
  <fieldset class="chips-fld"><legend>Best time to call</legend><div class="chips">
    <label class="chip"><input type="radio" name="best_time" value="Morning" checked><span>Morning</span></label>
    <label class="chip"><input type="radio" name="best_time" value="Middle of the day"><span>Middle of the day</span></label>
    <label class="chip"><input type="radio" name="best_time" value="Afternoon"><span>Afternoon</span></label></div></fieldset>
  <label class="fld"><span>What's it about? <em>(optional)</em></span><textarea name="message" rows="3"></textarea></label>
  <button type="submit" class="btn btn-primary btn-block">{ic("phone")} Ask Ali to call me</button>
  <div class="form-msg" role="status" aria-live="polite"></div>
</form>'''

def modals():
    return f'''<dialog class="modal" id="modal-quote" aria-labelledby="mq-h">
  <div class="modal-in">
    <button class="modal-x" data-close aria-label="Close">{ic("close")}</button>
    {eyebrow("Free quote")}<h2 class="h-md" id="mq-h">Tell Ali about the job</h2>
    <p class="muted">A few quick questions and a photo or two. It goes straight to Ali.</p>
    {quote_form("modal-quote-form")}
  </div>
</dialog>
<dialog class="modal modal-sm" id="modal-callback" aria-labelledby="mc-h">
  <div class="modal-in">
    <button class="modal-x" data-close aria-label="Close">{ic("close")}</button>
    {eyebrow("Callback")}<h2 class="h-md" id="mc-h">Request a callback</h2>
    <p class="muted">Leave your name and number and Ali will call you back.</p>
    {callback_form("modal-callback-form")}
  </div>
</dialog>'''

def biz_schema():
    return {"@type": "GeneralContractor", "@id": D + "/#business", "name": SITE["name"], "url": D + "/",
            "logo": D + "/img/logo.png", "image": D + "/img/deck-shadesail.webp",
            "telephone": SITE["phone_intl"], "email": SITE["email"], "founder": {"@type": "Person", "name": "Ali", "jobTitle": "Qualified carpenter"},
            "address": {"@type": "PostalAddress", "addressLocality": "Melbourne", "addressRegion": "VIC", "addressCountry": "AU"},
            "areaServed": {"@type": "City", "name": "Melbourne"}, "sameAs": [SITE["facebook"]],
            "description": "Qualified carpenter for decks, pergolas, doors and frames, fit-outs, repairs and maintenance across Melbourne. Residential and commercial.",
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Carpentry services", "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f'{D}/{s["slug"]}/'}} for s in SERVICES]}}

def crumb_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": D + (u or path)} for i, (n, u, path) in enumerate(items, 1)]}

def page(path, title, meta, active, body, schema=(), og_img="/img/deck-shadesail.webp", body_cls=""):
    graph = [biz_schema()] + list(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    url = D + path
    depth = len([x for x in path.split("/") if x and not x.endswith(".html")])
    pre = "../" * depth
    doc = f'''<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(meta)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Elite Chippy &amp; Maintenance">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(meta)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D}{og_img}">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1c1a18">
<meta name="geo.region" content="AU-VIC"><meta name="geo.placename" content="Melbourne">
<link rel="icon" href="/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/inter-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/css/site.css?v={VER}">
<script type="application/ld+json">{ld}</script>
</head>
<body class="{body_cls}" data-endpoint="/api/send.php">
{header(active)}
<main id="main">
{body}
</main>
{footer()}
{modals()}
<script src="/assets/js/site.js?v={VER}" defer></script>
</body>
</html>
'''
    return relativise(doc, pre, path == "/404.html")

def relativise(doc, pre, is404=False):
    """Make site links relative so it works at a domain root or in a subfolder (GitHub Pages)."""
    import re
    if is404:
        # 404 is served at any depth: work out the site root at runtime
        base = ('<script>(function(){var h=location.hostname,s=location.pathname.split("/")[1];'
                'document.write(\'<base href="\'+(/github\\.io$/.test(h)&&s?"/"+s+"/":"/")+\'">\')})()</script>')
        doc = doc.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n" + base, 1)
        return re.sub(r'((?:href|src|data-endpoint)=")/(?!/)', r'\1', doc).replace('href=""', 'href="./"')
    doc = re.sub(r'((?:href|src|data-endpoint)=")/(?!/)', lambda m: m.group(1) + pre, doc)
    return doc.replace('href=""', 'href="./"').replace('href="#', 'href="#')

def hero_inner(eb, h1, intro, crumb_items, image=None, extra=""):
    media = ""
    if image:
        media = f'<div class="hero-media">{img(image[0], image[1], 1600, 1067, eager=True)}</div>'
    return f'''<section class="hero-inner{' has-media' if image else ''}">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(crumb_items)}
      {eyebrow(eb)}
      <h1 class="h-xl">{h1}</h1>
      <p class="lead">{intro}</p>
      <div class="btns">{btn_quote()}{btn_callback("btn btn-ghost-light")}</div>
      {call_line()}{extra}
    </div>
    {media}
  </div>
</section>'''

# ---------- pages ----------
def build_home():
    trust = "".join(f'<li>{ic(i)}<div><strong>{t}</strong><span>{d}</span></div></li>' for i, t, d in [
        ("shield", "Qualified carpenter", "Framing, fixing and finishing done properly"),
        ("home", "Residential and commercial", "Homes, rentals, shops and offices"),
        ("tag", "Free quotes", "Send a few photos and get a price"),
        ("pin", "Across Melbourne", "Inner, north, east, south-east, bayside, west")])
    four = "".join(f'<li>{ic("check")}<div><strong>{t}</strong><span>{d}</span></div></li>' for t, d in FOUR)
    gallery = [("/img/jobs/entry-wall-after.webp", "New wall, frame and door by Ali", 552, 766, "Ali's job"),
               ("/img/deck-shadesail-800.webp", "Timber deck", 800, 532, ""),
               ("/img/fitout-joinery-800.webp", "Built-in joinery", 800, 1000, ""),
               ("/img/jobs/skirting-repair-after.webp", "Skirting repair by Ali", 724, 728, "Ali's job"),
               ("/img/pergola-beams-800.webp", "Pergola beams", 800, 546, ""),
               ("/img/door-install-800.webp", "Door installation", 800, 533, "")]
    gal = "".join(f'<figure class="g-item">{img(s, a, w, h)}{f"<span class=tag>{t}</span>" if t else ""}</figure>' for s, a, w, h, t in gallery)
    body = f'''<section class="hero">
  {img("/img/deck-shadesail.webp", "Timber deck built beside a weatherboard home", 1600, 1065, "hero-bg", eager=True)}
  <div class="wrap hero-content">
    {eyebrow("Qualified carpenter in Melbourne")}
    <h1 class="h-hero"><span class="sr-only">Qualified carpenter in Melbourne. </span>Built right.<br><span class="accent">Fixed properly.</span></h1>
    <p class="lead">Decks, pergolas, doors and frames, interior fit-outs, repairs and maintenance for homes and businesses across Melbourne. Quotes are free.</p>
    <div class="btns">{btn_quote()}{btn_callback("btn btn-ghost-light")}</div>
    {call_line()}
  </div>
</section>
<section class="trust" aria-label="Why Elite Chippy"><div class="wrap"><ul class="trust-list">{trust}</ul></div></section>

<section class="sec sec-light" id="services" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="sec-head">
      <div>{eyebrow("Residential and commercial carpentry, Melbourne")}<h2 class="h-lg" id="svc-h">Carpentry and maintenance, start to finish</h2></div>
      <p>For homes, rentals, shops and offices across Melbourne. Pick a service to see what is involved, or send the lot through for a free quote.</p>
    </div>
    {service_cards()}
    {box("Not sure which one it is?", "Describe the job and add a photo. Ali will work out what it needs and quote it.", True)}
  </div>
</section>

{before_after()}

<section class="sec sec-beige" aria-labelledby="about-h">
  <div class="wrap split">
    <div class="split-media">{img("/img/pencil-mark.webp", "Marking a cut line on a timber board with a pencil", 1600, 1067)}</div>
    <div>
      {eyebrow("About Elite Chippy &amp; Maintenance")}
      <h2 class="h-lg" id="about-h">Ali, qualified carpenter in Melbourne</h2>
      <p class="lead-dark">Elite Chippy &amp; Maintenance is Ali: quality carpentry, repairs and property maintenance across Melbourne, for homes and businesses.</p>
      <ul class="four">{four}</ul>
      <div class="btns"><a class="btn btn-dark" href="/about/">More about Ali {ic("arrow")}</a>{btn_quote(cls="btn btn-outline")}</div>
    </div>
  </div>
</section>

{how_it_works()}

<section class="sec sec-light" aria-labelledby="work-h">
  <div class="wrap">
    <div class="sec-head">
      <div>{eyebrow("Workmanship")}<h2 class="h-lg" id="work-h">The kind of work Ali does</h2></div>
      <p>Decks, pergolas, doors, fit-outs and repairs. Ali's own job photos are marked; the rest are for illustration and will be swapped for more of Ali's work as it comes in.</p>
    </div>
    <div class="gallery">{gal}</div>
    <p class="center"><a class="btn btn-outline" href="{SITE["facebook"]}" target="_blank" rel="noopener">{ic("fb")} See more on Facebook</a></p>
  </div>
</section>

{quote_section("What is the job?")}
{faq_block("Good to know", HOME_FAQS, "Questions", "Anything else, ask Ali directly.", "beige", "home-faq")}
{cta_final()}'''
    return page("/", "Carpenter Melbourne | Elite Chippy & Maintenance",
                "Qualified carpenter for decks, pergolas, doors and frames, fit-outs, repairs and maintenance across Melbourne. Residential and commercial. Get a free quote from Ali.",
                "home", body, [faq_schema(HOME_FAQS), {"@type": "WebSite", "name": SITE["name"], "url": D + "/"}], body_cls="is-home")

def build_services():
    body = f'''{hero_inner("Residential and commercial", "Carpentry services across Melbourne",
        "Everything from a sticking door to a new deck and pergola, done by a qualified carpenter. Pick a service to see what is involved, or send the job for a free quote.",
        [("Home", "/"), ("Services", None)], ("/img/deck-verandah.webp", "Covered timber deck and verandah"))}
<section class="sec sec-light" aria-label="Services">
  <div class="wrap">{service_cards()}
  {box("Got a few jobs at once?", "Put them all in one request. Ali will quote the lot together.", True)}</div>
</section>
{how_it_works()}
{quote_section("What do you need a quote for?")}
{cta_final()}'''
    return page("/services/", "Carpentry services Melbourne | Elite Chippy & Maintenance",
                "Decks, pergolas, doors and frames, interior fit-outs, repairs, maintenance, handyman and commercial carpentry across Melbourne. Get a free quote from Ali.",
                "services", body, [crumb_schema([("Home", "/", ""), ("Services", "/services/", "")])])

def build_service(s):
    path = f'/{s["slug"]}/'
    gal = "".join(f'<figure>{img(a, b)}</figure>' for a, b in s["gallery"])
    inc = "".join(f'<li>{ic("check")}{t}</li>' for t in s["included"])
    paras = "".join(f"<p>{p}</p>" for p in s["paras"])
    benefits = "".join(f'<li><span class="b-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    body = f'''{hero_inner(s["eyebrow"], s["h1"], s["intro"], [("Home", "/"), ("Services", "/services/"), (s["name"], None)], s["hero"])}
<section class="sec sec-dark pt0" aria-label="Photos">
  <div class="wrap"><div class="gal3">{gal}</div><p class="note">Photos are for illustration. Ali's own job photos will replace them.</p></div>
</section>
<section class="sec sec-light" aria-labelledby="inc-h">
  <div class="wrap inc">
    <div>
      {eyebrow("What is included")}
      <h2 class="h-lg" id="inc-h">{s["h2"]}</h2>
      <ul class="inc-list">{inc}</ul>
      <div class="prose">{paras}</div>
      {btn_quote("Get a free quote for this job", s["key"])}
    </div>
    <aside class="side-card" aria-label="Free quote">
      {eyebrow("Free quote")}
      <h2 class="h-md">Tell Ali about the job</h2>
      <p>A few quick questions and a photo or two. It goes straight to Ali.</p>
      <div class="btns col">{btn_quote(job=s["key"], cls="btn btn-primary btn-block")}{btn_callback("btn btn-outline btn-block")}</div>
      <a class="side-link" href="/contact/#book">{ic("cal")} Book a time instead</a>
      <a class="side-phone" href="{TEL}">{PH}</a>
    </aside>
  </div>
</section>
<section class="sec sec-dark" aria-labelledby="ben-h">
  <div class="wrap">
    {eyebrow("Why Ali")}
    <h2 class="h-lg" id="ben-h">Four things that do not change</h2>
    <ol class="benefits">{benefits}</ol>
  </div>
</section>
{faq_block(s["faq_title"], s["faqs"], "Questions", None, "beige", "svc-faq")}
<section class="sec sec-light" aria-labelledby="more-h">
  <div class="wrap">
    {eyebrow("Also from Elite Chippy")}
    <h2 class="h-lg" id="more-h">More carpentry services</h2>
    {more_services(s["slug"])}
    {box("Ready to get it quoted?", "Send the details now, or ask Ali to call you back.", True)}
  </div>
</section>
{cta_final()}'''
    svc_schema = {"@type": "Service", "name": s["name"], "serviceType": s["name"], "url": D + path,
                  "description": s["meta"], "provider": {"@id": D + "/#business"}, "areaServed": {"@type": "City", "name": "Melbourne"}}
    return page(path, s["title"], s["meta"], "services", body,
                [svc_schema, faq_schema(s["faqs"]), crumb_schema([("Home", "/", ""), ("Services", "/services/", ""), (s["name"], path, "")])],
                og_img=s["hero"][0])

def build_about():
    four = "".join(f'<li><span class="b-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    links = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]} {ic("arrow")}</a></li>' for s in SERVICES)
    body = f'''{hero_inner("About Elite Chippy &amp; Maintenance", "Ali, qualified carpenter in Melbourne",
        "Elite Chippy &amp; Maintenance is Ali: quality carpentry, repairs and property maintenance across Melbourne, for homes and businesses.",
        [("Home", "/"), ("About Ali", None)], ("/img/pencil-mark.webp", "Marking a cut line on a timber board with a pencil"))}
<section class="sec sec-light" aria-labelledby="four-h">
  <div class="wrap">
    {eyebrow("What you can count on")}
    <h2 class="h-lg" id="four-h">Four things that do not change</h2>
    <ol class="benefits light">{four}</ol>
    {box("Talk to Ali about your job.", "Send it through for a free quote, or ask for a callback.", True)}
  </div>
</section>
{how_it_works()}
<section class="sec sec-beige" aria-labelledby="does-h">
  <div class="wrap split">
    <div>
      {eyebrow("What Ali does")}
      <h2 class="h-lg" id="does-h">Carpentry, repairs and maintenance</h2>
      <p class="lead-dark">Residential and commercial work across Melbourne.</p>
      <a class="btn btn-dark" href="{SITE["facebook"]}" target="_blank" rel="noopener">{ic("fb")} Follow on Facebook</a>
    </div>
    <ul class="link-list">{links}</ul>
  </div>
</section>
{cta_final()}'''
    return page("/about/", "About Ali, qualified carpenter Melbourne | Elite Chippy",
                "Elite Chippy & Maintenance is Ali, a qualified carpenter doing carpentry, repairs and property maintenance across Melbourne for homes and businesses.",
                "about", body, [crumb_schema([("Home", "/", ""), ("About Ali", "/about/", "")])], og_img="/img/pencil-mark.webp")

def build_contact():
    short = ["Deck", "Pergola", "Doors or frames", "Interior fit-out", "Repairs or installs", "General maintenance", "Handyman jobs", "Commercial work", "Something else"]
    jobs = "".join(f'<label class="chip"><input type="radio" name="job" value="{l}" required><span>{l}</span></label>' for l in short)
    ways = [("doc", "Free quote", "Answer a few quick questions and add photos. It goes straight to Ali.", btn_quote("Get a free quote", cls="btn btn-primary")),
            ("phone", "Callback", "Leave your name and number and Ali will call you back.", btn_callback("btn btn-primary", "Request a callback")),
            ("cal", "Book a time", "Pick a day and a time of day that suit you. Ali will confirm it.", f'<a class="btn btn-primary" href="#book">Book a time {ic("arrow")}</a>')]
    wcards = "".join(f'<li class="way">{ic(i)}<h2 class="h-md">{t}</h2><p>{d}</p>{b}</li>' for i, t, d, b in ways)
    details = [("phone", "Call or text", f'<a href="{TEL}">{PH}</a>'), ("mail", "Email", f'<a href="mailto:{SITE["email"]}">{EMAIL_WBR}</a>'),
               ("pin", "Service area", SITE["area"]), ("fb", "Facebook", f'<a href="{SITE["facebook"]}" target="_blank" rel="noopener">Elite Chippy &amp; Maintenance</a>')]
    dcards = "".join(f'<li>{ic(i)}<div><span class="dl">{l}</span><strong>{v}</strong></div></li>' for i, l, v in details)
    body = f'''{hero_inner("Contact", "Get a free quote, book a time or ask for a callback",
        "Three ways to get the job started. Pick whichever suits you.", [("Home", "/"), ("Contact", None)])}
<section class="sec sec-dark pt0" aria-label="Ways to contact Ali">
  <div class="wrap"><ul class="ways">{wcards}</ul><ul class="details">{dcards}</ul></div>
</section>
<section class="sec sec-light" id="book" aria-labelledby="book-h">
  <div class="wrap quote-wrap">
    <div class="quote-intro">
      {eyebrow("Book a time")}
      <h2 class="h-lg" id="book-h">Pick a day that suits</h2>
      <p>Choose the job, a day and a time of day. Ali will confirm the time with you.</p>
      <p class="muted">Rather send the details first? <a class="link" href="#quote">Get a free quote</a> or <a class="link" href="#callback" data-open="callback">request a callback</a>.</p>
    </div>
    <form class="bkf card-form light" id="book-form" data-form="booking" novalidate>
      <input type="hidden" name="form_type" value="Booking request">
      <div class="hp" aria-hidden="true"><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
      <fieldset class="bk-step"><legend><span class="num">1</span> What is the job?</legend><div class="chips">{jobs}</div></fieldset>
      <fieldset class="bk-step"><legend><span class="num">2</span> Pick a day</legend><div class="days" data-days></div></fieldset>
      <fieldset class="bk-step"><legend><span class="num">3</span> What time of day suits?</legend><div class="tods">
        <label class="tod"><input type="radio" name="time_of_day" value="Morning (7am to 11am)" required><span><strong>Morning</strong>7am to 11am</span></label>
        <label class="tod"><input type="radio" name="time_of_day" value="Middle of the day (11am to 2pm)"><span><strong>Middle of the day</strong>11am to 2pm</span></label>
        <label class="tod"><input type="radio" name="time_of_day" value="Afternoon (2pm to 5pm)"><span><strong>Afternoon</strong>2pm to 5pm</span></label></div></fieldset>
      <fieldset class="bk-step"><legend><span class="num">4</span> Your details</legend><div class="row2">
        <label class="fld"><span>Name</span><input name="name" autocomplete="name" required></label>
        <label class="fld"><span>Mobile</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" required pattern="[0-9 +()]{{8,}}"></label>
        <label class="fld"><span>Suburb</span><input name="suburb" autocomplete="address-level2" required></label>
        <label class="fld"><span>Email <em>(optional)</em></span><input name="email" type="email" autocomplete="email"></label></div>
        <label class="fld"><span>Anything Ali should know? <em>(optional)</em></span><textarea name="message" rows="3"></textarea></label></fieldset>
      <button type="submit" class="btn btn-primary btn-block">{ic("cal")} Send booking request</button>
      <p class="qf-small">Ali will confirm the time with you. Prefer to talk? Call <a href="{TEL}">{PH}</a>.</p>
      <div class="form-msg" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>
{quote_section("What do you need a quote for?")}
<section class="sec sec-beige" id="callback" aria-labelledby="cb-h">
  <div class="wrap quote-wrap">
    <div class="quote-intro">{eyebrow("Callback")}<h2 class="h-lg" id="cb-h">Rather talk it through?</h2><p>Leave your name and number and Ali will call you back.</p>{call_line()}</div>
    <div class="card-form light">{callback_form("callback-form")}</div>
  </div>
</section>'''
    return page("/contact/", "Contact and free quotes | Elite Chippy & Maintenance Melbourne",
                "Get a free quote, book a time or request a callback from Ali, qualified carpenter across Melbourne. Call 0428 259 463 or email elitechippymaintenance@hotmail.com.",
                "contact", body, [crumb_schema([("Home", "/", ""), ("Contact", "/contact/", "")]), {"@type": "ContactPage", "url": D + "/contact/"}], body_cls="is-contact")

def build_areas():
    cards = "".join(f'''<li class="area">{ic("pin")}<h2 class="h-md">{n}</h2><p>{d}</p><p class="subs">Including {s} and surrounding suburbs.</p>
<div class="btns">{btn_quote(cls="btn btn-primary btn-sm")}{btn_callback("btn btn-outline btn-sm")}</div></li>''' for n, d, s in AREAS)
    links = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]} Melbourne {ic("arrow")}</a></li>' for s in SERVICES)
    body = f'''{hero_inner("Service areas", "Carpenter across Melbourne",
        "Ali works across Melbourne, residential and commercial. Not sure if your suburb is covered? Request a callback and ask.",
        [("Home", "/"), ("Service areas", None)], ("/img/tools-flatlay.webp", "Carpentry tools laid out ready for a job"))}
<section class="sec sec-light" aria-label="Areas">
  <div class="wrap"><ul class="areas">{cards}</ul>
  {box("Outside these areas?", "Ask anyway. Request a callback and Ali will let you know.", True)}</div>
</section>
<section class="sec sec-beige" aria-labelledby="sa-h">
  <div class="wrap split">
    <div>{eyebrow("Services across Melbourne")}<h2 class="h-lg" id="sa-h">What Ali does</h2>
    <p class="lead-dark">Carpentry, repairs and property maintenance for homes, rentals, shops and offices, wherever you are in Melbourne.</p></div>
    <ul class="link-list">{links}</ul>
  </div>
</section>
{cta_final()}'''
    return page("/service-areas/", "Carpenter across Melbourne | Elite Chippy & Maintenance",
                "Elite Chippy & Maintenance does carpentry, repairs and property maintenance across Melbourne, for homes and businesses. Get a free quote or request a callback.",
                "areas", body, [crumb_schema([("Home", "/", ""), ("Service areas", "/service-areas/", "")])])

def build_404():
    body = f'''{hero_inner("Page not found", "That page has moved or never existed",
        "Try one of the services below, or send the job straight to Ali for a free quote.", [("Home", "/"), ("Not found", None)])}
<section class="sec sec-light"><div class="wrap">{service_cards()}</div></section>'''
    return page("/404.html", "Page not found | Elite Chippy & Maintenance", "Page not found.", "", body).replace(
        '<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"')

def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(content)

def main():
    pages = {"index.html": build_home(), "services/index.html": build_services(), "about/index.html": build_about(),
             "contact/index.html": build_contact(), "service-areas/index.html": build_areas(), "404.html": build_404()}
    for s in SERVICES: pages[f'{s["slug"]}/index.html'] = build_service(s)
    for k, v in pages.items(): write(k, v)
    urls = ["/"] + ["/services/"] + [f'/{s["slug"]}/' for s in SERVICES] + ["/about/", "/contact/", "/service-areas/"]
    sm = "".join(f"<url><loc>{D}{u}</loc><changefreq>monthly</changefreq><priority>{'1.0' if u == '/' else '0.8'}</priority></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {D}/sitemap.xml\n")
    print("built", len(pages), "pages")

if __name__ == "__main__":
    main()
