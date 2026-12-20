#!/usr/bin/env python3
"""Build the site: every .md here and in posts/ becomes an .html beside it.
Where a page says `::: posts`, the list of posts is written in.

    python3 build.py                        build everything
    python3 build.py --drafts               ...including posts marked `draft: true`
    python3 build.py --preview posts/x.md   one self-contained preview/x.html

Needs pandoc (https://pandoc.org/installing.html) and nothing else.
"""
import argparse
import datetime
import json
import os
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
POSTS = ROOT / "posts"
AUTHOR = "Vikshar Rajesh"  # the byline of a post that names no author
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.47/dist/"
MARKER = "<!-- built by build.py from "  # how a generated page is recognised
LISTING = re.compile(r"^:::+ *posts *\n:::+ *$", re.M)  # where a page wants the list of posts


def pandoc(*args, stdin=None):
    try:
        done = subprocess.run(["pandoc", *map(str, args)], input=stdin,
                              stdout=subprocess.PIPE, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("pandoc is not installed: https://pandoc.org/installing.html")
    if done.returncode:
        sys.exit(done.returncode)  # pandoc has already said what is wrong
    return done.stdout


def front_matter(src):
    """The YAML block at the top of a markdown file, as a dict."""
    return json.loads(pandoc(src, "--to=markdown", "--wrap=none",
                             "--template", ROOT / "pandoc/meta.json"))


def render(source, out, options, root, text=None):
    """Turn one markdown file into a page; `text` stands in for what the file says."""
    pandoc("-" if text else source, "--from=markdown", "--to=html5", "--wrap=preserve",
           "--output", out,
           "--template", ROOT / "pandoc/template.html",
           "--lua-filter", ROOT / "pandoc/paper.lua",
           f"--katex={KATEX}",
           f"--variable=root:{root}",
           f"--variable=source:{source.relative_to(ROOT).as_posix()}",
           *options, stdin=text)
    return out


def options_for(src):
    """What pandoc needs to know about one file: (options, front matter, date)."""
    meta = front_matter(src)
    if src.parent != POSTS:  # a plain page
        return (["--variable=home"] if src.stem == "index" else []), meta, None

    name = src.relative_to(ROOT)
    for key in ("title", "date"):
        if key not in meta:
            sys.exit(f"{name}: add `{key}:` to the front matter")
    try:
        date = datetime.date.fromisoformat(str(meta["date"]))
    except ValueError:
        sys.exit(f"{name}: write the date as YYYY-MM-DD")

    options = ["--metadata=paper:true",
               f"--variable=date-display:{date:%B} {date.day}, {date.year}",
               f"--resource-path={POSTS}{os.pathsep}{ROOT}"]  # where .bib files are looked up
    if "author" not in meta:
        options.append(f"--metadata=author:{AUTHOR}")
    return options, meta, date


def build(drafts):
    pages, posts = [], []

    for src in sorted([*ROOT.glob("*.md"), *POSTS.glob("*.md")]):
        if src.name.lower() == "readme.md":
            continue
        options, meta, date = options_for(src)
        if meta.get("draft") and not drafts:
            continue
        pages.append((src, options, date))
        if date:  # a post: one entry of a markdown definition list, the month as the term
            title = meta["title"] + (" (draft)" if meta.get("draft") else "")
            posts.append((date, f'<time datetime="{date}">{date:%B} {date.year}</time>\n'
                                f":   [{title}](posts/{src.stem}.html)"))

    listing = "\n\n".join(entry for _, entry in sorted(posts, reverse=True))  # newest first
    built = set()
    for src, options, date in pages:
        text = None
        if not date:  # a plain page may ask for the list of posts
            said = src.read_text("utf-8")
            text = LISTING.sub(lambda _: listing, said) if LISTING.search(said) else None
        built.add(render(src, src.with_suffix(".html"), options, root="../" if date else "", text=text))

    # a page whose markdown is gone, or is a draft again, goes too
    for old in [*ROOT.glob("*.html"), *POSTS.glob("*.html")]:
        if old not in built and MARKER in old.read_text("utf-8", errors="ignore")[:400]:
            old.unlink()
            print("removed", old.relative_to(ROOT))

    print(f"built {len(built)} pages, {len(posts)} of them posts")


def preview(src):
    """One file with its stylesheet, images and math inlined."""
    src = src.resolve()
    options, _, _ = options_for(src)
    out = ROOT / "preview" / f"{src.stem}.html"
    out.parent.mkdir(exist_ok=True)
    render(src, out, [*options, "--embed-resources", f"--resource-path={src.parent}{os.pathsep}{ROOT}"], root="")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drafts", action="store_true", help="also build posts marked `draft: true`")
    parser.add_argument("--preview", metavar="FILE.md", type=pathlib.Path, help="write one self-contained page to preview/")
    args = parser.parse_args()
    preview(args.preview) if args.preview else build(args.drafts)
