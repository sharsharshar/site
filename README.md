# vikshar.me

The site is written in markdown. `build.py` turns every `.md` file here and in
`posts/` into an `.html` file beside it, using [pandoc](https://pandoc.org).

```
index.md, contact.md     pages             ->  index.html, contact.html
posts/some-post.md       a post            ->  posts/some-post.html
                         the list of posts ->  writing.html
styles.css               the one stylesheet
pandoc/template.html     the HTML around every page
pandoc/paper.lua         sidenotes, numbering, cross-references, citations
```

## Writing a post

Add a markdown file to `posts/`. Its file name is its address:
`posts/some-post.md` is served at `/posts/some-post.html`. It starts with:

```yaml
---
title: The title
date: 2026-12-20
---
```

Those two are required. Optional: `author` (one name or a list), `abstract`,
`description`, `bibliography` (a BibTeX file in `posts/`), `draft: true`,
`toc: false`, `number-sections: false`.

[`posts/example.md`](posts/example.md) is a draft that uses every feature once
and is the reference for the syntax. In short:

| Write                                  | Get                                   |
|:---------------------------------------|:--------------------------------------|
| `text.[^1]` and `[^1]: the note`       | a sidenote                            |
| `## Heading`                           | a numbered section, listed in the contents |
| `![caption](image.png){#fig:name}`     | a numbered figure                     |
| `: caption {#tbl:name}` under a table  | a numbered table                      |
| `$$ ... $$ {#eq:name}`                 | a numbered equation                   |
| `@fig:name`, `@tbl:name`, `@eq:name`, `@sec:heading-id` | a link to it, such as "Figure 2" |
| `[@key]`                               | a citation, and an entry under References |

Images for a post go in a folder next to it, such as `posts/some-post/`.

## Building

```bash
python3 build.py
```

```bash
python3 build.py --drafts
```

```bash
python3 build.py --preview posts/some-post.md
```

The first builds the site, the second also builds drafts, and the third writes
one self-contained file to `preview/` that opens anywhere without the rest of
the site. The only requirement is pandoc.

The generated `.html` files are committed, because GitHub Pages serves the
repository as it is. `.github/workflows/build.yml` runs the build whenever
markdown is pushed and commits the result, so pushing a `.md` file is enough
to publish it.
