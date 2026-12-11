#!/usr/bin/env python3
"""Build the portfolio homepage and case study pages from content/projects.json.

Run from the project root:  python3 scripts/build.py
Text in [square brackets] is highlighted on the page as a to-do.
See README.md for the list of content blocks.
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "content" / "projects.json").read_text())
SITE, PROJECTS = DATA["site"], DATA["projects"]
IMG = "assets/images/projects/"

ICONS = {
    "grid": '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z"/>',
    "building": '<path d="M4 21V4h10v17M14 9h6v12M7 8h2M7 12h2M7 16h2M17 13h1M17 17h1M3 21h18"/>',
    "school": '<path d="M2 9l10-5 10 5-10 5zM6 11v5c3 2 9 2 12 0v-5"/>',
    "spark": '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5L18 18M6 18l2.5-2.5M15.5 8.5L18 6"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.5 3.4-5 6.5-5s5.7 1.5 6.5 5M16 4.5a3.5 3.5 0 0 1 0 7M18.5 15c1.6.7 2.6 2.4 3 5"/>',
    "briefcase": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l5 5"/>',
    "wand": '<path d="M13 7 8.7 2.7a2.41 2.41 0 0 0-3.4 0L2.7 5.3a2.41 2.41 0 0 0 0 3.4L7 13M8 6l2-2M18 16l2-2M17 11l4.3 4.3c.94.94.94 2.46 0 3.4l-2.6 2.6c-.94.94-2.46.94-3.4 0L11 17M21.17 6.81a1 1 0 0 0-3.98-3.99L3.84 16.17a2 2 0 0 0-.5.83l-1.32 4.35a.5.5 0 0 0 .62.62l4.35-1.32a2 2 0 0 0 .83-.5zM15 5l4 4"/>',
    "trend": '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V17h5v-1.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3z"/>',
    "image": '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-9 9"/>',
    "play": '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M10 9l5 3-5 3z"/>',
    "alert": '<path d="M12 3l9.5 17h-19zM12 10v4M12 17v.5"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
}
CHAPTER_ICON = [("overview", "info"), ("who it", "users"), ("role", "briefcase"), ("discover", "search"), ("solution", "wand"),
                ("result", "trend"), ("reflect", "bulb"), ("motion", "play"), ("display", "image")]


def icon(name, cls="icon"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def chapter_icon(title):
    t = title.lower()
    return next((i for k, i in CHAPTER_ICON if k in t), "image")


def t(s):
    """Escape text, highlight [placeholders], support *emphasis* and **bold** (both render semi-bold)."""
    s = html.escape(str(s), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*(.+?)\*", r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]", r'<mark class="todo">[\1]</mark>', s)
    return s


def accent(s, tone="1"):
    """Render 'Selected *work*' with the starred words picked out in accent colour."""
    s = html.escape(s, quote=False)
    return re.sub(r"\*(.+?)\*", rf'<em class="accent accent--{tone}">\1</em>', s)


def img(src, alt, prefix):
    return f'<img src="{prefix}{IMG}{src}" alt="{html.escape(alt)}" loading="lazy">'


def ver(rel):
    """Short content hash so browsers re-download CSS/JS after every change."""
    import hashlib
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]


# --------------------------------------------------------------------------- shell

def social_extra(prefix):
    """Absolute og:image needs the live domain: set site.url in projects.json once it's known."""
    url = SITE.get("url", "").rstrip("/")
    if not url:
        return ""
    return f'\n  <meta property="og:image" content="{url}/assets/og-image.jpg">'


def newtab(name):
    """The CV and external profiles open in a new tab, so the portfolio stays open behind them."""
    return ' target="_blank" rel="noopener"' if name in ("CV", "LinkedIn") else ""


def head(title, desc, prefix, active=""):
    nav = [("Work", f"{prefix}index.html#work"), ("About me", f"{prefix}about.html"),
           ("CV", f"{prefix}{SITE['cv']}")] + [(n, u) for n, u in SITE["links"]]
    cur = ' aria-current="page"'
    links = "".join(
        f'<li><a class="nav__link"{cur if n == active else ""} href="{u}"{newtab(n)}>{html.escape(n)}</a></li>'
        for n, u in nav)
    mobile_links = "".join(
        f'<a class="nav-mobile__item"{cur if n == active else ""} href="{u}"{newtab(n)}>{html.escape(n)}</a>' for n, u in nav)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="theme-color" content="#f7f7f5" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#111112" media="(prefers-color-scheme: dark)">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="{html.escape(SITE['name'])}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta name="twitter:card" content="summary_large_image">{social_extra(prefix)}
  <link rel="icon" href="{prefix}assets/icons/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preconnect" href="https://api.fontshare.com" crossorigin>
  <link href="https://api.fontshare.com/v2/css?f[]=clash-display@500,600&display=swap" rel="stylesheet">
  <link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{prefix}css/tokens.css?v={ver("css/tokens.css")}">
  <link rel="stylesheet" href="{prefix}css/styles.css?v={ver("css/styles.css")}">
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="container site-header__inner">
      <a class="brand" href="{prefix}index.html"><img class="brand__avatar" src="{prefix}assets/images/avatar.jpg" alt="" width="28" height="28">{html.escape(SITE['name'])}</a>
      <nav class="nav" aria-label="Primary">
        <ul class="nav__list">{links}</ul>
        <button class="theme-toggle" type="button" data-theme-toggle aria-label="Toggle dark mode">
          <span class="theme-toggle__thumb" aria-hidden="true"></span>
          <svg class="theme-toggle__icon theme-toggle__icon--moon" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>
          <svg class="theme-toggle__icon theme-toggle__icon--sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor" stroke="none"/><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></svg>
        </button>
        <button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav-mobile">
          <span class="nav-toggle__bar"></span><span class="nav-toggle__bar"></span><span class="nav-toggle__bar"></span>
        </button>
      </nav>
    </div>
    <nav class="nav-mobile" id="nav-mobile" aria-label="Primary">{mobile_links}</nav>
  </header>
"""


def foot(prefix):
    return f"""  <footer class="site-footer">
    <div class="container site-footer__inner">
      <span>© <span data-year></span> {html.escape(SITE['name'])}</span>
    </div>
  </footer>
  <script src="{prefix}js/main.js?v={ver("js/main.js")}"></script>
</body>
</html>
"""


def metrics_row(items, cls="stats"):
    cells = "".join(
        f'<div class="stat"><div class="stat__value">{t(v)}</div><div class="stat__label">{t(l)}</div></div>'
        for v, l in items)
    return f'<div class="{cls}">{cells}</div>'


# --------------------------------------------------------------------------- blocks

def flow_html(steps, label=None, tone=""):
    """Horizontal user flow. A step can be a string, or [title, note], or {'branch': [...]}."""
    parts = []
    for i, s in enumerate(steps):
        if i:
            parts.append('<span class="flow__arrow" aria-hidden="true">→</span>')
        if isinstance(s, dict) and "branch" in s:
            opts = "".join(f'<span class="flow__node flow__node--small">{t(o)}</span>' for o in s["branch"])
            parts.append(f'<span class="flow__branch">{opts}</span>')
            continue
        title, note = (s, "") if isinstance(s, str) else (s[0], s[1])
        hl = " flow__node--hl" if title.startswith("!") else ""
        title = title.lstrip("!")
        n = f'<small>{t(note)}</small>' if note else ""
        parts.append(f'<span class="flow__node{hl}">{t(title)}{n}</span>')
    lab = f'<p class="label">{t(label)}</p>' if label else ""
    return f'<div class="flow {tone}">{lab}<div class="flow__track">{"".join(parts)}</div></div>'


def journey_html(j):
    """Journey map: stage columns; rows for doing, thinking, an emotion curve, pain point and what I designed."""
    st = j["stages"]
    n = len(st)
    faces = {-2: "😣", -1: "😕", 0: "😐", 1: "🙂", 2: "😄"}
    def row(key, label, cls="", ico=""):
        cells = "".join(f'<div class="jm__cell {cls}">{ico}<span>{t(s.get(key, ""))}</span></div>' for s in st)
        return f'<div class="jm__label">{label}</div>{cells}'
    head = '<div class="jm__label"></div>' + "".join(
        f'<div class="jm__stage"><span class="jm__num">{i+1}</span><b>{t(s["name"])}</b></div>' for i, s in enumerate(st))
    # emotion curve: scores -2..2 → y in a 0..100 box; smooth cubic path between stage centres
    W = n * 100
    pts = [(i * 100 + 50, 50 - s["feeling"] * 20) for i, s in enumerate(st)]
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        d += f" C{mx},{y0} {mx},{y1} {x1},{y1}"
    area = d + f" L{pts[-1][0]},50 L{pts[0][0]},50 Z"
    svg = (f'<svg class="jm__curve" viewBox="0 0 {W} 100" preserveAspectRatio="none" aria-hidden="true">'
           f'<defs><clipPath id="jmUp"><rect x="0" y="0" width="{W}" height="50"/></clipPath>'
           f'<clipPath id="jmDown"><rect x="0" y="50" width="{W}" height="50"/></clipPath></defs>'
           f'<rect x="0" y="0" width="{W}" height="50" class="jm__zone jm__zone--up"/>'
           f'<line x1="0" y1="50" x2="{W}" y2="50" class="jm__axis"/>'
           f'<path d="{area}" class="jm__area jm__area--up" clip-path="url(#jmUp)"/>'
           f'<path d="{area}" class="jm__area jm__area--down" clip-path="url(#jmDown)"/>'
           f'<path d="{d}" class="jm__line"/></svg>')
    marks = "".join(
        f'<span class="jm__face jm__face--{"pos" if s["feeling"] > 0 else "neg" if s["feeling"] < 0 else "mid"}" '
        f'style="left:{x / n}%;top:calc(12px + (100% - 24px) * {y / 100})" title="{t(s["name"])}">{faces[s["feeling"]]}</span>'
        for (x, y), s in zip(pts, st))
    feel = (f'<div class="jm__label">Feeling</div><div class="jm__feel" style="grid-column: span {n}">'
            f'<span class="jm__scale jm__scale--up">Positive</span><span class="jm__scale jm__scale--down">Frustrated</span>{svg}{marks}</div>')
    persona = ""
    if j.get("persona"):
        persona = (f'<div class="jm__persona"><span class="jm__avatar" aria-hidden="true">{icon("users")}</span>'
                   f'<p><b>{t(j["persona"])}</b> {t(j.get("goal", ""))}</p></div>')
    grid = (f'<div class="jm" style="--cols:{n}">{head}{row("doing", "Doing")}{row("thinking", "Thinking", "jm__cell--quote")}'
            f'{feel}{row("pain", "Pain point", "jm__cell--pain", icon("alert"))}{row("opportunity", "What I designed", "jm__cell--opp", icon("bulb"))}</div>')
    return f'<div class="jm-wrap">{persona}<div class="jm-scroll">{grid}</div></div>'


def swimlane_html(lanes):
    """User flow in swimlanes. Step prefixes: '!' highlight, '?' decision, '>' start/end."""
    rows = []
    for lane in lanes:
        parts = []
        for i, s in enumerate(lane["steps"]):
            if i:
                parts.append('<span class="flow__arrow" aria-hidden="true">→</span>')
            if isinstance(s, dict) and "branch" in s:
                opts = "".join(f'<span class="flow__node flow__node--small">{t(o)}</span>' for o in s["branch"])
                parts.append(f'<span class="flow__branch">{opts}</span>')
                continue
            title, note = (s, "") if isinstance(s, str) else (s[0], s[1])
            cls = "flow__node"
            if title.startswith("!"): cls += " flow__node--hl"
            if title.startswith("?"): cls += " flow__node--decision"
            if title.startswith(">"): cls += " flow__node--terminal"
            title = title.lstrip("!?>")
            n = f"<small>{t(note)}</small>" if note else ""
            parts.append(f'<span class="{cls}">{t(title)}{n}</span>')
        rows.append(f'<div class="lane"><div class="lane__label"><span class="lane__num">{len(rows)+1}</span>{t(lane["stage"])}</div>'
                    f'<div class="flow__track">{"".join(parts)}</div></div>')
    return f'<div class="lanes flow flow--after">{"".join(rows)}</div>'


def block(b, prefix, ch, sub):
    k = next(iter(b))
    v = b[k]
    if k == "p":
        return f"<p>{t(v)}</p>"
    if k == "h":
        sub[0] += 1
        return f'<h3 class="sub"><span>{ch}.{sub[0]}</span>{t(v)}</h3>'
    if k == "lead":
        return f'<p class="lead">{t(v)}</p>'
    if k == "list":
        return "<ul class=\"bullets\">" + "".join(f"<li>{t(x)}</li>" for x in v) + "</ul>"
    if k == "problem":
        return f'<div class="panel panel--problem"><p class="label">{icon("alert")} The problem</p><p class="panel__big">{t(v)}</p></div>'
    if k == "outcomes":
        items = "".join(f'<li><span class="outcomes__icon" aria-hidden="true">↗</span><span>{t(x)}</span></li>' for x in v)
        return f'<div class="panel"><p class="label label--good">{icon("trend")} Outcomes</p><ul class="outcomes">{items}</ul></div>'
    if k == "callout":
        return f'<div class="panel"><p class="label">{t(b.get("label", "Note"))}</p><p>{t(v)}</p></div>'
    if k == "quote":
        return f'<blockquote class="quote">{t(v)}</blockquote>'
    if k == "metrics":
        return metrics_row(v, "stats stats--panel")
    if k == "cards":
        cols = 3 if len(v) % 3 == 0 else 2
        cards = "".join(f'<div class="card"><h4>{t(a)}</h4><p>{t(c)}</p></div>' for a, c in v)
        return f'<div class="cards cards--{cols}">{cards}</div>'
    if k == "table":
        head_ = "".join(f"<th>{t(h)}</th>" for h in v["head"])
        rows = "".join("<tr>" + "".join(f"<td>{t(c)}</td>" for c in r) + "</tr>" for r in v["rows"])
        return f'<div class="table-wrap"><table><thead><tr>{head_}</tr></thead><tbody>{rows}</tbody></table></div>'
    if k == "journey":
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel">{journey_html(v)}</div>{cap}</figure>'
    if k == "swimlanes":
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel">{swimlane_html(v)}</div>{cap}</figure>'
    if k == "steps":
        items = "".join(
            f'<li class="steps__item"><div class="steps__phone">{img(s, ttl, prefix)}</div>'
            f'<p class="steps__title"><span>{i+1}</span>{t(ttl)}</p><p class="steps__note">{t(note)}</p></li>'
            for i, (s, ttl, note) in enumerate(v))
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel"><ol class="steps" style="--n:{len(v)}">{items}</ol></div>{cap}</figure>'
    if k == "images":
        layout = v
        figs = "".join(f"<figure>{img(s, a, prefix)}</figure>" for s, a in b["items"])
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel gallery gallery--{layout}">{figs}</div>{cap}</figure>'
    if k == "compare":
        def side(x, tag):
            phone = " compare__img--phone" if x.get("phone") else ""
            return (f'<figure class="compare__side"><span class="compare__tag compare__tag--{tag.lower()}">{tag}</span>'
                    f'<div class="compare__img{phone}">{img(x["src"], x["alt"], prefix)}</div>'
                    f'<figcaption>{t(x["alt"])}</figcaption></figure>')
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel compare">{side(v["before"], "Before")}{side(v["after"], "After")}</div>{cap}</figure>'
    if k == "devices":
        d, m = v["desktop"], v["mobile"]
        mob = "".join(f'<div class="device__phone">{img(s, a, prefix)}</div>' for s, a in (m if isinstance(m[0], list) else [m]))
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return (f'<figure class="shot"><div class="shot__panel devices"><div class="device__desktop">{img(d[0], d[1], prefix)}</div>'
                f'<div class="device__phones">{mob}</div></div>{cap}</figure>')
    if k == "flows":
        rows = "".join(flow_html(f["steps"], f.get("label"), f.get("tone", "")) for f in v)
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel flows">{rows}</div>{cap}</figure>'
    if k == "stack":
        # Simple layered diagram: [{"label":..,"items":[[title, note, highlight?],..]}, ...]
        rows = ""
        for layer in v:
            boxes = "".join(
                f'<div class="stack__box{" stack__box--me" if len(x) > 2 and x[2] else ""}">'
                f'{"<span class=label>" + t(x[2]) + "</span>" if len(x) > 2 and isinstance(x[2], str) and x[2] != "Me" else ""}'
                f'<strong>{t(x[0])}</strong>' + (f'<small>{t(x[1])}</small>' if x[1] else '') + '</div>' for x in layer["items"])
            rows += f'<div class="stack__row"><span class="stack__label">{t(layer["label"])}</span><div class="stack__boxes">{boxes}</div></div>'
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel stack">{rows}</div>{cap}</figure>'
    if k == "video":
        vids = "".join(
            f'<figure><video src="{prefix}{IMG}{s}" poster="{prefix}{IMG}{p}" controls muted playsinline preload="none"></video><figcaption>{html.escape(c)}</figcaption></figure>'
            for s, p, c in v)
        kind = "squares" if len(v) > 1 else "one"
        return f'<figure class="shot"><div class="shot__panel gallery gallery--{kind}">{vids}</div></figure>'
    if k == "html":
        cap = f'<figcaption>{t(b["caption"])}</figcaption>' if b.get("caption") else ""
        return f'<figure class="shot"><div class="shot__panel">{v}</div>{cap}</figure>'
    raise ValueError(f"Unknown block: {k}")


# --------------------------------------------------------------------------- pages

def mockup(m, prefix, alt=""):
    """Device composite on a tinted stage: a desktop window with one or two phones (or a side panel)
    overlapping it, optional floating callouts; or a staggered row of phones when there is no desktop."""
    src = lambda s: f'{prefix}{IMG}{s}'
    tone = f' mockup--{m["tone"]}' if m.get("tone") else ""
    chips = "".join(
        f'<span class="mockup__chip mockup__chip--{i+1}"><i class="mockup__chip-dot"></i>{t(c)}</span>'
        for i, c in enumerate(m.get("chips", [])))
    if "phones" in m:
        phones = "".join(f'<div class="mockup__phone"><img src="{src(s)}" alt="" loading="lazy"></div>' for s in m["phones"][:3])
        return f'<div class="mockup mockup--phones{tone}" role="img" aria-label="{html.escape(alt)}">{phones}{chips}</div>'
    mobiles = m["mobile"] if isinstance(m["mobile"], list) else [m["mobile"]]
    side = " mockup__mobile--panel" if m.get("panel") else ""
    two = " mockup--two" if len(mobiles) > 1 else ""
    mob = "".join(f'<div class="mockup__mobile mockup__mobile--{i+1}{side}"><img src="{src(s)}" alt="" loading="lazy"></div>'
                  for i, s in enumerate(mobiles[:2]))
    return (f'<div class="mockup{tone}{two}" role="img" aria-label="{html.escape(alt)}">'
            f'<div class="mockup__desktop"><div class="mockup__bar"><i></i><i></i><i></i></div>'
            f'<img src="{src(m["desktop"])}" alt="" loading="lazy"></div>{mob}{chips}</div>')


def work_card(p, i):
    tags = '<span class="dot">·</span>'.join(f"<span>{html.escape(x)}</span>" for x in p["tags"])
    media = p["cover"]
    if isinstance(media, dict):
        media_html = mockup(media, "", p["title"])
    elif isinstance(media, list):
        inner = "".join(f'<img src="{IMG}{s}" alt="" loading="lazy">' for s in media)
        media_html = f'<div class="phone-strip">{inner}</div>'
    else:
        media_html = f'<img src="{IMG}{media}" alt="" loading="{"eager" if i < 2 else "lazy"}">'
    flip = " work-card--flip" if i % 2 else ""
    return f"""      <a class="work-card reveal{flip}" href="work/{p['slug']}.html">
        <div class="work-card__media">{media_html}</div>
        <div class="work-card__body">
          <div class="work-card__meta"><span class="work-card__tags">{tags}</span><span>{t(p['years'])}</span></div>
          <h3 class="work-card__title">{t(p['title'])}</h3>
          <p class="work-card__summary">{t(p['summary'])}</p>
          {metrics_row(p['metrics'], 'stats stats--card')}
        </div>
      </a>
"""


def section_title(text, ico, tone):
    return f'<h2 class="section-title">{icon(ico)}<span class="section-title__text">{accent(text, tone)}</span></h2>'


def logo(name):
    """Inline a company's SVG logo (so it follows the text colour), or fall back to its name."""
    f = ROOT / "assets/images/logos" / (re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + ".svg")
    return f.read_text().strip() if f.exists() else f'<span>{html.escape(name)}</span>'


def build_index():
    cards = "".join(work_card(p, i) for i, p in enumerate(PROJECTS))
    companies = "".join(f'<li>{logo(c)}</li>' for c in SITE["companies"])
    now = "".join(f"<li>{t(x)}</li>" for x in SITE["now"])
    body = f"""  <main id="main">
    <section class="hero container">
      <div class="hero__text">
        <p class="mono hero__loc">{icon('pin')}{t(SITE['location'])}</p>
        <h1 class="hero__title">{accent(SITE['headline'], 'x')}</h1>
        <p class="hero__lede">{t(SITE['intro'])}</p>
        <div class="hero__actions">
          <button class="button button--primary" type="button" data-copy="{html.escape(SITE['email'])}">Copy email</button>
          <a class="button" href="{SITE['cv']}" target="_blank" rel="noopener">View CV</a>
        </div>
      </div>
      <aside class="now-card">
        <p class="label status"><span class="status__dot" aria-hidden="true"></span>Open to work</p>
        <ul>{now}</ul>
      </aside>
    </section>

    <section class="block container" id="work">
      {section_title('Selected *work*', 'grid', '1')}
      <div class="work-list">
{cards}      </div>
    </section>

    <section class="block container">
      {section_title("Companies I've worked *with*", 'building', '3')}
      <ul class="logo-grid">{companies}</ul>
    </section>

    <section class="block container contact" id="contact">
      {section_title("Let's *talk*", 'spark', '1')}
      <div class="panel contact__panel">
        <p class="panel__big">Have a product that needs a designer? I'd love to hear about it.</p>
        <div class="hero__actions">
          <button class="button button--primary" type="button" data-copy="{html.escape(SITE['email'])}">Copy email</button>
          <a class="button" href="{SITE['cv']}" target="_blank" rel="noopener">View CV</a>
        </div>
      </div>
    </section>
  </main>
"""
    (ROOT / "index.html").write_text(head(f"{SITE['name']} — {SITE['role']}", SITE["intro"], "", "Work") + body + foot(""))


def toc_bar(side, label):
    """Mobile chapter navigation: a sticky bar with a Show/Hide button that opens the list."""
    return f'''    <div class="toc-bar">
      <span class="toc-bar__label">{label}</span>
      <button class="toc-bar__toggle" type="button" aria-expanded="false" aria-controls="toc-menu">Show ↓</button>
    </div>
    <nav class="toc-menu" id="toc-menu" aria-label="{label}"><ol>{side}</ol></nav>'''


def build_case(p, prev, nxt):
    chapters = p["chapters"]
    side = "".join(f'<li><a href="#ch-{i+1}">{i+1} {html.escape(c["title"])}</a></li>' for i, c in enumerate(chapters))
    secs = ""
    for i, c in enumerate(chapters):
        sub = [0]
        inner = "".join(block(b, "../", i + 1, sub) for b in c["blocks"])
        secs += f"""        <section class="chapter" id="ch-{i+1}">
          <p class="chapter__kicker">Chapter {i+1}</p>
          <h2 class="chapter__title">{icon(chapter_icon(c['title']))}{t(c['title'])}</h2>
          <div class="prose">{inner}</div>
        </section>
"""
    tags = '<span class="dot">·</span>'.join(f"<span>{html.escape(x)}</span>" for x in p["tags"])
    meta = " · ".join(t(x) for x in p["meta_line"])
    hero = p["hero"]
    if isinstance(hero, dict):
        hero_html = mockup(hero, "../", p["title"])
    elif isinstance(hero, list):
        hero_html = '<div class="phone-strip">' + "".join(f'<img src="../{IMG}{s}" alt="">' for s in hero) + "</div>"
    else:
        hero_html = f'<img src="../{IMG}{hero}" alt="">'
    body = f"""  <main id="main" class="container case">
    <aside class="chapters" aria-label="Chapters">
      <p class="chapters__title">Chapters</p>
      <ol>{side}</ol>
      <a class="chapters__back" href="../index.html#work">← All work</a>
    </aside>
{toc_bar(side, "Chapters")}
    <article class="case__main">
      <a class="back" href="../index.html#work">← All work</a>
      <p class="case__tags">{tags}</p>
      <h1 class="case__title">{t(p['title'])}</h1>
      <p class="case__sub">{t(p['summary'])}</p>
      <p class="case__meta">{meta}</p>
      <div class="case__hero shot__panel">{hero_html}</div>
{secs}      <nav class="pager" aria-label="More projects">
        <a href="{prev['slug']}.html"><span class="label">← Previous</span><strong>{t(prev['title'])}</strong></a>
        <a href="{nxt['slug']}.html" class="pager__next"><span class="label">Next →</span><strong>{t(nxt['title'])}</strong></a>
      </nav>
    </article>
  </main>
"""
    out = head(f"{p['title']} — {SITE['name']}", p["summary"], "../", "Work") + body + foot("../")
    (ROOT / "work" / f"{p['slug']}.html").write_text(out)


def build_about():
    a = SITE.get("about", {})
    jobs = "".join(
        f'<li class="job"><div class="job__head"><div><strong>{t(j[0])}</strong><span>{t(j[1])}</span></div>'
        f'<span class="mono">{t(j[2])}</span></div>' + (f'<p>{t(j[3])}</p>' if len(j) > 3 else "") + "</li>"
        for j in a.get("experience", []))
    secs = [
        ("background", "Background", "".join(f"<p>{t(x)}</p>" for x in a.get("bio", []))),
        ("approach", "How I work", '<div class="cards cards--2">' + "".join(
            f'<div class="card"><h4>{t(h)}</h4><p>{t(x)}</p></div>' for h, x in a.get("approach", [])) + "</div>"),
        ("work-history", "Work history", f'<ul class="jobs">{jobs}</ul>'),
        ("skills", "Skills & tools", '<div class="cards cards--2">' + "".join(
            f'<div class="card"><h4>{t(h)}</h4><p>{t(x)}</p></div>' for h, x in a.get("skills", [])) + "</div>"),
        ("education", "Education", '<ul class="rows">' + "".join(
            f'<li><div><strong>{t(q)}</strong><span>{t(w)}</span></div><span class="mono">{t(y)}</span></li>'
            for q, w, y in a.get("education", [])) + "</ul>"),
        ("open-to-work", "Open to work", '<ul class="now-list">' + "".join(f"<li>{t(x)}</li>" for x in SITE.get("now", [])) + "</ul>"),
    ]
    side = "".join(f'<li><a href="#{i}">{html.escape(n)}</a></li>' for i, n, _ in secs)
    body_secs = "".join(
        f'      <section class="chapter about__section" id="{i}">\n        <h2 class="about__h2">{html.escape(n)}</h2>\n        <div class="prose">{c}</div>\n      </section>\n'
        for i, n, c in secs)
    body = f"""  <main id="main" class="container case about">
    <aside class="chapters" aria-label="Contents">
      <p class="chapters__title">Contents</p>
      <ol>{side}</ol>
    </aside>
{toc_bar(side, "Contents")}
    <article class="case__main">
      <header class="about__intro">
        <div>
          <p class="about__kicker">About me</p>
          <h1 class="about__name">{html.escape(SITE['name'])}</h1>
          <p class="about__role">{t(SITE['role'])} · {t(SITE['location'])}</p>
          <p class="about__lead">{t(a.get('lead', SITE['intro']))}</p>
        </div>
        <img class="about__portrait" src="assets/images/portrait.jpg" alt="Portrait of {html.escape(SITE['name'])}" width="720" height="720">
      </header>
{body_secs}    </article>
  </main>
"""
    (ROOT / "about.html").write_text(head(f"About — {SITE['name']}", SITE["intro"], "", "About me") + body + foot(""))


def build_404():
    """Netlify serves /404.html for unknown URLs. Root-relative links so it works at any depth."""
    body = """  <main id="main" class="container notfound">
    <p class="mono">404</p>
    <h1 class="notfound__title">This page doesn't exist</h1>
    <p class="notfound__text">The link may be old, or the page may have moved.</p>
    <div class="hero__actions"><a class="button button--primary" href="/">Go to the homepage</a><a class="button" href="/#work">See my work</a></div>
  </main>
"""
    (ROOT / "404.html").write_text(head(f"Page not found — {SITE['name']}", SITE["intro"], "/", "") + body + foot("/"))


if __name__ == "__main__":
    (ROOT / "work").mkdir(exist_ok=True)
    build_index()
    build_about()
    n = len(PROJECTS)
    for i, p in enumerate(PROJECTS):
        build_case(p, PROJECTS[(i - 1) % n], PROJECTS[(i + 1) % n])
    build_404()
    print(f"Built index.html and {n} case studies.")
