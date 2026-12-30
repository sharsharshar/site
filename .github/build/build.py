#!/usr/bin/env python3
"""Build the site into _site/.

    python3 .github/build/build.py             build the site
    python3 .github/build/build.py --drafts    ...including posts marked `draft: true`

A post is a folder in posts/ holding one markdown file and its images. It
becomes posts/<folder>/index.html, and a line in the list on the home page,
which is written between the two `posts` comments in index.html. One marked
`unlisted: true` is left off that list, and is reached by a link. Everything else
in the repository is copied as it is.

To look at the result: python3 -m http.server --directory _site

Needs pandoc (https://pandoc.org/installing.html) and nothing else.
"""
import argparse
import datetime
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
POSTS = ROOT / "posts"
OUT = ROOT / "_site"
AUTHOR = "Vikshar Rajesh"  # the byline of a post that names no author
KINDS = ("prose", "writeup")  # what a post's `type:` can be; the home page shows it beside the title
KATEX = "https://cdn.jsdelivr.net/npm/katex@0.16.47/dist/"
LISTING = re.compile(r"(<!-- posts\b.*?-->\n).*?(<!-- /posts -->)", re.S)  # where index.html lists the posts


def pandoc(*args):
    try:
        done = subprocess.run(["pandoc", *map(str, args)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")
    except FileNotFoundError:
        sys.exit("pandoc is not installed: https://pandoc.org/installing.html")
    for line in done.stderr.splitlines():
        # pandoc cannot see a footnote used inside an algorithm, and calls it unused
        unused = re.search(r"Note with key '(.+)' defined at (.+) line \d+ .*not used", line)
        if not (unused and re.search(rf"\[\^{re.escape(unused[1])}\](?!:)", pathlib.Path(unused[2]).read_text("utf-8"))):
            print(line, file=sys.stderr)
    if done.returncode:
        sys.exit(done.returncode)  # pandoc has already said what is wrong
    return done.stdout


def read_post(folder):
    """A post folder's markdown file, its front matter (values as HTML) and its date."""
    name = folder.relative_to(ROOT)
    sources = sorted(folder.glob("*.md"))
    if len(sources) != 1:
        sys.exit(f"{name}: a post folder holds one .md file, and this one has {len(sources)}")
    meta = json.loads(pandoc(sources[0], "--to=html", "--katex", "--template", HERE / "meta.json"))
    for key in ("title", "date"):
        if key not in meta:
            sys.exit(f"{name}/{sources[0].name}: add `{key}:` to the front matter")
    try:
        date = datetime.date.fromisoformat(str(meta["date"]))
    except ValueError:
        sys.exit(f"{name}/{sources[0].name}: write the date as YYYY-MM-DD")
    if "type" in meta and meta["type"] not in KINDS:
        sys.exit(f"{name}/{sources[0].name}: `type:` is {meta['type']!r}, and it can be {' or '.join(KINDS)}")
    return sources[0], meta, date


def build(drafts):
    for stray in sorted(POSTS.glob("*.md")):
        sys.exit(f"posts/{stray.name}: give the post a folder of its own, posts/{stray.stem}/")

    # everything that is not a post, or part of the build, is copied as it is
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir()
    for item in sorted(ROOT.iterdir()):
        if item.name.startswith(".") or item in (POSTS, OUT, ROOT / "preview"):
            continue
        shutil.copytree(item, OUT / item.name) if item.is_dir() else shutil.copy2(item, OUT / item.name)

    entries, built = [], 0
    for folder in sorted(p for p in POSTS.iterdir() if p.is_dir()):
        source, meta, date = read_post(folder)
        if meta.get("draft") and not drafts:
            continue
        page = OUT / "posts" / folder.name
        shutil.copytree(folder, page, ignore=shutil.ignore_patterns("*.md", "*.bib", "*.py", "*.flame", ".*"))  # its images
        pandoc(source, "--from=markdown", "--to=html5", "--wrap=preserve",
               "--output", page / "index.html",
               "--template", HERE / "template.html",
               "--lua-filter", HERE / "paper.lua",
               f"--katex={KATEX}",
               "--variable=root:../../",
               f"--variable=date-display:{date:%B} {date.day}, {date.year}",
               f"--resource-path={folder}",  # where a .bib file is looked up
               *([] if "author" in meta else [f"--metadata=author:{AUTHOR}"]))
        built += 1
        if meta.get("unlisted"):
            continue
        title = meta["title"] + (" (draft)" if meta.get("draft") else "")
        entries.append((date, folder.name,
                        f'<dt><time datetime="{date}">{date:%B} {date.year}</time></dt>\n'
                        f'<dd><a href="posts/{folder.name}/">{title}</a></dd>\n'
                        + (f'<dd class="kind">[{meta["type"]}]</dd>\n' if "type" in meta else "")))

    # the home page, with the posts listed newest first
    home = (ROOT / "index.html").read_text("utf-8")
    if not LISTING.search(home):
        sys.exit("index.html: the two comments that mark where the posts are listed, "
                 "`<!-- posts -->` and `<!-- /posts -->`, are missing")
    listing = "".join(entry for *_, entry in sorted(entries, reverse=True))
    (OUT / "index.html").write_text(LISTING.sub(lambda m: m[1] + listing + m[2], home), "utf-8")

    print(f"built {built} posts into {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--drafts", action="store_true", help="also build posts marked `draft: true`")
    build(parser.parse_args().drafts)
