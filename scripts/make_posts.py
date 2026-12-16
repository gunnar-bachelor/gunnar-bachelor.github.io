#!/usr/bin/env python3
"""Writes ~two dozen placeholder posts into content/posts. Delete when you have real ones."""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "content" / "posts"

P = [
    "I went out before sunrise with one lens and no plan. The streets were still wet from the night, and every surface held a little of the sky. I kept walking until the light changed from blue to gold, and then a little longer, just to see what came after.",
    "There's a particular kind of quiet that happens when you stop trying to make a picture and start waiting for one. The frame fills itself. A cyclist crosses, a shutter rolls up, somebody laughs in a doorway. You only have to be there.",
    "Most of what I know about colour I learned by getting it wrong. Too warm, too cold, too much of everything. Eventually you notice that the best colours are the ones that sit just underneath, holding the picture together without asking for attention.",
    "The camera was secondhand, the film expired, and the light meter optimistic at best. None of that mattered. What mattered was the habit of looking, which is the only piece of equipment that really improves with use.",
    "I keep a small notebook for things that don't make it into photographs: the smell of a bakery at 6am, the sound of a tram turning, a phrase overheard on a bench. Later they turn into captions, or titles, or nothing at all.",
    "Motion is just a photograph that refuses to sit still. When I started making short loops instead of single frames, I began to notice rhythm everywhere: waves, traffic lights, the slow drift of clouds over a ridge.",
    "We set off later than planned, which turned out to be lucky. By the time we reached the pass the fog had lifted, and the whole valley opened up beneath us like a page being turned.",
    "None of these frames are perfect. A few are soft, one is badly tilted, and the best of them was taken by accident while I was adjusting a strap. I've stopped fighting that. The accidents are often where the life is.",
    "Code and photography have more in common than people think. Both reward patience, both punish shortcuts, and both are mostly about deciding what to leave out.",
    "On the last evening, the light did something I've only seen a handful of times: it went pink, then violet, then a strange luminous grey that made everything look hand-tinted. Nobody else on the beach seemed to notice.",
    "I tried to describe the place to a friend afterwards and couldn't. So here are the pictures instead, in roughly the order they were taken, with as little commentary as I can manage.",
    "Simple rules, repeated many times, produce astonishing complexity. That's true of cellular automata, of fractals, of weather, and maybe of most good habits.",
    "The workshop is small, cluttered, and badly lit, and I love it more than any studio I've rented. Everything within reach, nothing precious, plenty of room to make mistakes.",
    "If there's a lesson in any of this, it's to carry the camera even when you don't feel like it. The days you don't feel like it are usually the days something happens.",
    "I printed the whole roll at postcard size and laid it out on the floor. Seen together, the pictures told a different story than any one of them alone: less about places, more about a mood that followed me around all week.",
    "There's a version of this hobby that's all about gear, and I understand the appeal. But the photographs I return to were almost all taken with whatever was in my pocket at the time.",
]
H = ["What I brought", "The first morning", "Getting there", "On light", "A note on process",
     "What went wrong", "Small details", "Afterwards", "The long way round", "How it was made",
     "Looking back", "Things I'd change"]

CODE = '''```rust
// One step of Conway's Game of Life on a wrapping grid
fn step(grid: &Grid) -> Grid {
    let mut next = grid.clone();
    for (x, y) in grid.cells() {
        let n = grid.neighbours(x, y).filter(|c| c.alive).count();
        next.set(x, y, matches!((grid.alive(x, y), n), (true, 2) | (_, 3)));
    }
    next
}
```'''

VIDEOS = ["mandelbrot", "life", "cellauto", "gradients", "sierpinski", "kenburns-a", "kenburns-b"]

POSTS = [
    # (date, title, subtitle, kind, tags, cover, cover_video, recipe)
    ("2026-12-02", "Chasing the Blue Hour Across Lisbon", "Seven hills, one lens, and twenty minutes of perfect light.", "photo", ["travel", "photography"], 16, "kenburns-b", "photo"),
    ("2026-11-24", "A Six-Second Study of Infinite Zoom", "Rendering the Mandelbrot set as a loop, and why fractals never get old.", "video", ["generative", "motion"], None, "mandelbrot", "video"),
    ("2026-11-15", "Notes on Building a Darkroom in a Closet", "Blackout tape, a borrowed enlarger, and a lot of patience.", "essay", ["analog", "diy"], 9, None, "essay"),
    ("2026-11-03", "Field Recording: Morning Market", "Sound, colour, and the choreography of setting up stalls at dawn.", "video", ["travel", "motion"], 1, "kenburns-a", "video"),
    ("2026-10-21", "Twelve Frames From the Coast", "A contact sheet from a windy week by the sea.", "photo", ["photography", "coast"], 22, None, "gallery"),
    ("2026-10-08", "Why I Stopped Editing My Photos", "", "essay", ["photography", "process"], 26, None, "essay"),
    ("2026-09-27", "Cellular Automata as a Sketchbook", "Rule 110 and the joy of systems that draw themselves.", "video", ["generative", "code"], None, "cellauto", "videocode"),
    ("2026-09-12", "The Color of Winter Light", "Low sun, long shadows, and the palette of the coldest months.", "photo", ["color", "photography"], 7, None, "photo"),
    ("2026-08-30", "A Slow Weekend in the Mountains", "Two days, one trail, no signal.", "mixed", ["travel", "outdoors"], 12, "kenburns-a", "mixed"),
    ("2026-08-14", "Before & After: Restoring Old Negatives", "Scanning, cleaning, and colour-correcting a box of family film.", "mixed", ["analog", "process"], 5, None, "compare"),
    ("2026-07-29", "Making a Timelapse With a Cheap Camera", "A thirty-dollar sensor, a Raspberry Pi, and one very patient window.", "video", ["diy", "motion"], 19, "gradients", "video"),
    ("2026-07-11", "Small Rituals for Creative Mornings", "", "essay", ["process", "life"], 31, None, "essay"),
    ("2026-06-25", "Gradients I Can't Stop Looking At", "A collection of soft colour fields, generated and found.", "photo", ["color", "generative"], 14, None, "gallery"),
    ("2026-06-06", "Notes From a Night Train", "Eleven hours, four borders, and a notebook full of half-sentences.", "essay", ["travel", "writing"], 15, None, "essay"),
    ("2026-05-20", "Game of Life, Rendered in Rust", "A weekend project that turned into a screensaver.", "video", ["code", "generative"], None, "life", "videocode"),
    ("2026-05-02", "Portraits of Strangers, Part One", "Asking permission is the hardest part. Everything after is easy.", "photo", ["photography", "people"], 3, None, "gallery"),
    ("2026-04-18", "What a Film Festival Taught Me About Pacing", "", "mixed", ["film", "writing"], 20, None, "embed"),
    ("2026-03-30", "Studio Tour: Where Things Get Made", "A small room, a big table, and far too many cables.", "mixed", ["studio", "diy"], 24, None, "mixed"),
    ("2026-03-09", "On Grain, Noise, and Imperfection", "In defence of pictures that aren't quite clean.", "essay", ["analog", "color"], 27, None, "essaypics"),
    ("2026-02-17", "Fractals at Dawn", "Self-similarity, slowly unfolding.", "video", ["generative", "motion"], None, "sierpinski", "video"),
    ("2026-01-28", "A Field Guide to Golden Hour", "Where to stand, what to expect, and when to put the camera down.", "mixed", ["photography", "guide"], 25, None, "mixed"),
    ("2026-01-06", "Desert Road, Five Hundred Miles", "Heat shimmer, empty motels, and a sky that never ended.", "photo", ["travel", "photography"], 33, None, "photo"),
    ("2025-12-14", "The Tools I Actually Use", "A short, honest list. Most of it is boring.", "essay", ["tools", "process"], 30, None, "tools"),
    ("2025-11-20", "Hello, World: Why This Blog Exists", "", "essay", ["meta", "writing"], 36, None, "essay"),
]


def im(n):
    return f"/media/img/img-{n:02d}.jpg"


def build(rng, recipe, title, cover_video):
    paras = rng.sample(P, 9)
    heads = rng.sample(H, 4)
    imgs = rng.sample([i for i in range(1, 37)], 12)
    b = []
    if recipe == "photo":
        b += [paras[0], paras[1], f'![]({im(imgs[0])} "First light, before anyone else was awake."){{.wide}}',
              f"## {heads[0]}", paras[2], f"![]({im(imgs[1])})", paras[3],
              f'![]({im(imgs[2])} "The colour shifted every few minutes."){{.full}}',
              f"## {heads[1]}", paras[4], ":::gallery", *[f"![]({im(i)})" for i in imgs[3:9]], ":::", paras[5]]
    elif recipe == "gallery":
        b += [paras[0], ":::gallery", *[f'![](%s "Frame %d")' % (im(i), k + 1) for k, i in enumerate(imgs[:12])], ":::",
              paras[1], f":::pullquote\n{paras[2].split('.')[0]}.\n:::", paras[3]]
    elif recipe in ("video", "videocode"):
        b += [paras[0], f'::video src="/media/video/{cover_video}.mp4" caption="The full clip. Hit play, or scrub through it." size="wide"',
              f"## {heads[0]}", paras[1], paras[2]]
        if recipe == "videocode":
            b += [CODE, paras[3]]
        other = rng.choice([v for v in VIDEOS if v != cover_video])
        b += [f'::loop src="/media/video/{other}.mp4" caption="A shorter, silent loop of a related experiment."',
              f"## {heads[1]}", paras[4], f'![]({im(imgs[0])} "A still from the session.")', paras[5]]
    elif recipe == "essay":
        b += [paras[0], paras[1], f"## {heads[0]}", paras[2], paras[3], f"> {paras[4]}",
              f"## {heads[1]}", paras[5], f":::pullquote\n{paras[6].split('.')[0]}.\n:::", paras[7],
              f"## {heads[2]}", paras[8]]
    elif recipe == "essaypics":
        b += [paras[0], paras[1], f'![]({im(imgs[0])} "Grain is information, not damage.")', f"## {heads[0]}",
              paras[2], paras[3], f'![]({im(imgs[1])}){{.wide}}', paras[4], f"## {heads[1]}", paras[5], paras[6]]
    elif recipe == "mixed":
        b += [paras[0], f'![]({im(imgs[0])} "Where it started."){{.wide}}', paras[1], f"## {heads[0]}", paras[2]]
        if cover_video:
            b += [f'::video src="/media/video/{cover_video}.mp4" caption="Thirty seconds of standing still, compressed to eight."']
        b += [f":::note\n**Kit:** one body, a 35mm lens, a spare battery, and a thermos.\n:::", paras[3],
              ":::gallery", *[f"![]({im(i)})" for i in imgs[1:5]], ":::", f"## {heads[1]}", paras[4], paras[5]]
    elif recipe == "compare":
        b += [paras[0], f"## {heads[0]}", paras[1],
              '::compare before="/media/img/restore-before.jpg" after="/media/img/restore-after.jpg" caption="Drag the handle: the raw scan versus the restored frame." size="wide"',
              paras[2], f"## {heads[1]}", "1. Scan at the highest resolution the film allows\n2. Dust removal by hand, not by algorithm\n"
              "3. Correct the colour cast with a neutral reference\n4. Stop before it looks digital", paras[3]]
    elif recipe == "embed":
        b += [paras[0], paras[1], '::youtube id="aqz-KE-bpKQ" caption="A good example of pacing: Big Buck Bunny (CC-BY Blender Foundation)." size="wide"',
              f"## {heads[0]}", paras[2], f"> {paras[3]}", paras[4], f"## {heads[1]}", paras[5]]
    elif recipe == "tools":
        b += [paras[0], f"## {heads[0]}",
              "- **Camera:** a ten-year-old mirrorless body with a cracked screen\n"
              "- **Lens:** a 35mm f/2 that never comes off\n"
              "- **Editing:** basically none (see `why I stopped editing`)\n"
              "- **Writing:** plain text files and this little generator\n"
              "- **Hosting:** GitHub Pages, which costs nothing",
              paras[1], "```bash\n# publishing a new post\n$ cp drafts/new-post.md content/posts/\n$ python3 build.py --serve\n$ git commit -am \"New post\" && git push\n```",
              f"## {heads[1]}", paras[2]]
    return "\n\n".join(b)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for idx, (date, title, sub, kind, tags, cover, cv, recipe) in enumerate(POSTS):
        rng = random.Random(idx * 97 + 13)
        slug = "".join(c if c.isalnum() else "-" for c in title.lower().replace("'", "")).strip("-")
        while "--" in slug:
            slug = slug.replace("--", "-")
        cover_path = im(cover) if cover else f"/media/video/{cv}.jpg"
        fm = [f"title: {title}"] + ([f"subtitle: {sub}"] if sub else []) + [
            f"date: {date}", f"kind: {kind}", f"tags: [{', '.join(tags)}]", f"cover: {cover_path}"]
        if cv:
            fm.append(f"cover_video: /media/video/{cv}.mp4")
        text = "---\n" + "\n".join(fm) + "\n---\n" + build(rng, recipe, title, cv) + "\n"
        (OUT / f"{date}-{slug}.md").write_text(text)
    print(f"wrote {len(POSTS)} posts")


if __name__ == "__main__":
    main()
