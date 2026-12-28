---
title: "Figures: a style guide"
date: 2026-12-28
type: writeup
description: How the moving and still figures on this site are drawn, with some of each kind to copy.
hero: array.svg
hero-alt: A 3 by 3 grid of squares. Blue dots step in from the left and black dots from above. Squares turn blue while the dots cross them, then settle to different greys.
draft: true
---

This draft exists to be copied. There are two kinds of figure here. Ones that
move are sketches: a few plain shapes that give the idea. Ones that stay still
are done the way a paper would do them, with axes, symbols and lettered panels.

Both are SVG files that sit in the post's folder and go in like any picture:

```
![What the reader should notice.](method.svg){#fig:method}
```

## What they share

- **Blue is the part to look at.** The rest is black, grey or white. Red is for
  what goes wrong.
- **The caption carries the explanation.** It says what is plotted and what to
  notice, so the picture needs no title.
- **Real numbers.** Where they are made up, the caption says so.

## Figures that move

The opener is named by `hero:` at the top of the file. It works best with no
words at all: grey shapes, one blue thing, and one motion that repeats. The one
above is a systolic array, a grid of small multipliers that pass numbers along to
each other.

Further down, once the reader knows what they are looking at, the same picture
can carry labels. @fig:systolic is the opener with its numbers showing.

![Two 3 by 3 matrices multiplied on a systolic array. Rows of the first come in from the left and columns of the second from above; each cell multiplies the pair it holds and adds the result to its total.](systolic.svg){#fig:systolic}

One moving part is enough. In @fig:flipflop it is the line that sweeps across,
and in @fig:stepsize the two sides take their steps together.

![A flip-flop copies d at each rising edge of the clock, marked by the dots, and ignores it the rest of the time. Both short blips fall between edges, so q never shows them.](flipflop.svg){#fig:flipflop}

![Gradient descent on $x^2$, eight steps each. The step size is 0.15 on the left and 1.05 on the right.](stepsize.svg){#fig:stepsize}

## Figures that stay still

A **method diagram** names things by their symbols, the same ones the text uses,
as in @fig:method. Blocks are models, small grids are arrays of numbers, solid
arrows are data and dashed ones lead to the loss.

![Training a 4-bit student to match a full-precision teacher. Both see the same input $x$. The student runs on rounded weights $Q(\theta)$, and the update goes to the unrounded $\theta$.](method.svg){#fig:method}

An **experiment** has a full frame, ticks on every side, and a spread as well as an
average. The lines differ in dash as well as color, so they survive a black and
white printer.

![Stochastic gradient descent on a noisy linear regression with 20 weights. (a) Loss above the best possible, for three step sizes; the line is the geometric mean of 10 runs and the band is one standard deviation. (b) The same loss averaged over the last 50 steps. Too small a step has not arrived yet, and too large a one never settles.](experiment.svg){#fig:experiment}

**Matrices** use one hue, darker for larger, with a scale beside them.

![Pruning by size, on random weights. (a) A 16 by 16 weight matrix $W$. (b) Its largest quarter, kept by the mask $M$. (c) How far the output moves when only part of $W$ is kept. Dropping the smallest weights costs much less than dropping weights at random; the dotted line marks the quarter shown in (b).](matrices.svg){#fig:matrices}

## Making one

The still figures come from `stills.py`, in this post's folder. The block of
settings at the top of it is what makes a plot look like a paper's; paste it at
the top of any matplotlib script and save as `.svg`.

A figure that was made for a paper is already in the right style. If it is a PDF,
this turns it into an SVG:

```
pdftocairo -svg figure.pdf figure.svg
```

A figure from someone else's paper needs its source in the caption. With the
paper in the post's `.bib` file, `[@key]` at the end of the caption does it.
