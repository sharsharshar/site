---
title: "Example: everything a post can do"
date: 2026-12-20
author:
  - Vikshar Rajesh
  - "[A. Coauthor](https://example.com)"
description: A reference post that uses every feature of the markdown pipeline once.
abstract: |
  This draft exists to be copied. It uses each thing a post can contain
  (sidenotes, numbered sections, figures, tables, equations, code and
  citations) once, so that reading `posts/example.md` next to the rendered
  page shows how each one is written.
bibliography: example.bib
draft: true
---

Text before the first heading is the introduction and gets no number. A
markdown footnote[^margin] becomes a sidenote, numbered in the order the
notes appear. Only `title` and `date` are required in the block at the top of
the file; everything else there is optional.

[^margin]: Like this one. On a wide screen it sits in the margin beside the
    line that refers to it; on a phone it stays hidden until its number is
    tapped.

## Sections

Headings are numbered automatically, and the contents list beside the text is
built from them. Start sections at `#` or at `##`, whichever you prefer: the
top level in the file becomes the top level on the page. Add `{-}` after a
heading to leave it unnumbered, and set `number-sections: false` or
`toc: false` at the top of the file to turn either off for a whole post.

### Subsections

A section can be referred to by the id pandoc gives its heading, which is the
heading in lowercase with hyphens: `@sec:figures-and-tables` renders as
@sec:figures-and-tables.

## Figures and tables

An image alone in a paragraph becomes a numbered figure, with its alt text as
the caption. Giving it a label lets the text point at it: @fig:pipeline shows
how a post is built.

![The build. One markdown file goes in and one page comes out; the filter is where footnotes turn into sidenotes and things get their numbers.](example/pipeline.svg){#fig:pipeline}

An image with no alt text, `![](picture.png)`, is shown as it is, with no
caption and no number. Tables work the same way as figures: a line starting
with `:` under the table is its caption, and @tbl:labels lists the labels.

| Written in the markdown           | Refers to           | Renders as              |
|:----------------------------------|:--------------------|:------------------------|
| `@fig:pipeline`                   | a figure            | @fig:pipeline           |
| `@tbl:labels`                     | a table             | @tbl:labels             |
| `@eq:mle`                         | an equation         | @eq:mle                 |
| `@sec:math`                       | a section           | @sec:math               |

: Cross-references. A label is attached with `{#fig:name}` after an image,
`{#tbl:name}` at the end of a table caption, or `{#eq:name}` after an equation. {#tbl:labels}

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

## Citations

Name a BibTeX file with `bibliography:` at the top of the post and cite its
entries by key. `[@knuth1984]` gives a citation in parentheses [@knuth1984],
`@shannon1948` one that reads as part of the sentence, as in @shannon1948, and
several keys can share one pair of brackets [@shannon1948; @knuth1984]. The
reference list is added at the end, with only the works that were cited.
