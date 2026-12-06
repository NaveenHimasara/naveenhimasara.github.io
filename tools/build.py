"""Build the portfolio site.

    python tools/build.py

Reads  site.json  and  projects/<slug>/project.json,
finds pictures in  projects/<slug>/images/  and videos in  projects/<slug>/videos/  by itself,
and writes  index.html  and  projects/<slug>/index.html.

To add a picture or video: drop the file into that project's images/ or videos/ folder and run this
script again. Files are shown in name order (start names with 01-, 02- ... to choose the order).
A caption can be set in project.json -> "captions": {"file name": "caption"}.
A video poster is a picture with the same name in videos/ (e.g. walk.mp4 + walk.jpg).
Only Python's standard library is used.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "projects"
DRAWINGS = ROOT / "drawings"
DRAW_COL = "#22d3ee"
import hashlib as _hl
ASSET_V = _hl.md5(b"".join((Path(__file__).resolve().parent.parent / "assets" / f).read_bytes() for f in ("site.css", "site.js", "viewer.js"))).hexdigest()[:8]
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}
VID_EXT = {".mp4", ".webm", ".mov"}
CATS = {
    "research": ("Research", "#fb923c"),
    "robotics": ("Robotics", "#34d399"),
    "vision": ("AI Vision", "#60a5fa"),
    "agents": ("AI Agents & Bots", "#a78bfa"),
    "embedded": ("Embedded & PCB", "#fbbf24"),
    "iot": ("IoT Systems", "#2dd4bf"),
    "tools": ("Tools & Systems", "#f472b6"),
    "apps": ("Apps", "#a3e635"),
}
LINKED = {"research", "apps"}   # categories with their own anchor (#research, #apps) and a clickable skill tile
QUESTIONS = [
    ("problem", "What problem was I trying to solve?", "target"),
    ("why", "Why did I develop this project?", "spark"),
    ("challenge", "What was technically challenging?", "mountain"),
    ("contribution", "What exactly was my contribution?", "hand"),
    ("tech", "What technologies and engineering skills did I use?", "chip"),
    ("value", "What makes this project valuable?", "gem"),
    ("result", "What was the final result?", "flag"),
]
ICONS = {
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',
    "flask": '<path d="M9 3h6M10 3v6L4.5 18.5A1.6 1.6 0 006 21h12a1.6 1.6 0 001.5-2.5L14 9V3"/><path d="M7.5 14h9"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/>',
    "mountain": '<path d="M3 20l6-10 4 6 3-4 5 8z"/><path d="M9 10l1.5 2.5"/>',
    "hand": '<path d="M8 13V5.5a1.5 1.5 0 013 0V12m0-1V4.5a1.5 1.5 0 013 0V12m0-.5V6a1.5 1.5 0 013 0v8a7 7 0 01-7 7h-.5A6.5 6.5 0 015 15.5L3.6 12a1.5 1.5 0 012.6-1.5L8 13"/>',
    "chip": '<rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/>',
    "gem": '<path d="M6 3h12l4 6-10 12L2 9z"/><path d="M2 9h20M9 3l3 18M15 3l-3 18"/>',
    "flag": '<path d="M5 21V4m0 0h11l-2 4 2 4H5"/>',
    "back": '<path d="M15 18l-6-6 6-6"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "github": '<path d="M9 19c-4 1.5-4-2-6-2.5m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 00-1.3-3.2 4.2 4.2 0 00-.1-3.2s-1-.3-3.4 1.3a11.6 11.6 0 00-6 0C6.8 2.3 5.7 2.6 5.7 2.6a4.2 4.2 0 00-.1 3.2A4.6 4.6 0 004.3 9c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 014 0v4M12 10v7"/>',
    "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 005 5L15 13l5 2v4a2 2 0 01-2 2A16 16 0 013 6a2 2 0 012-2"/>',
    "wifi": '<path d="M2 9a15 15 0 0120 0M5 12.5a10 10 0 0114 0M8.5 16a5 5 0 017 0"/><circle cx="12" cy="19.5" r="1"/>',
    "play": '<path d="M7 4l13 8-13 8z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "robot": '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 4v4M9 13v.01M15 13v.01M9 16.5h6M2 12v3M22 12v3"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "chat": '<path d="M21 12a8 8 0 01-11.6 7.1L4 20l1-4.6A8 8 0 1121 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/>',
    "board": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h4v4H7zM15 8v8M7 16h4M3 10h-1M3 14h-1M22 10h-1M22 14h-1"/>',
    "ruler": '<path d="M3 17L17 3l4 4L7 21z"/><path d="M7 13l2 2M10 10l2 2M13 7l2 2"/>',
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 018 0v4"/>',
    "mobile": '<rect x="6.5" y="2" width="11" height="20" rx="2.5"/><path d="M10.5 18.5h3"/>',
    "tool": '<path d="M14.7 6.3a4 4 0 00-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 005.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
}
CAT_ICON = {"robotics": "robot", "vision": "eye", "agents": "chat", "embedded": "board", "iot": "wifi", "tools": "tool", "drawings": "ruler", "research": "flask", "apps": "mobile"}


def esc(s):
    return html.escape(str(s), quote=True)


def icon(name, size=22, cls="ic"):
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')


def nice_name(fname):
    s = re.sub(r"^\d+[-_ ]*", "", Path(fname).stem)
    return s.replace("_", " ").replace("-", " ").strip().capitalize()


def rich(value):
    """Answer text: a string (may hold simple inline HTML I wrote) or a list -> bullet list."""
    if isinstance(value, list):
        return "<ul>" + "".join(f"<li>{v}</li>" for v in value) + "</ul>"
    return "".join(f"<p>{p.strip()}</p>" for p in str(value).split("\n\n") if p.strip())


def load_projects():
    items = []
    for pj in sorted(PROJECTS.glob("*/project.json")):
        p = json.loads(pj.read_text(encoding="utf-8"))
        folder = pj.parent
        p["slug"] = folder.name
        imgs = sorted(f.name for f in (folder / "images").glob("*") if f.suffix.lower() in IMG_EXT) \
            if (folder / "images").is_dir() else []
        vids = sorted(f.name for f in (folder / "videos").glob("*") if f.suffix.lower() in VID_EXT) \
            if (folder / "videos").is_dir() else []
        p["_images"] = imgs
        p["_videos"] = []
        for v in vids:
            stem = Path(v).stem
            poster = next((f.name for f in (folder / "videos").glob(stem + ".*") if f.suffix.lower() in IMG_EXT), None)
            p["_videos"].append((v, poster))
        cover = p.get("cover")
        if cover and cover in imgs:
            p["_cover"] = f"images/{cover}"
        elif imgs:
            p["_cover"] = f"images/{imgs[0]}"
        else:
            p["_cover"] = None
        items.append(p)
    items.sort(key=lambda p: (p.get("order", 99), p["title"]))
    return items


def cover_svg(p, w=1200, h=750):
    """A drawn cover for projects that have no picture yet."""
    label, col = CATS[p["category"]]
    ic = ICONS[CAT_ICON[p["category"]]]
    title = esc(p.get("short") or p["title"])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">
<defs><radialGradient id="g1" cx="25%" cy="20%" r="80%"><stop offset="0" stop-color="{col}" stop-opacity=".55"/><stop offset="1" stop-color="#0b1020" stop-opacity="0"/></radialGradient>
<radialGradient id="g2" cx="90%" cy="100%" r="70%"><stop offset="0" stop-color="#3b82f6" stop-opacity=".45"/><stop offset="1" stop-color="#0b1020" stop-opacity="0"/></radialGradient>
<pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#ffffff" stroke-opacity=".05"/></pattern></defs>
<rect width="{w}" height="{h}" fill="#0d1428"/><rect width="{w}" height="{h}" fill="url(#grid)"/>
<rect width="{w}" height="{h}" fill="url(#g1)"/><rect width="{w}" height="{h}" fill="url(#g2)"/>
<g transform="translate({w / 2 - 110},{h / 2 - 170}) scale(9.2)" fill="none" stroke="{col}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round">{ic}</g>
<text x="{w / 2}" y="{h - 120}" text-anchor="middle" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="58" font-weight="700" fill="#e8ecf7">{title}</text>
<text x="{w / 2}" y="{h - 68}" text-anchor="middle" font-family="Segoe UI, Inter, Arial, sans-serif" font-size="28" letter-spacing="6" fill="{col}">{esc(label.upper())}</text>
</svg>'''


def head(title, desc, rel, site, image=None, url=None):
    og_img = f'<meta property="og:image" content="{esc(site["base_url"] + "/" + image)}">' if image else ""
    og_url = f'<meta property="og:url" content="{esc(url)}">' if url else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#0b1020">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{og_img}{og_url}
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{rel}assets/site.css?v={ASSET_V}">
<script defer src="{rel}assets/site.js?v={ASSET_V}"></script>
</head>
<body>
<div class="bg" aria-hidden="true"><span></span><span></span><span></span></div>
'''


def topbar(site, rel, back=False, back_to="projects", back_text="All projects"):
    left = (f'<a class="back" href="{rel}index.html#{back_to}">{icon("back", 20)}<span>{back_text}</span></a>' if back else "")
    return f'''<header class="top">
  <a class="brand" href="{rel}index.html"><span class="mono">NH</span><span class="bname">{esc(site["name"])}</span></a>
  {left}
  <nav class="nav"><a href="{rel}index.html#projects">Projects</a><a href="{rel}index.html#research">Research</a><a href="{rel}index.html#apps">Apps</a><a href="{rel}index.html#skills">Skills</a><a href="{rel}index.html#drawings">Drawings</a><a href="{rel}index.html#about">About</a><a class="btn primary sm" href="{rel}index.html#contact">Contact</a></nav>
</header>
'''


def contact_buttons(site):
    out = []
    if site.get("email"):
        out.append(f'<a class="btn primary" href="mailto:{esc(site["email"])}">{icon("mail", 18)}<span>{esc(site["email"])}</span></a>')
    if site.get("phone"):
        tel = re.sub(r"[^\d+]", "", site["phone"])
        wa = re.sub(r"\D", "", site["phone"])
        out.append(f'<a class="btn" href="https://wa.me/{wa}" target="_blank" rel="noopener">{icon("chat", 18)}<span>WhatsApp</span></a>')
        out.append(f'<a class="btn" href="tel:{tel}">{icon("phone", 18)}<span>{esc(site["phone"])}</span></a>')
    if site.get("linkedin"):
        out.append(f'<a class="btn" href="{esc(site["linkedin"])}" target="_blank" rel="noopener">{icon("linkedin", 18)}<span>LinkedIn</span></a>')
    if site.get("github"):
        out.append(f'<a class="btn" href="{esc(site["github"])}" target="_blank" rel="noopener">{icon("github", 18)}<span>GitHub</span></a>')
    return "".join(out)


def footer(site):
    return f'''<footer class="foot"><p>© {esc(site.get("year", "2026"))} {esc(site["name"])} · {esc(site["title"])} · {esc(site.get("location", ""))}</p>
<p class="muted small">Pictures and videos on this site show my own work. Project source code is private.</p></footer>
<div class="lightbox" id="lightbox" hidden><button class="lb-close" aria-label="Close">✕</button><button class="lb-prev" aria-label="Previous">‹</button><figure><img alt=""><figcaption></figcaption></figure><button class="lb-next" aria-label="Next">›</button></div>
</body></html>
'''


def card_media(p, rel):
    if p["_cover"]:
        return f'<img src="{rel}projects/{p["slug"]}/{p["_cover"]}" alt="{esc(p["title"])}" loading="lazy">'
    return f'<img src="{rel}assets/covers/{p["slug"]}.svg" alt="{esc(p["title"])}" loading="lazy">'


def stats_html(stats, cls="stats", count=None):
    if not stats:
        return ""
    stats = [dict(s, value=str(count)) if s.get("value") == "auto" and count is not None else s for s in stats]
    cells = "".join(f'<div class="stat"><strong data-count="{esc(s["value"])}">{esc(s["value"])}</strong><span>{esc(s["label"])}</span></div>'
                    for s in stats)
    return f'<div class="{cls}">{cells}</div>'


def flow_html(flow):
    if not flow:
        return ""
    steps = "".join(f'<li style="--i:{i}"><span class="fnum">{i + 1}</span><span>{esc(s)}</span></li>' for i, s in enumerate(flow))
    return f'<div class="flow-wrap reveal"><h3 class="mini">How it works</h3><ol class="flow">{steps}</ol></div>'


def chat_html(chat):
    if not chat:
        return ""
    msgs = "".join(f'<div class="msg {esc(m["from"])}" style="--i:{i}">{esc(m["text"])}</div>' for i, m in enumerate(chat["messages"]))
    return f'''<div class="chatmock reveal"><div class="phone"><div class="phead"><span class="pdot"></span><div><b>{esc(chat.get("name", "Assistant"))}</b><small>{esc(chat.get("sub", "online"))}</small></div></div>
<div class="pbody">{msgs}</div></div><p class="muted small center">{esc(chat.get("note", "Illustration of a typical conversation (not a real customer)."))}</p></div>'''


def live_btn(p, rel):
    if not p.get("live"):
        return ""
    return (f'<div class="live-box"><a class="btn primary" href="{rel}apps/{esc(p["live"])}/index.html" target="_blank" rel="noopener">'
            f'{icon("play", 18)}Try it live in your browser</a><span class="muted small">{esc(p.get("live_note", "Opens the real tool in a new tab. Nothing to install."))}</span></div>')


def special_html(p):
    sp = p.get("special")
    if not sp:
        return ""
    pts = "".join(f'<li>{esc(x)}</li>' for x in sp.get("points", []))
    cards = "".join(
        f'<div class="ab-card reveal"><span class="ic">{icon(a.get("icon", "spark"), 26)}</span><b>{esc(a["title"])}</b>'
        f'<ul>{"".join(f"<li>{esc(x)}</li>" for x in a.get("items", []))}</ul></div>'
        for a in sp.get("abilities", []))
    return (f'<section class="special" id="special"><div class="sp-head reveal"><h2>{esc(sp.get("title", "Why it is special"))}</h2>'
            f'<p class="muted">{esc(sp.get("intro", ""))}</p></div>'
            + (f'<ul class="sp-points reveal">{pts}</ul>' if pts else "")
            + (f'<h3 class="sp-sub reveal">{esc(sp.get("abilities_title", "What she can do"))}</h3><div class="ab-grid">{cards}</div>' if cards else "")
            + '</section>')


def build_project(p, projects, site):
    rel = "../../"
    label, col = CATS[p["category"]]
    caps = p.get("captions", {})
    url = f'{site["base_url"]}/projects/{p["slug"]}/'
    og = f'projects/{p["slug"]}/{p["_cover"]}' if p["_cover"] and not p["_cover"].endswith(".svg") else None
    out = [head(f'{p["title"]} · {site["name"]}', p["tagline"], rel, site, og, url), topbar(site, rel, back=True)]
    hero_media = (f'<button class="hero-img zoom" data-src="{esc(p["_cover"])}" data-cap="{esc(caps.get(Path(p["_cover"]).name, p["title"]))}">'
                  f'<img src="{esc(p["_cover"])}" alt="{esc(p["title"])}"></button>') if p["_cover"] else \
        f'<div class="hero-img"><img src="{rel}assets/covers/{p["slug"]}.svg" alt="{esc(p["title"])}"></div>'
    meta = "".join(f'<span><b>{esc(k)}</b>{esc(v)}</span>' for k, v in p.get("meta", {}).items())
    out.append(f'''<main class="pmain" style="--cat:{col}">
<section class="phero">
  <div class="phero-text reveal">
    <a class="pill" href="{rel}index.html#projects" data-cat="{p["category"]}">{icon(CAT_ICON[p["category"]], 16)}{esc(label)}</a>
    <h1>{esc(p["title"])}</h1>
    <p class="lead">{esc(p["tagline"])}</p>
    <div class="meta">{meta}</div>
    {stats_html(p.get("stats"))}
    {live_btn(p, rel)}
  </div>
  <div class="phero-media reveal">{hero_media}</div>
</section>
''')
    rel_cards = []
    for r in p.get("related", []):
        if r.get("drawing"):
            ds = r["drawing"]
            if not (DRAWINGS / ds / "drawing.json").exists():
                continue
            dj = json.loads((DRAWINGS / ds / "drawing.json").read_text(encoding="utf-8"))
            rel_cards.append(f'''<a class="related reveal" href="{rel}drawings/{ds}/index.html" style="--cat:{DRAW_COL}">
  <span class="rel-media"><img src="{rel}drawings/{ds}/cover.webp" alt="{esc(dj["title"])}" loading="lazy" draggable="false"></span>
  <span class="rel-text"><small>{esc(r.get("label", "SolidWorks drawings"))}</small><b>{esc(dj["title"])}</b><span>{esc(r.get("text", dj["tagline"]))}</span></span>
  <span class="rel-go">{icon("arrow", 22)}</span></a>''')
            continue
        q = next((x for x in projects if x["slug"] == r["slug"]), None)
        if not q:
            continue
        rel_cards.append(f'''<a class="related reveal" href="../{q["slug"]}/index.html" style="--cat:{CATS[q["category"]][1]}">
  <span class="rel-media">{card_media(q, rel)}</span>
  <span class="rel-text"><small>{esc(r.get("label", "Related project"))}</small><b>{esc(q["title"])}</b><span>{esc(r.get("text", q["tagline"]))}</span></span>
  <span class="rel-go">{icon("arrow", 22)}</span></a>''')
    if rel_cards:
        out.append('<section class="related-wrap">' + "".join(rel_cards) + '</section>')
    out.append(special_html(p))
    out.append('<section class="media-top">')
    parts = []
    # gallery
    if p["_images"]:
        figs = "".join(
            f'<button class="g-item zoom reveal" data-src="images/{esc(f)}" data-cap="{esc(caps.get(f, nice_name(f)))}">'
            f'<img src="images/{esc(f)}" alt="{esc(caps.get(f, nice_name(f)))}" loading="lazy"><span>{esc(caps.get(f, nice_name(f)))}</span></button>'
            for f in p["_images"])
        parts.append(f'<section class="gallery-sec" id="gallery"><h2 class="sec-title reveal">Pictures</h2><div class="gallery">{figs}</div></section>')
    if p["_videos"]:
        vids = "".join(
            f'<figure class="vid reveal"><video controls preload="none" playsinline {"poster=" + chr(34) + "videos/" + esc(po) + chr(34) if po else ""}>'
            f'<source src="videos/{esc(v)}"></video><figcaption>{esc(caps.get(v, nice_name(v)))}</figcaption></figure>'
            for v, po in p["_videos"])
        vsec = f'<section class="gallery-sec" id="videos"><h2 class="sec-title reveal">Videos</h2><div class="videos">{vids}</div></section>'
        parts.insert(0, vsec) if p.get("videos_first") else parts.append(vsec)
    out.extend(parts)
    out.append('</section>')
    out.append('<div class="details-head reveal"><h2>Project details</h2><p class="muted">The problem, why I built it, the challenges, my contribution, the technology, the value and the result.</p></div>')
    short = ["The problem", "Why I built it", "Technical challenges", "My contribution", "Technology & skills", "Why it is valuable", "Final result"]
    qnav = "".join(f'<a href="#{k}"><span>{i + 1}</span>{esc(short[i])}</a>' for i, (k, q, _) in enumerate(QUESTIONS))
    out.append(f'<div class="qlayout"><nav class="qnav" aria-label="Questions">{qnav}</nav><div class="qcol">')
    out.append(flow_html(p.get("flow")))
    for i, (k, q, ic) in enumerate(QUESTIONS):
        body = rich(p.get(k, ""))
        extra = ""
        if k == "tech" and p.get("tech_tags"):
            extra = '<div class="chips">' + "".join(f"<span>{esc(t)}</span>" for t in p["tech_tags"]) + "</div>"
        if k == "contribution" and p.get("chat"):
            extra = chat_html(p["chat"])
        out.append(f'''<section class="qa reveal" id="{k}"><div class="qhead"><span class="qnum">{i + 1}</span>{icon(ic, 24)}<h2>{esc(q)}</h2></div>
<div class="qbody">{body}{extra}</div></section>''')
    if p.get("credits"):
        out.append(f'<p class="credits muted small">{p["credits"]}</p>')
    out.append("</div></div>")
    # next / previous
    idx = projects.index(p)
    nxt, prv = projects[(idx + 1) % len(projects)], projects[idx - 1]
    out.append(f'''<nav class="pn">
<a class="pn-card reveal" href="../{prv["slug"]}/index.html"><small>Previous project</small><b>{esc(prv["title"])}</b></a>
<a class="pn-card next reveal" href="../{nxt["slug"]}/index.html"><small>Next project</small><b>{esc(nxt["title"])}</b></a>
</nav>
<section class="cta reveal"><h2>Interested in this work?</h2><p class="muted">I am happy to explain the design in more detail or show it running.</p><div class="contact-btns">{contact_buttons(site)}</div></section>
</main>''')
    out.append(footer(site))
    (PROJECTS / p["slug"] / "index.html").write_text("".join(out), encoding="utf-8")


def load_drawings():
    out = []
    for f in sorted(DRAWINGS.glob("*/drawing.json")) if DRAWINGS.exists() else []:
        d = json.loads(f.read_text(encoding="utf-8"))
        sj = f.parent / "sheets.json"
        if not sj.exists():
            print(f"  skip drawing {f.parent.name}: run tools/prep_drawings.py first")
            continue
        d["_sheets"] = json.loads(sj.read_text(encoding="utf-8"))
        out.append(d)
    return sorted(out, key=lambda d: (d.get("order", 99), d["title"]))


def build_drawing(d, drawings, site):
    rel = "../../"
    url = f'{site["base_url"]}/drawings/{d["slug"]}/'
    n = len(d["_sheets"])
    out = [head(f'{d["title"]} · Drawings · {site["name"]}', d["tagline"], rel, site, f'drawings/{d["slug"]}/cover.webp', url),
           topbar(site, rel, back=True, back_to="drawings", back_text="All drawings")]
    meta = "".join(f'<span><b>{k}</b>{esc(v)}</span>' for k, v in
                   [("For", d.get("org", "")), ("Date", d.get("date", "")), ("Made in", "SolidWorks"), ("Sheets", str(n))] if v)
    thumbs = "".join(f'<button aria-label="Sheet {i + 1}"><img src="thumbs/{s["f"]}" alt="" loading="lazy" draggable="false"><i>{i + 1}</i></button>'
                     for i, s in enumerate(d["_sheets"]))
    btn = lambda a, label, txt: f'<button class="vbtn" data-a="{a}" aria-label="{label}" title="{label}">{txt}</button>'
    data = json.dumps({"base": "sheets/", "sheets": d["_sheets"]}, separators=(",", ":"))
    items = "".join(f"<li>{esc(c)}</li>" for c in d.get("contents", []))
    others = "".join(f'<a class="pn-card reveal" href="../{o["slug"]}/index.html"><small>Another drawing set</small><b>{esc(o["title"])}</b></a>'
                     for o in drawings if o is not d)
    out.append(f'''<main class="pmain dmain" style="--cat:{DRAW_COL}">
<section class="dhero reveal">
  <a class="pill" href="{rel}index.html#drawings">{icon("ruler", 16)}Engineering drawing</a>
  <h1>{esc(d["title"])}</h1>
  <p class="lead">{esc(d["tagline"])}</p>
  <div class="meta">{meta}</div>
</section>
<section class="viewer reveal" id="viewer" aria-label="Drawing viewer">
  <div class="vbar">
    <span class="vlabel">Sheet 1 / {n}</span>
    <span class="vtools">{btn("prev", "Previous sheet", "‹")}{btn("next", "Next sheet", "›")}<i class="vsep"></i>{btn("out", "Zoom out", "−")}{btn("in", "Zoom in", "+")}{btn("fit", "Fit sheet", "⤢")}{btn("full", "Full screen", "⛶")}</span>
  </div>
  <div class="vstage"><canvas></canvas><div class="vload">Loading sheet…</div><button class="vshield">{icon("lock", 22)}<span>Click to continue viewing</span></button></div>
  <div class="vthumbs">{thumbs}</div>
  <p class="vhint muted small">{icon("lock", 14)} View only. Scroll or pinch to zoom, drag to move, arrow keys change the sheet.</p>
</section>
<section class="dinfo">
  <div class="reveal"><h2>About this drawing set</h2><p>{esc(d["summary"])}</p></div>
  <div class="reveal"><h3 class="mini">What the {n} sheets contain</h3><ul class="dlist">{items}</ul></div>
</section>
<nav class="pn">{others}</nav>
<section class="cta reveal"><h2>Need a machine designed?</h2><p class="muted">I can take a machine from idea to full SolidWorks drawings ready for fabrication.</p><div class="contact-btns">{contact_buttons(site)}</div></section>
</main>
<script>window.DRAW={data};</script><script defer src="{rel}assets/viewer.js?v={ASSET_V}"></script>''')
    out.append(footer(site))
    (DRAWINGS / d["slug"] / "index.html").write_text("".join(out), encoding="utf-8")


def drawing_cards(drawings, rel=""):
    cards = []
    for d in drawings:
        st = "".join(f'<span><b>{esc(s["value"])}</b> {esc(s["label"])}</span>' for s in (d.get("stats") or [])[:2])
        cards.append(f'''<a class="card reveal" href="{rel}drawings/{d["slug"]}/index.html" data-cat="drawings" style="--cat:{DRAW_COL}" data-text="{esc((d["title"] + " " + d["tagline"] + " solidworks drawing " + d.get("org", "")).lower())}">
  <div class="card-media"><img src="{rel}drawings/{d["slug"]}/cover.webp" alt="{esc(d["title"])}" loading="lazy" draggable="false"><span class="badge">{len(d["_sheets"])} sheets</span></div>
  <div class="card-body"><span class="cat">{icon("ruler", 15)}SolidWorks drawing</span><h3>{esc(d["title"])}</h3><p>{esc(d["tagline"])}</p>
  <div class="cstats">{st}</div><div class="tags"><i>{esc(d.get("tag") or d.get("org", ""))}</i></div></div></a>''')
    return cards


def skills_section(site, projects=()):
    groups = site.get("skillset")
    if not groups:
        return ""
    by_slug = {p["slug"]: p for p in projects}
    pil = []
    for p in site.get("pillars", []):
        proof = "".join(f'<a href="projects/{q}/index.html">{esc(by_slug[q].get("short", by_slug[q]["title"]))}</a>' for q in p.get("proof", []) if q in by_slug)
        if p.get("drawings"):
            proof += '<a href="#drawings" data-goto="drawings">SolidWorks drawings</a>'
        pil.append(f'''<div class="pillar reveal" style="--cat:{p["color"]}">
  <span class="ic">{icon(p["icon"], 30)}</span><h3>{esc(p["title"])}</h3><p>{esc(p["text"])}</p>
  <div class="pl-tools">{"".join(f"<span>{esc(t)}</span>" for t in p["tools"])}</div>
  <div class="pl-proof"><small>See it in</small>{proof}</div></div>''')
    kit = "".join(
        f'<div class="kit-group reveal" style="--cat:{g.get("color", "#fb923c")}"><h4><span class="ic">{icon(g.get("icon", "spark"), 18)}</span>{esc(g["title"])}</h4>'
        f'<div class="kit-chips">{"".join(f"<span>{esc(x)}</span>" for x in g["items"])}</div></div>' for g in groups)
    exp = "".join(f'<li><span class="when">{esc(e["when"])}</span><b>{esc(e["what"])}</b><span class="where">{esc(e["where"])}</span></li>'
                  for e in site.get("experience", []))
    ws = site.get("workshop") or {}
    figs = "".join(f'<button class="g-item zoom reveal" data-src="assets/skills/{esc(f)}" data-cap="{esc(c)}"><img src="assets/skills/{esc(f)}" alt="{esc(c)}" loading="lazy"><span>{esc(c)}</span></button>'
                   for f, c in ws.get("images", []))
    vid = ""
    if ws.get("video"):
        po = ws["video"].rsplit(".", 1)[0] + ".jpg"
        vt = f'<b>{esc(ws["video_title"])}</b>' if ws.get("video_title") else ""
        vid = (f'<figure class="vid reveal sk-vid"><video controls preload="none" playsinline poster="assets/skills/{esc(po)}"><source src="assets/skills/{esc(ws["video"])}"></video>'
               f'<figcaption>{vt}{esc(ws.get("video_caption", ""))}</figcaption></figure>')
    if ws.get("photo"):   # second item next to the video, same row (no extra space)
        ph, pt, pc = ws["photo"]
        vid = (f'<div class="sk-media">{vid}<figure class="vid reveal sk-vid sk-photo"><button class="zoom" data-src="assets/skills/{esc(ph)}" data-cap="{esc(pt + ": " + pc)}">'
               f'<img src="assets/skills/{esc(ph)}" alt="{esc(pt)}" loading="lazy"></button><figcaption><b>{esc(pt)}</b>{esc(pc)}</figcaption></figure></div>')
    hist = "".join(
        (f'<a class="ph-item" href="{esc(h[3])}">' if h[3] else '<div class="ph-item">')
        + f'<b>{esc(h[0])}</b><span>{esc(h[1])}</span><em class="{"ongoing" if h[2] == "Ongoing" else "done"}">{esc(h[2])}</em>'
        + ("</a>" if h[3] else "</div>") for h in site.get("project_history", []))
    n_items = sum(len(g["items"]) for g in groups)
    ld = site.get("leadership") or {}
    lead = ""
    if ld:
        lfigs = "".join(f'<button class="g-item zoom reveal" data-src="assets/skills/{esc(f)}" data-cap="{esc(c)}"><img src="assets/skills/{esc(f)}" alt="{esc(c)}" loading="lazy"><span>{esc(c)}</span></button>'
                        for f, c in ld.get("images", []))
        lpts = "".join(f"<li>{esc(x)}</li>" for x in ld.get("points", []))
        lead = (f'<div class="lead-row"><div class="lead-text reveal"><span class="ic">{icon("hand", 28)}</span><h3>{esc(ld["title"])}</h3><p>{esc(ld["text"])}</p><ul>{lpts}</ul></div>'
                f'<div class="gallery lead-gallery">{lfigs}</div></div>')
    return f'''<section class="skillset" id="skills">
  <div class="sec-head reveal"><h2>Skills</h2><p class="muted">I take a machine from idea to working product myself: the design, the build, the electronics, the code and the AI. Every skill below is backed by a real project on this site.</p></div>
  <h3 class="sk-sub reveal">What I do</h3>
  <div class="pillars">{"".join(pil)}</div>
  <h3 class="sk-sub reveal">Full toolkit <span class="muted">{n_items} skills and tools</span></h3>
  <div class="kit">{kit}</div>
  {lead}
  <div class="sk-lower">
    <div class="sk-exp reveal"><h3>Experience & education</h3><ul>{exp}</ul></div>
    <div class="sk-work"><h3 class="reveal">In the workshop</h3>{vid}<div class="gallery sk-gallery">{figs}</div></div>
  </div>
  {f'<div class="ph reveal"><h3>All my projects</h3><p class="muted small">The full list from my CV. The ones with a page on this site open when you click them.</p><div class="ph-grid">{hist}</div></div>' if hist else ""}
</section>
'''


def build_home(projects, site, drawings=()):
    rel = ""
    out = [head(f'{site["name"]} · {site["title"]}', site["intro_short"], rel, site, site.get("og_image"), site["base_url"] + "/"),
           topbar(site, rel)]
    shows = [p for p in projects if p.get("featured")] + [p for p in projects if not p.get("featured")]

    def slide_img(p, i):
        src = f'projects/{p["slug"]}/{p["_cover"]}' if p["_cover"] else f'assets/covers/{p["slug"]}.svg'
        return f'<img src="{esc(src)}" alt="{esc(p["title"])}">' if i < 2 else f'<img data-src="{esc(src)}" alt="{esc(p["title"])}">'
    slides = "".join(f'<a class="slide{" on" if i == 0 else ""}" href="projects/{p["slug"]}/index.html">{slide_img(p, i)}'
                     f'<span class="slide-cap"><small>{esc(CATS[p["category"]][0])}</small><b>{esc(p["title"])}</b></span></a>'
                     for i, p in enumerate(shows))
    live_n = sum(1 for p in projects if p.get("live"))
    jump_items = [(k, l, c, CAT_ICON[k], sum(1 for p in projects if p["category"] == k)) for k, (l, c) in CATS.items() if any(p["category"] == k for p in projects)]
    jump = "".join(f'<a class="jp" href="#{k}" data-goto="{k}" style="--cat:{c}">{icon(ic, 16)}<span>{esc(l)}</span><b>{n}</b></a>' for k, l, c, ic, n in jump_items)
    if drawings:
        jump += f'<a class="jp" href="#drawings" data-goto="drawings" style="--cat:{DRAW_COL}">{icon("ruler", 16)}<span>SolidWorks Drawings</span><b>{len(drawings)}</b></a>'
    if site.get("skillset"):
        jump += f'<a class="jp" href="#skills" style="--cat:#fb923c">{icon("spark", 16)}<span>Skills</span><b>{sum(len(g["items"]) for g in site["skillset"])}</b></a>'
    if live_n:
        jump += f'<a class="jp" href="#try-live" style="--cat:#f472b6">{icon("play", 16)}<span>Try tools live</span><b>{live_n}</b></a>'
    out.append(f'''<main class="home">
<section class="hero">
  <div class="hero-text reveal">
    <p class="kicker"><span class="live-dot"></span>{esc(site.get("kicker", "Available for projects"))}</p>
    <h1><span class="grad">{esc(site["name"])}</span></h1>
    <p class="role">{esc(site["title"])} · {esc(site["subtitle"])}</p>
    <p class="lead">{esc(site["intro"])}</p>
    <div class="hero-btns"><a class="btn primary" href="#projects">See all {len(projects)} projects {icon("arrow", 18)}</a><a class="btn" href="#contact">{icon("mail", 17)}Contact me</a></div>
    <div class="jump reveal"><div class="jump-head"><h2>What you can explore</h2><p>Click any button to jump straight to that part of my work.</p></div><div class="jump-grid">{jump}</div></div>
    {stats_html([dict(x, value=str(len(drawings))) if x.get("value") == "auto-drawings" else x for x in site.get("stats", [])], "stats big", len(projects))}
  </div>
  <div class="showcase reveal" aria-label="Featured projects">{slides}<div class="sc-bar"><button class="sc-prev" aria-label="Previous project">{icon("back", 16)}</button><span class="sc-count"><b>1</b> / {len(shows)} projects</span><button class="sc-next" aria-label="Next project">{icon("arrow", 16)}</button></div><div class="sc-progress"><i></i></div></div>
</section>
''')
    skills = "".join((f'<a class="skill reveal" href="#{k}" data-goto="{k}" style="--cat:{CATS[k][1]};text-decoration:none;color:inherit">' if k in LINKED
                      else f'<div class="skill reveal" style="--cat:{CATS[k][1]}">')
                     + f'{icon(CAT_ICON[k], 28)}<h3>{esc(CATS[k][0])}</h3><p>{esc(site["skills"][k])}</p>' + ("</a>" if k in LINKED else "</div>")
                     for k in CATS if k in site.get("skills", {}))
    if drawings and site.get("skills", {}).get("drawings"):
        skills += (f'<a class="skill reveal" href="#drawings" data-goto="drawings" style="--cat:{DRAW_COL};text-decoration:none;color:inherit">{icon("ruler", 28)}'
                   f'<h3>Mechanical Design</h3><p>{esc(site["skills"]["drawings"])}</p></a>')
    out.append(f'<section class="skills">{skills}</section>')
    live = [p for p in projects if p.get("live")]
    nmedia = sum(1 for p in projects if p["_images"] or p["_videos"])
    if live:
        tl = "".join(f"""<div class="tl-card reveal"><a class="tl-media" href="projects/{p['slug']}/index.html">{card_media(p, rel)}</a>
  <div class="tl-body"><h3>{esc(p['title'])}</h3><p>{esc(p['tagline'])}</p>
  <div class="tl-btns"><a class="btn primary sm" href="apps/{esc(p['live'])}/index.html" target="_blank" rel="noopener">{icon("play", 15)}Try it live</a><a class="btn sm" href="projects/{p['slug']}/index.html">How I built it</a></div></div></div>""" for p in live)
        out.append(f"""<section class="trylive" id="try-live">
  <div class="sec-head reveal"><h2>Try it yourself</h2><p class="muted">These are my real tools, running in your browser. Open one in a new tab and use it. Your data stays on your own device.</p></div>
  <div class="tl-grid">{tl}</div>
</section>
""")

    cat_keys = [k for k in CATS if any(p["category"] == k for p in projects)]
    chips = (f'<button class="chip on" data-f="all" style="--cat:#e8ecf7">{icon("grid", 18)}<span>All</span><b>{len(projects) + len(drawings)}</b></button>' + "".join(
        f'<button class="chip" data-f="{k}"{f' id="{k}"' if k in LINKED else ""} style="--cat:{CATS[k][1]}">{icon(CAT_ICON[k], 18)}<span>{esc(CATS[k][0])}</span><b>{sum(1 for p in projects if p["category"] == k)}</b></button>'
        for k in cat_keys) + (
        f'<button class="chip" data-f="drawings" id="drawings" style="--cat:{DRAW_COL}">{icon("ruler", 18)}<span>Drawings</span><b>{len(drawings)}</b></button>' if drawings else ""))
    cards = []
    for p in projects:
        label, col = CATS[p["category"]]
        st = "".join(f'<span><b>{esc(s["value"])}</b> {esc(s["label"])}</span>' for s in (p.get("stats") or [])[:2])
        tags = "".join(f"<i>{esc(t)}</i>" for t in (p.get("tech_tags") or [])[:4])
        badge = f'<span class="badge">{esc(p["badge"])}</span>' if p.get("badge") else ""
        cards.append(f'''<a class="card reveal" href="projects/{p["slug"]}/index.html" data-cat="{p["category"]}" style="--cat:{col}" data-text="{esc((p["title"] + " " + p["tagline"] + " " + " ".join(p.get("tech_tags", []))).lower())}">
  <div class="card-media">{card_media(p, rel)}{badge}{('<span class="vbadge">' + icon("play", 12) + " video</span>") if p["_videos"] else ""}{('<span class="vbadge live">' + icon("play", 12) + " try it live</span>") if p.get("live") else ""}</div>
  <div class="card-body"><span class="cat">{icon(CAT_ICON[p["category"]], 15)}{esc(label)}</span><h3>{esc(p["title"])}</h3><p>{esc(p["tagline"])}</p>
  <div class="cstats">{st}</div><div class="tags">{tags}</div></div></a>''')
    by_cat = {}
    for p, c in zip(projects, cards):
        by_cat.setdefault(p["category"], []).append(c)
    def grp_head(k, label, col, ic, n):
        return f'<div class="grp-head" data-grp="{k}" style="--cat:{col}">{icon(ic, 20)}<h3>{esc(label)}</h3><b>{n}</b></div>'
    grouped = []
    for k in cat_keys:
        grouped.append(grp_head(k, CATS[k][0], CATS[k][1], CAT_ICON[k], len(by_cat[k])))
        grouped += by_cat[k]
    if drawings:
        grouped.append(grp_head("drawings", "SolidWorks Drawings", DRAW_COL, "ruler", len(drawings)))
        grouped += drawing_cards(drawings)
    out.append(f'''<section class="projects" id="projects">
  <div class="sec-head reveal"><h2>Projects &amp; Drawings</h2><p class="muted">{len(projects)} projects and {len(drawings)} SolidWorks drawing sets, all my own work, sorted into {len(cat_keys) + (1 if drawings else 0)} groups. Pick a group, or scroll to see them all.</p></div>
  <div class="filters reveal"><small class="pick-label">Choose a category</small><div class="chips-row">{chips}</div></div>
  <div class="grid">{"".join(grouped)}</div>
</section>
''')
    steps = "".join(f'<li class="reveal" style="--i:{i}"><b>{esc(a)}</b><span>{esc(b)}</span></li>' for i, (a, b) in enumerate(site["process"]))
    out.append(skills_section(site, projects))
    out.append(f'''<section class="about" id="about">
  <div class="about-text reveal"><h2>About me</h2>{rich(site["about"])}</div>
  <div class="process reveal"><h3 class="mini">How I work</h3><ol>{steps}</ol></div>
</section>
<section class="cta" id="contact"><h2 class="reveal">Let's talk</h2><p class="muted reveal">{esc(site["contact_text"])}</p><div class="contact-btns reveal">{contact_buttons(site)}</div></section>
</main>''')
    out.append(footer(site))
    (ROOT / "index.html").write_text("".join(out), encoding="utf-8")


def main():
    site = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    projects = load_projects()
    (ROOT / "assets" / "covers").mkdir(parents=True, exist_ok=True)
    for p in projects:
        if p["category"] not in CATS:
            sys.exit(f'{p["slug"]}: unknown category {p["category"]}')
        (ROOT / "assets" / "covers" / f'{p["slug"]}.svg').write_text(cover_svg(p), encoding="utf-8")
        build_project(p, projects, site)
    drawings = load_drawings()
    for d in drawings:
        build_drawing(d, drawings, site)
    build_home(projects, site, drawings)
    print(f"built {len(projects)} project pages, {len(drawings)} drawing pages + index.html")
    for p in projects:
        print(f'  {p["slug"]:28s} {len(p["_images"])} pictures, {len(p["_videos"])} videos')


if __name__ == "__main__":
    main()
