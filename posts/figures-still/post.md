---
title: "Figures: still"
date: 2026-12-28
type: writeup
description: Diagrams, plots and matrices done the way a paper would do them.
unlisted: true
draft: true
---

Part of [the figure guide](../figures/), which has the rules every figure here follows.

## Diagrams

A **method diagram** names things by their symbols, the same ones the text uses,
as in @fig:method. Blocks are models, small grids are arrays of numbers, solid
arrows are data and dashed ones lead to the loss.

![Training a 4-bit student to match a full-precision teacher. Both see the same input $x$. The student runs on rounded weights $Q(\theta)$, and the update goes to the unrounded $\theta$.](method.svg){#fig:method}

When the method starts from a picture, show the picture. In @fig:views three patches
each get a color and keep it all the way through, so the drawing needs very few
labels. Blue, orange and green here stand for which patch, not for good or bad.

![Teaching an encoder to match patches, in the style of the diagrams in the [I-JEPA paper](https://arxiv.org/abs/2301.08243). Two overlapping crops of one photo go through the same encoder $f_\theta$. Each patch from the first is compared with each from the second, and the score should be high only on the diagonal, where both show the same spot.](views.svg){#fig:views}

## Results

An **experiment** has a full frame, ticks on every side, and a spread as well as an
average. The lines differ in dash as well as color, so they survive a black and
white printer.

![Stochastic gradient descent on a noisy linear regression with 20 weights. (a) Loss above the best possible, for three step sizes; the line is the geometric mean of 10 runs and the band is one standard deviation. (b) The same loss averaged over the last 50 steps. Too small a step has not arrived yet, and too large a one never settles.](experiment.svg){#fig:experiment}

**Matrices** use one hue, darker for larger, with a scale beside them.

![Pruning by size, on random weights. (a) A 16 by 16 weight matrix $W$. (b) Its largest quarter, kept by the mask $M$. (c) How far the output moves when only part of $W$ is kept. Dropping the smallest weights costs much less than dropping weights at random; the dotted line marks the quarter shown in (b).](matrices.svg){#fig:matrices}

## Making one

The still figures come from `stills.py`, in `posts/figures`, which needs matplotlib. The block of settings
at the top of it is what makes a plot look like a paper's; paste it at the top of any
matplotlib script and save as `.svg`.
