#!/usr/bin/env python3
"""Builds Ali Sabry's portfolio from content/*.json into dist/.

Add a project: drop poster.jpg and preview.mp4 into media/<slug>/,
add a block to content/projects.json, run `python3 build.py`.
"""
import json, os, shutil, html, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "dist")

def read(p):
    with open(os.path.join(ROOT, p), encoding="utf-8") as f:
        return json.load(f)

SITE = read("content/site.json")
def load_projects():
    """One JSON file per piece in content/work/. Order: the `order` number, then the title."""
    d = os.path.join(ROOT, "content", "work")
    out = []
    for name in sorted(os.listdir(d)):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(d, name), encoding="utf-8") as f:
            p = json.load(f)
        p.setdefault("slug", name[:-5])
        out.append(p)
    out = [p for p in out if not p.get("hidden")]
    out.sort(key=lambda p: (p.get("order", 999), p.get("title", "")))
    return out

PROJECTS = load_projects()
E = lambda s: html.escape(str(s), quote=True)

def sentence_case(s):
    return s[:1].upper() + s[1:] if s else s

def categories():
    seen = []
    for p in PROJECTS:
        if p["category"] not in seen:
            seen.append(p["category"])
    return seen

def head(title, desc, base=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#080D0A">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{base}assets/fonts/space-grotesk-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/style.css">
<script src="{base}assets/app.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def nav(current, base=""):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{base}{href}"{cur}>{label}</a>'
    return f"""<header class="nav">
  <a class="brand" href="{base}index.html">
    <span class="brand-en">{E(SITE['name'])}</span>
    <span class="brand-ar" lang="ar" dir="rtl">{E(SITE['nameAr'])}</span>
  </a>
  <nav aria-label="Main">{a('work/index.html','Work','work')}{a('about/index.html','About','about')}{a('contact/index.html','Contact','contact')}</nav>
</header>
"""

def foot(base=""):
    return f"""<footer class="foot">
  <div class="foot-row">
    <span>{E(SITE['name'])} <span lang="ar" dir="rtl" class="foot-ar">{E(SITE['nameAr'])}</span></span>
    <a href="mailto:{E(SITE['email'])}">{E(SITE['email'])}</a>
  </div>
</footer>
</body>
</html>
"""

def media_block(p, base, sizes, eager=False):
    """Poster over a blurred copy, so vertical footage sits in a landscape card without cropping."""
    src = f"{base}media/{p['poster']}"
    prev = f"{base}media/{p['preview']}"
    load = "" if eager else ' loading="lazy"'
    vid = f'<video muted loop playsinline preload="none" data-preview="{prev}" aria-hidden="true" tabindex="-1"></video>' if p.get("preview") else ""
    return f"""<div class="media" style="--pos:{p.get('position','50% 50%')}">
      <img class="bg" src="{src}" alt="" aria-hidden="true"{load}>
      <img class="fg" src="{src}" alt="" sizes="{sizes}"{load}>
      {vid}
    </div>"""

def card(p, i, base="", sizes="(max-width: 760px) 92vw, 46vw", eager=False):
    return f"""<a class="card" href="{base}work/{p['slug']}/index.html" data-project="{p['slug']}" data-category="{E(p['category'])}" aria-label="{E(p['title'])} — {E(p['category'])}">
      {media_block(p, base, sizes, eager)}
      <span class="card-meta">
        <span class="idx">{i:02d}</span>
        <span class="t">{E(p['title'])}</span>
        <span class="d">{E(p['duration'])}</span>
      </span>
    </a>"""

def featured(p, base=""):
    return f"""<a class="hero-card" href="{base}work/{p['slug']}/index.html" data-project="{p['slug']}" data-category="{E(p['category'])}" aria-label="{E(p['title'])} — {E(p['category'])}">
      {media_block(p, base, '(max-width: 760px) 94vw, 60vw', eager=True)}
      <span class="hero-card-meta">
        <span class="kicker">Featured</span>
        <span class="t">{E(p['title'])}</span>
        <span class="c">{E(p['category'])} · {E(p['duration'])}</span>
      </span>
    </a>"""

HOME_LIMIT = 6

def build_index():
    feat = next((p for p in PROJECTS if p.get("featured")), PROJECTS[0])
    rest = [p for p in PROJECTS if p is not feat]
    shown = rest[:HOME_LIMIT]
    cards = "\n".join(card(p, PROJECTS.index(p) + 1) for p in shown)
    cat_chips = "".join(
        f'<a class="chip" href="work/index.html">{E(c)} <span>{len([p for p in PROJECTS if p["category"] == c]):02d}</span></a>'
        for c in categories())
    more = ""
    if len(PROJECTS) > len(shown) + 1:
        more = f'<p class="more-line"><a class="text-link" href="work/index.html">All {len(PROJECTS)} pieces <span aria-hidden="true">→</span></a></p>'
    body = f"""<main id="main">
  <section class="hero">
    <div class="hero-copy">
      <p class="kicker">{E(SITE['role'])} · {E(SITE['based'])}</p>
      <h1>{E(SITE['headline'])}</h1>
      <p class="sub">{E(SITE['subhead'])}</p>
      <dl class="specs">
        <div><dt>Based</dt><dd>{E(SITE['based'])}</dd></div>
        <div><dt>Now</dt><dd>Head of video, Al-Midan</dd></div>
        <div><dt>Languages</dt><dd>AR · EN · PT</dd></div>
      </dl>
      <p class="avail"><span class="dot" aria-hidden="true"></span>{E(SITE['availability'])}</p>
    </div>
    {featured(feat)}
  </section>
  <div class="section-head"><h2>Selected work</h2><a href="work/index.html">All work <span aria-hidden="true">→</span></a></div>
  <div class="grid grid-home">
{cards}
  </div>
  {more}
  <nav class="cats" aria-label="Sections">{cat_chips}</nav>
  <section class="split">
    <div><p class="kicker">About</p><h2 class="h2">I cut football for a living.</h2></div>
    <div class="prose">
      <p>{E(SITE['about'][0])}</p>
      <p><a class="text-link" href="about/index.html">Full background <span aria-hidden="true">→</span></a></p>
    </div>
  </section>
  <section class="split">
    <div><p class="kicker">Contact</p><h2 class="h2">Tell me what you are making.</h2></div>
    <div class="prose">
      <p>Send the brief, the deadline and the footage you already have. I answer email fastest.</p>
      <p class="contact-links">
        <a class="pill" href="mailto:{E(SITE['email'])}">{E(SITE['email'])}</a>
        <a class="pill ghost" href="tel:{E(SITE['phone'].replace(' ',''))}">{E(SITE['phone'])}</a>
      </p>
    </div>
  </section>
</main>
"""
    page = head(f"{SITE['name']} — {SITE['role']}", SITE['subhead']) + nav("home") + body + foot()
    write("index.html", page)

def build_work():
    cats = categories()
    chips = '<button class="chip is-on" data-filter="all">All <span>' + f"{len(PROJECTS):02d}" + "</span></button>"
    for c in cats:
        n = len([p for p in PROJECTS if p["category"] == c])
        chips += f'<button class="chip" data-filter="{E(c)}">{E(c)} <span>{n:02d}</span></button>'
    cards = "\n".join(card(p, i + 1, "../") for i, p in enumerate(PROJECTS))
    body = f"""<main id="main">
  <section class="page-head">
    <p class="kicker">Work</p>
    <h1 class="h1">{len(PROJECTS)} pieces, cut to length.</h1>
    <p class="sub">{E(", ".join(cats[:-1]) + " and " + cats[-1])}. Hover a card to see it move.</p>
  </section>
  <div class="filters" role="group" aria-label="Filter work by type">{chips}</div>
  <div class="grid grid-work" id="grid">
{cards}
  </div>
  <p class="empty" hidden>Nothing in that section yet.</p>
  <p class="archive"><a href="{E(SITE['archive'])}" target="_blank" rel="noopener">Full archive on Drive <span aria-hidden="true">↗</span></a><span class="archive-note">Every piece, including the ones not on this page.</span></p>
</main>
"""
    page = head(f"Work — {SITE['name']}", "Selected video work.", "../") + nav("work", "../") + body + foot("../")
    write("work/index.html", page)

def build_project(p, i):
    others = [q for q in PROJECTS if q is not p]
    nxt = others[0]
    related = [q for q in PROJECTS if q["category"] == p["category"] and q is not p]
    rel_html = ""
    if related:
        rel_html = '<div class="grid grid-2">' + "".join(card(q, PROJECTS.index(q) + 1, "../../") for q in related) + "</div>"
    meta = []
    meta.append(("Type", p["category"]))
    if p.get("client"): meta.append(("For", p["client"]))
    meta.append(("Length", p["duration"]))
    meta.append(("Format", p["format"]))
    rows = "".join(f"<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>" for k, v in meta)
    poster = f"../../media/{p['poster']}"

    prev = f"../../media/{p['preview']}"
    play_btn = ""
    if p.get("preview"):
        play_btn = ('<button class="play" type="button" data-src="' + prev + '" data-external="0" data-title="'
                    + E(p["title"]) + '" aria-label="Play ' + E(p["title"]) + '">'
                    '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.6v12.8c0 .8.9 1.3 1.6.9l10-6.4a1 1 0 0 0 0-1.8l-10-6.4C8.9 4.3 8 4.8 8 5.6z"/></svg></button>')
    body = f"""<main id="main">
  <article class="project">
    <p class="back"><a href="../index.html"><span aria-hidden="true">←</span> All work</a></p>
    <div class="player" style="--ar:{p['aspect']};aspect-ratio:{p['aspect']}">
      <img src="{poster}" alt="" style="object-position:{p.get('position','50% 50%')}">
      {play_btn}
    </div>
    <div class="project-head">
      <h1>{E(p['title'])}</h1>
      <p class="sub">{E(p['summary'])}</p>
    </div>
    <div class="project-body">
      <div class="prose"><p>{E(p['body'])}</p></div>
      <dl class="specs specs-v">{rows}</dl>
    </div>
    {f'<section class="related"><p class="kicker">More {E(p["category"])}</p>{rel_html}</section>' if rel_html else ''}
    <nav class="next"><a href="../{nxt['slug']}/index.html">Next: {E(nxt['title'])} <span aria-hidden="true">→</span></a></nav>
  </article>
</main>
"""
    page = head(f"{p['title']} — {SITE['name']}", p["summary"], "../../") + nav("work", "../../") + body + foot("../../")
    write(f"work/{p['slug']}/index.html", page)

def build_about():
    exp = "".join(f"""<li><span class="when">{E(w) if w else '&nbsp;'}</span><span class="what"><strong>{E(org)}</strong> {E(role)}</span></li>""" for w, org, role in SITE["experience"])
    langs = "".join(f"<li><span>{E(a)}</span><span class=\"lvl\">{E(b)}</span></li>" for a, b in SITE["languages"])
    credits = "".join(f"<li>{E(c)}</li>" for c in SITE["credits"])
    paras = "".join(f"<p>{E(x)}</p>" for x in SITE["about"])
    links = []
    if SITE.get("linkedin"): links.append((SITE["linkedin"], "LinkedIn"))
    if SITE.get("behance"): links.append((SITE["behance"], "Behance"))
    if SITE.get("archive"): links.append((SITE["archive"], "Full archive on Drive"))
    elsewhere = "".join(f'<li><a class="text-link" href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a></li>' for u, t in links)
    body = f"""<main id="main">
  <section class="page-head">
    <p class="kicker">About</p>
    <h1 class="h1">{E(SITE['name'])}<span class="h1-ar" lang="ar" dir="rtl">{E(SITE['nameAr'])}</span></h1>
    <p class="sub">{E(SITE['role'])} in {E(SITE['based'])}.</p>
  </section>
  <div class="about-grid">
    <div class="prose">{paras}</div>
    <aside>
      <h2 class="mini">Experience</h2>
      <ul class="timeline">{exp}</ul>
      <h2 class="mini">Languages</h2>
      <ul class="langs">{langs}</ul>
      <h2 class="mini">Credits</h2>
      <ul class="plain">{credits}</ul>
      <h2 class="mini">Education</h2>
      <ul class="plain"><li><strong>{E(SITE['education'][0])}</strong><br>{E(SITE['education'][1])}</li></ul>
      <h2 class="mini">Elsewhere</h2>
      <ul class="plain">{elsewhere}</ul>
    </aside>
  </div>
</main>
"""
    page = head(f"About — {SITE['name']}", "Background, experience and credits.", "../") + nav("about", "../") + body + foot("../")
    write("about/index.html", page)

def build_contact():
    li = f'<a class="pill ghost" href="{E(SITE["linkedin"])}" target="_blank" rel="noopener">LinkedIn</a>' if SITE.get("linkedin") else ""
    body = f"""<main id="main">
  <section class="page-head">
    <p class="kicker">Contact</p>
    <h1 class="h1">Tell me what<br>you are making.</h1>
    <p class="sub">Brief, deadline, footage. I answer email fastest.</p>
  </section>
  <div class="contact-block">
    <a class="mailto" href="mailto:{E(SITE['email'])}">{E(SITE['email'])}</a>
    <p class="contact-links">
      <a class="pill ghost" href="tel:{E(SITE['phone'].replace(' ',''))}">{E(SITE['phone'])}</a>
      <a class="pill ghost" href="{E(SITE['behance'])}" target="_blank" rel="noopener">Behance</a>
      {li}
    </p>
    <p class="note">Based in {E(SITE['based'])}. Working with producers and broadcasters across the Gulf and Egypt.</p>
  </div>
</main>
"""
    page = head(f"Contact — {SITE['name']}", "Get in touch.", "../") + nav("contact", "../") + body + foot("../")
    write("contact/index.html", page)

def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    os.makedirs(os.path.join(OUT, "media"), exist_ok=True)
    for p in PROJECTS:
        f = os.path.join(ROOT, "media", p["poster"])
        if not os.path.isfile(f):
            sys.exit(f"missing poster for {p['slug']}: {p['poster']}")
        shutil.copy2(f, os.path.join(OUT, "media", p["poster"]))
        if p.get("preview") and os.path.isfile(os.path.join(ROOT, "media", p["preview"])):
            shutil.copy2(os.path.join(ROOT, "media", p["preview"]), os.path.join(OUT, "media", p["preview"]))
    build_index()
    build_work()
    for i, p in enumerate(PROJECTS):
        build_project(p, i)
    build_about()
    build_contact()
    # The stats-graphic tool is a standalone page served at /al-hamza/.
    tool_src = os.path.join(ROOT, "al-hamza")
    if os.path.isdir(tool_src):
        shutil.copytree(tool_src, os.path.join(OUT, "al-hamza"))
    print(f"built {len(PROJECTS)} projects into dist/")

if __name__ == "__main__":
    main()
