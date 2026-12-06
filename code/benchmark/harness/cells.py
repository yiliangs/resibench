"""The four cells of the benchmark: the one table every runner, renderer and adapter reads.

Two prompts by two modes (the first author, 2026-11-13). The prompt is the template prompt_<prompt>.md;
the mode selects the {{#<mode>}} blocks of the templates and the tool policy; only the explicit
own-tools cell has the grader as a tool (the first author, 2026-11-13). No cell has a web tool (task-spec
Section 7). Every cell gives the cores; the cores-free variant is dropped (the first author, 2026-11-14).

The footer is the harness's delivery text appended after the rendered prompt: where the answer
goes and, in the grader cell, the grader command. The once footer is the pilot's zero-shot footer
(pilot.py FOOTER_ZS, removed 2026-11-15); the tools footers keep the pilot's tool-use wording for the file and
the grader and drop its tool restriction, which the own-tools mode does not have.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

MODES = ("once", "tools")
OUTPUT_NAME = "layout.json"     # the answer file, in the run's work folder
PROMPT_NAME = "prompt.md"       # the rendered prompt and footer, the only file the work folder starts with


@dataclass(frozen=True)
class Cell:
    name: str
    prompt: str        # template variant: "blind" (implicit) or "rules" (explicit)
    mode: str          # "once" (one attempt) or "tools" (own tools)
    grader: bool       # the grader is a tool in this cell
    ruleset: Optional[str] = None   # the rule set it is graded by and shown, None grade.RULESET
    block_cap: int = 3   # the most blocks the cell runs (clause C-BLOCK-CAP)
    stop_rule: bool = True   # the precision stop rule may end the cell before its cap (clause C-BLOCK-CAP)

    def policy(self, grader_command: Optional[str] = None) -> "ToolPolicy":
        if self.grader and not grader_command:
            raise ValueError(f"cell {self.name} needs the grader command")
        return ToolPolicy(write=True, shell=self.mode == "tools",
                          grader=grader_command if self.grader else None, web=False)


@dataclass(frozen=True)
class ToolPolicy:
    """What the agent may use, in vendor-neutral terms; an adapter turns it into flags.
    write: write the answer file (every cell; in the once mode the only tool, as in the pilot's
    zero-shot runs); shell: run commands, read and write files, the agent's own built-in tools;
    grader: the exact grader command line, or None; web: always False."""
    write: bool
    shell: bool
    grader: Optional[str]
    web: bool = False


CELLS = {c.name: c for c in (
    Cell("implicit-once", "blind", "once", False, block_cap=3, stop_rule=False),
    Cell("implicit-tools", "blind", "tools", False, block_cap=3, stop_rule=False),     # the headline (the first author, 2026-11-13)
    Cell("explicit-once", "rules", "once", False, block_cap=3),
    Cell("explicit-grader", "rules", "tools", True, block_cap=1),     # the ceiling (the first author, 2026-11-13)
)}
HEADLINE = "implicit-tools"
# Author decision of 2026-11-16: the cell measures performance in a realistic session, and a
# person stops after about 6 rounds of revision
GRADER_CAP = 6

# The precision stop rule of a (vendor, cell) batch (author decision of 2026-11-16). The floors
# run in blocks of BLOCK_SIZE (the first author, 2026-11-16: 5 blocks of 30, 10 floors per size group); the
# rule is read at block ends only (agent judgment: every cell stays a multiple of 30 floors with
# equal size groups). A cell stops when the 95 per cent Wilson score interval (agent judgment:
# Wilson behaves at rates near 0 and 1) of each of its reported rates has a half-width of at most
# STOP_HALF_WIDTH (the first author, 2026-11-16: 8 percentage points). Every cell runs at most its
# Cell.block_cap blocks (clause C-BLOCK-CAP): three in the one-attempt cells (author decision of
# 2026-11-16: a floor of 6 or more units took 2,215 s in a one-attempt cell on 2026-11-16, and at
# 90 floors a rate near 50 per cent has a half-width of about 10 points) and in the headline, and
# one in the grader cell (author decision of 2026-11-29: every agent runs one block of 30 floors
# there, so that the agents are even). The rule is read at the block ends of the rules-stated cells
# only; the two cells with no rule stated run every block up to the cap (author decision of
# 2026-12-02: 90 floors for both, because every contrast is paired on these floors; his decision of
# 2026-11-16 that the headline is exempt from the stop rule).
BLOCK_SIZE = 30
STOP_HALF_WIDTH = 0.08
STOP_Z = 1.959963984540054      # two-sided 95 per cent normal quantile

# The per-run time limit is a guard, not a budget, the same for every run, floor, cell and vendor,
# and the agent is not told it (author decision of 2026-11-16); its value is agent judgment the
# owner accepted on 2026-11-16: a floor of 6 or more units took 2,215 s and 231,181 output tokens
# in a one-attempt Claude run (about 104 tokens per second) and the October pilot's Opus runs on
# large floors ended at 384,000 to 512,000 output tokens, so 5,400 s (about 563,000 tokens at that
# speed) lies above the point where a run ends for other reasons. Calibration (agent judgment the
# owner accepted on 2026-11-16, after Terminal-Bench, arXiv 2601.11868): a run of block 1 that hits
# the guard pauses the batch before block 2 (bench.EXIT_CALIBRATION).
TIME_LIMIT_S = 5400


def wilson(k: int, n: int, z: float = STOP_Z) -> tuple:
    """The Wilson score interval (low, high) of k successes in n trials; (0, 1) when n is 0."""
    if n <= 0:
        return 0.0, 1.0
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def cell(name: str) -> Cell:
    try:
        return CELLS[name]
    except KeyError:
        raise ValueError(f"unknown cell {name}; cells: {', '.join(CELLS)}") from None


FOOTER_ONCE = """
---

Output instructions for this run (they replace the line above that says to return the JSON object only):

- Write the JSON object, and nothing else, to the file {output} in your working folder.
- The file holds exactly one JSON object in the shape the task above defines, with no Markdown fence and no text around it.
- Use no other tool. Do not read, search, list or run anything, and do not open any file. Work from this prompt alone.
- After writing the file, reply with the single word: done
"""

FOOTER_TOOLS = """
---

Output instructions for this run:

- Write your answer, the JSON object and nothing else, to the file {output} in your working folder.
- The file holds exactly one JSON object in the shape the task above defines, with no Markdown fence and no text around it.
- You may use the tools you have, for example to write and run your own code that draws and checks the layout.{grader}
- The file as it stands when you finish is your final answer.
- After the final write, reply with the single word: done
"""

GRADER_LINE = """
- You may grade the current file with this exact command, run from your working folder, at most {cap} times in all:
  {command} {output}
  It prints the converter report of the draft (the spaces, areas and doors your walls make, facts of geometry only), then its grade record: the three verdicts (building code, built practice, architects' preferences), the first failing check of each and the detail of every check. If a verdict is not PASS, revise the draft to fix that group's first failing check, write it again and grade it again."""


def footer(c: Cell, grader_command: Optional[str] = None) -> str:
    if c.mode == "once":
        return FOOTER_ONCE.format(output=OUTPUT_NAME)
    line = GRADER_LINE.format(cap=GRADER_CAP, command=grader_command, output=OUTPUT_NAME) if c.grader else ""
    return FOOTER_TOOLS.format(output=OUTPUT_NAME, grader=line)
