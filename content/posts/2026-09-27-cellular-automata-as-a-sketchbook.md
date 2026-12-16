---
title: Cellular Automata as a Sketchbook
subtitle: Rule 110 and the joy of systems that draw themselves.
date: 2026-09-27
kind: video
tags: [generative, code]
cover: /media/video/cellauto.jpg
cover_video: /media/video/cellauto.mp4
---
Simple rules, repeated many times, produce astonishing complexity. That's true of cellular automata, of fractals, of weather, and maybe of most good habits.

::video src="/media/video/cellauto.mp4" caption="The full clip. Hit play, or scrub through it." size="wide"

## Things I'd change

Motion is just a photograph that refuses to sit still. When I started making short loops instead of single frames, I began to notice rhythm everywhere: waves, traffic lights, the slow drift of clouds over a ridge.

I tried to describe the place to a friend afterwards and couldn't. So here are the pictures instead, in roughly the order they were taken, with as little commentary as I can manage.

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

Code and photography have more in common than people think. Both reward patience, both punish shortcuts, and both are mostly about deciding what to leave out.

::loop src="/media/video/kenburns-a.mp4" caption="A shorter, silent loop of a related experiment."

## Small details

There's a version of this hobby that's all about gear, and I understand the appeal. But the photographs I return to were almost all taken with whatever was in my pocket at the time.

![](/media/img/img-27.jpg "A still from the session.")

We set off later than planned, which turned out to be lucky. By the time we reached the pass the fog had lifted, and the whole valley opened up beneath us like a page being turned.
