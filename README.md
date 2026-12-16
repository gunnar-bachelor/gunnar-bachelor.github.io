# Parallax: a static, media-first blog

Zero-dependency static blog for GitHub Pages. Python 3.12+ standard library only.

```bash
python3 build.py --serve     # build to _site/ and preview at http://localhost:8000
python3 build.py --watch --serve --port 8765   # rebuild on every change; open pages reload themselves
```

## Deploying to GitHub Pages
1. Push this folder as its own repo.
2. In the repo, go to **Settings → Pages → Source** and choose **GitHub Actions**.
3. Edit `config.json`: set `site_url` (used in the RSS feed and og:image) and `base_path` (used only by 404.html). For a user site (`you.github.io`) use `"/"`; for a project site use `"/repo-name/"`.

Every push to `main` rebuilds and deploys via `.github/workflows/pages.yml`. All other links are relative, so the site works at any path.

## Writing posts
Each post is a file in `content/posts/YYYY-MM-DD-slug.md`:

```markdown
---
title: My Post
subtitle: Optional deck line
date: 2026-12-15
kind: photo            # photo | video | essay | mixed (index filters; essay shows as "Text")
tags: [travel, photography]
cover: /media/img/cover.jpg
cover_video: /media/video/clip.mp4   # optional: autoplay hero + hover preview on cards
featured: true                       # optional: pin as homepage hero
draft: true                          # optional: skip when building
---
```

Put files in `static/media/` and reference them as `/media/...`.

| Block | Syntax |
|---|---|
| Image + caption | `![alt](/media/img/x.jpg "Caption")` |
| Gallery (4:5 grid) | `:::gallery` … image lines … `:::` |
| Video with controls | `::video src="/media/video/x.mp4" caption="…"` (poster: same-name `.jpg`, or `poster="…"`) |
| Silent GIF-style loop | `::loop src="/media/video/x.mp4" caption="…"` |
| YouTube / Vimeo | `::youtube id="VIDEO_ID"` / `::vimeo id="123"` |
| Before/after slider | `::compare before="/a.jpg" after="/b.jpg" caption="…"` |
| Pull quote / note | `:::pullquote` … `:::` / `:::note` … `:::` |

There is also standard Markdown: headings, lists, quotes, code fences, links, and **bold**/*italic*. Raw HTML passes through.

Open **"A Tour of Every Block"** on the site for a live style guide.

## Video tips
GitHub has a 100 MB per-file limit, and Pages sites should stay under about 1 GB. Encode web-friendly H.264:
```bash
ffmpeg -i in.mov -vf scale=1280:-2 -c:v libx264 -crf 26 -preset slow -movflags +faststart -an out.mp4
```
For long or large videos, upload to YouTube or Vimeo and embed them.

## Design
Swiss/brutalist and dark-only. Blocks sit on a centre axis and the text inside them is flush left. Sans serif only (Inter Tight + Inter), hairline rules, near-black background with one signal red (`--accent`). The index is a 2-column image grid with type filters. Every page uses the same centred column (`--col`) and the same header block: a label line, title, subtitle, and a hairline row (post metadata on posts, filters on the index). The header bar and footer align to the column edges, and the index and tag pages share the same 2-column grid. Posts end with the newsletter signup. All styling is in `static/assets/style.css`, and the variables at the top control the palette, widths and fonts.

## Dummy content
**Coming-soon mode:** the workflow currently runs `python build.py --coming-soon`, which publishes only a holding page (not indexed by search engines). Remove `--coming-soon` from `.github/workflows/pages.yml` to launch the full site. Local builds are unaffected.

`scripts/make_media.sh` and `scripts/make_posts.py` generated the placeholder media and posts. Delete `content/posts/*`, `static/media/*` and `scripts/` once you have real content.

## Newsletter (Listmonk)

A signup form sits between the header and the grid on the index, and at the bottom of every post, the archive, the tags page, each tag page and the About page. It's a plain HTML form that posts to Listmonk's public `/subscription/form` endpoint, so no JavaScript or CORS setup is needed. Configure it in `config.json`:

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
