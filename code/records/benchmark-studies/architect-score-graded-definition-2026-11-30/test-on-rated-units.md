# Test of the graded architects' unit score on the 93 rated units, 2026-11-30

Figures of the final definition (bands.json) against the first author's ratings of 93 units on five floors (rated on
2026-11-29 and 2026-11-30) and its distribution on the 641 units of the 150 built floors. Rows marked
"measured" were produced on 2026-11-30 by `measure.py` and `score.py` of this folder at freeze 16 and
reproduce the development scripts on every unit (largest difference 0.00005 points on the 93 rated and the
641 built units). Rows marked "restated" are copied from the development tables of the same day, which are
not committed; they are not recomputed here.

Reproduce (repository root of a checkout at freeze 16, `MSD_V2_DATA` set; the tasks files list the 35 rated
plans and the 150 built floors, one JSON object per plan):

    python -E -B <folder>/measure.py rated-tasks.jsonl --out rows-rated.jsonl --procs 3
    python -E -B <folder>/measure.py built-tasks.jsonl --out rows-built.jsonl --procs 3
    python -E -B <folder>/score.py test rows-rated.jsonl --ratings <folder>/rated-units.jsonl --built rows-built.jsonl

## Figures of the final definition (measured)

Columns: Spearman and Pearson correlation of score and rating; MAE = mean absolute error; signed = mean of
score minus rating; agreement at 7 = share of units on the same side of 7; 2 by 2 = score and rating both 7 or
more, score only, rating only, neither; within 1 and within 2 = units whose score lies that close to the
rating; disqualified = disqualified units rated under 7 and rated 7 or more.

ratings | Spearman | Pearson | MAE | signed | agreement at 7 | 2 by 2 | within 1 | within 2 | 3 or more off (high/low) | disqualified
---|---|---|---|---|---|---|---|---|---|---
original | 0.842 | 0.840 | 1.00 | +0.07 | 0.839 | 44, 6, 9, 34 | 59 | 86 | 2 (0/2) | 13 / 0
four revised | 0.856 | 0.868 | 0.92 | +0.09 | 0.860 | 46, 4, 9, 34 | 62 | 88 | 1 (0/1) | 13 / 0

"Four revised" replaces four ratings by the ratings the first author gave on the review page of 2026-11-30 after he
had seen the score (review-notes.json), so that column is not blind.

## Bias by column (measured; mean of score minus rating)

column | units | original ratings | four revised
---|---|---|---
built | 8 | -0.44 | -0.56
without the rules | 21 | +0.13 | +0.04
with the first rules | 25 | +0.09 | +0.21
with the new rules | 39 | +0.14 | +0.19

## Built units (measured)

The 641 units of the 150 built floors: disqualified 0.128 (82 units), score 7 or more 0.351, mean 5.85;
percentiles 10, 25, 50, 75, 90 of the score: 3.00, 4.52, 5.98, 7.15, 8.44; 5 units carry no cut.

score | built units
---|---
1 to 3 | 101
over 3 to under 5 | 112
5 to under 7 | 203
7 to under 9 | 195
9 to 10 | 30

## The six versions (restated, except the final row, which is measured)

Each version was tested on the same 93 units; "built" is the share of built units at 7 or more and their mean
score. The first definition is the committed record `architect-score-definition-2026-11-30.md`.

version | rule of adding up | Spearman | Pearson | MAE | signed | agreement at 7 | 2 by 2 | disqualified | built 7 or more / mean
---|---|---|---|---|---|---|---|---|---
first definition | 10 minus the class sizes 5, 3, 2, 1 of the failed statements | 0.766 | 0.771 | 1.67 | +0.01 | 0.828 | - | 20 / 0 | -
second | graded bands, 10 minus the plain sum of points | 0.746 | 0.736 | 1.61 | +0.34 | 0.839 | 49, 11, 4, 29 | 10 / 0 | 0.353 / 5.23
third | faults of the notes added; largest cut in full, the others half | 0.815 | 0.792 | 1.22 | +0.01 | 0.871 | 49, 8, 4, 32 | 10 / 0 | 0.406 / 5.69
fourth | third-version cuts, share formula with constant 11 | 0.819 | 0.803 | 1.11 | +0.25 | 0.849 | 47, 8, 6, 32 | 10 / 0 | 0.359 / 5.95
fifth | intensity: every quantity runs the whole ladder | 0.832 | 0.838 | 1.02 | +0.14 | 0.828 | 45, 8, 8, 32 | 13 / 0 | 0.353 / 5.87
sixth, with the crooked-room cut | his last notes added, jog count trial | 0.811 | 0.828 | 1.00 | -0.22 | 0.806 | 41, 6, 12, 34 | 13 / 0 | 0.276 / 5.64
sixth, final (without the crooked-room cut) | his last notes added | 0.842 | 0.840 | 1.00 | +0.07 | 0.839 | 44, 6, 9, 34 | 13 / 0 | 0.351 / 5.85

Against the four revised ratings the fifth version reads 0.847, 0.94, +0.16, 0.849 and the sixth with the
crooked-room cut 0.829, 0.92, -0.20, 0.828 (Spearman, MAE, signed, agreement at 7; restated).

## Adding-up rules compared on the third-version cuts (restated)

Fitted constants minimise squared error to the rating with the death cap applied; "left out" fits on four
floors and scores the fifth. F2 is the rule of the final definition: score = 1 + 9 * product of (1 - points / K).

rule | Spearman | Pearson | MAE | signed | agreement at 7 | within 2 | 3 or more off | built 7 or more / mean
---|---|---|---|---|---|---|---|---
F0 plain sum | 0.786 | 0.751 | 1.52 | -0.78 | 0.796 | 76 | 17 | 0.220 / 4.40
F1 largest in full, others half | 0.815 | 0.792 | 1.22 | +0.01 | 0.871 | 84 | 5 | 0.406 / 5.69
F2, K = 9 | 0.816 | 0.797 | 1.15 | -0.17 | 0.796 | 81 | 4 | 0.220 / 5.43
F2, K = 10 | 0.816 | 0.801 | 1.11 | +0.06 | 0.796 | 83 | 4 | 0.220 / 5.71
F2, K = 10.6 fitted | 0.816 | 0.802 | 1.11 | +0.17 | 0.839 | 83 | 4 | 0.321 / 5.86
F2, K fitted, left out by floor | 0.808 | 0.795 | 1.13 | +0.21 | 0.860 | 84 | 4 | -
F2, K = 11 | 0.819 | 0.803 | 1.11 | +0.25 | 0.849 | 84 | 3 | 0.359 / 5.95
F2, K = 12 | 0.821 | 0.805 | 1.13 | +0.41 | 0.849 | 81 | 2 | 0.370 / 6.17
F2, K = 15 | 0.820 | 0.802 | 1.26 | +0.80 | 0.871 | 78 | 1 | 0.484 / 6.67
F3 exponential, tau 9.65 fitted | 0.811 | 0.799 | 1.09 | +0.18 | 0.796 | 83 | 3 | 0.220 / 5.87
F3, tau fitted, left out by floor | 0.795 | 0.793 | 1.11 | +0.20 | 0.828 | 82 | 4 | -
F4 isotonic remap of the plain sum, fitted | 0.821 | 0.819 | 0.94 | -0.02 | 0.796 | 87 | 2 | 0.220 / 5.91
F4, left out by floor | 0.765 | 0.725 | 1.14 | +0.02 | 0.785 | 82 | 5 | -
F4 isotonic remap of the F1 total, fitted | 0.837 | 0.832 | 0.90 | -0.02 | 0.839 | 87 | 1 | 0.321 / 5.92
F4, left out by floor | 0.773 | 0.735 | 1.11 | +0.00 | 0.839 | 82 | 5 | -
F5 linear 8.37 - 0.337 points, fitted | 0.813 | 0.784 | 1.03 | -0.02 | 0.849 | 83 | 1 | 0.370 / 6.04
F5, left out by floor | 0.791 | 0.751 | 1.07 | -0.01 | 0.817 | 80 | 5 | -

The fitted K per held-out floor was 10.6 (1708), 10.6 (2994), 10.0 (14140), 10.9 (45339) and 11.4 (45758).
Made-up units under F2 (restated for K = 10 and 12; K = 11 is the arithmetic of the formula): one slight cut
9.10, 9.18, 9.25; four slight cuts 6.90, 7.15, 7.35; one solid cut 6.40, 6.73, 7.00; two solid cuts 4.24,
4.64, 5.00 (K = 10, 11, 12).

## Units 3 or more off (measured)

unit (floor, agent, column, unit) | rating | revised | score | cuts (kind, step, points taken)
---|---|---|---|---
1708, codex, without, 1 | 9 | - | 5.53 | living shape slight 0.55; living_too_small clear 1.64; corridor_share slight 0.50; arch.living_corner slight 0.45; arch.area_order clear 1.34
14140, qwen, new, 3 | 6 | 4 | 2.50 | dining_narrow solid 3.27; pair_dining_living_corridor clear 0.66; pair_kitchen_dining solid 2.08; living_too_small slight 0.18; kitchen_too_small clear 0.54; dining_over_living clear 0.44; corridor_mean_width slight 0.17; two_two_none_own slight 0.15

The second unit is 3 or more off against the original rating only; the first author revised it to 4 on the review page
("I didn't see the big piece in the dining").

## Units per cut kind and step (measured)

A unit counts once per kind and step; "their ratings" are the original ratings of the rated units that carry
the cut; built units are of 641.

family | kind | step | rated units | their ratings | built units
---|---|---|---|---|---
connectivity | arch.balcony_access | clear | 3 | 5, 5, 6 | 11
connectivity | arch.bedroom_entry | death | 4 | 1, 2, 4, 5 | 22
connectivity | arch.circulation_fallback | solid | 1 | 3 | 1
connectivity | arch.kitchen_link | solid | 1 | 4 | 140
connectivity | entry_kitchen | death | 0 | - | 10
connectivity | pair_dining_living_corridor | clear | 1 | 6 | 3
connectivity | pair_dining_living_kitchen | solid | 2 | 1, 5 | 2
connectivity | pair_kitchen_dining | solid | 5 | 3, 5, 6, 6, 6 | 1
connectivity | pair_kitchen_living_no_path | death | 1 | 4 | 12
connectivity | through_bathroom_bathroom | death | 0 | - | 10
connectivity | through_bathroom_bedroom | death | 0 | - | 2
connectivity | through_bathroom_storeroom | clear | 1 | 3 | 4
connectivity | through_dining_bathroom | death | 0 | - | 3
connectivity | through_dining_bedroom | death | 1 | 1 | 3
connectivity | through_dining_corridor | clear | 0 | - | 3
connectivity | through_dining_living | solid | 1 | 5 | 7
connectivity | through_dining_storeroom | slight | 1 | 1 | 0
connectivity | through_kitchen_bathroom | death | 0 | - | 8
connectivity | through_kitchen_bedroom | death | 1 | 2 | 12
connectivity | through_kitchen_corridor | death | 0 | - | 4
connectivity | through_kitchen_dining | solid | 2 | 1, 3 | 2
connectivity | through_kitchen_living | death | 4 | 3, 3, 4, 5 | 28
connectivity | through_living_bathroom | slight | 9 | 2, 3, 4, 5, 6, 6, 7, 7, 9 | 111
connectivity | through_living_bedroom | slight | 13 | 1, 1, 3, 3, 4, 4, 5, 6, 6, 7, 7, 7, 9 | 171
connectivity | through_storeroom_bathroom | clear | 0 | - | 1
connectivity | through_storeroom_bedroom | clear | 0 | - | 4
connectivity | through_storeroom_storeroom | clear | 1 | 1 | 0
flat | arch.area_order | clear | 1 | 9 | 11
flat | arch.balcony_kitchen | slight | 8 | 1, 2, 3, 3, 4, 4, 5, 9 | 112
flat | arch.bathroom_facade | slight | 3 | 5, 6, 8 | 91
flat | arch.bathroom_proportion | slight | 1 | 6 | 42
flat | arch.bathrooms_side_by_side | slight | 19 | 1, 3, 5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 9 | 199
flat | arch.bedroom_width | slight | 4 | 3, 3, 6, 8 | 36
flat | arch.corridor_boxy | slight | 2 | 7, 8 | 44
flat | arch.corridor_end | slight | 10 | 3, 4, 4, 4, 6, 6, 7, 7, 8, 8 | 21
flat | arch.corridor_facade | clear | 4 | 3, 4, 6, 6 | 57
flat | arch.corridor_leg | slight | 0 | - | 35
flat | arch.corridor_unneeded | slight | 0 | - | 1
flat | arch.kitchen_attached | slight | 2 | 2, 8 | 110
flat | arch.kitchen_proportion | slight | 2 | 5, 8 | 59
flat | arch.living_corner | slight | 19 | 1, 1, 3, 3, 3, 4, 4, 6, 6, 6, 6, 7, 7, 7, 8, 8, 9, 9, 10 | 41
flat | arch.living_far | clear | 0 | - | 4
flat | arch.one_dining | solid | 0 | - | 2
flat | arch.storeroom | slight | 1 | 7 | 26
narrow | bathroom | slight | 0 | - | 16
narrow | bathroom | clear | 0 | - | 41
narrow | bathroom | solid | 0 | - | 7
narrow | bathroom | death | 1 | 2 | 3
narrow | corridor | slight | 2 | 6, 7 | 5
narrow | corridor | clear | 1 | 6 | 29
narrow | corridor | solid | 1 | 4 | 12
narrow | corridor | death | 0 | - | 2
narrow | storeroom | slight | 1 | 7 | 18
narrow | storeroom | clear | 0 | - | 7
notes | bath_corner | solid | 2 | 2, 5 | 11
notes | kitchen_open_living_closed | clear | 6 | 2, 3, 3, 5, 5, 5 | 13
notes | two_two_none_own | slight | 28 | 1, 3, 3, 4, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9 | 279
notes | view_any_door | slight | 32 | 1, 3, 3, 3, 4, 5, 5, 5, 5, 5, 5, 5, 6, 6, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 9, 9, 9, 10, 10 | 297
shape | bedroom | slight | 7 | 5, 5, 7, 7, 7, 8, 9 | 32
shape | bedroom | clear | 6 | 5, 5, 6, 7, 7, 8 | 16
shape | bedroom | solid | 2 | 6, 6 | 3
shape | bedroom | death | 2 | 1, 3 | 0
shape | bedroom_narrow | solid | 1 | 1 | 2
shape | bedroom_narrow | death | 2 | 3, 4 | 1
shape | dining | slight | 0 | - | 2
shape | dining | solid | 1 | 5 | 0
shape | dining_narrow | solid | 1 | 6 | 0
shape | further_rooms | extra | 1 | 1 | 12
shape | kitchen | slight | 2 | 4, 7 | 21
shape | kitchen | clear | 0 | - | 5
shape | kitchen | solid | 0 | - | 2
shape | kitchen_narrow | solid | 0 | - | 4
shape | living | slight | 6 | 1, 4, 6, 7, 7, 9 | 71
shape | living | clear | 2 | 4, 5 | 53
shape | living | solid | 3 | 3, 5, 6 | 25
shape | living | death | 0 | - | 7
shape | living_narrow | solid | 0 | - | 9
size | bathroom_share | slight | 7 | 4, 4, 7, 8, 8, 8, 10 | 35
size | bathroom_share | clear | 5 | 1, 5, 5, 7, 7 | 1
size | bathroom_share | solid | 2 | 5, 6 | 0
size | corridor_mean_width | slight | 12 | 5, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 8 | 97
size | corridor_mean_width | clear | 0 | - | 17
size | corridor_share | slight | 3 | 3, 7, 9 | 61
size | corridor_share | clear | 1 | 1 | 35
size | corridor_share | solid | 0 | - | 2
size | dining_over_living | slight | 0 | - | 2
size | dining_over_living | clear | 2 | 6, 6 | 1
size | dining_over_living | solid | 1 | 6 | 3
size | dining_over_living | death | 0 | - | 1
size | kitchen_too_large | slight | 5 | 4, 5, 7, 7, 7 | 26
size | kitchen_too_large | clear | 1 | 7 | 12
size | kitchen_too_large | solid | 1 | 4 | 1
size | kitchen_too_small | slight | 4 | 6, 7, 7, 8 | 0
size | kitchen_too_small | clear | 3 | 1, 5, 6 | 0
size | living_proportion | slight | 3 | 5, 6, 8 | 49
size | living_proportion | clear | 2 | 7, 9 | 11
size | living_proportion | solid | 2 | 1, 3 | 10
size | living_too_small | slight | 14 | 3, 3, 5, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8 | 35
size | living_too_small | clear | 10 | 2, 3, 5, 5, 5, 6, 6, 7, 8, 9 | 10
size | living_too_small | solid | 1 | 4 | 5
size | living_too_small | death | 0 | - | 4
