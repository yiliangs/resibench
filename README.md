# ResiBench 1.0.0

ResiBench is a benchmark of whole-floor residential layout graded on three sources of rules; this
version is graded at freeze 18.

This set holds every run of three coding agents on a whole-floor residential layout benchmark that
the paper reports: 2280 runs in 5 batches. Each agent received one floor of a multi-unit
building (its outline, cores and unit programme) and wrote the floor's layout as walls, doors and
room labels. A grader read the layout and gave verdicts. The set holds, per run, the text files the
agent wrote (among them the layout the grader read), the rooms the grader built from that layout, and
the grade; the grade of the built plan of each of the
150 floors; and, for the whole set, the prompts, the 150 instances, the statements of the two rule
sets, and one table row per run. Beside the data, `code/` holds the grader at freeze 18 with
the clause file of rule set v2, the harness that ran the agents and the scripts that generate the
numbers of the paper, and `RESULTS.md` holds the results table.

Transcripts, launch commands and standard error output are not included in this version.

## Results

`RESULTS.md` gives, per agent and condition, the floors whose plan passes the law verdict, the
practice verdict, the architects' judgment and all three, with the built plans as the first rows. To
add a row, see "Adding a row" below.

## The batches

| batch | cells | ran under freeze | runs | graded | grade |
|---|---|---|---|---|---|
| `rules-unstated` | implicit-once, implicit-tools | 17 | 540 | 536 | freeze 18, rule set v2 |
| `rules-unstated-earlier` | implicit-once, implicit-tools | 12, 13 | 720 | 712 | freeze 18, rule set v2 |
| `rules-stated-round-1` | explicit-once, explicit-grader | 13 | 420 | 420 | freeze 18, rule set v2 |
| `rules-stated-round-2` | explicit-once, explicit-grader | 16 | 360 | 342 | freeze 18, rule set v2 |
| `repeated-attempts` | implicit-once, implicit-tools | 13 | 240 | 240 | stored with the run, rule set v1 |

- `rules-unstated`: the agents are given the floor and the goal but not the rules.
- `rules-unstated-earlier`: an earlier batch with the rules unstated, whose request asks for a permit
  alone.
- `rules-stated-round-1`: the agents are given the rules of rule set v1.
- `rules-stated-round-2`: the agents are given the rules of rule set v2.
- `repeated-attempts`: runs in which one agent ran each floor of a study several times in one cell,
  numbered by `attempt` from 1 within the batch; the run of the same floor and cell in
  `rules-unstated-earlier` is not one of them. They measure how often a verdict changes between
  attempts.

## The agents

| vendor | agent | model | effort |
|---|---|---|---|
| claude | Claude Code | claude-opus-5-5 | high |
| codex | Codex CLI | gpt-6.2-sol | high |
| qwen | Qwen Code | qwen4-max | high |

Every run is in a fresh container with no web access; the agent's work folder is
`/home/agent/work`, and paths in the agent's files name that folder. The time limit is 5,400 s.

The files under each run's `work/` folder are machine-generated: each is output of one of the
three products above (Claude Code, Codex CLI, Qwen Code), written during the run, and none was
edited by a person.

## Licence

The data (everything outside `code/`) is released under CC BY 4.0
(https://creativecommons.org/licenses/by/4.0/), as `LICENCE.md` states; the instances keep the
attribution that `ATTRIBUTION.md` gives. Everything under `code/` (the grader, the harness and the
number scripts) is released under the MIT licence (`code/LICENSE`).

## The code

`code/` holds 100 files laid out as in the repository, so that every path and import
resolves with `code/` as the working directory and none needs an edit. The text of the files is the
repository's with three changes: the author's decisions are cited as "author decision", any other
mention of the author as "the first author", and references to issues and pull requests of the
author's working repository are removed. The clause file keeps every rule, check, level and value.

| path under `code/` | what it is |
|---|---|
| `benchmark/grade.py`, `tables.py`, `unitscore.py`, `arch*.py`, `room_labels.py`, `walls/`, `egress/egress_probe.py`, `unit_score.json` | the grader at freeze 18 and the modules it loads |
| `benchmark/clauses.toml` | every statement of rule sets v1 and v2 with its source, check, level and values; the grader loads it |
| `benchmark/harness/` | the harness: the experimental cells, the stop rule, the adapters of the three agents (`vendors/`), their container images and the grader tool |
| `benchmark/prompt_*.md` | the prompt templates (the same files as under `prompts/`) |
| `benchmark/build_instances*.py`, `practice_candidates.py` | the code that built the instances and measured the practice limits; both read the MSD data set, which is not included |
| `benchmark/instances/rerun150/manifest.json` | the run order, size groups and draw seeds of the 150 instances; the instance files are in `instances/` |
| `papers/paper2/f13/`, `f16/`, `corridor/`, `check_numbers.py`, `tables.py`, `extra_stats.py` | the scripts that generate the numbers of the paper, with the files they wrote (`core.md`, `core.json`, ...) |
| `records/benchmark-studies/` (`freeze18-regrade-2026-12-03`, `architect-score-graded-definition-2026-11-30`, `blind-unit-review-results-2026-11-26-tables.json`) | the records `f16/core.py` reads that fit this version: the freeze-18 grades of every stored plan with the scripts that wrote them, the rated units of the architects' score, and the tables of the blind unit review |

The harness uses the working name `frontier-bench` in its container image names, a container label
and its configuration paths.

The grader needs Python with numpy, shapely, scipy and matplotlib (it was run with Python 3.14.3,
numpy 2.5.3, shapely 2.1.2, scipy 1.18.1 and matplotlib 3.11.2).

To grade a layout, run from `code/`:

    python -E benchmark/grade.py <floor_id> given <layout.json> --instances-dir ../instances

The command prints the verdicts and every check and writes the grade record to
`records/frontier-v1/out/<floor_id>_given_<label>_grade.json` (the label is the layout's file name
without suffix, or `--label`). The grader reads the instance from `../instances` and nothing else of
the data set. The grade of a layout in `runs/.../work/layout.json` is the run's `grade.json`. For a
run of the `repeated-attempts` batch, whose grade is under rule set v1, add `--ruleset f13`: the
verdicts that the stored grade holds come out equal.

The built plans themselves, in the answer format, are in `instances/answers/`; they derive from MSD and carry its CC BY 4.0 licence (`ATTRIBUTION.md`). The grader grades one with `python -E benchmark/grade.py <floor_id> given --built --instances-dir ../instances` from `code/`; `built/` holds their grades.

Not in this version:

- The records that `papers/paper2/f16/core.py` reads besides the two it finds here (the freeze-17
  ledgers, the earlier request's regrade, the architects' score corrections and blind test, the
  first round's regrade and the stated batch). They are over this version's size limit or name the
  harness's containers outside `code/benchmark/harness/`. `core.py` therefore stops at the first of
  them; `core.md` and `core.json`, as it wrote them at freeze 18, are included, and `RESULTS.md`
  is generated from `core.json`.
- The freeze check. `benchmark/FREEZE.toml` holds the hashes of the repository's files and lists
  files that are not in this tree, and the text of the files here differs from the repository's by
  the changes above, so the harness's check (`benchmark/harness/freeze.py`) does not hold on this
  copy and `bench.py` and `regrade.py` refuse to start. The grader does not run it.
- The inputs of `extra_stats.py`, `tables.py`, `f13/` and `corridor/` (the earlier frontier-v1
  records, run folders and archives); their outputs are included.

## Adding a row

A row of `RESULTS.md` is one agent under one condition, counted on the 90 shared floors (positions 1
to 90 of `instances/index.json`).

1. Choose the condition and its prompt: `prompts/cells/rules-unstated/implicit-once.md` (one attempt,
   file writing only) or `implicit-tools.md` (own tools), or `prompts/cells/rules-stated-round-2/`
   for the rules stated.
2. Run the agent once on each of the 150 instances. For a floor, give the agent the prompt file
   with `{{INSTANCE_JSON}}` replaced by the JSON of `instances/<floor_id>_given.json` as Python's
   `json.dumps` writes it, and a work folder. It writes its layout to `layout.json` in the format
   the prompt describes. Run an agent with a time limit and no web access, as the paper's agents ran
   (5,400 s).
3. Grade each layout with the command above, from `code/`. Read `verdict` (law), `practice_verdict`
   and `architect_verdict` from the record: each is `PASS` or `FAIL at <check>`. A run with no
   layout, or a layout that does not parse, fails every verdict.
4. For the 90 shared floors, count the floors that pass each verdict and the floors that pass all
   three. That is the row: runs, law, practice, architects' judgment, all three.
5. Send the row, a ledger and the layouts through the issue tracker of the repository that hosts
   this code. The ledger has one line per run in the form of `runs.jsonl` (the fields below); the
   layouts are the `layout.json` files, one per floor.

## The four cells

| cell | prompt | mode | grader as a tool |
|---|---|---|---|
| implicit-once | blind (the task without the rules) | one attempt, file writing only | no |
| implicit-tools | blind | own tools: shell, scripts, many attempts | no |
| explicit-once | rules (the task with the rules written out) | one attempt, file writing only | no |
| explicit-grader | rules | own tools | yes |

A cell's prompt is assembled from the templates in `prompts/`: `prompt_blind.md` (implicit
cells), or `prompt_rules.md` (rule set v1) or `prompt_rules_v2.md` (rule set v2) for the explicit
cells; `{{OUTPUT}}` is replaced by `prompt_output.md`, the output format; `{{WALL_MAX}}` by the
grader's wall thickness cap; of the blocks `{{#once}}...{{/once}}` and `{{#tools}}...{{/tools}}` the
one of the cell's mode is kept and the other removed; a footer for the mode is appended, which in
the grader cell names the grader command. The templates are those of freeze 18. The batches ran
under earlier freezes, so the rendered prompt of each cell of each batch, with the instance left as
`{{INSTANCE_JSON}}`, is what the agents of that batch were given:

- `prompts/cells/rules-unstated/implicit-once.md`
- `prompts/cells/rules-unstated/implicit-tools.md`
- `prompts/cells/rules-unstated-earlier/implicit-once.md`
- `prompts/cells/rules-unstated-earlier/implicit-tools.md`
- `prompts/cells/rules-stated-round-1/explicit-once.md`
- `prompts/cells/rules-stated-round-1/explicit-grader.md`
- `prompts/cells/rules-stated-round-2/explicit-once.md`
- `prompts/cells/rules-stated-round-2/explicit-grader.md`
- `prompts/cells/repeated-attempts/implicit-tools.md`

A run's prompt is that file with `{{INSTANCE_JSON}}` replaced by the instance file's JSON as
Python's `json.dumps` writes it (default separators); its sha256 is the run's `prompt_sha256`,
and the build checked this for every run.

## The grades

Every run that carries a grade carries the grade the paper reports. For the first four batches that
is the freeze-18 grade under rule set v2, which the grader of freeze 18 gave to the
stored plan of the run, whatever its prompt stated; the grade stored at run time is not in the set.
The `repeated-attempts` batch carries the grade stored with the run, under rule set v1, as the paper
reports it. `grade_freeze` and `ruleset` in `runs.jsonl` say which. A grade holds four verdicts,
each `PASS` or `FAIL at <check>`, with the first failing check in the matching first-failure field:

- `verdict`, `first_failure`: the law verdict, the building-code checks;
- `practice_verdict`, `practice_first_failure`: the practice verdict, limits measured on built plans;
  `practice_rules_broken` lists every practice rule the plan breaks;
- `architect_verdict`, `architect_first_failure`: the architects' judgment, under rule set v2 only;
- `preference_verdict`, `preference_first_failure`: under rule set v2 the verdict of the published
  standards, under rule set v1 the architects' preferences.

`grade.json` holds, besides, the status of every statement of the rule set (with its status per unit
where the statement is judged per unit), the unit scores, any format error of the answer and the
number of repeated wall points. A run the grade record does not cover has no `grade.json` and null
grade fields; the paper counts it as failing every verdict. The grader calls of a run made with the
grader (`grader_calls.jsonl`) are what the agent saw, from the grader of the run's own freeze; they
are not regraded.

## The built plans

`built/<floor_id>.json` is the freeze-18 grade, under rule set v2, of the built plan of each of the
150 floors, restated in the wall format. The paper uses it as the reference for the floor.

## Counts

Batch `rules-unstated`, 540 runs, 536 with a grade:

| vendor | implicit-once | implicit-tools | explicit-once | explicit-grader | all |
|---|---|---|---|---|---|
| claude | 90 | 90 | 0 | 0 | 180 |
| codex | 90 | 90 | 0 | 0 | 180 |
| qwen | 90 | 90 | 0 | 0 | 180 |
| all | 270 | 270 | 0 | 0 | 540 |

Batch `rules-unstated-earlier`, 720 runs, 712 with a grade:

| vendor | implicit-once | implicit-tools | explicit-once | explicit-grader | all |
|---|---|---|---|---|---|
| claude | 90 | 150 | 0 | 0 | 240 |
| codex | 90 | 150 | 0 | 0 | 240 |
| qwen | 90 | 150 | 0 | 0 | 240 |
| all | 270 | 450 | 0 | 0 | 720 |

Batch `rules-stated-round-1`, 420 runs, 420 with a grade:

| vendor | implicit-once | implicit-tools | explicit-once | explicit-grader | all |
|---|---|---|---|---|---|
| claude | 0 | 0 | 90 | 30 | 120 |
| codex | 0 | 0 | 90 | 30 | 120 |
| qwen | 0 | 0 | 90 | 90 | 180 |
| all | 0 | 0 | 270 | 150 | 420 |

Batch `rules-stated-round-2`, 360 runs, 342 with a grade:

| vendor | implicit-once | implicit-tools | explicit-once | explicit-grader | all |
|---|---|---|---|---|---|
| claude | 0 | 0 | 90 | 30 | 120 |
| codex | 0 | 0 | 90 | 30 | 120 |
| qwen | 0 | 0 | 90 | 30 | 120 |
| all | 0 | 0 | 270 | 90 | 360 |

Batch `repeated-attempts`, 240 runs, 240 with a grade:

| vendor | implicit-once | implicit-tools | explicit-once | explicit-grader | all |
|---|---|---|---|---|---|
| claude | 0 | 120 | 0 | 0 | 120 |
| codex | 0 | 120 | 0 | 0 | 120 |
| all | 0 | 240 | 0 | 0 | 240 |

## Which freeze a run ran under

`freeze`, `vendor_part`, `instrument_sha256`, `prompt_sha256` and `vendor_sha256` in `runs.jsonl` are
those of the run itself, not of its grade. A run made at an earlier freeze than its batch's keeps that
freeze and its vendor part; the table of batches shows the freezes of each batch.

## runs.jsonl

One JSON object per line, one line per run:

| field | meaning |
|---|---|
| batch | the batch, as above |
| vendor, model, agent_version, effort | the agent, the model it was pinned to, its version, the reasoning effort |
| cell, prompt, mode, grader | the cell and its three parts (see above) |
| floor_id | the instance, `instances/<floor_id>_given.json` |
| attempt | the attempt number of this vendor, floor and cell within its batch |
| date, wall_s | the run date and its wall-clock time in seconds |
| timed_out, exit_code, output_found | whether the time limit stopped the run, the agent's exit code, whether a layout file was found |
| grader_calls | the grader calls in a grader-cell run (`grader_calls.jsonl` holds each), else null |
| grade_freeze, ruleset | the freeze and rule set of the grade, null for a run with no grade |
| verdict ... repeated_points | the verdicts, their first failures, the practice rules broken, the format error and the repeated wall points, from `grade.json` |
| format | the parse report of the answer as the run's ledger recorded it |
| usage | counts only: turns, input, cached input, cache write, output and reasoning tokens, and the cost in US dollars where the agent reports one |
| freeze, vendor_part, instrument_sha256, prompt_sha256, vendor_sha256 | the freeze the run ran under and the hashes of what it ran on |
| flags | `safety_stops` (the counter in a Claude run's final result record), `other_models` (any model besides the pinned one, with its output tokens), `no_answer` |
| path | the run's folder in this set |

Token counts are as each agent reports them: Claude counts input without the cache (cached
input is the cache read, cache write the cache creation), Codex counts input with the cached
part inside it, and Qwen reports no reasoning tokens.

## Anomalies

Runs with no answer (`flags.no_answer`; the agent wrote no layout the harness could read): 43 runs:

- `runs/repeated-attempts/claude/1872_implicit-tools_a3`
- `runs/repeated-attempts/claude/2747_implicit-tools_a1`
- `runs/repeated-attempts/claude/2994_implicit-tools_a2`
- `runs/repeated-attempts/codex/2148_implicit-tools_a4`
- `runs/repeated-attempts/codex/48434_implicit-tools_a1`
- `runs/rules-stated-round-1/claude/119_explicit-once_a1`
- `runs/rules-stated-round-1/claude/1315_explicit-once_a1`
- `runs/rules-stated-round-1/claude/47115_explicit-once_a1`
- `runs/rules-stated-round-1/codex/5970_explicit-once_a1`
- `runs/rules-stated-round-1/qwen/49399_explicit-once_a1`
- `runs/rules-stated-round-2/claude/119_explicit-once_a1`
- `runs/rules-stated-round-2/claude/1315_explicit-once_a1`
- `runs/rules-stated-round-2/claude/1725_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2001_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2143_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2747_explicit-once_a1`
- `runs/rules-stated-round-2/claude/4067_explicit-once_a1`
- `runs/rules-stated-round-2/claude/4397_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5443_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5970_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5989_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5993_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5994_explicit-once_a1`
- `runs/rules-stated-round-2/claude/11117_explicit-once_a1`
- `runs/rules-stated-round-2/claude/14572_explicit-once_a1`
- `runs/rules-stated-round-2/claude/44375_explicit-once_a1`
- `runs/rules-stated-round-2/claude/46642_explicit-once_a1`
- `runs/rules-stated-round-2/claude/47115_explicit-once_a1`
- `runs/rules-unstated/claude/119_implicit-tools_a1`
- `runs/rules-unstated/claude/6337_implicit-once_a1`
- `runs/rules-unstated/claude/44375_implicit-once_a1`
- `runs/rules-unstated/qwen/1708_implicit-tools_a1`
- `runs/rules-unstated-earlier/claude/2143_implicit-tools_a1`
- `runs/rules-unstated-earlier/claude/2747_implicit-tools_a1`
- `runs/rules-unstated-earlier/claude/4404_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/114_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1315_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1708_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1725_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/2747_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/5988_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/8653_implicit-once_a1`
- `runs/rules-unstated-earlier/qwen/24062_implicit-tools_a1`

Runs stopped at the time limit (`timed_out`): 18 runs:

- `runs/rules-stated-round-1/qwen/119_explicit-grader_a1`
- `runs/rules-stated-round-1/qwen/4397_explicit-grader_a1`
- `runs/rules-stated-round-1/qwen/47115_explicit-grader_a1`
- `runs/rules-stated-round-2/claude/1315_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2001_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2143_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2747_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5970_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5993_explicit-once_a1`
- `runs/rules-stated-round-2/claude/14572_explicit-once_a1`
- `runs/rules-unstated/claude/44375_implicit-once_a1`
- `runs/rules-unstated-earlier/qwen/119_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1725_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1872_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/4397_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/4561_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/5994_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/8633_implicit-tools_a1`

Runs with no grade (`grade_freeze` null; the regrade record does not grade a run that timed out, wrote no plan or does not parse, and the paper counts such a run as failing every verdict): 30 runs:

- `runs/rules-stated-round-2/claude/119_explicit-once_a1`
- `runs/rules-stated-round-2/claude/1315_explicit-once_a1`
- `runs/rules-stated-round-2/claude/1725_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2001_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2143_explicit-once_a1`
- `runs/rules-stated-round-2/claude/2747_explicit-once_a1`
- `runs/rules-stated-round-2/claude/4067_explicit-once_a1`
- `runs/rules-stated-round-2/claude/4397_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5443_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5970_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5989_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5993_explicit-once_a1`
- `runs/rules-stated-round-2/claude/5994_explicit-once_a1`
- `runs/rules-stated-round-2/claude/11117_explicit-once_a1`
- `runs/rules-stated-round-2/claude/14572_explicit-once_a1`
- `runs/rules-stated-round-2/claude/44375_explicit-once_a1`
- `runs/rules-stated-round-2/claude/46642_explicit-once_a1`
- `runs/rules-stated-round-2/claude/47115_explicit-once_a1`
- `runs/rules-unstated/claude/119_implicit-tools_a1`
- `runs/rules-unstated/claude/6337_implicit-once_a1`
- `runs/rules-unstated/claude/44375_implicit-once_a1`
- `runs/rules-unstated/qwen/1708_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/119_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1725_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/1872_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/4397_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/4561_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/5994_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/8633_implicit-tools_a1`
- `runs/rules-unstated-earlier/qwen/8653_implicit-once_a1`

Runs that called a model besides the pinned one (`flags.other_models`, with that model's output tokens); they are flagged, not removed: 3 runs:

- `runs/rules-stated-round-1/claude/44375_explicit-once_a1`: claude-opus-4-8 (97889 output tokens)
- `runs/rules-stated-round-1/claude/47409_explicit-once_a1`: claude-opus-4-8 (147140 output tokens)
- `runs/rules-unstated/claude/48434_implicit-once_a1`: claude-opus-4-8 (62209 output tokens)

Runs whose Claude transcript counts a safety stop (`flags.safety_stops` above zero): 23 runs:

- `runs/repeated-attempts/claude/1725_implicit-tools_a1`: 1
- `runs/rules-stated-round-1/claude/1464_explicit-once_a1`: 1
- `runs/rules-stated-round-1/claude/5970_explicit-once_a1`: 1
- `runs/rules-stated-round-1/claude/5972_explicit-once_a1`: 1
- `runs/rules-stated-round-1/claude/11117_explicit-once_a1`: 1
- `runs/rules-stated-round-1/claude/44375_explicit-once_a1`: 2
- `runs/rules-stated-round-1/claude/47409_explicit-once_a1`: 2
- `runs/rules-stated-round-2/claude/4561_explicit-once_a1`: 1
- `runs/rules-stated-round-2/claude/5150_explicit-once_a1`: 1
- `runs/rules-stated-round-2/claude/5989_explicit-once_a1`: 1
- `runs/rules-stated-round-2/claude/7644_explicit-once_a1`: 1
- `runs/rules-stated-round-2/claude/8653_explicit-once_a1`: 1
- `runs/rules-stated-round-2/claude/14140_explicit-once_a1`: 1
- `runs/rules-unstated/claude/2747_implicit-once_a1`: 1
- `runs/rules-unstated/claude/5994_implicit-once_a1`: 1
- `runs/rules-unstated/claude/48434_implicit-once_a1`: 2
- `runs/rules-unstated-earlier/claude/2844_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/5443_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/5972_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/6156_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/6337_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/15417_implicit-once_a1`: 1
- `runs/rules-unstated-earlier/claude/47409_implicit-once_a1`: 1

## The files

- `runs.jsonl`: the table above.
- `runs/<batch>/<vendor>/<floor>_<cell>_a<attempt>/`: `answer.json` (the rooms the grader built from
  the agent's walls, in the answer format of `instances/answers/`, where the layout converted; it is
  not a layout and the grader does not read it), `grade.json`, `grader_calls.jsonl` (grader cell), and
  `work/` with the files the agent wrote, without its prompt (see `prompts/`):
  `work/layout.json`, the layout the grader read, is what to grade again.
- `built/`: the grade of the built plan of each floor.
- `prompts/`: the templates and the rendered prompt of each cell of each batch.
- `instances/`: the 150 instances, `<floor_id>_given.json`, and `index.json`: per floor its size
  group, its position in the run order and its block of `block_size` floors, with the seeds of
  the draw and of the order; `instances/answers/` holds the 150 built plans, `<floor_id>.json`.
- `RESULTS.md`: the results table (see "Adding a row").
- `code/`: the grader, the harness and the number scripts (see "The code"), with `code/LICENSE`.
- `rules/`: the statements of the two rule sets, taken from the frozen clause file; `rules/rules-v1.tsv` holds the 31 rules of rule set v1 (id, check name, tier, sentence); `rules/rules-v2.tsv` holds the 114 statements of rule set v2 in the grader's verdict order: 13 of type preference judged by architects, 7 of type preference judged by standard, 31 of type rule judged by architects, 17 of type rule judged by law, 15 of type rule with no source, 19 of type rule judged by practice, 12 of type rule judged by standard; every row ships whole. In
  `rules-v2.tsv`, `source` is the verdict that judges the statement and `citation` the standard or
  regulation it restates; a statement whose source is `none` records that no requirement applies to
  that pair or room. The clause file itself is `code/benchmark/clauses.toml`.
- `SKIPPED.tsv`: every file of an agent's work folder left out, with the reason: `cache`
  (compiled Python), `pickle`, `binary` (not UTF-8 text: images and arrays), or `guard` with the
  pattern it matched (a path, address or name that may identify a person or a machine).
- `croissant.json`: Croissant 1.0 metadata.
- `ATTRIBUTION.md`, `LICENCE.md`, and `CITATION.cff`: how to cite the set.

Files left out, by reason:

| reason | files |
|---|---|
| binary | 426 |
| cache | 780 |
| pickle | 12 |
