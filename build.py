#!/usr/bin/env python3
"""Zero-dependency static blog generator (Python 3.12+, standard library only).

    python3 build.py                  # build the full site into _site/
    python3 build.py --serve          # build, then serve on http://localhost:8000
    python3 build.py --watch --serve  # rebuild on every change; open pages reload themselves
    python3 build.py --coming-soon    # build only the holding page (used by the deploy workflow)
    --port N                          # serve on another port

Posts live in content/posts/*.md (front matter + Markdown + media shortcodes),
pages in content/pages/*.md. Everything under static/ is copied verbatim.
Internal links are relative, so the output works at a domain root or a
GitHub Pages project path.
"""
import datetime as dt
import html
import json
import os
import re
import shutil
import struct
import sys
import time
from email.utils import format_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT, STATIC, OUT = ROOT / "content", ROOT / "static", ROOT / "_site"
CFG = json.loads((ROOT / "config.json").read_text())
esc = html.escape
WATCH = "--watch" in sys.argv
# Injected only in --watch builds: poll the build stamp and reload when it changes.
LIVE_RELOAD = """<script>(()=>{let v;setInterval(async()=>{try{const t=await(await fetch("/__build",{cache:"no-store"})).text();if(v&&t!==v)location.reload();v=t}catch(e){}},600)})()</script>"""


# ---------------------------------------------------------------- helpers
def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def parse_front(text):
    meta = {}
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                v = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
            elif v.lower() in ("true", "false"):
                v = v.lower() == "true"
            else:
                v = v.strip("\"'")
            meta[k.strip()] = v
        text = text[m.end():]
    return meta, text.strip("\n")


def link(u, root):
    """Site-absolute paths (/media/x.jpg) become relative to the current page."""
    return root + u[1:] if u.startswith("/") and not u.startswith("//") else u


def image_size(src):
    """Read width/height from a local JPEG/PNG so the browser can reserve space."""
    if not src.startswith("/"):
        return None
    p = STATIC / src[1:]
    try:
        data = p.read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    return None


def attrs(s):
    return dict(re.findall(r'(\w+)="([^"]*)"', s))


# ---------------------------------------------------------------- markdown
def inline(s, root):
    stash = []

    def keep(h):
        stash.append(h)
        return f"\x00{len(stash) - 1}\x00"

    s = re.sub(r"`([^`]+)`", lambda m: keep(f"<code>{esc(m.group(1))}</code>"), s)
    s = re.sub(r'!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)',
               lambda m: keep(img(m.group(2), m.group(1), root)), s)
    s = re.sub(r"\[([^\]]+)\]\((\S+?)\)",
               lambda m: keep(f'<a href="{esc(link(m.group(2), root))}">') + m.group(1) + keep("</a>"), s)
    s = re.sub(r"&(?!#?\w+;)", "&amp;", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    s = re.sub(r"(?<!\w)_(?!\s)(.+?)(?<!\s)_(?!\w)", r"<em>\1</em>", s)
    s = re.sub(r"~~(.+?)~~", r"<del>\1</del>", s)
    s = s.replace(" -- ", " &mdash; ")
    while "\x00" in s:
        s = re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], s)
    return s


def img(src, alt, root, zoom=True):
    size = image_size(src)
    wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
    z = " data-zoom" if zoom else ""
    return (f'<img src="{esc(link(src, root))}" alt="{esc(alt)}"{wh} '
            f'loading="lazy" decoding="async"{z}>')


def figure(inner, caption, cls, root):
    cap = f"<figcaption>{inline(caption, root)}</figcaption>" if caption else ""
    return f'<figure class="{cls}">{inner}{cap}</figure>'


# A trailing {.class} (e.g. the old {.wide}) is still accepted but ignored: everything is column width.
IMG_LINE = re.compile(r'!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)(?:\{\.[\w-]+\})?$')


def shortcode(line, root):
    """::video  ::loop  ::youtube  ::vimeo  ::compare  -- one line each."""
    name, _, rest = line.partition(" ")
    a = attrs(rest)
    cap = a.get("caption", "")
    if name in ("video", "loop"):
        src = a["src"]
        poster = a.get("poster") or re.sub(r"\.\w+$", ".jpg", src)
        poster_attr = f' poster="{esc(link(poster, root))}"' if (STATIC / poster.lstrip("/")).exists() else ""
        flags = ("autoplay muted loop playsinline" if name == "loop"
                 else 'controls playsinline preload="metadata"')
        inner = (f'<video {flags}{poster_attr}><source src="{esc(link(src, root))}" '
                 f'type="video/mp4">Your browser does not support video.</video>')
        return figure(inner, cap, f"media video {name}", root)
    if name in ("youtube", "vimeo"):
        url = (f"https://www.youtube-nocookie.com/embed/{a['id']}" if name == "youtube"
               else f"https://player.vimeo.com/video/{a['id']}")
        inner = (f'<div class="embed"><iframe src="{url}" title="{esc(cap or name)}" loading="lazy" '
                 'allow="accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen" '
                 "allowfullscreen></iframe></div>")
        return figure(inner, cap, "media embed-fig", root)
    if name == "compare":
        inner = (f'<div class="compare" style="--pos:50%">{img(a["after"], "After", root, False)}'
                 f'<div class="compare-before">{img(a["before"], "Before", root, False)}</div>'
                 '<input type="range" min="0" max="100" value="50" aria-label="Drag to compare">'
                 '<span class="compare-label l">Before</span><span class="compare-label r">After</span></div>')
        return figure(inner, cap, "media", root)
    return f"<!-- unknown shortcode {esc(name)} -->"


def container(kind, lines, root):
    """:::gallery / :::note / :::pullquote blocks."""
    if kind.endswith("gallery"):
        items = []
        for ln in lines:
            m = IMG_LINE.match(ln.strip())
            if m:
                alt, src, title = m.group(1), m.group(2), m.group(3)
                cap = f"<figcaption>{inline(title, root)}</figcaption>" if title else ""
                items.append(f"<figure>{img(src, alt, root)}{cap}</figure>")
        return f'<div class="gallery">{"".join(items)}</div>'
    if kind == "pullquote":
        return f'<aside class="pullquote">{inline(" ".join(l.strip() for l in lines), root)}</aside>'
    return f'<aside class="note">{markdown(chr(10).join(lines), root)}</aside>'


LIST = re.compile(r"\s*([-*+]|\d+\.)\s+")


def markdown(text, root):
    lines, out, para, i = text.split("\n"), [], [], 0

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para), root)}</p>")
            para.clear()

    while i < len(lines):
        s = lines[i].strip()
        if not s:
            flush(); i += 1; continue
        if s.startswith("```"):
            flush()
            lang, buf = s[3:].strip(), []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            label = f' data-lang="{esc(lang)}"' if lang else ""
            out.append(f"<pre{label}><code>{esc(chr(10).join(buf))}</code></pre>")
            continue
        if s.startswith(":::"):
            flush()
            kind, buf = s[3:].strip(), []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                buf.append(lines[i]); i += 1
            i += 1
            out.append(container(kind, buf, root))
            continue
        if s.startswith("::"):
            flush(); out.append(shortcode(s[2:], root)); i += 1; continue
        m = re.match(r"(#{1,6})\s+(.*)", s)
        if m:
            flush()
            n = len(m.group(1))
            out.append(f'<h{n} id="{slugify(m.group(2))}">{inline(m.group(2), root)}</h{n}>')
            i += 1; continue
        if re.fullmatch(r"(-{3,}|\*{3,})", s):
            flush(); out.append("<hr>"); i += 1; continue
        if s.startswith(">"):
            flush()
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(re.sub(r"^\s*>\s?", "", lines[i])); i += 1
            out.append(f"<blockquote>{markdown(chr(10).join(buf), root)}</blockquote>")
            continue
        if LIST.match(lines[i]):
            flush()
            tag = "ol" if s[0].isdigit() else "ul"
            items = []
            while i < len(lines) and LIST.match(lines[i]):
                items.append(LIST.sub("", lines[i], count=1)); i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x, root)}</li>" for x in items) + f"</{tag}>")
            continue
        m = IMG_LINE.match(s)
        if m and not para:
            alt, src, title = m.groups()
            out.append(figure(img(src, alt, root), title or "", "media", root))
            i += 1; continue
        if s.startswith("<") and not para:
            buf = []
            while i < len(lines) and lines[i].strip():
                buf.append(lines[i]); i += 1
            out.append("\n".join(buf))
            continue
        para.append(s); i += 1
    flush()
    return "\n".join(out)


# ---------------------------------------------------------------- content model
class Post:
    def __init__(self, path):
        meta, body = parse_front(path.read_text())
        self.meta, self.body = meta, body
        self.slug = meta.get("slug") or re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        self.title = meta["title"]
        self.date = dt.date.fromisoformat(str(meta["date"]))
        self.tags = meta.get("tags", [])
        self.kind = meta.get("kind", "essay")
        self.cover = meta.get("cover", "")
        self.cover_video = meta.get("cover_video", "")
        self.subtitle = meta.get("subtitle", "")
        plain = re.sub(r"(:::?\S.*|!\[.*?\]\(.*?\)|```.*?```|<[^>]+>|[#*_>`\[\]])", " ", body, flags=re.S)
        words = len(plain.split())
        media = len(re.findall(r"(!\[|::video|::youtube|::vimeo|::loop|::compare)", body))
        self.minutes = max(1, round(words / 230 + media * 0.15))
        self.excerpt = meta.get("excerpt") or self._first_para(plain)

    @staticmethod
    def _first_para(plain):
        txt = " ".join(plain.split())
        return txt[:180].rsplit(" ", 1)[0] + "…" if len(txt) > 180 else txt

    def url(self, root):
        return f"{root}posts/{self.slug}/"


# ---------------------------------------------------------------- templates
KIND_LABEL = {"video": "Video", "photo": "Photo", "essay": "Text", "mixed": "Mixed"}


def no(p):
    return f"{p.num:03d}"


def absolute(path):
    """Full public URL for a site path such as 'posts/x/' or '/media/a.jpg'."""
    return CFG["site_url"].rstrip("/") + "/" + path.lstrip("/")


def layout(title, body, root, *, path=None, desc="", image="", cls="", section=""):
    site = CFG["title"]
    full_title = f"{esc(title)} — {esc(site)}" if title != site else esc(site)
    url = esc(absolute(path)) if path is not None else ""
    canonical = (f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">'
                 if url else '<meta name="robots" content="noindex">')
    og = (f'<meta property="og:image" content="{esc(absolute(image))}">\n'
          '<meta name="twitter:card" content="summary_large_image">') if image else ""
    def links(items):
        return "".join(
            f'<a href="{root}{href}"{" aria-current=\"page\"" if key == section else ""}>{label}</a>'
            for key, label, href in items)
    nav = links([("index", "Index", ""), ("archive", "Archive", "archive/"),
                 ("tags", "Tags", "tags/"), ("about", "About", "about/")])
    def contact(item):
        url, label = esc(item["url"]), esc(item["label"])
        if url.startswith("http"):  # external profile: new tab, rel=me for profile verification
            return f'<a href="{url}" rel="me noopener" target="_blank">{label}<span class="ext"> ↗</span></a>'
        return f'<a href="{url}">{label}</a>'  # mailto: and the like
    social = "".join(contact(s) for s in CFG.get("social", []) if s.get("url"))
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{esc(desc or CFG['description'])}">
{canonical}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(site)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc or CFG['description'])}">
{og}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400..700&family=Inter+Tight:wght@500..800&family=JetBrains+Mono:wght@400;600&display=swap">
<link rel="stylesheet" href="{root}assets/style.css">
<link rel="alternate" type="application/rss+xml" title="{esc(site)}" href="{root}feed.xml">
<link rel="icon" href="{root}assets/favicon.svg">
</head>
<body class="{cls}">
<a class="skip" href="#main">Skip to content</a>
<header class="bar">
  <a class="brand" href="{root}">{esc(site)}</a>
  <nav class="nav">{nav}{f'<span class="social">{social}</span>' if social else ""}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <span>{esc(site)} © {dt.date.today().year}</span>
  {f"<span>{esc(CFG['footer'])}</span>" if CFG.get('footer') else ''}
  <a href="{root}feed.xml">RSS</a>
  <a href="#main">Top ↑</a>
</footer>
<dialog class="lightbox" aria-label="Image viewer">
  <button class="lb-close" aria-label="Close">Close</button>
  <button class="lb-prev" aria-label="Previous">←</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-next" aria-label="Next">→</button>
</dialog>
<script src="{root}assets/site.js" defer></script>
{LIVE_RELOAD if WATCH else ""}
</body>
</html>
"""


def tile(p, root):
    prev = (f'<video class="tile-preview" muted loop playsinline preload="none" '
            f'data-src="{esc(link(p.cover_video, root))}"></video>') if p.cover_video else ""
    media = img(p.cover, "", root, False) if p.cover else '<span class="tile-blank"></span>'
    return f"""<article class="tile">
  <a href="{p.url(root)}">
    <div class="tile-media">{media}{prev}
      <span class="tile-hover"><time datetime="{p.date}">{p.date:%d.%m.%Y}</time><span>{p.minutes} min</span></span>
      {'<span class="tile-play" aria-hidden="true"></span>' if p.kind == 'video' else ''}
    </div>
    <p class="tile-cap"><span class="n">{no(p)}</span><span class="t">{esc(p.title)}</span><span class="k">{KIND_LABEL.get(p.kind, '')}</span></p>
  </a>
</article>"""


def grid(posts, root):
    return f'<section class="grid">{"".join(tile(p, root) for p in posts)}</section>'


def page_head(label, title, sub="", extra=""):
    """The header block every page shares: label line, title, optional subtitle and extra row."""
    return f"""<header class="post-head">
  <p class="post-no">{label}</p>
  <h1>{title}</h1>
  {f'<p class="post-sub">{sub}</p>' if sub else ''}
  {extra}
</header>"""


def signup():
    """Newsletter form. Posts to Listmonk's public /subscription/form endpoint (no JS needed)."""
    nl = CFG.get("newsletter") or {}
    if not nl.get("listmonk_url") or not nl.get("lists"):
        return ""
    action = esc(nl["listmonk_url"].rstrip("/") + "/subscription/form")
    lists = "".join(f'<input type="hidden" name="l" value="{esc(u)}">' for u in nl["lists"])
    return f"""<section class="signup">
  <h2 class="label">{esc(nl.get('heading', 'Newsletter'))}</h2>
  <p class="signup-text">{esc(nl.get('text', ''))}</p>
  <form class="signup-form" method="post" action="{action}">
    <input type="hidden" name="nonce">{lists}
    <label class="sr-only" for="signup-email">Email address</label>
    <input id="signup-email" type="email" name="email" required autocomplete="email" placeholder="you@example.com">
    <button type="submit">Subscribe →</button>
  </form>
</section>"""


def render_index(posts):
    root = ""
    body = f"""<div class="sheet">
{page_head(f"Index <span>/ {len(posts)} entries</span>", esc(CFG.get('tagline', CFG['title'])), esc(CFG['description']))}
{signup()}
{grid(posts, root)}
</div>"""
    return layout(CFG["title"], body, root, path="", cls="home", section="index",
                  image=posts[0].cover if posts else "")


def render_post(p):
    root = "../../"
    if p.cover_video:
        cover = (f'<video autoplay muted loop playsinline poster="{esc(link(p.cover, root))}">'
                 f'<source src="{esc(link(p.cover_video, root))}" type="video/mp4"></video>')
    else:
        cover = img(p.cover, p.title, root) if p.cover else ""
    tags = ", ".join(f'<a href="{root}tags/{slugify(t)}/">{esc(t)}</a>' for t in p.tags)

    body = f"""<article class="post sheet">
  <header class="post-head">
    <p class="post-no">No. {no(p)} <span>/ {KIND_LABEL.get(p.kind, '')}</span></p>
    <h1>{esc(p.title)}</h1>
    {f'<p class="post-sub">{esc(p.subtitle)}</p>' if p.subtitle else ''}
    <dl class="post-meta">
      <div><dt>Date</dt><dd><time datetime="{p.date}">{p.date:%d %B %Y}</time></dd></div>
      <div><dt>Reading</dt><dd>{p.minutes} min</dd></div>
      {f'<div><dt>Tags</dt><dd>{tags}</dd></div>' if tags else ''}
    </dl>
  </header>
  {f'<figure class="post-cover">{cover}</figure>' if cover else ''}
  <div class="prose">
{markdown(p.body, root)}
  </div>
  {signup()}
</article>"""
    return layout(p.title, body, root, path=f"posts/{p.slug}/", desc=p.excerpt, image=p.cover, cls="post-page")


def render_tag(tag, posts):
    root = "../../"
    title = tag.capitalize()
    intro = f"{len(posts)} entr{'ies' if len(posts) != 1 else 'y'} tagged {esc(tag)}."
    body = f"""<div class="sheet">
{page_head('Tag <span>/ <a href="../">all tags</a></span>', esc(title), intro)}
{grid(posts, root)}
{signup()}
</div>"""
    return layout(title, body, root, path=f"tags/{slugify(tag)}/", cls="home", section="tags")


def render_archive(posts):
    root = "../"
    rows = []
    year = None
    for p in posts:
        if p.date.year != year:
            year = p.date.year
            rows.append(f'<li class="yr">{year}</li>')
        rows.append(f"""<li><a href="{p.url(root)}">
<span class="n">{no(p)}</span>
<span class="th">{img(p.cover, '', root, False) if p.cover else ''}</span>
<span class="t">{esc(p.title)}</span>
<span class="k">{KIND_LABEL.get(p.kind, '')}</span>
<time datetime="{p.date}">{p.date:%d.%m.%Y}</time></a></li>""")
    body = f"""<div class="sheet">
{page_head(f"Archive <span>/ {len(posts)} entries</span>", "Archive", "Every entry, newest first.")}
<ol class="archive">
<li class="head"><span class="n">No.</span><span class="th"></span><span class="t">Title</span><span class="k">Type</span><span class="d">Date</span></li>
{''.join(rows)}</ol>
{signup()}
</div>"""
    return layout("Archive", body, root, path="archive/", cls="archive-page", section="archive")


def render_tags(tagmap):
    root = "../"
    items = "".join(f'<li><a href="{slugify(t)}/"><span class="t">{esc(t)}</span><span class="c">{len(ps):02d}</span></a></li>'
                    for t, ps in sorted(tagmap.items(), key=lambda kv: (-len(kv[1]), kv[0])))
    body = f"""<div class="sheet">
{page_head(f"Tags <span>/ {len(tagmap)} subjects</span>", "Tags", "Every subject, by number of entries.")}
<ul class="taglist">{items}</ul>
{signup()}
</div>"""
    return layout("Tags", body, root, path="tags/", cls="tags-page", section="tags")


def render_page(path):
    meta, text = parse_front(path.read_text())
    root = "../"
    body = f"""<article class="post page sheet">
  <header class="post-head"><p class="post-no">Page <span>/ {esc(meta['title'])}</span></p><h1>{esc(meta['title'])}</h1>
  {f'<p class="post-sub">{esc(meta["subtitle"])}</p>' if meta.get('subtitle') else ''}</header>
  <div class="prose">{markdown(text, root)}</div>
  {signup() if path.stem == 'about' else ''}</article>"""
    return layout(meta["title"], body, root, path=f"{path.stem}/", desc=meta.get("subtitle", ""),
                  cls="post-page", section=path.stem)


def render_feed(posts):
    base = absolute("")
    items = []
    for p in posts[:20]:
        when = dt.datetime.combine(p.date, dt.time(12), tzinfo=dt.timezone.utc)
        content = markdown(p.body, base)
        items.append(f"""<item><title>{esc(p.title)}</title><link>{base}posts/{p.slug}/</link>
<guid>{base}posts/{p.slug}/</guid><pubDate>{format_datetime(when)}</pubDate>
<description>{esc(content)}</description></item>""")
    return f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel><title>{esc(CFG['title'])}</title><link>{base}</link>
<description>{esc(CFG['description'])}</description>{''.join(items)}</channel></rss>"""


def render_sitemap(paths):
    urls = "".join(f"<url><loc>{esc(absolute(p))}</loc></url>" for p in paths)
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')


def render_404():
    base = CFG.get("base_path", "/")
    body = f"""<div class="sheet">{page_head("Error <span>/ 404</span>", "Not found", f'Nothing here. <a href="{base}">Back to the index →</a>')}</div>"""
    # 404 is served from arbitrary depths, so it needs absolute asset paths.
    return layout("Not found", body, base, cls="nf-page")


# ---------------------------------------------------------------- build
def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def clean_out():
    OUT.mkdir(exist_ok=True)
    for child in OUT.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()


def build():
    clean_out()
    shutil.copytree(STATIC, OUT, dirs_exist_ok=True)
    posts = sorted((Post(f) for f in (CONTENT / "posts").glob("*.md")
                    if not f.name.startswith("_")), key=lambda p: p.date, reverse=True)
    posts = [p for p in posts if not p.meta.get("draft")]
    for n, p in enumerate(reversed(posts), 1):
        p.num = n

    write(OUT / "index.html", render_index(posts))
    for p in posts:
        write(OUT / "posts" / p.slug / "index.html", render_post(p))

    tagmap = {}
    for p in posts:
        for t in p.tags:
            tagmap.setdefault(t, []).append(p)
    write(OUT / "tags" / "index.html", render_tags(tagmap))
    for t, ps in tagmap.items():
        write(OUT / "tags" / slugify(t) / "index.html", render_tag(t, ps))

    write(OUT / "archive" / "index.html", render_archive(posts))
    for page in (CONTENT / "pages").glob("*.md"):
        write(OUT / page.stem / "index.html", render_page(page))
    write(OUT / "feed.xml", render_feed(posts))
    write(OUT / "404.html", render_404())
    pages = ["", "archive/", "tags/"] + [f"{pg.stem}/" for pg in (CONTENT / "pages").glob("*.md")]
    pages += [f"tags/{slugify(t)}/" for t in tagmap] + [f"posts/{p.slug}/" for p in posts]
    write(OUT / "sitemap.xml", render_sitemap(pages))
    write(OUT / "robots.txt", f"User-agent: *\nAllow: /\nSitemap: {absolute('sitemap.xml')}\n")
    (OUT / ".nojekyll").touch()
    if WATCH:
        (OUT / "__build").write_text(str(time.time()))
    print(f"Built {len(posts)} posts, {len(tagmap)} tags → {OUT.relative_to(ROOT)}/")


def build_coming_soon():
    """Holding page for the live site: one page, no posts, no media, not indexed."""
    clean_out()
    (OUT / "assets").mkdir()
    for name in ("style.css", "favicon.svg"):
        shutil.copy(STATIC / "assets" / name, OUT / "assets" / name)
    site, base = esc(CFG["title"]), CFG.get("base_path", "/")
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{site} — Coming soon</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400..700&family=Inter+Tight:wght@500..800&display=swap">
<link rel="stylesheet" href="{base}assets/style.css">
<link rel="icon" href="{base}assets/favicon.svg">
</head>
<body class="soon">
<main id="main">
  <div class="sheet"><header class="post-head"><h1>Coming soon.</h1></header></div>
</main>
</body>
</html>"""
    write(OUT / "index.html", page)
    write(OUT / "404.html", page)
    write(OUT / "robots.txt", "User-agent: *\nDisallow: /\n")
    (OUT / ".nojekyll").touch()
    print(f"Built coming-soon page → {OUT.relative_to(ROOT)}/")


def snapshot():
    """Fingerprint of every source file: (path, mtime, size)."""
    files = [ROOT / "config.json", ROOT / "build.py"]
    for d in (CONTENT, STATIC):
        files += [f for f in d.rglob("*") if f.is_file()]
    return {(str(f), f.stat().st_mtime_ns, f.stat().st_size) for f in files if f.exists()}


def serve(port):
    import functools
    import http.server
    import threading
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(Quiet, directory=str(OUT))
    server = http.server.ThreadingHTTPServer(("", port), handler)
    print(f"Serving on http://localhost:{port}  (Ctrl+C to stop)", flush=True)
    if WATCH:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    else:
        server.serve_forever()


if __name__ == "__main__":
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 8000
    if WATCH:
        try:
            build()
        except Exception as e:  # keep watching even if a post is broken
            print(f"Build failed: {e!r}", flush=True)
        if "--serve" in sys.argv:
            serve(port)
        print("Watching content/, static/, config.json and build.py for changes…", flush=True)
        before = snapshot()
        while True:
            time.sleep(0.4)
            now = snapshot()
            if now != before:
                time.sleep(0.15)  # let editors finish writing
                # Restart the process so changes to build.py and config.json take effect.
                print(f"Change detected ({time.strftime('%H:%M:%S')}), rebuilding…", flush=True)
                os.execv(sys.executable, [sys.executable] + sys.argv)
    build_coming_soon() if "--coming-soon" in sys.argv else build()
    if "--serve" in sys.argv:
        serve(port)
