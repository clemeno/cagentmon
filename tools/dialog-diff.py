"""Compare the question dialog of two Claude Code versions, before adding the new one to MAPPED.

usage: python -I -X utf8 tools/dialog-diff.py <mapped version> <new version>

Reads the binaries in ~/.local/share/claude/versions and prints a diff of each part of the
bundle that the keys of `keys` (src/ask.rs) go through: the dialog itself, the select input
hook, and the multi-select's state hook and component. Minified names, memo-cache slots and
chunk names are normalized, so what remains is mostly real change. A change only to how
things look or to mouse handling keeps the keys; anything in key handling needs a reading.
"""

import difflib
import mmap
import os
import re
import sys

# name, anchor, bytes before, bytes after; the window spans the last group of matches,
# which lies in the bundle's source (earlier matches sit in its bytecode's string table)
PARTS = [
    ("dialog", rb"Chat about this", 40000, 40000),
    ("select input hook", rb"\(\{isDisabled:[\w$]+=!1,jumpsGoToNo:", 300, 15000),
    (
        "multi-select state",
        rb"\{options:[\w$]+,defaultValue:[\w$]+,onChange:[\w$]+,onSubmit:[\w$]+,"
        rb"onFocus:[\w$]+,onCancel:[\w$]+,isDisabled:[\w$]+,submitButtonText:",
        300,
        15000,
    ),
    (
        "multi-select",
        rb"\{isDisabled:[\w$]+,refuseInput:[\w$]+,visibleOptionCount:[\w$]+,overflowHint:",
        300,
        15000,
    ),
]
KEEP = {"if", "do", "in", "of", "for", "let", "new", "try", "var"}
# a short literal, kept whole so that key names ("n", "tab") stay; else a short name, but
# not a property after a single dot (a spread's "..." does not count)
TOKEN = re.compile(r'"[\w$+-]*"|(?<![\w$])(?:(?<=\.\.\.)|(?<!\.))([A-Za-z_$][\w$]{0,2})(?![\w$])')


def window(data: mmap.mmap, anchor: bytes, before: int, after: int) -> str:
    """The text around the last group of the anchor's matches."""
    marks = [m.start() for m in re.finditer(anchor, data)]
    if not marks:
        sys.exit(f"anchor not found: {anchor!r}")
    group = [m for m in marks if marks[-1] - m < 50000]
    return data[group[0] - before : group[-1] + after].decode("utf-8", "replace")


def normalize(text: str) -> list[str]:
    """One statement per line, short names as `_`, memo slots as `#`, no chunk names.

    The window's first and last lines are cut mid-statement and dropped.
    """
    text = re.sub(r"([;{}])", r"\1\n", text)
    text = TOKEN.sub(lambda m: m.group(0) if m.group(1) is None or m.group(1) in KEEP else "_", text)
    # shortcut: any index of a short name reads as a memo slot (m[0] too); read the raw code
    # around a hunk when its indexes matter
    text = re.sub(r"_\[\d+\]", "_[#]", text)
    text = re.sub(r"chunk-[a-z0-9]+\.js", "chunk-#.js", text)
    return [line for line in text.split("\n")[1:-1] if not line.startswith("// Version:")]


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    old, new = sys.argv[1], sys.argv[2]
    root = os.path.expanduser("~/.local/share/claude/versions")
    texts: dict[str, list[list[str]]] = {}
    for version in (old, new):
        with open(os.path.join(root, version), "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data:
            texts[version] = [normalize(window(data, anchor, b, a)) for _, anchor, b, a in PARTS]
    for i, (name, *_) in enumerate(PARTS):
        diff = list(difflib.unified_diff(texts[old][i], texts[new][i], old, new, n=1, lineterm=""))
        print(f"===== {name}: {sum(1 for line in diff[2:] if line[:1] in '+-')} changed lines")
        for line in diff[2:]:
            # a change may lie past the cut: changed lines print whole
            print(line if line[:1] in "+-" else line[:240])


# self-check of the normalization
assert normalize('x;let a=b.c(1),z=[...zn];q[12]=O.key==="n";y') == [
    "let _=_.c(1),_=[..._];",
    '_[#]=_.key==="n";',
]
if __name__ == "__main__":
    main()
