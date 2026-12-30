---
title: "Figures: flame graphs"
date: 2026-12-28
type: writeup
description: Showing where the time goes.
unlisted: true
draft: true
---

Part of [the figure guide](../figures/), which has the rules every figure here follows.

A flame graph shows where the time goes. Every box is as wide as the time it takes and
sits on what it runs inside. This kind is not drawn at all: it is a list in the post, and
it can be pointed at. The example post shows how to write one.

## To point at

```flame
batch 21.6 ms: Everything that happens to one batch of frames.
  load 2.6 ms: Picks up the raw echoes and hands them to the GPU.
  upload 3.0 ms: Copies the echoes from the computer's memory to the GPU.
  beamform 14.8 ms: Turns echoes into a picture. All of this runs on the GPU.
    demod 1.9 ms: Strips off the carrier wave, leaving how strong each echo is and where it sits in its cycle.
      filter 1.3 ms: Smooths away what is left of the carrier wave.
    delays 2.0 ms: Works out how long sound takes to get from every pixel back to every sensor.
    **das** 8.4 ms: Delay and sum, the beamforming itself. For every pixel, lines up the echoes and adds them.
      interp 5.4 ms: Finds each echo at the exact moment needed, which falls between two samples.
        read 3.2 ms: Gets the two samples from memory. Most of this is waiting.
        blend 1.4 ms: Mixes the two samples, depending on which is closer.
      sum 2.3 ms: Adds up the echoes from all the sensors.
    compound 2.5 ms: Averages the pictures taken at several angles into one cleaner frame.
  save 1.2 ms: Copies the finished frames back and saves them.
```
: One batch of frames, with the single kernel of [the beamforming race](../figures-moving/#fig:kernels) in blue. Timings are made up. {#fig:flame}

Most of the time goes to `das`{.step}, and over half of that is `interp`{.step}. Naming
the boxes in the text like this lights them up, both ways.

## Still

In a paper, or anywhere it cannot be pointed at, the same list can be a still figure.
Two versions go one above the other on the same scale, as in @fig:flames, so the faster
one is visibly shorter.

![The same batch as a still figure. A box shows its time only where there is room. Timings are made up.](flame.svg){#fig:still-flame}

![Beamforming one batch of frames. (a) One kernel interpolates and a second one adds, and the GPU stalls while it waits for memory to hold the result in between. (b) A single kernel does both. Timings are made up.](flames.svg){#fig:flames}

## Moving

It can also move. The line sweeps across at an even pace and each box fills while its
step runs, so the long one feels long.

![The same batch, slowed down 420 times. Timings are made up.](playhead.svg){#fig:playhead}

## A real one

A real measurement has far more boxes. @fig:dense is Python drawing three of [the still
figures](../figures-still/), which takes about half a second. Reading the LaTeX math in the labels,
`mathtext.parse`{.step}, is 14% of it. Past a hundred boxes the rows get thinner, and a name
shows only where a few letters fit, so pointing at a box is how to read it.

![Drawing the method, matching and matrix figures, from 16,096 looks at what Python was doing. Boxes under 0.16% of the time are left out, and a function that calls itself again counts as one box.](drawing.flame){#fig:dense}

A list this long is a file of its own, `drawing.flame`, and goes in like an image.

## Making one

`moving.py` and `stills.py`, in `posts/figures`, read the flame graph from the list in the post, so changing a time there and
running them again redraws all of them.
