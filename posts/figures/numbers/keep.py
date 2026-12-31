"""Where the numbers go: charts.json for the still charts, and the `const data` line of a page for the others."""

import json
import pathlib
import re
import sys

sys.dont_write_bytecode = True
GUIDE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GUIDE))  # for misses.py


def keep(**parts):
    file = GUIDE / "charts.json"
    old = json.loads(file.read_text()) if file.exists() else {}
    new = {**old, **json.loads(json.dumps(parts))}
    file.write_text("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(new[k])}" for k in sorted(new)) + "\n}\n")


def fill(page, data):
    file = GUIDE.parent / f"figures-{page}"
    line = f"  const data = {json.dumps(data, separators=(',', ':'))};"
    text, n = re.subn(r"^  const data = .*;$", lambda _: line, file.read_text(), flags=re.M)
    assert n == 1, page
    file.write_text(text)
