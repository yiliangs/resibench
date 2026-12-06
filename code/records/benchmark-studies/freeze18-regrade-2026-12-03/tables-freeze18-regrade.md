# Checks of the freeze-18 regrade (written by checks.py)

Manifest: 150 floors in `order`; `order` equals the order of `instances`: False; the first 90 floors of the two lists are the same set: False. Blocks are cut from `order`, as bench.py blocks() and papers/paper2/f16/core.py cut them; blocks 1 to 3 hold 90 floors, block 1 30.

## A. Statement statuses against the stored grades

set | plans graded | stored rows | equal | differ | no stored row | stored rows not graded
---|---|---|---|---|---|---
built | 150 | 150 | 150 | 0 | 0 | 0
batch | 536 | 536 | 536 | 0 | 0 | 0
stated | 342 | 342 | 342 | 0 | 0 | 0
round1 | 420 | 420 | 420 | 0 | 0 | 0
earlier | 712 | 712 | 703 | 9 | 0 | 0

Plans that differ:

- earlier `rerun-claude-f13|implicit-tools` floor 2747: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure demising).
- earlier `rerun-claude-f13|implicit-tools` floor 2143: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure None).
- earlier `rerun-claude-f13|implicit-tools` floor 4404: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 4 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure kitchen.size).
- earlier `rerun-qwen-f13|implicit-tools` floor 1708: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure corridor width).
- earlier `rerun-qwen-f13|implicit-tools` floor 2747: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure corridor width).
- earlier `rerun-qwen-f13|implicit-tools` floor 24062: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 6 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure demising).
- earlier `rerun-qwen-f13|implicit-tools` floor 1315: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 11 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure corridor width).
- earlier `rerun-qwen-f13|implicit-tools` floor 114: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure demising).
- earlier `rerun-qwen-f13|implicit-tools` floor 5988: stored error KeyError: 'units'. Reason: the stored row carries its driver's error instead of statuses; the text repeats 1 wall point(s), dropped since freeze 17, and freeze 18 grades it (law first failure living.size).

## B. Unit rows against the stored corrected rows

set | plans compared | unit rows compared | equal | differ | other
---|---|---|---|---|---
built | 150 | 641 | 641 | 0 | none
batch | 536 | 2333 | 2333 | 0 | none
stated | 342 | 1450 | 1450 | 0 | none
round1 | 412 | 1760 | 1760 | 0 | plans scored only under freeze 18 3; plans with stored unit rows and no freeze-18 unit row 1
earlier | 712 | 3000 | 3000 | 0 | plans with an error row on one side 9

Mismatches:

- round1 `rerun-qwen-f13|explicit-grader` floor 119: no stored unit row; freeze 18 has 6 unit row(s); the run timed out: True
- round1 `rerun-qwen-f13|explicit-grader` floor 4397: no stored unit row; freeze 18 has 7 unit row(s); the run timed out: True
- round1 `rerun-qwen-f13|explicit-grader` floor 47115: no stored unit row; freeze 18 has 15 unit row(s); the run timed out: True
- round1 `rerun-qwen-f13|explicit-once` floor 49399: stored error row (KeyError: 'units'), freeze 18 none (freeze-18 verdict FAIL at parse)
- earlier `rerun-claude-f13|implicit-tools` floor 2143: stored ["KeyError: 'units'"] units, freeze 18 4 units
- earlier `rerun-claude-f13|implicit-tools` floor 2747: stored ["KeyError: 'units'"] units, freeze 18 7 units
- earlier `rerun-claude-f13|implicit-tools` floor 4404: stored ["KeyError: 'units'"] units, freeze 18 7 units
- earlier `rerun-qwen-f13|implicit-tools` floor 114: stored ["KeyError: 'units'"] units, freeze 18 6 units
- earlier `rerun-qwen-f13|implicit-tools` floor 1315: stored ["KeyError: 'units'"] units, freeze 18 7 units
- earlier `rerun-qwen-f13|implicit-tools` floor 1708: stored ["KeyError: 'units'"] units, freeze 18 3 units
- earlier `rerun-qwen-f13|implicit-tools` floor 2747: stored ["KeyError: 'units'"] units, freeze 18 7 units
- earlier `rerun-qwen-f13|implicit-tools` floor 5988: stored ["KeyError: 'units'"] units, freeze 18 6 units
- earlier `rerun-qwen-f13|implicit-tools` floor 24062: stored ["KeyError: 'units'"] units, freeze 18 4 units

## C. Pass counts

On the 90 shared floors (blocks 1 to 3). An asterisk marks freeze-18 counts that differ from the expected counts. The stored-grades recount for the freeze-17 batch needs --f17-units for the architects' column.

set | agent | cell | floors | valid | expected (law / practice / architects / all three) | freeze 18 | recount rules, freeze-18 grades | recount rules, stored grades
---|---|---|---|---|---|---|---|---
built | built | built | 90 | 90 | 81 / 86 / 67 / 62 | 81 / 86 / 67 / 62 | 81 / 86 / 67 / 62 | 81 / 86 / 67 / 62
batch | claude | implicit-once | 90 | 88 | 55 / 73 / 38 / 27 | 55 / 73 / 38 / 27 | 55 / 73 / 38 / 27 | 55 / 73 / 38 / 27
batch | claude | implicit-tools | 90 | 89 | 61 / 75 / 48 / 34 | 61 / 75 / 48 / 34 | 61 / 75 / 48 / 34 | 61 / 75 / 48 / 34
batch | codex | implicit-once | 90 | 90 | 60 / 49 / 41 / 27 | 60 / 49 / 41 / 27 | 60 / 49 / 41 / 27 | 60 / 49 / 41 / 27
batch | codex | implicit-tools | 90 | 90 | 73 / 53 / 41 / 27 | 73 / 53 / 41 / 27 | 73 / 53 / 41 / 27 | 73 / 53 / 41 / 27
batch | qwen | implicit-once | 90 | 90 | 10 / 34 / 16 / 5 | 10 / 34 / 16 / 5 | 10 / 34 / 16 / 5 | 10 / 34 / 16 / 5
batch | qwen | implicit-tools | 90 | 89 | 15 / 33 / 16 / 5 | 15 / 33 / 16 / 5 | 15 / 33 / 16 / 5 | 15 / 33 / 16 / 5
stated | claude | explicit-once | 90 | 72 | 63 / 72 / 69 / 62 | 63 / 72 / 69 / 62 | 63 / 72 / 69 / 62 | 63 / 72 / 69 / 62
stated | codex | explicit-once | 90 | 90 | 71 / 84 / 77 / 67 | 71 / 84 / 77 / 67 | 71 / 84 / 77 / 67 | 71 / 84 / 77 / 67
stated | qwen | explicit-once | 90 | 90 | 3 / 37 / 13 / 3 | 3 / 37 / 13 / 3 | 3 / 37 / 13 / 3 | 3 / 37 / 13 / 3

Other counts (no expected value):

set | agent | cell | floors | valid | expected (law / practice / architects / all three) | freeze 18 | recount rules, freeze-18 grades | recount rules, stored grades
---|---|---|---|---|---|---|---|---
built | built | built | 150 (all 150) | 150 |  | 136 / 143 / 118 / 109 | 136 / 143 / 118 / 109 | 136 / 143 / 118 / 109
stated | claude | explicit-grader | 30 (block 1) | 30 |  | 30 / 30 / 30 / 30 | 30 / 30 / 30 / 30 | 30 / 30 / 30 / 30
stated | codex | explicit-grader | 30 (block 1) | 30 |  | 30 / 30 / 28 / 28 | 30 / 30 / 28 / 28 | 30 / 30 / 28 / 28
stated | qwen | explicit-grader | 30 (block 1) | 30 |  | 18 / 22 / 17 / 11 | 18 / 22 / 17 / 11 | 18 / 22 / 17 / 11
round1 | claude | explicit-once | 90 (all of the cell) | 87 |  | 61 / 71 / 73 / 48 | 61 / 71 / 73 / 48 | 61 / 71 / 73 / 48
round1 | claude | explicit-grader | 30 (all of the cell) | 30 |  | 23 / 28 / 26 / 20 | 23 / 28 / 26 / 20 | 23 / 28 / 26 / 20
round1 | codex | explicit-once | 90 (all of the cell) | 89 |  | 29 / 51 / 51 / 17 | 29 / 51 / 51 / 17 | 29 / 51 / 51 / 17
round1 | codex | explicit-grader | 30 (all of the cell) | 30 |  | 13 / 19 / 18 / 9 | 13 / 19 / 18 / 9 | 13 / 19 / 18 / 9
round1 | qwen | explicit-once | 90 (all of the cell) | 89 |  | 8 / 38 / 23 / 5 | 8 / 38 / 23 / 5 | 8 / 38 / 23 / 5
round1 | qwen | explicit-grader | 90 (all of the cell) | 87 |  | 25 / 39 / 47 / 12 | 25 / 39 / 47 / 12 | 25 / 39 / 47 / 12
earlier | claude | implicit-once | 90 (blocks 1 to 3) | 90 |  | 55 / 66 / 50 / 30 | 55 / 66 / 50 / 30 | 55 / 66 / 50 / 30
earlier | claude | implicit-tools | 150 (all 150) | 147 |  | 95 / 117 / 63 / 37 | 95 / 117 / 63 / 37 | 95 / 117 / 63 / 37
earlier | codex | implicit-tools | 150 (all 150) | 150 |  | 134 / 71 / 64 / 31 | 134 / 71 / 64 / 31 | 134 / 71 / 64 / 31
earlier | codex | implicit-once | 90 (blocks 1 to 3) | 90 |  | 61 / 33 / 31 / 15 | 61 / 33 / 31 / 15 | 61 / 33 / 31 / 15
earlier | qwen | implicit-once | 90 (blocks 1 to 3) | 89 |  | 8 / 22 / 15 / 5 | 8 / 22 / 15 / 5 | 8 / 22 / 15 / 5
earlier | qwen | implicit-tools | 150 (all 150) | 137 |  | 27 / 45 / 36 / 9 | 27 / 45 / 36 / 9 | 27 / 45 / 36 / 9

