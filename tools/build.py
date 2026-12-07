#!/usr/bin/env python3
"""Builds the static site into the repo root. Run: python3 tools/build.py
Copy lives in tools/content.py; layouts are below."""
import json, os, html, re
from content import SITE, SERVICES, PICKS, HOW, FOUR, HOME_FAQS, AREAS, JOBS, REVIEWS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = SITE["domain"]
PH, TEL = SITE["phone"], "tel:" + SITE["phone_intl"]
EMAIL_WBR = SITE["email"].replace("@", "<wbr>@")
VER = "64"

SMALL = set("a an the and but or nor for so yet at by in of on to as from with into via per vs".split())
def tc_text(t, state):
    """Title-case plain text. state[0] True = next word starts a title/sentence."""
    out = []
    for tok in re.split(r"(\s+)", t):
        if not tok or tok.isspace(): out.append(tok); continue
        core = tok.lstrip("\"'(“‘")
        lead = tok[:len(tok) - len(core)]
        if core and core[0].isalpha() and not core.startswith("&"):
            low = core.lower().rstrip(".,!?:;")
            if state[0] or low not in SMALL:
                core = "-".join(p[:1].upper() + p[1:] if p else p for p in core.split("-"))
        out.append(lead + core)
        state[0] = bool(re.search(r"[.!?:]$", tok))
    return "".join(out)

def title_case_html(inner):
    parts = re.split(r"(<[^>]+>)", inner)
    words = [i for i, x in enumerate(parts) if not x.startswith("<") and x.strip()]
    state = [True]
    for i in words: parts[i] = tc_text(parts[i], state)
    # last word always capitalised
    if words:
        j = words[-1]; m = re.search(r"([A-Za-z][\w'-]*)([^\w]*)$", parts[j].rstrip())
        if m: parts[j] = parts[j][:m.start(1)] + m.group(1)[:1].upper() + m.group(1)[1:] + parts[j][m.end(1):]
    return "".join(parts)

def title_case_headings(doc):
    def rep(m):
        if "faq-q" in m.group(2): return m.group(0)
        return m.group(1) + title_case_html(m.group(2)) + m.group(3)
    doc = re.sub(r"(<h[1-4][^>]*>)(.*?)(</h[1-4]>)", rep, doc, flags=re.S)
    doc = re.sub(r'(<legend[^>]*>)(.*?)(</legend>)', rep, doc, flags=re.S)
    doc = re.sub(r'(<(?:strong|span) class="(?:tb-t-h|wk-cap|tile-name)"[^>]*>)(.*?)(</(?:strong|span)>)', rep, doc, flags=re.S)
    doc = re.sub(r'(<button class="ba-tab"[^>]*>)(.*?)(</button>)', rep, doc, flags=re.S)
    return doc

def esc(s): return html.escape(s, quote=True)
def strip(s): return re.sub(r"<[^>]+>", "", s).replace("&amp;", "&")

ICONS = {
 "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "arrow-l": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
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
 "hand": '<path d="M9 11V5a2 2 0 0 1 4 0v5"/><path d="M13 10V9a2 2 0 0 1 4 0v2"/><path d="M17 11a2 2 0 0 1 4 0v3a8 8 0 0 1-8 8h-1a7 7 0 0 1-5.4-2.6L4 16a2 2 0 0 1 3-2.6l2 2"/>',
 "hammer": '<path d="m15 12-8.4 8.4a2.1 2.1 0 1 1-3-3L12 9"/><path d="m18 15 4-4"/><path d="m21.5 11.5-1.9-1.9A2 2 0 0 1 19 8.2V7l-2.3-1.1a6 6 0 0 0-2.2-.6L12 5l.9.9a4 4 0 0 1 1.1 3.5L14 9.4"/>',
 "ruler": '<path d="M3 17 17 3l4 4L7 21z"/><path d="m7 13 2 2M10 10l2 2M13 7l2 2"/>',
}
def ic(name, cls="i"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

def img(src, alt, w=800, h=533, cls="", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="{src}" alt="{esc(alt)}" width="{w}" height="{h}" {load}{c}>'

def btn_quote(label="Get Free Quote", job="", cls="btn btn-primary"):
    dj = f' data-job="{job}"' if job else ""
    return f'<a href="/contact/#quote" class="{cls}" data-open="quote"{dj}>{label} {ic("arrow")}</a>'

def btn_callback(cls="btn btn-line", label="Request a callback"):
    return f'<a href="/contact/#callback" class="{cls}" data-open="callback">{ic("phone")} {label}</a>'

def call_line():
    return f'<p class="call-line">Or call Ali on <a href="{TEL}">{PH}</a></p>'

def label(t, n=None):
    num = f'<span class="lbl-n">{n}</span>' if n else ""
    return f'<p class="lbl">{num}{t}</p>'

def crumbs(items):
    lis = "".join(f'<li><a href="{u}">{n}</a></li>' if u else f'<li aria-current="page">{n}</li>' for n, u in items)
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{lis}</ol></nav>'

def quote_form(fid, preset=""):
    picks = "".join(f'<label class="pick"><input type="radio" name="job" value="{k}" required{" checked" if k == preset else ""}><span class="pick-n">{("0" + str(i)) if k != "other" else "+"}</span><span class="pick-l">{l if k != "other" else "Something else? Describe the job"}</span>{ic("arrow")}</label>'
                    for i, (k, l) in enumerate(PICKS, 1))
    return f'''<form class="qf" id="{fid}" data-form="quote" novalidate enctype="multipart/form-data">
  <input type="hidden" name="form_type" value="Quote request">
  <div class="hp" aria-hidden="true"><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
  <ol class="qf-progress" aria-hidden="true"><li class="on">Job</li><li>Details</li><li>Photos</li><li>You</li></ol>
  <fieldset class="qf-step" data-step="1">
    <legend class="qf-legend">What is the job?</legend>
    <p class="pick-hint" aria-hidden="true"><span class="ph-hand">{ic("hand")}</span>Tap one to get started<span class="ph-arrow">{ic("chev")}</span></p>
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
  <button type="submit" class="btn btn-primary btn-block">{ic("phone")} Ask Ali to Call Me</button>
  <div class="form-msg" role="status" aria-live="polite"></div>
</form>'''


def biz_schema():
    return {"@type": "GeneralContractor", "@id": D + "/#business", "name": SITE["name"], "url": D + "/",
            "logo": D + "/img/logo.png", "image": D + "/img/stock/deck-shadesail.webp",
            "telephone": SITE["phone_intl"], "email": SITE["email"], "founder": {"@type": "Person", "name": "Ali", "jobTitle": "Qualified carpenter"},
            "address": {"@type": "PostalAddress", "addressLocality": "Melbourne", "addressRegion": "VIC", "addressCountry": "AU"},
            "areaServed": {"@type": "City", "name": "Melbourne"}, "sameAs": [SITE["facebook"]],
            "description": "Qualified carpenter for decks, pergolas, doors and frames, fit-outs, repairs and maintenance across Melbourne. Residential and commercial.",
            "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Carpentry services", "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name"], "url": f'{D}/{s["slug"]}/'}} for s in SERVICES]}}


def crumb_schema(items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": D + (u or path)} for i, (n, u, path) in enumerate(items, 1)]}


def faq_schema(items):
    return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": strip(q),
            "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}


def relativise(doc, pre, is404=False):
    """Make site links relative so it works at a domain root or in a subfolder (GitHub Pages)."""
    import re
    if is404:
        # 404 is served at any depth: work out the site root at runtime
        base = ('<script>(function(){var h=location.hostname,s=location.pathname.split("/")[1];'
                'document.write(\'<base href="\'+(/github\\.io$/.test(h)&&s?"/"+s+"/":"/")+\'">\')})()</script>')
        doc = doc.replace("<meta charset=\"utf-8\">", "<meta charset=\"utf-8\">\n" + base, 1)
        return re.sub(r'((?:href|src|data-endpoint|data-img)=")/(?!/)', r'\1', doc).replace('href=""', 'href="./"')
    doc = re.sub(r'((?:href|src|data-endpoint|data-img)=")/(?!/)', lambda m: m.group(1) + pre, doc)
    return doc.replace('href=""', 'href="./"').replace('href="#', 'href="#')


def write(rel, content):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f: f.write(content)


# ---------------------------------------------------------------- chrome
def header(active):
    svc = "".join(f'<li><a href="/{s["slug"]}/">{img(s["card"], "", 120, 80)}<span>{s["name"]}<small>{s["short"]}</small></span></a></li>' for s in SERVICES)
    def a(href, label_, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{href}"{cur}>{label_}</a>'
    svc_cur = ' aria-current="page"' if active == "services" else ""
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap topbar-in">
  <p><span>{ic("shield")} Qualified carpenter</span><span>{ic("pin")} Across Melbourne</span><span class="hide-s">{ic("tag")} Free quotes</span></p>
  <p><a href="mailto:{SITE["email"]}" class="hide-s">{ic("mail")} {SITE["email"]}</a><a href="{SITE["facebook"]}" target="_blank" rel="noopener" aria-label="Facebook">{ic("fb")}</a></p>
</div></div>
<header class="site-header" id="top">
  <div class="wrap hdr">
    <a class="brand" href="/" aria-label="Elite Chippy &amp; Maintenance home"><img src="/img/logo.webp" alt="Elite Chippy &amp; Maintenance" width="150" height="61"></a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul class="nav-list">
        <li>{a("/", "Home", "home")}</li>
        <li>{a("/about/", "About", "about")}</li>
        <li class="has-sub">
          <a href="/services/"{svc_cur}>Services</a>
          <button class="sub-toggle" aria-expanded="false" aria-controls="sub-services" aria-label="Show services">{ic("chev")}</button>
          <div class="sub" id="sub-services"><ul class="sub-grid">{svc}</ul>
            <div class="sub-foot"><a href="/services/">All Services {ic("arrow")}</a><a href="/service-areas/">Areas We Cover {ic("arrow")}</a></div></div>
        </li>
        <li>{a("/service-areas/", "Service Areas", "areas")}</li>
        <li>{a("/contact/", "Contact", "contact")}</li>
      </ul>
      <div class="nav-mobile-cta">{btn_quote()}<a class="btn btn-line" href="{TEL}">{ic("phone")} Call {PH}</a></div>
    </nav>
    <div class="hdr-cta">
      <a class="hdr-phone" href="{TEL}"><span class="hp-ic">{ic("phone")}</span><span class="hp-t"><small>Call Ali</small>{PH}</span></a>
      <a href="/contact/#quote" class="btn btn-primary btn-sm hdr-quote" data-open="quote">Get Free Quote</a>
      <button class="menu-btn" aria-expanded="false" aria-controls="nav" aria-label="Open menu">{ic("menu", "i i-open")}{ic("close", "i i-close")}</button>
    </div>
  </div>
<div class="hdr-rule" aria-hidden="true"><span class="hdr-rule-fill"></span></div>
</header>'''

def footer():
    svc = "".join(f'<li><a href="/{s["slug"]}/">{s["name"]}</a></li>' for s in SERVICES)
    cards = [("phone", "Call or Text Ali", PH, TEL), ("mail", "Email", SITE["email"], "mailto:" + SITE["email"]), ("pin", "Service Area", "Across Melbourne, VIC", "/service-areas/")]
    cc = "".join(f'<a class="fc" href="{h}"><span class="fc-ic">{ic(i)}</span><span><small>{l}</small><strong>{v}</strong></span></a>' for i, l, v, h in cards)
    return f'''<footer class="site-footer">
  <div class="wrap ft-cards">{cc}</div>
  <div class="wrap ft-cols">
    <div class="ft-brand">
      <img src="/img/logo.webp" alt="Elite Chippy &amp; Maintenance" width="200" height="81" loading="lazy">
      <p>Quality carpentry, repairs and property maintenance across Melbourne. Residential and commercial, by Ali, a qualified carpenter.</p>
    </div>
    <div><h2 class="foot-h">Services</h2><ul class="ft-links ft-2col">{svc}</ul></div>
    <div><h2 class="foot-h">Elite Chippy</h2><ul class="ft-links">
      <li><a href="/">Home</a></li><li><a href="/about/">About Ali</a></li><li><a href="/services/">All Services</a></li><li><a href="/#before-after">Before and After</a></li>
      <li><a href="/service-areas/">Service Areas</a></li><li><a href="/contact/">Contact</a></li></ul></div>
    <div class="ft-cta"><h2 class="foot-h">Ready When You Are</h2>
      <p>Send the job with a few photos and get a free quote from Ali.</p>
      {btn_quote()}
      <a class="ft-book" href="/contact/#book">{ic("cal")} Or Book a Time</a></div>
  </div>
  <div class="wrap ft-base">
    <p>&copy; <span data-year>2026</span> Elite Chippy &amp; Maintenance. Carpentry and maintenance, Melbourne VIC.</p>
    <a class="ft-fb" href="{SITE["facebook"]}" target="_blank" rel="noopener" aria-label="Elite Chippy &amp; Maintenance on Facebook">{ic("fb")}</a>
  </div>
</footer>
<a class="totop" href="#top" aria-label="Back to top"><svg class="totop-ring" viewBox="0 0 52 52" aria-hidden="true"><circle cx="26" cy="26" r="23"/><circle class="totop-p" cx="26" cy="26" r="23"/></svg>{ic("hammer", "i totop-i")}<span class="totop-nail" aria-hidden="true"></span></a>
<div class="mobile-bar" aria-label="Call Ali">
  <a href="{TEL}" class="mb-call">{ic("phone")} Call Now</a>
</div>'''

def modals():
    return f'''<dialog class="modal" id="modal-quote" aria-labelledby="mq-h">
  <div class="modal-in">
    <button class="modal-x" data-close aria-label="Close">{ic("close")}</button>
    {label("Free quote")}<h2 class="h-md" id="mq-h">Tell Ali about the job</h2>
    <p class="muted">A few quick questions and a photo or two. It goes straight to Ali.</p>
    {quote_form("modal-quote-form")}
  </div>
</dialog>'''

def page(path, title, meta, active, body, schema=(), og_img="/img/stock/deck-shadesail.webp", body_cls=""):
    graph = [biz_schema()] + list(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    url = D + path
    if '<section class="banner' in body: body_cls = (body_cls + " has-banner").strip()
    depth = len([x for x in path.split("/") if x and not x.endswith(".html")])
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
<meta name="theme-color" content="#121212">
<meta name="geo.region" content="AU-VIC"><meta name="geo.placename" content="Melbourne">
<link rel="icon" href="/img/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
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
    doc = title_case_headings(doc)
    doc = re.sub(r'(/img/[^"?]+\.(?:webp|png))"', r'\1?v=' + VER + '"', doc)  # cache-bust images
    return relativise(doc, "../" * depth, path == "/404.html")

# ---------------------------------------------------------------- blocks
def quick_quote(cls=""):
    opts = "".join(f'<option value="{k}">{l if k != "other" else "Something else"}</option>' for k, l in PICKS)
    return f'''<form class="quick {cls}" data-quick action="/contact/#quote">
  <label for="qq-{cls or 'x'}">Quick quote</label>
  <div class="quick-row"><select id="qq-{cls or 'x'}" name="job"><option value="">What's the job?</option>{opts}</select>
  <button class="btn btn-primary" type="submit">Start {ic("arrow")}</button></div>
</form>'''

def hero_form(job=""):
    opts = "".join(f'<option value="{l if k != "other" else "Something else"}"{" selected" if k == job else ""}>{l if k != "other" else "Something else"}</option>' for k, l in PICKS)
    return f'''<form class="hform" id="hero-form" data-form="callback" data-done="Sent to Ali. He'll look at the job and get back to you with a free quote." novalidate>
  <input type="hidden" name="form_type" value="Banner enquiry">
  <div class="hp" aria-hidden="true"><label>Leave this empty <input name="website" tabindex="-1" autocomplete="off"></label></div>
  <p class="hform-k">Free quote</p>
  <h2 class="hform-h">Tell Ali about the job</h2>
  <p class="hform-s">Goes straight to Ali. He'll get back to you with a free quote.</p>
  <div class="row2">
    <label class="fld"><span>Name</span><input name="name" autocomplete="name" required></label>
    <label class="fld"><span>Mobile</span><input name="phone" type="tel" autocomplete="tel" inputmode="tel" required pattern="[0-9 +()]{{8,}}"></label>
  </div>
  <div class="row2">
    <label class="fld"><span>Suburb</span><input name="suburb" autocomplete="address-level2" required></label>
    <label class="fld"><span>Job</span><select name="job" required><option value="">Choose one</option>{opts}</select></label>
  </div>
  <label class="fld"><span>Details <em>(optional)</em></span><textarea name="message" rows="2" placeholder="Sizes, what needs doing, when"></textarea></label>
  <button type="submit" class="btn btn-primary btn-block">Get Free Quote {ic("arrow")}</button>
  <p class="hform-f">Want to send photos? <a href="/contact/#quote" data-open="quote"{f' data-job="{job}"' if job else ""}>Use the full quote form</a></p>
  <div class="form-msg" role="status" aria-live="polite"></div>
</form>'''

def hero_page(eb, h1, intro, crumb_items, image, quick=False, home=False, job=""):
    h = f'<h1 class="{"h-hero" if home else "h-xl"}">{h1}</h1>'
    trust_ul = "" if home else '<ul class="banner-trust">' + "".join(f'<li>{ic("check")}{x}</li>' for x in ["Qualified Carpenter", "Residential and Commercial", "Free Quotes"]) + "</ul>"
    return f'''<section class="banner{' banner-home' if home else ''}">
  <div class="banner-bg">{img(image[0], image[1], 1600, 1067, eager=True)}</div>
  <div class="wrap banner-in">
    <div class="banner-copy">
      {crumbs(crumb_items) if crumb_items else ""}
      {label(eb)}
      {h}
      <p class="lead">{intro}</p>
      <div class="btns">{btn_quote()}<a class="btn btn-line-light" href="{TEL}">{ic("phone")} {PH}</a></div>
      {trust_ul}
    </div>
    <div class="banner-form">{hero_form(job)}</div>
  </div>
</section>'''

def hero_plain(eb, h1, intro, crumb_items):
    return f'''<section class="phero-plain">
  <div class="wrap">
    {crumbs(crumb_items)}
    {label(eb)}
    <h1 class="h-xl">{h1}</h1>
    <p class="lead">{intro}</p>
    <div class="btns">{btn_quote()}</div>
    {call_line()}
  </div>
</section>'''

def trust():
    items = [("shield", "Qualified carpenter", "Framing, fixing and finishing done properly"),
             ("home", "Residential and commercial", "Homes, rentals, shops and offices"),
             ("tag", "Free quotes", "Send a few photos and get a price"),
             ("pin", "Across Melbourne", "Inner, north, east, south-east, bayside and west")]
    li = "".join(f'<li class="tb-item"><span class="tb-ic">{ic(i)}</span><span class="tb-t"><strong class="tb-t-h">{t}</strong><span>{d}</span></span></li>' for i, t, d in items)
    return f'<section class="tbar" aria-label="Why Elite Chippy"><div class="wrap"><ul class="tb">{li}</ul></div></section>'

def services_index(title="Carpentry and maintenance, start to finish", intro="For homes, rentals, shops and offices across Melbourne. Pick a service to see what is involved, or send the lot through for a free quote.", eb="Residential and commercial carpentry, Melbourne", h_tag="h2"):
    rows = "".join(f'''<li><a class="sx-row" href="/{s["slug"]}/" data-img="{s["card"]}">
  <span class="sx-n">0{i}</span>{img(s["card"], "", 160, 107, "sx-thumb")}
  <span class="sx-name">{s["name"]}</span><span class="sx-short">{s["short"]}</span><span class="sx-go">{ic("arrow")}</span></a></li>''' for i, s in enumerate(SERVICES, 1))
    first = SERVICES[0]
    return f'''<section class="sec" id="services" aria-labelledby="svc-h">
  <div class="wrap sx">
    <div class="sx-side">
      {label(eb, "01")}
      <{h_tag} class="h-lg" id="svc-h">{title}</{h_tag}>
      <p class="muted">{intro}</p>
      <div class="sx-preview" aria-hidden="true">{img(first["card"], "", 800, 533)}</div>
    </div>
    <ul class="sx-list">{rows}</ul>
  </div>
  <div class="wrap">{strip_cta("Not sure which one it is?", "Describe the job and add a photo. Ali will work out what it needs and quote it.")}</div>
</section>'''

TAGS = {"decks": "Outdoor living", "pergolas": "Outdoor living", "doors-and-frames": "Doors", "interior-fit-outs": "Interiors",
        "repairs-and-installations": "Repairs", "property-maintenance": "Property care", "handyman": "Odd jobs", "commercial-carpentry": "Commercial"}

def services_stack():
    cards = ""
    for i, s in enumerate(SERVICES, 1):
        ticks = "".join(f'<li>{ic("check")}{t}</li>' for t in s["included"][:4])
        tone = "light" if i % 2 else "dark"
        cards += f'''<li class="stk stk-{tone}" style="--i:{i}">
  <div class="stk-copy">
    <div class="stk-top"><span class="stk-n">0{i}</span><span class="stk-tag">{TAGS[s["slug"]]}</span></div>
    <h3 class="stk-h">{s["name"]}</h3>
    <p class="stk-p">{s["intro"]}</p>
    <ul class="stk-list">{ticks}</ul>
    <div class="stk-btns"><a class="btn btn-primary" href="/{s["slug"]}/">Learn More {ic("arrow")}</a>{btn_quote(job=s["key"], cls="stk-link")}</div>
  </div>
  <figure class="stk-img">{img(s["hero"][0], s["hero"][1], 1600, 1067)}</figure>
</li>'''
    return f'''<section class="stack-sec" id="services" aria-labelledby="svc-h">
  <div class="wrap">
    <header class="stack-head">
      {label("Our Services")}
      <h2 class="h-xl" id="svc-h">Carpentry and maintenance, <span class="accent">start to finish.</span></h2>
      <p>For homes, rentals, shops and offices across Melbourne. Pick a service to see what is involved, or send the lot through for a free quote.</p>
    </header>
    <ol class="stack">{cards}</ol>
    {strip_cta("Not sure which one it is?", "Describe the job and add a photo. Ali will work out what it needs and quote it.", True)}
  </div>
</section>'''

def strip_cta(title, text, dark=False):
    return f'''<div class="strip{' strip-dark' if dark else ''}">
  <div class="strip-t"><h3>{title}</h3><p>{text}</p></div>
  <div class="strip-b">{btn_quote()}</div>
</div>'''

def before_after(n="02"):
    cards = ""
    for i, j in enumerate(JOBS, 1):
        b, a = j["before"], j["after"]
        ticks = "".join(f'<li>{ic("check")}{t}</li>' for t in j["done"])
        cards += f'''<article class="bx-card">
  <div class="bx-slider">
    <div class="ba" style="--pos:50%">
      <img class="ba-after" src="{a[0]}" alt="{esc(a[1])}" width="{j["w"]}" height="{j["h"]}" loading="lazy" decoding="async">
      <div class="ba-before-wrap"><img class="ba-before" src="{b[0]}" alt="{esc(b[1])}" width="{j["w"]}" height="{j["h"]}" loading="lazy" decoding="async"></div>
      <span class="ba-tag ba-tag-b">Before</span><span class="ba-tag ba-tag-a">After</span>
      <span class="ba-line" aria-hidden="true"><span class="ba-knob">{ic("drag")}</span></span>
      <input class="ba-range" type="range" min="0" max="100" value="50" aria-label="Compare before and after: {esc(j["title"])}">
    </div>
  </div>
  <div class="bx-body">
    <h3 class="bx-h">{j["title"]}</h3>
    <p class="bx-p">{j["text"]}</p>
    <ul class="bx-done">{ticks}</ul>
    {btn_quote(job=j["key"])}
  </div>
</article>'''
    return f'''<section class="bx-sec" id="before-after" aria-labelledby="ba-h">
  <div class="wrap">
    <header class="bx-head">
      {label("From Ali's Own Photos")}
      <h2 class="h-xl" id="ba-h">Before and <span class="accent">After.</span></h2>
      <p>Two jobs from the Elite Chippy &amp; Maintenance Facebook page. Drag the handle to compare.</p>
    </header>
    <div class="bx-grid">{cards}</div>
  </div>
</section>'''

def about_block(n="03"):
    four = "".join(f'<li><span class="f-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    return f'''<section class="sec sec-beige" aria-labelledby="about-h">
  <div class="wrap ab">
    <figure class="ab-media">{img("/img/stock/pencil-mark.webp", "Marking a cut line on timber", 1600, 1067)}
      <figcaption><span>Talk to Ali</span><a href="{TEL}"><strong>{PH}</strong></a></figcaption></figure>
    <div class="ab-copy">
      {label("About Elite Chippy &amp; Maintenance", n)}
      <h2 class="h-lg" id="about-h">Ali, qualified carpenter in Melbourne</h2>
      <p class="statement">Elite Chippy &amp; Maintenance is Ali: quality carpentry, repairs and property maintenance across Melbourne, for homes and businesses.</p>
      <ul class="four">{four}</ul>
      <div class="btns">{btn_quote()}<a class="btn btn-dark" href="/about/">More About Ali {ic("arrow")}</a></div>
    </div>
  </div>
</section>'''

def how_it_works(n="04"):
    steps = "".join(f'<li class="step"><span class="step-dot"></span><span class="step-n">Step 0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(HOW, 1))
    return f'''<section class="sec sec-dark how" aria-labelledby="how-h">
  <div class="wrap">
    <div class="how-head">{label("How it works", n)}<h2 class="h-lg" id="how-h">Measure twice, cut once</h2></div>
    <div class="ruler" aria-hidden="true"><div class="ruler-fill"></div></div>
    <ol class="steps">{steps}</ol>
  </div>
</section>'''

def workmanship(n="05"):
    items = [("/img/jobs/entry-wall-after.webp", "New wall, frame and door by Ali", 552, 766, "Ali's job", "New wall, frame and door"),
             ("/img/deck-shadesail-800.webp", "Timber deck", 800, 532, "", "Decks"),
             ("/img/fitout-joinery-800.webp", "Built-in joinery", 800, 1000, "", "Interior fit-outs"),
             ("/img/jobs/skirting-repair-after.webp", "Skirting repair by Ali", 724, 728, "Ali's job", "Wall and skirting repair"),
             ("/img/pergola-beams-800.webp", "Pergola beams", 800, 546, "", "Pergolas"),
             ("/img/door-install-800.webp", "Cavity sliding door with frosted glass", 800, 533, "", "Doors and frames"),
             ("/img/office-fitout-800.webp", "Wall framing on a large build", 800, 533, "", "Commercial carpentry")]
    li = "".join(f'<li class="wk-item">{img(s, a, w, h)}<span class="wk-cap">{f"<em>{t}</em>" if t else ""}{c}</span></li>' for s, a, w, h, t, c in items)
    return f'''<section class="sec" aria-labelledby="work-h">
  <div class="wrap wk-head">
    <div>{label("Workmanship", n)}<h2 class="h-lg" id="work-h">The kind of work Ali does</h2></div>
    <div class="wk-ctrl"><button class="circ" data-scroll="-1" aria-label="Scroll back">{ic("arrow-l")}</button><button class="circ" data-scroll="1" aria-label="Scroll forward">{ic("arrow")}</button></div>
  </div>
  <ul class="wk" tabindex="0" aria-label="Photo gallery">{li}</ul>
  <div class="wrap"><p class="note">Photos marked Ali's job are Ali's own. The others are for illustration and will be swapped for Ali's work as it comes in. <a href="{SITE["facebook"]}" target="_blank" rel="noopener">More on Facebook</a></p></div>
</section>'''

def quote_section(title="What is the job?", sid="quote", n=None, tone="beige"):
    return f'''<section class="sec sec-{tone}" id="{sid}" aria-labelledby="{sid}-h">
  <div class="wrap qs">
    <div class="qs-intro">
      {label("Free quote · Step 01 starts here", n)}
      <h2 class="h-lg" id="{sid}-h">{title}</h2>
      <p class="muted">Pick one, answer a few quick questions and add a photo or two. It goes straight to Ali, and the quote is free.</p>
      <ul class="ticks">{"".join(f"<li>{ic('check')}{t}</li>" for t in ["Free, no-obligation quote", "Add up to 5 photos", "Goes straight to Ali"])}</ul>
      <p class="muted">Rather talk it through? Call Ali on <a class="link" href="{TEL}">{PH}</a>.</p>
    </div>
    <div class="form-card">{quote_form(sid + "-form")}</div>
  </div>
</section>'''

def faq_block(title, items, intro="Anything else, ask Ali directly.", idp="faq", n=None, tone=""):
    qs = "".join(f'''<div class="faq-item">
  <h3><button class="faq-q" aria-expanded="false" aria-controls="{idp}-{i}" id="{idp}-q{i}">{q}<span class="faq-ic">{ic("plus")}</span></button></h3>
  <div class="faq-a" id="{idp}-{i}" role="region" aria-labelledby="{idp}-q{i}" hidden><p>{a}</p></div>
</div>''' for i, (q, a) in enumerate(items))
    return f'''<section class="sec {('sec-' + tone) if tone else ''}" aria-labelledby="{idp}-h">
  <div class="wrap faq">
    <div class="faq-head">{label("Questions", n)}<h2 class="h-lg" id="{idp}-h">{title}</h2><p class="muted">{intro}</p>
      <div class="btns">{btn_quote()}</div></div>
    <div class="faq-list">{qs}</div>
  </div>
</section>'''

# ---------------- homepage "fx" sections: same feel as services / before-after ----------------
def fx_head(lbl, title, text, hid):
    return f'<header class="fx-head">{label(lbl)}<h2 class="h-xl" id="{hid}">{title}</h2><p>{text}</p></header>'

def about_fx(lbl="About Elite Chippy &amp; Maintenance", title='Straight to <span class="accent">the Carpenter.</span>', text="No call centre and no middleman. The qualified carpenter who quotes your job is the one who does the work, for homes and businesses right across Melbourne."):
    panels = [("Qualified Carpenter", FOUR[0][1], "/img/stock/pencil-mark.webp", "Marking a cut line on timber", "/about/", "More About Ali", ""),
              ("Free Quotes", FOUR[1][1], "/img/stock/tools-flatlay.webp", "Carpentry tools laid out", "/contact/#quote", "Get Free Quote", "quote"),
              ("Homes and Businesses", FOUR[2][1], "/img/stock/office-fitout.webp", "Office fit-out", "/services/", "See Services", ""),
              ("Across Melbourne", FOUR[3][1], "/img/stock/deck-verandah.webp", "Covered deck and verandah", "/service-areas/", "See Service Areas", "")]
    li = ""
    for i, (t, d, src, alt, href, cta, op) in enumerate(panels, 1):
        attr = ' data-open="quote"' if op else ""
        li += f'''<li><a class="pnl" href="{href}"{attr}>
  {img(src, alt, 1600, 1067)}
  <span class="pnl-in"><span class="pnl-n">0{i}</span><span class="pnl-t">{t}</span>
  <span class="pnl-more"><span class="pnl-d">{d}</span><span class="pnl-cta">{cta} {ic("arrow")}</span></span></span></a></li>'''
    return f'''<section class="fx fx-dark ab-sec" aria-labelledby="about-h">
  <div class="wrap">
    {fx_head(lbl, title, text, "about-h")}
  </div>
  <ul class="pnls">{li}</ul>
</section>'''

def how_fx():
    steps = "".join(f'<li class="step fx-step"><span class="step-dot"></span><span class="stk-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(HOW, 1))
    return f'''<section class="fx fx-light how" aria-labelledby="how-h">
  <div class="wrap">
    {fx_head("How It Works", 'Measure Twice, <span class="accent">Cut Once.</span>', "From the first message to the finished job, here is how Ali works.", "how-h")}
    <div class="fx-steps-wrap"><div class="tape" aria-hidden="true"><div class="tape-track"><div class="tape-blade"><span class="tape-hook"></span></div></div><div class="tape-case"><span class="tape-reel"></span></div><span class="tape-mark" style="--m:0"><b>01</b></span><span class="tape-mark" style="--m:1"><b>02</b></span><span class="tape-mark" style="--m:2"><b>03</b></span><span class="tape-mark" style="--m:3"><b>04</b></span></div><ol class="steps fx-steps">{steps}</ol></div>
    <div class="fx-btns">{btn_quote()}</div>
  </div>
</section>'''

def work_fx():
    items = [("/img/jobs/entry-wall-after.webp", "New wall, frame and door by Ali", 552, 766, "", "New wall, frame and door"),
             ("/img/deck-shadesail-800.webp", "Hardwood deck with a spiral stair, built by Ali", 800, 800, "", "Deck and spiral stair"),
             ("/img/fitout-joinery-800.webp", "Interior wall framing by Ali", 800, 800, "", "Interior framing"),
             ("/img/jobs/skirting-repair-after.webp", "Skirting repair by Ali", 724, 728, "", "Wall and skirting repair"),
             ("/img/pergola-beams-800.webp", "Roof trusses going up", 800, 800, "", "Roof trusses"),
             ("/img/door-install-800.webp", "Cavity sliding door with frosted glass", 800, 800, "", "Cavity sliding door"),
             ("/img/office-fitout-800.webp", "Wall framing on a large build", 800, 600, "", "Framing")]
    li = "".join(f'<li class="wk-item">{img(s, a, w, h)}<span class="wk-cap">{f"<em>{t}</em>" if t else ""}{c}</span></li>' for s, a, w, h, t, c in items)
    dup = "".join(f'<li class="wk-item" aria-hidden="true">{img(s, "", w, h)}<span class="wk-cap">{f"<em>{t}</em>" if t else ""}{c}</span></li>' for s, a, w, h, t, c in items)
    return f'''<section class="fx fx-dark" aria-labelledby="work-h">
  <div class="wrap">{fx_head("Workmanship", 'The Kind of Work <span class="accent">Ali Does.</span>', "Decks, pergolas, doors, framing and repairs, from Ali's own jobs across Melbourne.", "work-h")}</div>
  <div class="wk-marquee" aria-label="Photo gallery"><ul class="wk-track">{li}{dup}</ul></div>
</section>'''

def quote_fx():
    perks = [("tag", "Free, no-obligation quote", "No cost and nothing to sign. Just a price for the job."),
             ("camera", "Add up to 5 photos", "Photos help Ali quote accurately without a site visit first."),
             ("shield", "Goes straight to Ali", "No call centre. Your job goes to the qualified carpenter doing the work.")]
    pk = "".join(f'<li><span class="qx-ic">{ic(i)}</span><span><strong>{t}</strong><span>{d}</span></span></li>' for i, t, d in perks)
    steps = "".join(f'<li><span>0{i}</span>{t}</li>' for i, t in enumerate(["Pick the job", "Answer a few questions", "Add photos", "Your details"], 1))
    return f'''<section class="qx" id="quote" aria-labelledby="quote-h">
  <div class="wrap qx-grid">
    <div class="qx-copy">
      {label("Free Quote")}
      <h2 class="h-xl" id="quote-h">What Is <span class="accent">the Job?</span></h2>
      <p class="qx-lead">Pick one, answer a few quick questions and add a photo or two. It goes straight to Ali, and the quote is free.</p>
      <ul class="qx-perks">{pk}</ul>
      <ol class="qx-steps" aria-label="Four quick steps">{steps}</ol>
      <a class="qx-call" href="{TEL}"><span class="qx-call-ic">{ic("phone")}</span><span><small>Rather talk it through?</small>Call Ali on {PH}</span></a>
    </div>
    <div class="qx-form-wrap">
      <span class="qx-badge">{ic("tag")} Free Quote</span>
      <div class="form-card qx-form">{quote_form("quote-form")}</div>
    </div>
  </div>
</section>'''

def faq_fx(items, idp="home-faq", title='Good <span class="accent">to Know.</span>', intro="Anything else, ask Ali directly."):
    qs = "".join(f'''<div class="faq-item">
  <h3><button class="faq-q" aria-expanded="false" aria-controls="{idp}-{i}" id="{idp}-q{i}">{q}<span class="faq-ic">{ic("plus")}</span></button></h3>
  <div class="faq-a" id="{idp}-{i}" role="region" aria-labelledby="{idp}-q{i}" hidden><p>{a}</p></div>
</div>''' for i, (q, a) in enumerate(items))
    return f'''<section class="fx fx-light" aria-labelledby="{idp}-h">
  <div class="wrap">
    {fx_head("Questions", title, intro, idp + "-h")}
    <div class="faq-map">
      <div class="map-card">
        <iframe title="Map of Melbourne, the area Elite Chippy &amp; Maintenance services" src="https://www.google.com/maps?q=Melbourne%20VIC%20Australia&amp;z=10&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
        <div class="map-info"><span class="stk-tag">Service Area</span><strong>Across Melbourne, VIC</strong><a href="{TEL}">{ic("phone")} {PH}</a></div>
      </div>
      <div><div class="faq-list fx-faq">{qs}</div><div class="fx-btns fx-btns-l">{btn_quote()}</div></div>
    </div>
  </div>
</section>'''

def accent_last(t, n=2):
    w = t.split(" ")
    if len(w) <= n: return f'<span class="accent">{t}.</span>'
    return " ".join(w[:-n]) + ' <span class="accent">' + " ".join(w[-n:]) + '.</span>'

def services_cards():
    cards = ""
    for s in SERVICES:
        ticks = "".join(f'<span class="sg-tick">{ic("check")}{t}</span>' for t in s["included"][:3])
        cards += f'''<li><a class="sg sg-home" href="/{s["slug"]}/">
  <span class="sg-img">{img(s["card"], s["name"] + " in Melbourne", 800, 533)}<span class="stk-tag">{TAGS[s["slug"]]}</span></span>
  <span class="sg-b"><span class="sg-t">{s["name"]}</span><span class="sg-s">{s["short"]}</span><span class="sg-ticks">{ticks}</span><span class="sg-more">Learn More {ic("arrow")}</span></span></a></li>'''
    return f'''<section class="fx fx-dark" id="services" aria-labelledby="svc-h">
  <div class="wrap">
    {fx_head("Our Services", 'Carpentry and Maintenance, <span class="accent">Start to Finish.</span>', "For homes, rentals, shops and offices across Melbourne. Pick a service to see what is involved, or send the lot through for a free quote.", "svc-h")}
    <ul class="sg-grid">{cards}</ul>
    {strip_cta("Not sure which one it is?", "Describe the job and add a photo. Ali will work out what it needs and quote it.", True)}
  </div>
</section>'''

def svc_grid_fx(exclude=None, lbl="Also from Elite Chippy", title='More Carpentry <span class="accent">Services.</span>', text="Carpentry, repairs and maintenance for homes, rentals, shops and offices across Melbourne."):
    cards = ""
    for i, s in enumerate(SERVICES, 1):
        if s["slug"] == exclude: continue
        cards += f'''<li><a class="sg" href="/{s["slug"]}/">
  <span class="sg-img">{img(s["card"], s["name"] + " in Melbourne", 800, 533)}<span class="stk-tag">{TAGS[s["slug"]]}</span></span>
  <span class="sg-b"><span class="sg-t">{s["name"]}</span><span class="sg-s">{s["short"]}</span><span class="sg-more">Learn More {ic("arrow")}</span></span></a></li>'''
    return f'''<section class="fx fx-dark" aria-labelledby="sg-h">
  <div class="wrap">
    {fx_head(lbl, title, text, "sg-h")}
    <ul class="sg-grid">{cards}</ul>
  </div>
</section>'''

def benefits_fx(lbl="Why Ali", title='Four Things That <span class="accent">Do Not Change.</span>'):
    cards = "".join(f'<li class="fx-card"><span class="stk-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    return f'''<section class="fx fx-dark" aria-labelledby="ben-h">
  <div class="wrap">
    {fx_head(lbl, title, "What you can count on, whatever the size of the job.", "ben-h")}
    <ul class="fx-cards">{cards}</ul>
    <div class="fx-btns">{btn_quote()}</div>
  </div>
</section>'''

STOCK_GALLERY = {"deck-cutting-800", "deck-coast-800", "deck-patio-800", "door-frosted-800", "doors-double-800", "fitout-wardrobe-800",
                 "fitout-cabinet-800", "room-trim-800", "tool-belt-800", "office-open-800"}

def included_fx(s):
    ph = s["photo"]
    ticks = "".join(f'<li>{ic("check")}{t}</li>' for t in s["included"])
    paras = "".join(f"<p>{p}</p>" for p in s["paras"])
    return f'''<section class="fx fx-light" aria-labelledby="inc-h">
  <div class="wrap">
    {fx_head("What Is Included", accent_last(s["h2"]), s["intro"], "inc-h")}
    <div class="inc-grid">
      <div class="inc-card">
        <div class="stk-top"><span class="stk-tag">{TAGS[s["slug"]]}</span></div>
        <h3>{s["name"]}: What Ali Does</h3>
        <ul class="stk-list">{ticks}</ul>
        <div class="prose">{paras}</div>
        <div class="stk-btns">{btn_quote(job=s["key"])}<a class="stk-link" href="/contact/#book">{ic("cal")} Book a Time</a></div>
      </div>
      <figure class="inc-frame">{img(ph[0], ph[1], ph[2], ph[3])}<figcaption class="inc-badge"><span class="inc-badge-ic">{ic("shield")}</span><span>Qualified<br>carpenter</span></figcaption></figure>
    </div>
  </div>
</section>'''

def reviews_fx():
    rank = {r["name"]: i for i, r in enumerate(sorted(REVIEWS, key=lambda r: -len(r["text"])))}
    card = lambda r, hide=False: f'''<li class="rv-card{' rv-dup' if hide else (' rv-extra' if rank[r["name"]] > 2 else '')}" style="--o:{rank[r["name"]]}"{' aria-hidden="true"' if hide else ''}><svg class="rv-q" viewBox="0 0 48 36" aria-hidden="true"><path d="M0 36V22C0 9.5 6.3 2.2 19 0l2 5.4C13.8 7.3 10.6 11.5 10.4 17H19v19zm27 0V22C27 9.5 33.3 2.2 46 0l2 5.4C40.8 7.3 37.6 11.5 37.4 17H46v19z"/></svg><blockquote><p class="rv-t">{esc(r["text"])}</p></blockquote><div class="rv-foot"><p class="rv-by">{esc(r["name"])}</p>{'<button type="button" class="rv-more" aria-expanded="false"' + (' tabindex="-1"' if hide else '') + '>Read more</button>' if len(r["text"]) > 200 else ''}</div></li>'''
    li = "".join(card(r) for r in REVIEWS)
    dup = "".join(card(r, True) for r in REVIEWS)
    return f'''<section class="fx fx-light rv-sec" aria-labelledby="rv-h">
  <div class="wrap">
    {fx_head("Reviews", 'What Customers <span class="accent">Say.</span>', "Feedback from homeowners and businesses across Melbourne.", "rv-h")}
  </div>
  <div class="rv-marquee" aria-label="Customer reviews"><ul class="rv-track">{li}{dup}</ul></div>
  <div class="wrap rv-more-wrap"><button type="button" class="rv-loadmore" aria-expanded="false">Load more reviews {ic("chev")}</button></div>
</section>'''

AREA_CENTRE = {"Inner Melbourne": ("Melbourne VIC", 12), "Northern suburbs": ("Coburg VIC", 11), "Eastern suburbs": ("Box Hill VIC", 11),
               "South-east": ("Dandenong VIC", 11), "Bayside": ("Sandringham VIC", 12), "Western suburbs": ("Sunshine VIC", 11)}

def map_src(q, z):
    from urllib.parse import quote
    return f"https://www.google.com/maps?q={quote(q + ', Australia')}&z={z}&output=embed"

def areas_fx():
    regions = ""
    for i, (n, d, sub) in enumerate(AREAS):
        q, z = AREA_CENTRE[n]
        subs = "".join(f'<li><button type="button" class="am-sub" data-q="{esc((x.strip() if x.strip() != "CBD" else "Melbourne CBD") + " VIC")}" aria-pressed="false">{x.strip()}</button></li>' for x in sub.split(","))
        regions += f'''<li class="am-region{' is-open' if i == 0 else ''}" data-region>
  <button type="button" class="am-head" data-q="{esc(q)}" data-z="{z}" aria-expanded="{'true' if i == 0 else 'false'}" aria-controls="am-r{i}">
    <span class="am-pin">{ic("pin")}</span><span class="am-name">{n}</span><span class="am-count">{len(sub.split(","))}+ suburbs</span><span class="am-chev">{ic("chev")}</span>
  </button>
  <div class="am-body" id="am-r{i}"{'' if i == 0 else ' hidden'}><p>{d}</p><ul class="am-subs">{subs}<li><span class="am-more">And surrounds</span></li></ul></div>
</li>'''
    q0, z0 = AREA_CENTRE[AREAS[0][0]]
    return f'''<section class="fx fx-light" aria-labelledby="ar-h">
  <div class="wrap">
    {fx_head("Service Areas", 'Carpentry <span class="accent">Across Melbourne.</span>', "Pick an area or a suburb to see it on the map. Not sure if yours is covered? Search it or call Ali.", "ar-h")}
    <div class="am" data-areas>
      <div class="am-panel">
        <label class="am-search"><span class="sr-only">Search your suburb</span>{ic("pin")}<input type="search" placeholder="Search your suburb, e.g. Preston" autocomplete="off" data-am-search></label>
        <p class="am-none" data-am-none hidden>Not on the list? Ali covers surrounding suburbs too. <a href="{TEL}">Call {PH}</a> to check.</p>
        <ul class="am-list">{regions}</ul>
      </div>
      <div class="am-map map-card">
        <iframe title="Map of the selected Melbourne service area" src="{map_src(q0, z0)}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen data-am-map></iframe>
        <div class="map-info"><span class="stk-tag">Showing</span><strong data-am-label>{AREAS[0][0]}</strong>{btn_quote(cls="btn btn-primary btn-sm")}</div>
      </div>
    </div>
    <p class="fx-note">Outside these areas? Ask anyway. Call Ali on <a href="{TEL}">{PH}</a>.</p>
  </div>
</section>'''

def cta_final():
    return f'''<section class="cta">
  <div class="wrap cta-in">
    <div>
      {label("Free quotes across Melbourne")}
      <h2 class="h-xl">Get a free quote from Ali</h2>
      <p class="lead">Send the job with a few photos and Ali will get back to you with a free quote.</p>
    </div>
    <div class="cta-actions">
      {btn_quote(cls="btn btn-light")}
      <a class="btn btn-line-light" href="/contact/#book">{ic("cal")} Book a Time</a>
      <a class="cta-phone" href="{TEL}"><small>Or call Ali on</small>{PH}</a>
    </div>
  </div>
</section>'''

def service_tiles():
    return "<ul class=\"tiles\">" + "".join(f'''<li><a class="tile" href="/{s["slug"]}/">
  <span class="tile-img">{img(s["card"], s["name"] + " in Melbourne", 800, 533)}</span>
  <span class="tile-b"><span class="tile-n">0{i}</span><span class="tile-name">{s["name"]}</span><span class="tile-short">{s["short"]}</span><span class="tile-more">See What's Involved {ic("arrow")}</span></span></a></li>''' for i, s in enumerate(SERVICES, 1)) + "</ul>"

def related(exclude):
    return "<ul class=\"rel\">" + "".join(f'<li><a href="/{s["slug"]}/">{img(s["card"], "", 160, 107)}<span>{s["name"]}<small>{s["short"]}</small></span>{ic("arrow")}</a></li>' for s in SERVICES if s["slug"] != exclude) + "</ul>"

# ---------------------------------------------------------------- pages
def build_home():
    body = f'''{hero_page("Qualified carpenter in Melbourne", '<span class="sr-only">Qualified carpenter in Melbourne. </span>Built right.<br><span class="accent">Fixed properly.</span>',
        "Decks, pergolas, doors and frames, interior fit-outs, repairs and maintenance for homes and businesses across Melbourne. Quotes are free.",
        None, ("/img/stock/deck-shadesail.webp", "Timber deck built beside a weatherboard home"), quick=True, home=True)}
{trust()}
{reviews_fx()}
{services_cards()}
{before_after()}
{about_fx()}
{how_fx()}
{work_fx()}
{faq_fx(HOME_FAQS)}
{quote_fx()}'''
    return page("/", "Carpenter Melbourne | Elite Chippy & Maintenance",
                "Qualified carpenter for decks, pergolas, doors and frames, fit-outs, repairs and maintenance across Melbourne. Residential and commercial. Get a free quote from Ali.",
                "home", body, [faq_schema(HOME_FAQS), {"@type": "WebSite", "name": SITE["name"], "url": D + "/"}], body_cls="is-home")

def build_services():
    body = f'''{hero_page("Residential and commercial", "Carpentry services across Melbourne",
        "Everything from a sticking door to a new deck and pergola, done by a qualified carpenter. Pick a service to see what is involved, or send the job for a free quote.",
        [("Home", "/"), ("Services", None)], ("/img/stock/deck-verandah.webp", "Covered deck and verandah"))}
{services_stack()}
{how_fx()}
{quote_fx()}'''
    return page("/services/", "Carpentry services Melbourne | Elite Chippy & Maintenance",
                "Decks, pergolas, doors and frames, interior fit-outs, repairs, maintenance, handyman and commercial carpentry across Melbourne. Get a free quote from Ali.",
                "services", body, [crumb_schema([("Home", "/", ""), ("Services", "/services/", "")])])

def build_service(s):
    path = f'/{s["slug"]}/'
    g = s["gallery"]
    inc = "".join(f'<li>{ic("check")}<span>{t}</span></li>' for t in s["included"])
    paras = "".join(f"<p>{p}</p>" for p in s["paras"])
    benefits = "".join(f'<li><span class="f-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    body = f'''{hero_page(s["eyebrow"], s["h1"], s["intro"], [("Home", "/"), ("Services", "/services/"), (s["name"], None)], s["hero"], job=s["key"])}
{included_fx(s)}
{benefits_fx()}
{faq_fx(s["faqs"], "svc-faq", accent_last(s["faq_title"]), "Anything else, ask Ali directly.")}
{svc_grid_fx(s["slug"])}
{quote_fx()}'''
    svc_schema = {"@type": "Service", "name": s["name"], "serviceType": s["name"], "url": D + path,
                  "description": s["meta"], "provider": {"@id": D + "/#business"}, "areaServed": {"@type": "City", "name": "Melbourne"}}
    return page(path, s["title"], s["meta"], "services", body,
                [svc_schema, faq_schema(s["faqs"]), crumb_schema([("Home", "/", ""), ("Services", "/services/", ""), (s["name"], path, "")])],
                og_img=s["hero"][0])

def build_about():
    four = "".join(f'<li><span class="f-n">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(FOUR, 1))
    links = "".join(f'<li><a href="/{s["slug"]}/"><span>{s["name"]}</span>{ic("arrow")}</a></li>' for s in SERVICES)
    body = f'''{hero_page("About Elite Chippy &amp; Maintenance", "Ali, qualified carpenter in Melbourne",
        "Elite Chippy &amp; Maintenance is Ali: quality carpentry, repairs and property maintenance across Melbourne, for homes and businesses.",
        [("Home", "/"), ("About Ali", None)], ("/img/stock/pencil-mark.webp", "Marking a cut line on timber"))}
{reviews_fx()}
{about_fx("What You Can Count On", 'Four Things That <span class="accent">Do Not Change.</span>', "Residential and commercial carpentry, repairs and maintenance across Melbourne.")}
{how_fx()}
{svc_grid_fx(None, "What Ali Does", 'Carpentry, Repairs <span class="accent">and Maintenance.</span>', "Residential and commercial work across Melbourne.")}
{quote_fx()}'''
    return page("/about/", "About Ali, qualified carpenter Melbourne | Elite Chippy",
                "Elite Chippy & Maintenance is Ali, a qualified carpenter doing carpentry, repairs and property maintenance across Melbourne for homes and businesses.",
                "about", body, [crumb_schema([("Home", "/", ""), ("About Ali", "/about/", "")])], og_img="/img/pencil-mark.webp")

def build_contact():
    short = ["Deck", "Pergola", "Doors or frames", "Interior fit-out", "Repairs or installs", "General maintenance", "Handyman jobs", "Commercial work", "Something else"]
    jobs = "".join(f'<label class="chip"><input type="radio" name="job" value="{l}" required><span>{l}</span></label>' for l in short)
    details = [("phone", "Call or text", f'<a href="{TEL}">{PH}</a>'), ("mail", "Email", f'<a href="mailto:{SITE["email"]}">{EMAIL_WBR}</a>'),
               ("pin", "Service area", SITE["area"]), ("fb", "Facebook", f'<a href="{SITE["facebook"]}" target="_blank" rel="noopener">Elite Chippy &amp; Maintenance</a>')]
    dl = "".join(f'<li>{ic(i)}<div><span>{l}</span><strong>{v}</strong></div></li>' for i, l, v in details)
    body = f'''<section class="fx fx-light bk-sec" id="book" aria-labelledby="book-h">
  <div class="wrap bk-grid">
    <div class="bk-copy">
      {crumbs([("Home", "/"), ("Contact", None)])}
      {label("Book a Time")}
      <h1 class="h-xl" id="book-h">Book a Time <span class="accent">with Ali.</span></h1>
      <p class="bk-lead">Choose the job, a day and a time of day. Ali will confirm the time with you.</p>
      <ul class="details bk-details">{dl}</ul>
    </div>
    <form class="bkf form-card" id="book-form" data-form="booking" novalidate>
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
      <button type="submit" class="btn btn-primary btn-block">{ic("cal")} Send Booking Request</button>
      <p class="qf-small">Ali will confirm the time with you. Prefer to talk? Call <a href="{TEL}">{PH}</a>.</p>
      <div class="form-msg" role="status" aria-live="polite"></div>
    </form>
  </div>
</section>'''
    return page("/contact/", "Contact and free quotes | Elite Chippy & Maintenance Melbourne",
                "Get a free quote, book a time or request a callback from Ali, qualified carpenter across Melbourne. Call 0428 259 463 or email elitechippymaintenance@hotmail.com.",
                "contact", body, [crumb_schema([("Home", "/", ""), ("Contact", "/contact/", "")]), {"@type": "ContactPage", "url": D + "/contact/"}], body_cls="is-contact")

def build_areas():
    cards = "".join(f'''<li class="area"><span class="area-n">0{i}</span><h2 class="h-md">{n}</h2><p>{d}</p>
<p class="subs">{"".join(f"<span>{x.strip()}</span>" for x in s.split(","))}<span>and surrounds</span></p>
<div class="area-b">{btn_quote(cls="btn btn-primary btn-sm")}</div></li>''' for i, (n, d, s) in enumerate(AREAS, 1))
    links = "".join(f'<li><a href="/{s["slug"]}/"><span>{s["name"]} Melbourne</span>{ic("arrow")}</a></li>' for s in SERVICES)
    body = f'''{hero_page("Service areas", "Carpenter across Melbourne",
        "Ali works across Melbourne, residential and commercial. Not sure if your suburb is covered? Call Ali and ask.",
        [("Home", "/"), ("Service areas", None)], ("/img/stock/tools-flatlay.webp", "Carpentry tools laid out"))}
{areas_fx()}
{svc_grid_fx(None, "Services Across Melbourne", 'What <span class="accent">Ali Does.</span>', "Carpentry, repairs and property maintenance for homes, rentals, shops and offices, wherever you are in Melbourne.")}
{quote_fx()}'''
    return page("/service-areas/", "Carpenter across Melbourne | Elite Chippy & Maintenance",
                "Elite Chippy & Maintenance does carpentry, repairs and property maintenance across Melbourne, for homes and businesses. Get a free quote or request a callback.",
                "areas", body, [crumb_schema([("Home", "/", ""), ("Service areas", "/service-areas/", "")])])

def build_404():
    body = f'''{hero_plain("Page not found", "That page has moved or never existed", "Try one of the services below, or send the job straight to Ali for a free quote.", [("Home", "/"), ("Not found", None)])}
<section class="sec pt0"><div class="wrap">{service_tiles()}</div></section>'''
    return page("/404.html", "Page not found | Elite Chippy & Maintenance", "Page not found.", "", body).replace(
        '<meta name="viewport"', '<meta name="robots" content="noindex">\n<meta name="viewport"', 1)

def main():
    pages = {"index.html": build_home(), "services/index.html": build_services(), "about/index.html": build_about(),
             "contact/index.html": build_contact(), "service-areas/index.html": build_areas(), "404.html": build_404()}
    for s in SERVICES: pages[f'{s["slug"]}/index.html'] = build_service(s)
    for k, v in pages.items(): write(k, v)
    urls = ["/", "/services/"] + [f'/{s["slug"]}/' for s in SERVICES] + ["/about/", "/contact/", "/service-areas/"]
    sm = "".join(f"<url><loc>{D}{u}</loc><changefreq>monthly</changefreq><priority>{'1.0' if u == '/' else '0.8'}</priority></url>" for u in urls)
    write("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n')
    write("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: {D}/sitemap.xml\n")
    print("built", len(pages), "pages")

if __name__ == "__main__":
    main()
