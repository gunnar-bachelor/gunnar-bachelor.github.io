---
title: Game of Life, Rendered in Rust
subtitle: A weekend project that turned into a screensaver.
date: 2026-05-20
kind: video
tags: [code, generative]
cover: /media/video/life.jpg
cover_video: /media/video/life.mp4
---
If there's a lesson in any of this, it's to carry the camera even when you don't feel like it. The days you don't feel like it are usually the days something happens.

::video src="/media/video/life.mp4" caption="The full clip. Hit play, or scrub through it." size="wide"

## Looking back

Motion is just a photograph that refuses to sit still. When I started making short loops instead of single frames, I began to notice rhythm everywhere: waves, traffic lights, the slow drift of clouds over a ridge.

Code and photography have more in common than people think. Both reward patience, both punish shortcuts, and both are mostly about deciding what to leave out.

```rust
// One step of Conway's Game of Life on a wrapping grid
fn step(grid: &Grid) -> Grid {
    let mut next = grid.clone();
    for (x, y) in grid.cells() {
        let n = grid.neighbours(x, y).filter(|c| c.alive).count();
        next.set(x, y, matches!((grid.alive(x, y), n), (true, 2) | (_, 3)));
    }
    next
}
```

I tried to describe the place to a friend afterwards and couldn't. So here are the pictures instead, in roughly the order they were taken, with as little commentary as I can manage.

::loop src="/media/video/kenburns-a.mp4" caption="A shorter, silent loop of a related experiment."

## What went wrong

The workshop is small, cluttered, and badly lit, and I love it more than any studio I've rented. Everything within reach, nothing precious, plenty of room to make mistakes.

![](/media/img/img-35.jpg "A still from the session.")

There's a particular kind of quiet that happens when you stop trying to make a picture and start waiting for one. The frame fills itself. A cyclist crosses, a shutter rolls up, somebody laughs in a doorway. You only have to be there.
