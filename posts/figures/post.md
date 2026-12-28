---
title: "Figures: a style guide"
date: 2026-12-28
type: writeup
description: How the moving and still figures on this site are drawn, with one of each kind to copy.
hero: systolic.svg
hero-alt: A 3 by 3 grid of cells. Blue numbers step in from the left and black numbers from above, and each cell adds the products of the pairs that meet in it. A bar chart counts the busy cells in each cycle, from 1 up to 7 and back down to 1.
draft: true
---

This draft exists to be copied. There are two kinds of figure here: ones that
move, for things that happen over time, and ones that stay still, for
everything else. Both are SVG files that sit in the post's folder and go in the
same way as a picture:

```
![What the reader should notice.](flipflop.svg){#fig:flipflop}
```

An SVG is text, so it stays sharp at any size and the file is small: the graphic
at the top of this page is about 10 KB. A `.gif` works in the same places, for
something recorded off a screen.

## What they share

- **One blue thing.** Blue (`#2f45d8`) marks the part to look at. The rest is
  black, grey or white. Red (`#c8452f`) only ever means that something went wrong.
- **Labels on the thing itself,** not in a key off to the side. They are plain,
  lowercase and set in the system's sans-serif, so they read as part of the
  picture and not of the text.
- **No title in the picture.** The caption does that job, and says what to notice.
- **Drawn about 560 wide, with text at 15.** Figures shrink to fit a phone, and
  smaller text stops being readable there.
- **Real numbers** where there are numbers. If they are made up, the caption
  says so.

## Figures that move

The one at the top opens the page, named by `hero:` in the front matter. It
multiplies two small matrices the way a systolic array does, and it works as an
opener because it shows the whole idea before any of it is explained.

Inside a post, one moving part is enough. In @fig:flipflop it is the line that
sweeps across.

![A flip-flop copies d at each rising edge of the clock, marked by the dots, and ignores it the rest of the time. Both short blips fall between edges, so q never shows them.](flipflop.svg){#fig:flipflop}

Two panels running side by side make a comparison, as in @fig:stepsize. This is
the place for red.

![Gradient descent on $x^2$, eight steps each. The step size is 0.15 on the left and 1.05 on the right.](stepsize.svg){#fig:stepsize}

Each one plays by itself, holds still at the end long enough to be read, and
starts again. The ending has to make sense to someone who looks up only then.

## Figures that stay still

A **diagram** is boxes and arrows, with the part under discussion in blue. A
dashed arrow is a path that goes back.

![The array from the top of the page, and what feeds it.](blocks.svg){#fig:blocks}

A **chart** has faint horizontal lines, no frame, and names written at the ends
of its lines. @fig:loss is the still counterpart of @fig:stepsize.

![Loss over 40 steps of gradient descent on $(x^2 + 25y^2)/2$, for three step sizes. Each line on the vertical axis is 100 times the one below it.](loss.svg){#fig:loss}

A **grid** suits matrices, masks and images: one hue, darker for larger.

![Pruning keeps the largest quarter of the weights and drops the rest. The weights here are random numbers.](weights.svg){#fig:weights}

## Which one to use

If the point is a before and an after, or a number, keep it still. If the point
is the order that things happen in, let it move. A post with one moving figure at
the top and still ones after it is a good default.
