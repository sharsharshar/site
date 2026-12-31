---
title: "Figures: a style guide"
date: 2026-12-30
type: writeup
description: The rules for figures on this site, and a list of the ones to copy.
draft: true
---

This draft exists to be copied. This page has the rules and a list of what there
is; each kind of figure has a page of its own.

Most are SVG files that sit in the post's folder and go in like any picture:

```
![What the reader should notice.](method.svg){#fig:method}
```

## What they share

- **Blue is the part to look at.** The rest is black, grey or white. Red is for
  what goes wrong.
- **The caption carries the explanation.** It says what is plotted and what to
  notice, so the picture needs no title.
- **Real numbers.** Where they are made up, the caption says so.
- **The page's lettering.** Words in a moving figure use the page's own font, and
  numbers and variables use the font its math is set in. Still figures use LaTeX's
  font throughout, except the tables of results, which are part of the page.

## What to copy

| To show | Copy |
|:-----------------------------|:-----------------------------|
| **[Moving](../figures-moving/)** | |
| a whole idea, start to finish | [detailed opener](../figures-moving/) |
| one motion, before any words | [plain opener](../figures-moving/#fig:array) |
| one motion, with its numbers | [matrices on a grid](../figures-moving/#fig:systolic) |
| that one way is faster | [race](../figures-moving/#fig:kernels) |
| a signal over time | [sweeping line](../figures-moving/#fig:flipflop) |
| two settings, step by step | [side by side](../figures-moving/#fig:stepsize) |
| one input, two results | [one source, two results](../figures-moving/#fig:noise) |
| runs that look alike, results that do not | [racing bars](../figures-moving/#fig:drift) |
| the same answer in fewer steps | [side by side logs](../figures-moving/#fig:gcd) |
| text that arrives out of order | [filling in](../figures-moving/#fig:fill) |
| things that move or swap | [tiles](../figures-moving/#fig:sorts) |
| what each setting does | [a simulator](../figures-moving/#fig:cache) |
| **[Still](../figures-still/)** | |
| how a method fits together | [method diagram](../figures-still/#fig:method) |
| a method that starts from a picture | [matched patches](../figures-still/#fig:views) |
| a result and its spread | [experiment](../figures-still/#fig:experiment) |
| a grid of numbers | [matrices](../figures-still/#fig:matrices) |
| a process with steps back | [flowchart](../figures-still/#fig:flow) |
| how often each step is taken | [counts on arrows](../figures-still/#fig:machine) |
| many things, before and after | [a table with dots](../figures-still/#fig:dots) |
| many things, one number each | [a table with bars](../figures-still/#fig:bars) |
| **[Comparing things](../figures-charts/)** | |
| which one wins, for every pair | [head to head](../figures-charts/#fig:head), or [still](../figures-charts/#fig:heads) |
| where things stop working | [big grid](../figures-charts/#fig:heat), or [two rows of labels](../figures-charts/#fig:cases) |
| the same, with the numbers | [small grid](../figures-charts/#fig:grid) |
| how much of it went well | [shares, blue to red](../figures-charts/#fig:shares), or [in grey](../figures-charts/#fig:bands) |
| what each one is good at | [radar](../figures-charts/#fig:radar), or [still](../figures-charts/#fig:hexagon) |
| what one change cost | [three measures](../figures-charts/#fig:three) |
| how far each one moved | [before and after](../figures-charts/#fig:dumbbell) |
| several changes together | [bars with switches](../figures-charts/#fig:switches) |
| what each part was worth | [one part taken out](../figures-charts/#fig:without) |
| better or worse than before | [either side of a line](../figures-charts/#fig:ranges) |
| better or worse than luck | [away from a line](../figures-charts/#fig:chance) |
| whether a result holds | [two measurements a row](../figures-charts/#fig:tracks) |
| **[To explore](../figures-explore/)** | |
| signals that depend on each other | [timing diagram](../figures-explore/#fig:wave) |
| something that goes round | [ring](../figures-explore/#fig:ring) |
| which lines of code matter | [notes on each line](../figures-explore/#fig:lines) |
| one thing in several forms | [tabs](../figures-explore/#fig:bits) |
| where it all goes | [bands](../figures-explore/#fig:flows) |
| what leads to what | [two routes](../figures-explore/#fig:routes) |
| hundreds of things at once | [map](../figures-explore/#fig:cloud) |
| **[Flame graphs](../figures-flame/)** | |
| where the time goes | [to point at](../figures-flame/#fig:flame) |
| the same, in a paper | [still](../figures-flame/#fig:still-flame) |
| before and after | [two on one scale](../figures-flame/#fig:flames) |
| how long each step feels | [moving](../figures-flame/#fig:playhead) |
| a real measurement | [dense](../figures-flame/#fig:dense) |
| **[Rooflines](../figures-roofline/)** | |
| what holds each kernel back | [plain](../figures-roofline/#fig:basic) |
| several memories | [a slope for each](../figures-roofline/#fig:levels) |
| a small change | [drawn in the plot](../figures-roofline/#fig:tiles) |
| a bigger change | [two panels](../figures-roofline/#fig:panels) |
| a change, less formally | [in greys](../figures-roofline/#fig:soft) |
| the room left above a kernel | [to point at](../figures-roofline/#fig:point) |
| how much of the roof is reached | [with bars](../figures-roofline/#fig:share) |
| a kernel getting faster | [to step through](../figures-roofline/#fig:walk) |
| the same, and what it works on | [with a little matrix](../figures-roofline/#fig:cells) |

## From a paper

A figure that was made for a paper is already in the right style. If it is a PDF,
this turns it into an SVG:

```
pdftocairo -svg figure.pdf figure.svg
```

A figure from someone else's paper needs its source in the caption. With the
paper in the post's `.bib` file, `[@key]` at the end of the caption does it.
