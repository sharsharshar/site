---
title: "Figures: to explore"
date: 2026-12-31
type: writeup
description: Figures the reader can point at, drag and play with.
unlisted: true
draft: true
---

Part of [the figure guide](../figures/), which has the rules every figure here follows.

These are for when there is more to see than one picture can hold. Each should make its point before
anyone touches it, and work by tapping as well as by pointing. Some of the layouts are borrowed from
[off policy](https://offpolicyinc.com/).

## How something works

**Signals under each other**, like a timing diagram. Drag across it, or press play.

![Handing words from a sender to a receiver. A word goes over in the shaded cycles, when valid and ready are both high.](wave.html){#fig:wave}

**A circle with knobs.** For anything that goes round.

![A ring buffer. Writes go in at the blue mark and reads come out at the dark one.](ring.html){#fig:ring}

**Notes on each line.** For code or text where some lines matter more than others.

![How often each line of a sieve runs. Drag to change the size.](lines.html){#fig:lines}

**The same thing in different forms**, one at a time under tabs. Tapping a bit flips it.

![The number 0.1 in four formats.](bits.html){#fig:bits}

## How things connect

**Where it all goes.** The bands move when you switch, so the eye can follow the one that grew.

![Where a 16 by 16 matrix multiply finds its numbers, with a first cache of 8 lines and a second of 72. $A$ and $B$ are multiplied into $C$.](flows.html){#fig:flows}

**What leads to what.** Each row is a topic and each step to the right is one more layer. Pointing at a dot shows everything
it needs.

![Learning how a computer runs a program, in two different orders. The list was drawn up by hand.](routes.html){#fig:routes}

**A map of everything.** For hundreds of things, where pointing at a dot shows the thing itself.

![640 small programs. Ones that use memory in a similar way sit close together, and the directions mean nothing by themselves. The names come from how each program was made, and the layout never sees them.](cloud.html){#fig:cloud}

## Making one

Each is a small web page that goes in the post like an image. Its style, its markup and its script are all in that one file,
so to make a new one, copy the closest and change what it shows. The numbers in `flows.html` and `cloud.html` come from
`numbers/caches.py`, in `posts/figures`; the rest work out their own, except the list in `routes.html`, which is written out at the top of
its script.
