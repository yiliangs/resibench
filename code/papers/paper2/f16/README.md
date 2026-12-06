# Freeze-16 numbers for paper 2

Generated tables that the draft cites for rule set v2 under instrument freeze 16, as `../f13/` does for
freeze 13. Nothing here is edited by hand; a rerun replaces every output.

| file | what it is |
|---|---|
| `core.py` | Writes [core.md](core.md) and `core.json`: nineteen sections (runs, pass rates per verdict, built plans, changes between conditions, per-statement failure rates, tier 3 and the bedroom entry, first failures, grader calls, time and tokens, unit score, ratings, the first rule set on the same runs, floor difficulty, the two Claude runs with a model fallback, runs with a safety stop, stating the rules on the shared floors, the two rounds with the rules stated, all three of law, practice and architects, the two rounds and the unstated plans paired by floor). |
| `stored_counts.py` | Writes [stored_counts.md](stored_counts.md) and `stored_counts.json`: the split of `bathroom.main` failures between area and short side on the plans of Table F17, entrance-door near misses on the freeze-17 batch, and transcript events of the freeze-17 batch, each with its check on an earlier set (record `stored-run-counts-2026-12-03.md`). Reads the untracked run folders. |
| `geometry.py` | Writes [geometry.md](geometry.md) and `geometry.json`: the measures of `../f13/geometry.py`, run by its own code, on the plans of record of rule set v2, passing being the law, practice and architects' verdicts. Reads the untracked run folders. |
| `multiplicity.py` | Writes [multiplicity.md](multiplicity.md) and `multiplicity.json`: the exact McNemar p-value of every per-rule comparison of the paired recount of Table F15 (record `first-round-per-rule-paired-failures-only-2026-12-03.md`) and the rules that remain under Holm and Benjamini-Hochberg within each agent and comparison (record `per-rule-multiplicity-2026-12-03.md`). |
| `rules.py` |  Writes [rules.md](rules.md) and `rules.json`: the rule tables of the appendices per tier from `benchmark/clauses.toml`, with the built failure of each rule. |

Run from the repository root:

    .venv\Scripts\python.exe -E -B papers/paper2/f16/core.py
    .venv\Scripts\python.exe -E -B papers/paper2/f16/rules.py
    .venv\Scripts\python.exe -E -B papers/paper2/f16/figures.py --out <academic-figures>/projects/roomlayout-solver/data

`figures.py` writes `figures.json`, the data of every figure module `fig_<name>.py` listed in it (Figures 4
to 7 are `headline_dots`, `rules_vs_built`, `two_lists` and `kitchen`), and with `--out` a JSON per figure,
plus a CSV with a `source` column for the modules that export one, for the drawing scripts of academic-figures.

Inputs are committed files only: the records under `records/benchmark-studies/` that each table names in
its source line (the freeze-17 batch with the rules unstated and its grades, the rules-unstated regrade of
2026-11-30, the built plans per statement, the unit score corrections, the blind test and the graded score
definition, the blind unit review of 2026-11-26), the manifest `benchmark/instances/rerun150/manifest.json`
and `benchmark/clauses.toml`.

The two conditions with the rules unstated come from the freeze-17 batch, the result of record by author decision of 2026-12-03: ledgers `ledger-freeze17-<agent>.jsonl` of `freeze17-batch-2026-12-03`, validity and
per-statement grades from `freeze17-batch-grades-2026-12-03` (`plans-batch.jsonl`, `grades-batch.jsonl.gz`).
The earlier request with the rules unstated (`rules-unstated-regrade-freeze16-2026-11-30`) stays loaded apart
(`core.Data.E`) and is read only where an input exists for its plans alone: the pairing with round 1
(Sections 17 and 19 and Figure 6), the first rule set's verdicts (Section 12), the unit score and the blind
test (Sections 10 and 11) and the bedroom-door log (the last rows of Section 6's second table); each such
caption says so.

The record of the batch with the rules stated, the folder `rules-stated-batch-freeze16-final-2026-12-01` under
`records/benchmark-studies/` (the complete batch; `rules-stated-batch-freeze16-2026-12-01` is its cut at 60
Claude runs in one attempt), is read when it exists (ledgers `ledger-rerun-<agent>-f16.jsonl`, `grades-batch.jsonl.gz`, `plans-batch.jsonl`,
`units-batch.jsonl`, `units-batch-corrected-2.jsonl`). Until then every table that needs those conditions
says "not yet recorded", and a rerun after the record lands fills them with no code change. A condition
with fewer runs than its block cap is marked provisional. The environment variable `F16_STATED_RECORD`
points the loader at a test copy of that layout and is unset in every real run.

The bootstrap resamples floors, 2000 draws with seed 20261201 (agent judgment, carried from
`../f13/core.py`), so two runs over the same files write identical files.
