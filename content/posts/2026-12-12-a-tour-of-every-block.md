---
title: A Tour of Every Block This Blog Can Render
subtitle: Images, galleries, video, loops, embeds, before/after sliders, code and quotes — all in one post, as a living style guide.
date: 2026-12-12
kind: mixed
tags: [meta, guide]
cover: /media/img/img-13.jpg
featured: true
---
This post is a style guide in disguise. Every block that the generator understands appears below at least once, so when you change the design you can open this page and see whether anything broke. Write posts in plain Markdown; the media blocks are one-line shortcodes so they stay readable in a text editor.

## Images

A single image on its own line becomes a figure. The text in quotes becomes the caption, and clicking the image opens the lightbox.

![Pink and orange haze](/media/img/img-01.jpg "A standard figure sits in the text column.")

Every block on this page — images, video, galleries, code — shares one column width and one left edge, so the page reads top to bottom without jumps.

![Swirl](/media/img/img-02.jpg "Images always fill the column.")

## Galleries

Wrap image lines in a `:::gallery` block. Frames are cropped to a uniform 4:5 grid, two across, matching the index.

:::gallery
![](/media/img/img-03.jpg "Gallery frames are")
![](/media/img/img-07.jpg "cropped to 4:5")
![](/media/img/img-05.jpg)
![](/media/img/img-09.jpg "captions sit below")
![](/media/img/img-11.jpg)
![](/media/img/img-08.jpg)
:::

## Video

A `::video` shortcode gives you a native player with a poster frame. Files are self-hosted MP4s, so nothing depends on a third party.

::video src="/media/video/mandelbrot.mp4" caption="Native video with controls. The poster image is picked up automatically if a matching .jpg exists."

`::loop` is for short, silent clips that should behave like a GIF. They autoplay muted, loop, and pause when scrolled off-screen.

::loop src="/media/video/gradients.mp4" caption="A silent loop: better quality and far smaller than an animated GIF."

YouTube and Vimeo work too (privacy-enhanced embeds, lazy loaded):

::youtube id="aqz-KE-bpKQ" caption="An embedded YouTube video (Big Buck Bunny, CC-BY Blender Foundation)."

## Before / after

Drag the handle. It's good for edits, restorations, and "what the scene looked like vs. what the camera saw".

::compare before="/media/img/restore-before.jpg" after="/media/img/restore-after.jpg" caption="Drag to compare the scanned negative with the restored print."

## Text blocks

> Blockquotes are for other people's words. They get a thin red rule.

:::pullquote
Pull quotes are for your own best line, pulled out large so a skimmer catches it.
:::

:::note
**Note blocks** hold asides, equipment lists, or warnings. They can contain *any* Markdown, including [links](/about/) and `inline code`.
:::

Lists work as you'd expect:

- Unordered lists for loose collections
- with **bold**, *italic* and ~~strikethrough~~
- and [links](/archive/)

1. Ordered lists for steps
2. that need to happen in sequence
3. like a recipe

```python
# Code blocks get a language label and fill the column
def develop(film, minutes=9.5, temp_c=20):
    agitate(every=60)
    return film.fix().wash().dry()
```

---

That's everything.
