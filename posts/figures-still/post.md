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

A **process** with steps back in it, as in @fig:flow, uses diamonds for questions, dashed lines for going
back and stacked pages for files. Blue is the loop the text is about.

![Proving a theorem with a proof checker, much simplified. A step can split a goal into smaller ones, so it goes around until none are left.](flow.svg){#fig:flow}

When things change from one state to another, write how often on each arrow, and make the busy ones
thicker.

![How a line's state changes in a core's cache, counted over 80,000 loads and stores by four cores. Red is losing the line. Blue is the change that needs no message to the other cores, which is what E is for.](machine.svg){#fig:machine}

## Results

An **experiment** has a full frame, ticks on every side, and a spread as well as an
average. The lines differ in dash as well as color, so they survive a black and
white printer.

![Stochastic gradient descent on a noisy linear regression with 20 weights. (a) Loss above the best possible, for three step sizes; the line is the geometric mean of 10 runs and the band is one standard deviation. (b) The same loss averaged over the last 50 steps. Too small a step has not arrived yet, and too large a one never settles.](experiment.svg){#fig:experiment}

**Matrices** use one hue, darker for larger, with a scale beside them.

![Pruning by size, on random weights. (a) A 16 by 16 weight matrix $W$. (b) Its largest quarter, kept by the mask $M$. (c) How far the output moves when only part of $W$ is kept. Dropping the smallest weights costs much less than dropping weights at random; the dotted line marks the quarter shown in (b).](matrices.svg){#fig:matrices}

**Tables** suit a list of results, with every number written out. Two numbers each are drawn
as dots, a hollow one for before and a blue one for after, as in @fig:dots.

```results
floor searched: plain, aimed
empty room 83% 2%
a few boxes 88% 7%
warehouse shelves 84% 7%
cluttered floor 87% 18%
four rooms 99% 24%
one wall 91% 39%
dead end 99% 53%
maze 66% 62%
winding corridor 96% 93%
```
: How much of the floor a robot searches before it finds the shortest way across. The plain search spreads out evenly, and the aimed one tries places nearer the goal first. Aiming helps most in the open, and does next to nothing when the way there keeps turning back. {#fig:dots}

One number each is drawn as a bar, as in @fig:bars. The rows can be in groups, and the blue one is
the one the text is about.

```results
loads that miss
dropping the line unused the longest:
  three loops 42.2%
  swapped 9.4%
  tiles of 8 10.4%
  **tiles of 4** 4.7%
dropping the best one, knowing what comes next:
  three loops 17.2%
  swapped 8.1%
  tiles of 8 4.4%
  **tiles of 4** 3.8%
```
: One 16 by 16 matrix multiply, written four ways, with a cache of 16 lines. [The simulator](../figures-moving/#fig:cache) gives the same numbers. {#fig:bars}

## Making one

The tables are lists in the post, like a flame graph; the example post shows how to write one, and
`numbers/robot.py` and `misses.py` work out the numbers above. The other still figures come from `stills.py`, which needs
matplotlib, except the last two diagrams, which come from `charts.py`. The block of settings at the top of it is what makes a plot look like a paper's; paste it
at the top of any matplotlib script and save as `.svg`. The scripts are in `posts/figures`.
