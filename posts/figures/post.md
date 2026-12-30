---
title: "Figures: a style guide"
date: 2026-12-28
type: writeup
description: How the moving and still figures on this site are drawn, with some of each kind to copy.
hero: adder.svg
hero-alt: A circuit of five logic gates tried on all eight inputs. Wires carrying a 1 turn blue, each answer is written into a table, and the table shows that the circuit is a full adder.
draft: true
---

This draft exists to be copied. There are two kinds of figure here. Ones that
move show how something works, a step at a time. Ones that stay still are done
the way a paper would do them, with axes, symbols and lettered panels.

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
- **The page's lettering.** Words in a moving figure use the page's own font, and
  numbers and variables use the font its math is set in. Still figures use LaTeX's
  font throughout.

## Figures that move

The opener is named by `hero:` at the top of the file. It can go one of two ways.

A **detailed** opener, like the one above, runs the post's whole idea once, from
start to finish. This one tries every input on an unknown circuit until the table
says what it is. It has labels, a count of where it is up to, and a last frame that
holds long enough to read.

A **plain** opener has no words: grey shapes, one blue thing, and one motion that
repeats. It suits a post whose idea takes some text to explain. @fig:array would be
the plain opener for a post about systolic arrays, which are grids of small
multipliers that pass numbers along to each other.

![A plain opener. Numbers come in from the left and from above, and each cell ends up as dark as its total.](array.svg){#fig:array}

Further down, once the reader knows what they are looking at, the same picture
can carry its numbers, as in @fig:systolic.

![Two 3 by 3 matrices multiplied on a systolic array. Rows of the first come in from the left and columns of the second from above; each cell multiplies the pair it holds and adds the result to its total.](systolic.svg){#fig:systolic}

An opener can also be a **race**, for a post about making something faster. In
@fig:kernels both sides fill in the same picture on the same clock, so the reader sees
which one wins, and why, before any text explains it.

![Beamforming a batch of ultrasound frames on a GPU. Each square is a block of pixels. Two kernels go over the picture twice, and first wait for memory to hold the result in between; one kernel goes over it once. A real GPU works on many blocks at a time. Timings are made up.](kernels.svg){#fig:kernels}

Nothing should jump. Things that appear fade in over about a quarter of a second,
things that move speed up and slow down, numbers count instead of skipping, and the
end fades out before the loop starts again.

One moving part is enough. In @fig:flipflop it is the line that sweeps across,
and in @fig:stepsize the two sides take their steps together.

![A flip-flop copies $d$ at each rising edge of the clock, marked by the dots, and ignores it the rest of the time. Both short blips fall between edges, so $q$ never shows them.](flipflop.svg){#fig:flipflop}

![Gradient descent on $x^2$, eight steps each. The step size is 0.15 on the left and 1.05 on the right.](stepsize.svg){#fig:stepsize}

### Made of words and numbers

Often the thing worth watching is text. These five are layouts to reuse, and any of
them could open a post. New words come in blue and turn black, so the eye follows
the newest one.

**One source, two results.** For when the same input goes well one way and badly the
other. The verdict only appears at the end.

![One message sent twice over a wire that flips 1% of its bits, marked by the ticks. Sent bare, every flip is a wrong letter. A Hamming code adds three bits to every four and can undo one flip in each group. At this rate it repairs the whole message about 7 times in 10; this is one of those.](noise.svg){#fig:noise}

**Racing bars.** For when the runs look alike and the difference is in the result.

![Adding 0.1 ten thousand times drifts, because 0.1 has no exact form in binary. Adding 0.125 does not, because it is exactly one eighth. Digits that differ from the true total are red.](drift.svg){#fig:drift}

**Side by side logs.** For when two methods agree but one takes much longer. The dull
middle is skipped and the bar shows how much of it there was.

![The greatest common divisor of 7416 and 42, found by subtracting and by taking remainders.](gcd.svg){#fig:gcd}

**Filling in.** For text that arrives out of order, with the dots counting the steps.

![The opening of the Gettysburg Address, filled in over ten steps, starting with the words that occur most often in it.](fill.svg){#fig:fill}

**Tiles.** For small things that move or get swapped, with an outline on the pair in
question.

![Two ways to sort six words. The list starts out nearly in order, which is where insertion sort does best.](sorts.svg){#fig:sorts}

## Figures that stay still

A **method diagram** names things by their symbols, the same ones the text uses,
as in @fig:method. Blocks are models, small grids are arrays of numbers, solid
arrows are data and dashed ones lead to the loss.

![Training a 4-bit student to match a full-precision teacher. Both see the same input $x$. The student runs on rounded weights $Q(\theta)$, and the update goes to the unrounded $\theta$.](method.svg){#fig:method}

When the method starts from a picture, show the picture. In @fig:views three patches
each get a color and keep it all the way through, so the drawing needs very few
labels. Blue, orange and green here stand for which patch, not for good or bad.

![Teaching an encoder to match patches, in the style of the diagrams in the [I-JEPA paper](https://arxiv.org/abs/2301.08243). Two overlapping crops of one photo go through the same encoder $f_\theta$. Each patch from the first is compared with each from the second, and the score should be high only on the diagonal, where both show the same spot.](views.svg){#fig:views}

An **experiment** has a full frame, ticks on every side, and a spread as well as an
average. The lines differ in dash as well as color, so they survive a black and
white printer.

![Stochastic gradient descent on a noisy linear regression with 20 weights. (a) Loss above the best possible, for three step sizes; the line is the geometric mean of 10 runs and the band is one standard deviation. (b) The same loss averaged over the last 50 steps. Too small a step has not arrived yet, and too large a one never settles.](experiment.svg){#fig:experiment}

**Matrices** use one hue, darker for larger, with a scale beside them.

![Pruning by size, on random weights. (a) A 16 by 16 weight matrix $W$. (b) Its largest quarter, kept by the mask $M$. (c) How far the output moves when only part of $W$ is kept. Dropping the smallest weights costs much less than dropping weights at random; the dotted line marks the quarter shown in (b).](matrices.svg){#fig:matrices}

## Flame graphs

A flame graph shows where the time goes. Every box is as wide as the time it takes and
sits on what it runs inside. This kind is not drawn at all: it is a list in the post, and
it can be pointed at. The example post shows how to write one.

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
: One batch of frames, with the single kernel of @fig:kernels in blue. Timings are made up. {#fig:flame}

Most of the time goes to `das`{.step}, and over half of that is `interp`{.step}. Naming
the boxes in the text like this lights them up, both ways.

In a paper, or anywhere it cannot be pointed at, the same list can be a still figure.
Two versions go one above the other on the same scale, as in @fig:flames, so the faster
one is visibly shorter.

![The same batch as a still figure. A box shows its time only where there is room. Timings are made up.](flame.svg){#fig:still-flame}

![Beamforming one batch of frames. (a) One kernel interpolates and a second one adds, and the GPU stalls while it waits for memory to hold the result in between. (b) A single kernel does both. Timings are made up.](flames.svg){#fig:flames}

It can also move. The line sweeps across at an even pace and each box fills while its
step runs, so the long one feels long.

![The same batch, slowed down 420 times. Timings are made up.](playhead.svg){#fig:playhead}

A real measurement has far more boxes. @fig:dense is Python drawing three of the still
figures above, which takes about half a second. Reading the LaTeX math in the labels,
`mathtext.parse`{.step}, is 14% of it. Past a hundred boxes the rows get thinner, and a name
shows only where a few letters fit, so pointing at a box is how to read it.

![Drawing the method, matching and matrix figures, from 16,096 looks at what Python was doing. Boxes under 0.16% of the time are left out, and a function that calls itself again counts as one box.](drawing.flame){#fig:dense}

A list this long is a file of its own, `drawing.flame`, and goes in like an image.

## Making one

The moving figures are drawn by `moving.py`, in this post's folder. It needs only
Python, and naming figures redraws just those:

```
python3 moving.py gcd sorts
```

To make a new one, copy the function whose layout is closest and change what it
shows. If the figure lives in another post's folder, take `math.woff2` and
`math-italic.woff2` along with the script.

The still figures come from `stills.py`, which needs matplotlib. The block of settings
at the top of it is what makes a plot look like a paper's; paste it at the top of any
matplotlib script and save as `.svg`.

Both scripts read the flame graph from the list in the post, so changing a time there and
running them again redraws all of them.

A figure that was made for a paper is already in the right style. If it is a PDF,
this turns it into an SVG:

```
pdftocairo -svg figure.pdf figure.svg
```

A figure from someone else's paper needs its source in the caption. With the
paper in the post's `.bib` file, `[@key]` at the end of the caption does it.
