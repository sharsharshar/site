---
title: "Example: everything a post can do"
date: 2026-12-20
type: writeup
author:
  - Vikshar Rajesh
  - "[A. Coauthor](https://example.com)"
description: A reference post that uses every feature of the markdown pipeline once.
hero: hero.svg
hero-alt: A sketch of a post, with its contents list on the left and a sidenote appearing in the margin.
links:
  - paper: https://example.com/paper.pdf
  - poster: https://example.com/poster.pdf
  - code: https://example.com/code
bibliography: example.bib
draft: true
---

This draft exists to be copied. It uses each thing a post can contain once,
so that reading `posts/example/post.md` next to the rendered page shows how each
one is written.

Text before the first heading is the introduction. A markdown
footnote[^margin] becomes a sidenote, numbered in the order the notes appear.

Only `title` and `date` are required in the block at the top of the file;
everything else there is optional. `hero` names an opening graphic shown under
the title, which can be an image, a gif, or an `.mp4` or `.webm` video that
plays on a loop. `links` is a list of buttons, such as a paper, a poster and
the code, shown in the order they are written. `type` says what kind of post
this is, `prose` or `writeup`, and the home page shows it beside the title.
`draft: true` keeps a post off the site until it is ready, and `unlisted: true`
puts it on the site but not on the home page, for a page reached by a link.

[^margin]: Like this one. On a wide screen it sits in the margin beside the
    line that refers to it; on a phone it stays hidden until its number is
    tapped.

## Sections

The contents list beside the text is built from the headings; `toc: false`
at the top of the file removes it. Start sections at `#` or at `##`, whichever
you prefer: the top level in the file becomes the top level on the page.

Headings carry no numbers. Setting `number-sections: true` at the top of the
file numbers them like a paper, here and in the contents list, and `{-}`
after a heading leaves that one out of the numbering.

### Subsections

A section can be referred to by the id pandoc gives its heading, which is the
heading in lowercase with hyphens: `@sec:figures-and-tables` renders as
@sec:figures-and-tables. The link shows the heading's text, or "Section 2"
in a post that numbers its headings.

## Figures and tables

An image alone in a paragraph becomes a numbered figure, with its alt text as
the caption. Giving it a label lets the text point at it: @fig:pipeline shows
how a post is built.

![The build. One markdown file goes in and one page comes out; the filter is where footnotes turn into sidenotes and things get their numbers.](pipeline.svg){#fig:pipeline}

An image with no alt text, `![](picture.png)`, is shown as it is, with no
caption and no number. A post whose images are screenshots rather than drawn
figures can put `screenshots: true` at the top of the file: each image is then
kept to a modest height, and a click opens it full size. Tables work the same way as figures: a line starting
with `:` under the table is its caption, and @tbl:labels lists the labels.

| Written in the markdown           | Refers to           | Renders as              |
|:----------------------------------|:--------------------|:------------------------|
| `@fig:pipeline`                   | a figure            | @fig:pipeline           |
| `@tbl:labels`                     | a table             | @tbl:labels             |
| `@alg:floorplan`                  | an algorithm        | @alg:floorplan          |
| `@eq:mle`                         | an equation         | @eq:mle                 |
| `@sec:math`                       | a section           | @sec:math               |

: Cross-references. A label is attached with `{#fig:name}` after an image,
`{#tbl:name}` or `{#alg:name}` at the end of a table's or an algorithm's
caption, or `{#eq:name}` after an equation. {#tbl:labels}

## Math

Inline math goes between single dollar signs, $e^{i\pi} + 1 = 0$, and display
math between double ones. An equation followed by a label is numbered:

$$ \hat{\theta} = \arg\max_{\theta} \sum_{i=1}^{n} \log p(x_i \mid \theta) $$ {#eq:mle}

so that later text can refer to @eq:mle. An equation with no label has no
number:

$$ H(X) = -\sum_{x} p(x) \log_2 p(x) $$

Math works inside sidenotes too.[^entropy]

[^entropy]: $H(X)$ is the entropy of $X$, in bits, as defined by
    @shannon1948.

## Code

A fenced block with a language name is highlighted:

```verilog
module mux2 (input a0, a1, s, output x);
  assign x = s ? a1 : a0;
endmodule
```

## Algorithms

A fenced block marked `algorithm` is pseudocode, as in @alg:floorplan. Each
line is a numbered step, indenting a line nests it, and a blank line leaves a
gap. Words like `if` and `while` at the start of a line turn bold. Math needs no
dollar signs here: single letters, `h_i`, `<-`, `<=`, `!=` and `*` are typed
plainly, and so is LaTeX such as `\sqrt{A}`. Longer words are left as they are.
`//` starts a short comment, which stays on the line, and a footnote on a line
becomes a sidenote beside it. The caption goes underneath, written like a
table's.

```algorithm
input: B, a set of n modules (h_i, w_i, r_i, p_i)
output: B, with every position p_i filled in

A <- total area of the modules
X, Y <- round(\sqrt{A})  // start from a square
while X*Y < A
    if X < Y then X <- X + 1
    else Y <- Y + 1
h <- SelectSeed(X, Y)[^seed]

while some module is unplaced
    *full* <- SortingProcess(h, X, Y)
    if *full* then h <- FullProcess()
    else h <- ExtensionProcess()  // no room left, so grow the frame
```
: the main loop {#alg:floorplan}

[^seed]: A real sidenote, on a line of the algorithm. It is written like any
    other footnote and numbered along with them.

## Flame graphs

A fenced block marked `flame` is a flame graph, as in @fig:flame. Each line is a
name, how long it took, and after a colon what it does, which shows when the box is
pointed at or tapped. An indented line runs inside the one above it, and the name in
bold is the blue one. Times can be in any unit, and a line without one takes as long
as what is inside it. The caption goes underneath, and the graph is numbered with the
other figures.

```flame
build 2.0 s: Everything the build does. These times are made up.
  read 0.3 s: Looks through posts/ for markdown files.
  **pandoc** 1.4 s: Turns each markdown file into a page.
    filter 0.8 s: Makes the sidenotes and numbers the figures.
    math 0.3 s: Marks up the equations.
  list 0.2 s: Writes the posts into the home page.
```
: Where the time goes in a build. Timings are made up. {#fig:flame}

A name in the text can be tied to its box: writing `` `pandoc`{.step} `` gives
`pandoc`{.step}, and pointing at either one lights up both.

A long list can be a file of its own, ending in `.flame`, that goes in like an image:
`![Caption](name.flame){#fig:name}`.

## Rooflines

A fenced block marked `roofline` shows how close each kernel gets to the fastest the
chip allows, as in @fig:roofline. The chip comes first: its memory, in bytes a
second, and its math units, in FLOP/s. Then a line for each kernel has its name, its
speed, `at` its flop per byte, and after a colon what to say about it.

```roofline
memory 100 GB/s
math units 1 TFLOP/s
copy and add 0.02 at 0.25: Hardly any math for each byte, so it waits for memory.
convolution 0.6 at 30: Uses each number many times. These speeds are made up.
```
: Two kernels under one roof. Speeds are made up. {#fig:roofline}

Written as `` ```{.roofline .bars} ``, it also has a row of boxes showing how much of the roof
each kernel reaches. With `.steps` the lines are versions of one kernel to go through in order,
and `.color` fills in the part under the roof. Under a step, lines of `#`, `+` and `.` draw a
little matrix in blue, pale blue and grey. The page on rooflines in the figure guide has one of each.

## Results

A fenced block marked `results` is a table with its numbers drawn in the middle, as in @fig:results.
The first line says what is measured and names the two columns. Each line after it is a name and its
two numbers, with the unit right after the number.

```results
build time: before, after
this post 2.4s 0.9s
the home page 0.6s 0.5s
```
: Two pages, before and after. Times are made up. {#fig:results}

Without the names of the columns, a line has one number and gets a bar, and the name in bold is the
blue one. A line that ends in a colon starts a group.

A small program can go in a post too. Put its style, markup and script in one file and add it like an
image: `![Caption](name.html){#fig:name}`.

## Citations

Name a BibTeX file with `bibliography:` at the top of the post and cite its
entries by key. `[@knuth1984]` gives a citation in parentheses [@knuth1984],
`@shannon1948` one that reads as part of the sentence, as in @shannon1948, and
several keys can share one pair of brackets [@shannon1948; @knuth1984]. The
reference list is added at the end, with only the works that were cited.
