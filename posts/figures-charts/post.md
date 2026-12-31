---
title: "Figures: comparing things"
date: 2026-12-31
type: writeup
description: Charts for which one is better, by how much, and when.
unlisted: true
draft: true
---

Part of [the figure guide](../figures/), which has the rules every figure here follows.

The charts here are the ones for results. They use light blues and reds, so that the numbers on
top stay readable. Most of the layouts are borrowed from [off policy](https://offpolicyinc.com/), and every
number is worked out by a script.

@fig:head, @fig:heads, @fig:shares and @fig:radar all show the same results: nine rules for which line a full
cache drops, on 50 workloads, with a cache of 32 lines.

## Every pair

For many things that each win sometimes. Blue is a win for the row and red is a loss, and the
deeper the color the more lopsided it is.

![Every pair of rules. A cell counts the workloads where the rule in its row missed less, then where it missed more.](head.html){#fig:head}

![The same table for a paper.](heads.svg){#fig:heads}

## Easiest to hardest

Put the columns in order, and the place where things stop working becomes an edge to look at. White is
halfway.

![How often a random logic puzzle has an answer. Each unknown is true or false, and each rule asks for at least one of three things. Up to about 4.27 rules for each unknown nearly every big puzzle can be solved, and past it almost none can. The more unknowns, the sharper the edge.](heat.svg){#fig:heat}

@fig:cases has two rows of labels, and a scale that spreads out the good end.

![Seven ways to read a handwritten digit, on each digit with its picture spoiled in six ways, easiest to hardest. They all learned from clean pictures. Moving one by a single pixel does the most damage.](cases.svg){#fig:cases}

A small one has room for its numbers, and needs only one color.

![How often five branch predictors guess right, in percent, on nine patterns of 4,000 branches. The first three never learn that a branch alternates; the last two remember what came before. Nothing can guess a coin flip.](grid.svg){#fig:grid}

## Shares of a whole

One bar for each thing, split by how good it is, with the number that matters written at the end.

![How close each rule gets to the most hits possible. "Good" is 90% or more.](shares.svg){#fig:shares}

When only the bad end matters, the rest can be grey.

![How far off a number ends up when one of its bits flips, by format. It takes 4,000 random numbers, mostly between -2 and 2, and flips every bit of each in turn. On the right, the share that end up off by 3 or more.](bands.svg){#fig:bands}

## A shape for each thing

For what each one is good at. Two shapes are easy to compare, and four are not. The area means
nothing, because it changes with the order of the corners.

![The nine rules on five kinds of work. The edge is every hit that was possible, the inner ring is half, and the faint outlines are the rules you have not picked.](radar.html){#fig:radar}

![The same kind of chart for a paper. It scores three sorts by how few comparisons they make on 64 numbers. The edge is the fewest of any sort tried, and halfway in is twice as many.](hexagon.svg){#fig:hexagon}

## What a change did

**One change, a few measures.** This one is small enough to sit between two paragraphs, and it shows what got
worse as well as what got better.

![A 64-bit ripple adder against a Kogge-Stone one. It is ten times faster and pays for it in cells and wires.](three.svg){#fig:three}

**Before and after.** Hollow is before, filled is after, and the line is the change.

![Sending numbers over eight wires in plain binary, or in Gray code, where one step up changes one wire. It pays off for numbers that move slowly, and not for text.](dumbbell.svg){#fig:dumbbell}

**Several changes.** The dots underneath say what was turned on for each bar.

![Three changes to a small neural network, in every combination, tested on digits moved by one pixel. Showing it moved copies while it learns helps far more than the other two.](switches.svg){#fig:switches}

**One part taken out.** For what each part was worth.

![A branch predictor with one part removed at a time, on 12 made-up programs. It leans most on knowing which branch it is looking at.](without.svg){#fig:without}

## Either side of a line

The dashed line is no change, so the side a dot is on is the answer. The shaded rows went the wrong
way.

![Loading the next line early, on eight ways of using memory, with a cache of 32 lines and one stray load in eight. Bars hold nine runs in ten. It helps when the next line is wanted, and pushes out useful lines when it is not.](ranges.svg){#fig:ranges}

The line can also be what luck would give, as in @fig:chance. A row can hold two measurements, a dot and a
diamond, which shows whether a result holds, as in @fig:tracks.

![Putting 120 keys into 256 slots, by their low bits, or by multiplying them first. (a) Collisions, against what luck would give. Squares and pointers are left out, at 6 and 14 times luck by their low bits. (b) How those two do.](chance.svg){#fig:chance}

![640 small programs, with a cache of 4 lines and one of 8. (a) How each trait goes along with missing. (b) What changes if the cache drops the newest line and not the oldest. Bars hold eight programs in ten.](tracks.svg){#fig:tracks}

## Making one

The still ones come from `charts.py`, in `posts/figures`, which has one function for each and needs matplotlib. Naming charts
redraws just those:

```
python3 charts.py heat shares
```

Their numbers are in `charts.json`, and the scripts in `numbers` work them out again. The other two, `head.html` and
`radar.html`, are small web pages that go in the post like an image, with their numbers on the line that starts with
`const data`.
