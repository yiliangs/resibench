"""Check that every number in paper2/draft.md comes from paper2/tables.md or a cited file.

Usage, from the repository root:  python -E paper2/check_numbers.py

A number is a token of digits, optionally with a decimal part or a scientific exponent. Each
number in the prose and tables of draft.md must occur as a number in paper2/tables.md or in a
file named by a `<!-- src: ... -->` comment anywhere in draft.md. Text inside HTML comments,
citation brackets and [PLACEHOLDER: ...] brackets is not checked, nor are heading numbers, table
row indices in the first column, or "Section N" and "Table N" references. Thousands separators
are removed before matching. Exit status 1 when any number is unmatched; each one is printed
with its line.
"""
from __future__ import annotations

import gzip
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DRAFT = HERE / "draft.md"
TABLES = HERE / "tables.md"

NUM = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?:e-?\d+)?(?![\w])")


def numbers(text: str) -> set[str]:
    return {norm(m.group(0)) for m in NUM.finditer(text)}


def norm(tok: str) -> str:
    tok = tok.replace(",", "")
    if "e" in tok:
        return tok
    if "." in tok:
        tok = tok.rstrip("0").rstrip(".") or "0"
    return tok


def read(p: Path) -> str:
    if p.suffix == ".gz":
        return gzip.open(p, "rt", encoding="utf-8").read()
    return p.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    draft = DRAFT.read_text(encoding="utf-8")
    known = numbers(TABLES.read_text(encoding="utf-8"))
    missing_src = []
    for m in re.finditer(r"<!--\s*src:(.*?)-->", draft, re.S):
        for part in m.group(1).split(";"):
            path = part.strip().split(",")[0].split(" ")[0]
            if not path or "/" not in path:
                continue
            p = ROOT / path
            if p.is_file():
                known |= numbers(read(p))
            else:
                missing_src.append(path)
    # strip what is not checked
    body = re.sub(r"<!--.*?-->", "", draft, flags=re.S)
    body = re.sub(r"\[PLACEHOLDER:[^\]]*\]", "", body)
    body = re.sub(r"\[[^\]]*@[^\]]*\]", "", body)
    bad = []
    checked = 0
    for i, line in enumerate(body.splitlines(), 1):
        if line.startswith("#"):
            continue
        line = re.sub(r"\b(Section|Sections|Table|Figure|Appendix)\s+\d+(?:\.\d+)?(?:\s+and\s+\d+)?", "", line)
        line = re.sub(r"^\|\s*\d+\s*\|", "|", line)
        for m in NUM.finditer(line):
            checked += 1
            if norm(m.group(0)) not in known:
                bad.append((i, m.group(0), line.strip()[:90]))
    print(f"numbers checked: {checked}; unmatched: {len(bad)}")
    for path in missing_src:
        print(f"note: cited source not in the repository tree (not read): {path}")
    for i, tok, ctx in bad:
        print(f"  line {i}: {tok!r} in: {ctx}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
