---
title: "Figures: rooflines"
date: 2026-12-28
type: writeup
description: Showing how much speed is left to get.
unlisted: true
draft: true
---

Part of [the figure guide](../figures/), which has the rules every figure here follows.

A roofline shows whether there is any speed left to get. Each dot is a kernel. Further
right, it does more math with every byte it loads; further up, it runs faster. Nothing can
go above the roof: on the slope a kernel is waiting for memory, and on the flat part it is
waiting for the math units.

The numbers on this page are made up.

## Still

The plain one, @fig:basic, is the place to start. Add a slope for each cache only when the
text talks about them, as in @fig:levels.

![Four kernels under one roof. The ones left of the dashed line are held back by memory, the one right of it by the math units.](basic.svg){#fig:basic}

![Several memories, each with its own slope. In tiles, the matrix multiply gets most of its numbers from the L2 cache, so it can go above the slope of the memory.](levels.svg){#fig:levels}

When the figure is about making something faster, show what changed as well as how far it
moved. A small change fits inside the plot, as in @fig:tiles, and a bigger one gets a panel of
its own, as in @fig:panels.

![Making a matrix multiply faster. The little matrices show the numbers it works on at a time.](tiles.svg){#fig:tiles}

![The same change with more room. (a) Three versions of one matrix multiply. (b) The numbers each one works on at a time, in blue. In the third, small tiles sit inside bigger ones, shown paler.](panels.svg){#fig:panels}

@fig:soft is a softer version of the same thing, closer to a diagram than a plot.

![The same change again, without the frame. The darker part is where the math units are the limit.](soft.svg){#fig:soft}

## To point at

```roofline
memory 1 TB/s
math units 80 TFLOP/s
dot product 0.21 at 0.25: One multiply and one add for every pair of numbers it loads, so it waits for memory.
stencil 0.7 at 1: Averages each point with its neighbors, which are often still in the cache.
FFT 0.6 at 6: Jumps around in memory, so it gets nowhere near what the memory could give it.
matrix multiply 55 at 268: Uses each number many times once it is loaded, so only the math units hold it back.
```
: Four kernels. Pointing at one draws the way up to the roof. {#fig:point}

Bars underneath show how much of the roof each kernel reaches before anything is pointed at,
as in @fig:share.

```{.roofline .bars .color}
memory 1 TB/s
math units 80 TFLOP/s
dot product 0.21 at 0.25: One multiply and one add for every pair of numbers it loads, so it waits for memory.
stencil 0.7 at 1: Averages each point with its neighbors, which are often still in the cache.
FFT 0.6 at 6: Jumps around in memory, so it gets nowhere near what the memory could give it.
matrix multiply 55 at 268: Uses each number many times once it is loaded, so only the math units hold it back.
```
: The same four, with bars for how much of the roof each one reaches. {#fig:share}

## To step through

```{.roofline .steps}
memory 1 TB/s
math units 80 TFLOP/s
three loops 0.16 at 0.25: The textbook version. It loads two numbers for every multiply and add.
one kept 0.4 at 0.5: Keeps one of the two numbers close by, so the same math loads half the bytes.
tiles 8 at 12: Works on blocks small enough for the cache, so each number is used many times.
tiles in tiles 64 at 120: Smaller blocks inside the blocks, one size for each cache. Now the math units are the limit.
```
: A matrix multiply, made faster in three steps. {#fig:walk}

When each step changes what is worked on, a little matrix can change along with it, as in
@fig:cells. It is typed out under the step.

```{.roofline .steps .color}
memory 1 TB/s
math units 80 TFLOP/s
three loops 0.16 at 0.25: The textbook version. It works on a whole row at a time, which does not fit in the cache.
  ........
  ........
  ########
  ........
  ........
  ........
  ........
  ........
tiles 8 at 9: Works on blocks small enough for the cache, so each number is used many times.
  ####....
  ####....
  ####....
  ####....
  ........
  ........
  ........
  ........
tiles in tiles 64 at 268: Smaller blocks inside the blocks, one size for each cache. Now the math units are the limit.
  ##++....
  ##++....
  ++++....
  ++++....
  ........
  ........
  ........
  ........
```
: The same idea in two steps, with a little matrix that changes at each one. {#fig:cells}

## Making one

The still ones are drawn by `rooflines.py`, in `posts/figures`, which needs matplotlib and
the other two scripts beside it. The others are lists in the post, like a flame graph; the example post
shows how to write one.
