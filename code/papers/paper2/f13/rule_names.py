"""The display names of the 31 rules of freeze 13, as the Paper 2 draft prints them.

The draft's prose and tables name the rules (Table A1 for rules 1 to 13, column Check; Table B1
for rules 14 to 31, without the pilot's "(P5)"-style label); the grader names them by its check
keys (benchmark/clauses.toml R01 to R31, field `check`). Some differ on purpose ("corridor share"
is the draft's "Public corridor share"), so a figure prints the draft name and matches data by
the rule number. Used by the figure exporters fig_*.py.
"""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DRAFT = ROOT / "papers" / "paper2" / "draft.md"
CLAUSES = ROOT / "benchmark" / "clauses.toml"
T1_HEADER, TA1_HEADER = "| Rule | Check | Kind |", "| Rule | Role |"


def table(lines: list[str], header: str) -> list[list[str]]:
    """The body rows of the markdown table whose header line starts with `header`."""
    i = next(k for k, ln in enumerate(lines) if ln.startswith(header))
    rows = []
    for ln in lines[i + 2:]:
        if not ln.startswith("|"):
            break
        rows.append([c.strip() for c in ln.strip().strip("|").split("|")])
    return rows


def draft_names() -> dict[int, str]:
    """{rule number: draft name}, rules 1 to 13 from Table A1 and 14 to 31 from Table B1."""
    lines = DRAFT.read_text(encoding="utf-8").splitlines()
    names = {int(r[0]): r[1] for r in table(lines, T1_HEADER) if r[0]}
    for r in table(lines, TA1_HEADER):
        m = re.match(r"(\d+)\s*(?:\(P\w+\))?\s*(.*)", r[0])
        if m:
            names[int(m.group(1))] = m.group(2)
    return names


def grader_numbers() -> dict[str, int]:
    """{grader check key: rule number} from clauses R01 to R31 (R<nn> is rule nn)."""
    out = {}
    for c in tomllib.loads(CLAUSES.read_text(encoding="utf-8"))["clause"]:
        m = re.fullmatch(r"R(\d\d)", c["id"])
        if m and "check" in c:
            out[c["check"]] = int(m.group(1))
    return out


def short(name: str) -> str:
    """A chart-row form: the draft name up to its first comma (or colon, as in rule 17)."""
    return re.split(r"[,:]", name)[0].strip()


def names() -> tuple[dict[int, str], dict[str, int]]:
    """Both maps, asserted to cover the same rule numbers, 1 to the last without a gap."""
    d, g = draft_names(), grader_numbers()
    assert sorted(d) == sorted(g.values()) == list(range(1, len(d) + 1)), (sorted(d), sorted(g.values()))
    return d, g
