# A static, media-first blog

Zero-dependency static blog for GitHub Pages. Python 3.12+ standard library only.

```bash
python3 build.py                                # build the full site into _site/
python3 build.py --serve                        # build and preview at http://localhost:8000
python3 build.py --watch --serve --port 8765    # rebuild on every change; open pages reload themselves
python3 build.py --coming-soon                  # build only the holding page
```

## Deploying to GitHub Pages
1. Push this folder as its own repo.
2. In the repo, go to **Settings → Pages → Source** and choose **GitHub Actions**.
3. In `config.json`, set `site_url` (used for canonical URLs, the RSS feed, the sitemap and social previews) and `base_path` (used by `404.html` and the coming-soon page). For a user site (`you.github.io`) use `"/"`; for a project site use `"/repo-name/"`.

Every push to `main` rebuilds and deploys via `.github/workflows/pages.yml`. Page links are relative, so the site works at any path.

### Coming-soon mode
The workflow currently runs `python build.py --coming-soon`, which publishes only a holding page. Search engines are told not to index it. Local builds are unaffected, so you can keep working and pushing.

### Launch checklist
- [ ] Replace the dummy posts and media (see **Dummy content** below), and rewrite `content/pages/about.md`.
- [ ] In `config.json`, set `description`, `tagline` and `footer` (or empty `footer` to hide it).
- [ ] Set your X profile URL in `social` in `config.json`.
- [ ] Fill in the `newsletter` block in `config.json` (see **Newsletter** below).
- [ ] Remove `--coming-soon` from `.github/workflows/pages.yml` and push.

## Writing posts
Each post is a file in `content/posts/YYYY-MM-DD-slug.md`:

```markdown
---
title: My Post
subtitle: Optional deck line
date: 2026-12-15
kind: photo            # photo | video | essay | mixed (shown as the type label; essay shows as "Text")
tags: [travel, photography]
cover: /media/img/cover.jpg
cover_video: /media/video/clip.mp4   # optional: autoplay cover on the post + hover preview on tiles
excerpt: Optional summary for search results and social previews (defaults to the first paragraph)
draft: true                          # optional: skip when building
---
```

Pages (such as About) are Markdown files in `content/pages/`, published at `/<filename>/`.

Put files in `static/media/` and reference them as `/media/...`.

| Block | Syntax |
|---|---|
| Image + caption | `![alt](/media/img/x.jpg "Caption")` |
| Gallery (square grid, two across) | `:::gallery` … image lines … `:::` |
| Video with controls | `::video src="/media/video/x.mp4" caption="…"` (poster: same-name `.jpg`, or `poster="…"`) |
| Silent GIF-style loop | `::loop src="/media/video/x.mp4" caption="…"` |
| YouTube / Vimeo | `::youtube id="VIDEO_ID"` / `::vimeo id="123"` |
| Before/after slider | `::compare before="/a.jpg" after="/b.jpg" caption="…"` |
| Pull quote / note | `:::pullquote` … `:::` / `:::note` … `:::` |

There is also standard Markdown: headings, lists, quotes, code fences, links, and **bold**/*italic*. Raw HTML passes through. Every block is the width of the column.

Open **"A Tour of Every Block"** on the site for a live style guide.

## Video tips
GitHub has a 100 MB per-file limit, and Pages sites should stay under about 1 GB. Encode web-friendly H.264:
```bash
ffmpeg -i in.mov -vf scale=1280:-2 -c:v libx264 -crf 26 -preset slow -movflags +faststart -an out.mp4
```
For long or large videos, upload to YouTube or Vimeo and embed them.

## Newsletter (Listmonk)
A signup form sits under the header on the index, and at the bottom of every post, the archive, the tags pages and the About page. It's a plain HTML form that posts to Listmonk's public `/subscription/form` endpoint, so no JavaScript or CORS setup is needed. Configure it in `config.json`:

```json
"newsletter": {
  "listmonk_url": "https://lists.example.com",
  "lists": ["your-list-uuid"],
  "heading": "Newsletter",
  "text": "New entries by email…"
}
```

- Find the list UUID in Listmonk under **Lists → (your list)**. The list must be **Public** to accept form signups. Use **Double opt-in** so subscribers confirm by email.
- After submitting, visitors land on Listmonk's own confirmation page.
- Remove the `newsletter` block (or empty `listmonk_url`) to hide the forms.

## Social links
Links in the header after the nav, from `social` in `config.json`. Web links open in a new tab and carry `rel="me"`; `mailto:` links open the visitor's mail app. Add more entries in the same shape; entries with an empty `url` are hidden.

```json
"social": [
  { "label": "X", "url": "https://x.com/your_handle" },
  { "label": "Email", "url": "mailto:you@example.com" }
]
```

## Design
Swiss/brutalist and dark only. Sans serif only (Inter Tight + Inter), hairline rules, a near-black background and one signal red (`--accent`). Every page uses the same centred column (`--col`) with flush-left text, and the same header block: a label line, title and subtitle (plus date, reading time and tags on posts). The header bar and footer align to the column edges. The index and tag pages are a 2-column grid of square image tiles. All styling is in `static/assets/style.css`, and the variables at the top control the palette, widths and fonts.

## What gets built
`_site/` contains the pages, `feed.xml` (RSS, latest 20 posts), `sitemap.xml`, `robots.txt` and `404.html`. Every page has a canonical URL and Open Graph/Twitter preview tags.

## Dummy content
`scripts/make_media.sh` and `scripts/make_posts.py` generated the placeholder media and posts. Delete `content/posts/*`, `static/media/*` and `scripts/` once you have real content.
