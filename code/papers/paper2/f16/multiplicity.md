# Multiplicity of the per-rule paired comparisons (Appendix F.12, F.13)

Built by multiplicity.py (this folder); see its docstring. b: floors where the rule fails in the round 1 plan only; c: in the unstated plan only. p: exact two-sided McNemar on b and c. Holm and BH within the family (agent and comparison, m = 79), and Holm and BH over the pooled 711 tests. Boot: the floor bootstrap interval of core.py (core.p_boot_ratio), count b.

## Summary

| Family | Tests | Discordant | Boot excludes 0 (up/down) | McNemar p<0.05 | Holm (m=79) | BH (m=79) | Holm (m=discordant) | BH (m=discordant) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude a | 79 | 65 | 22 (7/15) | 18 | 8 | 10 | 9 | 12 |
| claude b | 79 | 56 | 15 (5/10) | 8 | 2 | 2 | 2 | 2 |
| claude c | 79 | 56 | 13 (5/8) | 9 | 3 | 5 | 3 | 5 |
| codex a | 79 | 69 | 28 (10/18) | 23 | 13 | 16 | 13 | 16 |
| codex b | 79 | 52 | 20 (11/9) | 16 | 6 | 9 | 7 | 10 |
| codex c | 79 | 60 | 18 (9/9) | 14 | 6 | 9 | 6 | 10 |
| qwen a | 79 | 75 | 23 (5/18) | 18 | 10 | 10 | 10 | 10 |
| qwen b | 79 | 69 | 11 (0/11) | 6 | 1 | 1 | 1 | 1 |
| qwen c | 79 | 72 | 22 (6/16) | 16 | 6 | 7 | 6 | 7 |
| pooled 711 | 711 | 574 | 172 (58/114) | 128 | 29 | 70 | 31 | 70 |

## claude, comparison (a): unstated one attempt to round 1 one attempt (Table F15)

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `arch.circulation` | stated | 87 | 35 | 2 | 1 | 34 | -37.9 [-48.3, -27.6] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `entrance door width` | stated | 87 | 24 | 0 | 0 | 24 | -27.6 [-36.8, -18.4] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `unit.sanitary_count` | stated | 87 | 21 | 1 | 0 | 20 | -23.0 [-32.2, -14.9] | down | 2e-06 | 0.00015 | 5.3e-05 | 0.001 | 0.00011 |
| `access.no_room_as_passage` | partly | 87 | 39 | 12 | 6 | 33 | -31.0 [-43.7, -18.4] | down | 1.4e-05 | 0.001 | 0.00024 | 0.010 | 0.00051 |
| `corridor share` | stated | 87 | 17 | 0 | 0 | 17 | -19.5 [-28.7, -11.5] | down | 1.5e-05 | 0.001 | 0.00024 | 0.010 | 0.00051 |
| `kitchen.facade` | not stated | 87 | 0 | 15 | 15 | 0 | +17.2 [10.3, 25.3] | up | 6.1e-05 | 0.005 | 0.0008 | 0.042 | 0.001 |
| `bathroom.main` | partly | 87 | 28 | 52 | 31 | 7 | +27.6 [14.9, 39.1] | up | 0.00012 | 0.008 | 0.001 | 0.079 | 0.003 |
| `kitchen.size` | partly | 87 | 0 | 13 | 13 | 0 | +14.9 [8.0, 23.0] | up | 0.00024 | 0.018 | 0.002 | 0.164 | 0.004 |
| `arch.kitchen_link` | not stated | 87 | 5 | 21 | 19 | 3 | +18.4 [9.2, 27.6] | up | 0.00085 | 0.061 | 0.008 | 0.561 | 0.011 |
| `arch.kitchen_proportion` | stated | 87 | 10 | 0 | 0 | 10 | -11.5 [-18.4, -5.7] | down | 0.002 | 0.137 | 0.015 | 1.000 | 0.021 |
| `bedroom.proportion` | partly | 87 | 6 | 17 | 13 | 2 | +12.6 [4.6, 20.7] | up | 0.007 | 0.510 | 0.051 | 1.000 | 0.070 |
| `wall thickness` | stated | 87 | 8 | 0 | 0 | 8 | -9.2 [-16.1, -3.4] | down | 0.008 | 0.531 | 0.051 | 1.000 | 0.070 |
| `bathroom.second` | partly | 87 | 1 | 10 | 10 | 1 | +10.3 [3.4, 17.2] | up | 0.012 | 0.785 | 0.066 | 1.000 | 0.100 |
| `unit.outline` | not stated | 87 | 15 | 6 | 1 | 10 | -10.3 [-17.2, -3.4] | down | 0.012 | 0.785 | 0.066 | 1.000 | 0.100 |
| `bedroom.size` | stated | 87 | 9 | 2 | 0 | 7 | -8.0 [-13.8, -2.3] | down | 0.016 | 1.000 | 0.082 | 1.000 | 0.115 |
| `storeroom.width` | not stated | 87 | 59 | 41 | 18 | 36 | -20.7 [-35.6, -3.4] | down | 0.020 | 1.000 | 0.098 | 1.000 | 0.142 |
| `unit.programme` | stated | 87 | 12 | 3 | 2 | 11 | -10.3 [-18.4, -2.3] | down | 0.022 | 1.000 | 0.104 | 1.000 | 0.155 |
| `bedroom.width` | not stated | 87 | 0 | 6 | 6 | 0 | +6.9 [2.3, 12.6] | up | 0.031 | 1.000 | 0.137 | 1.000 | 0.190 |
| `arch.living_fill` | not stated | 87 | 35 | 23 | 11 | 23 | -13.8 [-26.4, -1.1] | down | 0.058 | 1.000 | 0.235 | 1.000 | 0.306 |
| `corridor width` | stated | 87 | 5 | 0 | 0 | 5 | -5.7 [-10.3, -1.1] | down | 0.062 | 1.000 | 0.235 | 1.000 | 0.306 |
| `corridor.ends` | stated | 87 | 10 | 3 | 2 | 9 | -8.0 [-14.9, -1.1] | down | 0.065 | 1.000 | 0.235 | 1.000 | 0.312 |
| `corridor.width` | not stated | 87 | 10 | 3 | 2 | 9 | -8.0 [-16.1, -1.1] | down | 0.065 | 1.000 | 0.235 | 1.000 | 0.312 |
| `bathroom.proportion` | not stated | 87 | 11 | 18 | 15 | 8 | +8.0 [-2.3, 18.4] | holds 0 | 0.210 | 1.000 | 0.721 | 1.000 | 0.701 |
| `arch.living_size` | not stated | 87 | 9 | 4 | 3 | 8 | -5.7 [-13.8, 1.1] | holds 0 | 0.227 | 1.000 | 0.746 | 1.000 | 0.703 |
| `arch.corridor_leg` | partly | 87 | 2 | 6 | 6 | 2 | +4.6 [-1.1, 11.5] | holds 0 | 0.289 | 1.000 | 0.913 | 1.000 | 0.806 |
| `kitchen.width` | not stated | 87 | 1 | 4 | 4 | 1 | +3.4 [-1.1, 9.2] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `unit.angles` | stated | 87 | 7 | 4 | 2 | 5 | -3.4 [-9.2, 2.3] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.shape` | stated | 87 | 11 | 7 | 6 | 10 | -4.6 [-13.8, 4.6] | holds 0 | 0.454 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 87 | 12 | 16 | 10 | 6 | +4.6 [-4.6, 13.8] | holds 0 | 0.454 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 87 | 87 | 85 | 0 | 2 | -2.3 [-5.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_private` | not stated | 87 | 0 | 2 | 2 | 0 | +2.3 [0.0, 5.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.overwidth` | not stated | 87 | 2 | 4 | 2 | 0 | +2.3 [0.0, 5.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 87 | 2 | 0 | 0 | 2 | -2.3 [-5.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.shape` | partly | 87 | 5 | 8 | 8 | 5 | +3.4 [-4.6, 11.5] | holds 0 | 0.581 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.narrow_piece` | not stated | 87 | 34 | 30 | 13 | 17 | -4.6 [-17.2, 6.9] | holds 0 | 0.585 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 87 | 11 | 8 | 6 | 9 | -3.4 [-12.6, 4.6] | holds 0 | 0.607 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.area_order` | partly | 87 | 4 | 2 | 1 | 3 | -2.3 [-6.9, 2.3] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 87 | 1 | 3 | 3 | 1 | +2.3 [-2.3, 6.9] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width.built` | not stated | 87 | 5 | 7 | 4 | 2 | +2.3 [-2.3, 8.0] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.storeroom` | not stated | 87 | 12 | 10 | 7 | 9 | -2.3 [-11.5, 6.9] | holds 0 | 0.804 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 87 | 29 | 27 | 13 | 15 | -2.3 [-14.9, 9.2] | holds 0 | 0.851 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_proportion` | partly | 87 | 14 | 16 | 15 | 13 | +2.3 [-9.2, 13.8] | holds 0 | 0.851 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 87 | 29 | 31 | 20 | 18 | +2.3 [-11.5, 16.1] | holds 0 | 0.871 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 87 | 1 | 1 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 87 | 9 | 9 | 6 | 6 | +0.0 [-6.9, 6.9] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 87 | 1 | 2 | 2 | 1 | +1.1 [-2.3, 5.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bedroom_entry` | stated | 87 | 2 | 2 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_boxy` | not stated | 87 | 15 | 15 | 10 | 10 | +0.0 [-10.3, 10.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 87 | 22 | 23 | 12 | 11 | +1.1 [-10.3, 11.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 87 | 13 | 14 | 11 | 10 | +1.1 [-9.2, 11.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_only` | not stated | 87 | 2 | 2 | 2 | 2 | +0.0 [-4.6, 4.6] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 87 | 2 | 2 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 87 | 2 | 1 | 1 | 2 | -1.1 [-5.7, 2.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 87 | 1 | 1 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 87 | 5 | 4 | 3 | 4 | -1.1 [-6.9, 4.6] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.shape` | not stated | 87 | 4 | 4 | 4 | 4 | +0.0 [-5.7, 6.9] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 87 | 60 | 60 | 13 | 13 | +0.0 [-11.5, 11.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 87 | 14 | 15 | 8 | 7 | +1.1 [-8.0, 9.2] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.size` | not stated | 87 | 2 | 3 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `demising` | stated | 87 | 11 | 10 | 6 | 7 | -1.1 [-9.2, 6.9] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 87 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.proportion` | stated | 87 | 1 | 1 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 87 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 87 | 0 | 1 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 87 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 87 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## claude, comparison (b): unstated own tools to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `access.no_room_as_passage` | partly | 30 | 16 | 0 | 0 | 16 | -53.3 [-70.0, -36.6] | down | 3.1e-05 | 0.002 | 0.002 | 0.021 | 0.00092 |
| `arch.circulation` | stated | 30 | 15 | 0 | 0 | 15 | -50.0 [-70.0, -33.3] | down | 6.1e-05 | 0.005 | 0.002 | 0.042 | 0.001 |
| `arch.kitchen_proportion` | stated | 30 | 8 | 0 | 0 | 8 | -26.7 [-43.3, -10.0] | down | 0.008 | 0.602 | 0.154 | 1.000 | 0.070 |
| `wall thickness` | stated | 30 | 8 | 0 | 0 | 8 | -26.7 [-43.3, -10.0] | down | 0.008 | 0.602 | 0.154 | 1.000 | 0.070 |
| `arch.kitchen_link` | not stated | 30 | 3 | 13 | 12 | 2 | +33.3 [13.2, 53.3] | up | 0.013 | 0.970 | 0.204 | 1.000 | 0.107 |
| `unit.sanitary_count` | stated | 30 | 7 | 0 | 0 | 7 | -23.3 [-40.0, -10.0] | down | 0.016 | 1.000 | 0.206 | 1.000 | 0.115 |
| `corridor.ends` | stated | 30 | 6 | 0 | 0 | 6 | -20.0 [-33.3, -6.7] | down | 0.031 | 1.000 | 0.309 | 1.000 | 0.190 |
| `kitchen.shape` | stated | 30 | 6 | 0 | 0 | 6 | -20.0 [-33.3, -6.7] | down | 0.031 | 1.000 | 0.309 | 1.000 | 0.190 |
| `entrance door width` | stated | 30 | 5 | 0 | 0 | 5 | -16.7 [-30.0, -3.3] | down | 0.062 | 1.000 | 0.449 | 1.000 | 0.306 |
| `kitchen.facade` | not stated | 30 | 0 | 5 | 5 | 0 | +16.7 [3.3, 30.0] | up | 0.062 | 1.000 | 0.449 | 1.000 | 0.306 |
| `kitchen.size` | partly | 30 | 0 | 5 | 5 | 0 | +16.7 [6.6, 30.0] | up | 0.062 | 1.000 | 0.449 | 1.000 | 0.306 |
| `bathroom.main` | partly | 30 | 9 | 15 | 7 | 1 | +20.0 [3.3, 36.7] | up | 0.070 | 1.000 | 0.463 | 1.000 | 0.323 |
| `storeroom.width` | not stated | 30 | 22 | 14 | 4 | 12 | -26.7 [-50.0, -3.3] | down | 0.077 | 1.000 | 0.467 | 1.000 | 0.346 |
| `arch.corridor_end` | not stated | 30 | 8 | 14 | 8 | 2 | +20.0 [0.0, 40.0] | holds 0 | 0.109 | 1.000 | 0.617 | 1.000 | 0.468 |
| `bathroom.second` | partly | 30 | 0 | 4 | 4 | 0 | +13.3 [3.3, 26.7] | up | 0.125 | 1.000 | 0.617 | 1.000 | 0.468 |
| `corridor width` | stated | 30 | 4 | 0 | 0 | 4 | -13.3 [-26.7, -3.3] | down | 0.125 | 1.000 | 0.617 | 1.000 | 0.468 |
| `arch.corridor_boxy` | not stated | 30 | 2 | 6 | 5 | 1 | +13.3 [0.0, 30.0] | holds 0 | 0.219 | 1.000 | 0.960 | 1.000 | 0.703 |
| `unit.outline` | not stated | 30 | 5 | 1 | 1 | 5 | -13.3 [-30.0, 0.0] | holds 0 | 0.219 | 1.000 | 0.960 | 1.000 | 0.703 |
| `arch.balcony_access` | not stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-20.0, 0.0] | holds 0 | 0.250 | 1.000 | 1.000 | 1.000 | 0.728 |
| `arch.narrow_piece` | not stated | 30 | 12 | 8 | 3 | 7 | -13.3 [-33.3, 6.7] | holds 0 | 0.344 | 1.000 | 1.000 | 1.000 | 0.929 |
| `arch.storeroom` | not stated | 30 | 1 | 4 | 4 | 1 | +10.0 [-3.3, 23.3] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `arch.living_fill` | not stated | 30 | 15 | 11 | 4 | 8 | -13.3 [-33.3, 6.7] | holds 0 | 0.388 | 1.000 | 1.000 | 1.000 | 0.977 |
| `arch.facade_niche` | not stated | 30 | 8 | 11 | 5 | 2 | +10.0 [-6.7, 26.7] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor share` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.width` | not stated | 30 | 3 | 1 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `demising` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 30 | 9 | 12 | 9 | 6 | +10.0 [-16.7, 36.7] | holds 0 | 0.607 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 30 | 2 | 4 | 4 | 2 | +6.7 [-6.7, 23.3] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_proportion` | partly | 30 | 6 | 8 | 5 | 3 | +6.7 [-10.0, 26.7] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.proportion` | not stated | 30 | 3 | 5 | 5 | 3 | +6.7 [-10.0, 26.7] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 30 | 11 | 13 | 6 | 4 | +6.7 [-13.3, 26.7] | holds 0 | 0.754 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 30 | 23 | 21 | 4 | 6 | -6.7 [-26.7, 13.3] | holds 0 | 0.754 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 30 | 30 | 29 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.area_order` | partly | 30 | 1 | 2 | 2 | 1 | +3.3 [-6.7, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bedroom_entry` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_leg` | partly | 30 | 2 | 1 | 1 | 2 | -3.3 [-13.4, 6.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_only` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_private` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.shape` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 30 | 6 | 5 | 3 | 4 | -3.3 [-20.0, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.size` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.width` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.overwidth` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.size` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.proportion` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.shape` | partly | 30 | 2 | 2 | 2 | 2 | +0.0 [-13.3, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width.built` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 30 | 4 | 4 | 2 | 2 | +0.0 [-13.3, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.angles` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.programme` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## claude, comparison (c): unstated one attempt to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `access.no_room_as_passage` | partly | 30 | 14 | 0 | 0 | 14 | -46.7 [-63.3, -30.0] | down | 0.00012 | 0.010 | 0.010 | 0.083 | 0.003 |
| `arch.kitchen_link` | not stated | 30 | 0 | 13 | 13 | 0 | +43.3 [26.7, 60.0] | up | 0.00024 | 0.019 | 0.010 | 0.164 | 0.004 |
| `arch.circulation` | stated | 30 | 12 | 0 | 0 | 12 | -40.0 [-60.0, -23.3] | down | 0.00049 | 0.038 | 0.013 | 0.323 | 0.006 |
| `entrance door width` | stated | 30 | 10 | 0 | 0 | 10 | -33.3 [-50.0, -16.7] | down | 0.002 | 0.148 | 0.031 | 1.000 | 0.021 |
| `unit.sanitary_count` | stated | 30 | 10 | 0 | 0 | 10 | -33.3 [-50.0, -16.7] | down | 0.002 | 0.148 | 0.031 | 1.000 | 0.021 |
| `corridor.ends` | stated | 30 | 7 | 0 | 0 | 7 | -23.3 [-40.0, -10.0] | down | 0.016 | 1.000 | 0.206 | 1.000 | 0.115 |
| `demising` | stated | 30 | 6 | 0 | 0 | 6 | -20.0 [-33.4, -6.7] | down | 0.031 | 1.000 | 0.309 | 1.000 | 0.190 |
| `unit.programme` | stated | 30 | 6 | 0 | 0 | 6 | -20.0 [-36.7, -6.7] | down | 0.031 | 1.000 | 0.309 | 1.000 | 0.190 |
| `arch.living_proportion` | partly | 30 | 1 | 8 | 8 | 1 | +23.3 [6.7, 40.0] | up | 0.039 | 1.000 | 0.343 | 1.000 | 0.224 |
| `kitchen.facade` | not stated | 30 | 0 | 5 | 5 | 0 | +16.7 [3.3, 30.0] | up | 0.062 | 1.000 | 0.427 | 1.000 | 0.306 |
| `kitchen.size` | partly | 30 | 0 | 5 | 5 | 0 | +16.7 [6.6, 30.0] | up | 0.062 | 1.000 | 0.427 | 1.000 | 0.306 |
| `bathroom.main` | partly | 30 | 9 | 15 | 7 | 1 | +20.0 [3.3, 36.7] | up | 0.070 | 1.000 | 0.427 | 1.000 | 0.323 |
| `unit.outline` | not stated | 30 | 7 | 1 | 1 | 7 | -20.0 [-40.0, -3.3] | down | 0.070 | 1.000 | 0.427 | 1.000 | 0.323 |
| `arch.corridor_end` | not stated | 30 | 7 | 14 | 11 | 4 | +23.3 [-3.3, 46.7] | holds 0 | 0.118 | 1.000 | 0.624 | 1.000 | 0.468 |
| `arch.corridor_facade` | not stated | 30 | 5 | 12 | 11 | 4 | +23.3 [0.0, 50.0] | holds 0 | 0.118 | 1.000 | 0.624 | 1.000 | 0.468 |
| `storeroom.width` | not stated | 30 | 20 | 14 | 4 | 10 | -20.0 [-43.3, 3.3] | holds 0 | 0.180 | 1.000 | 0.887 | 1.000 | 0.605 |
| `arch.balcony_access` | not stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-23.3, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `corridor share` | stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-20.0, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `kitchen.shape` | stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-23.3, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `unit.angles` | stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-23.3, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `wall thickness` | stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-20.0, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `arch.narrow_piece` | not stated | 30 | 12 | 8 | 2 | 6 | -13.3 [-30.0, 3.3] | holds 0 | 0.289 | 1.000 | 1.000 | 1.000 | 0.806 |
| `bathroom.proportion` | not stated | 30 | 2 | 5 | 4 | 1 | +10.0 [-3.3, 23.3] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `bathroom.second` | partly | 30 | 1 | 4 | 4 | 1 | +10.0 [-3.3, 23.4] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `arch.bedroom_entry` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_proportion` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.shape` | not stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 30 | 2 | 4 | 2 | 0 | +6.7 [0.0, 16.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.size` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor width` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.size` | not stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.width` | not stated | 30 | 3 | 1 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 30 | 10 | 13 | 7 | 4 | +10.0 [-10.0, 30.0] | holds 0 | 0.549 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 30 | 3 | 1 | 1 | 3 | -6.7 [-20.0, 6.7] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 30 | 7 | 5 | 1 | 3 | -6.7 [-20.0, 3.3] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 30 | 3 | 1 | 1 | 3 | -6.7 [-20.0, 6.7] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 30 | 23 | 21 | 3 | 5 | -6.7 [-23.4, 13.3] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 30 | 30 | 29 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.area_order` | partly | 30 | 2 | 2 | 2 | 2 | +0.0 [-13.3, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_boxy` | not stated | 30 | 7 | 6 | 4 | 5 | -3.3 [-23.3, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_leg` | partly | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_only` | not stated | 30 | 2 | 1 | 1 | 2 | -3.3 [-16.7, 6.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_private` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 30 | 12 | 11 | 4 | 5 | -3.3 [-23.3, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_fill` | not stated | 30 | 10 | 11 | 6 | 5 | +3.3 [-16.7, 23.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.storeroom` | not stated | 30 | 4 | 4 | 3 | 3 | +0.0 [-16.7, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.width` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.overwidth` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.proportion` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.shape` | partly | 30 | 2 | 2 | 2 | 2 | +0.0 [-13.3, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width.built` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 30 | 4 | 4 | 3 | 3 | +0.0 [-16.7, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## codex, comparison (a): unstated one attempt to round 1 one attempt (Table F15)

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `access.no_room_as_passage` | partly | 89 | 46 | 9 | 8 | 45 | -41.6 [-55.1, -28.1] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `arch.circulation` | stated | 89 | 40 | 2 | 1 | 39 | -42.7 [-52.8, -32.6] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `arch.kitchen_link` | not stated | 89 | 12 | 59 | 51 | 4 | +52.8 [40.4, 64.0] | up | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `arch.kitchen_proportion` | stated | 89 | 24 | 0 | 0 | 24 | -27.0 [-36.0, -18.0] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `bathroom.main` | partly | 89 | 11 | 61 | 52 | 2 | +56.2 [44.9, 66.3] | up | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `corridor share` | stated | 89 | 35 | 2 | 1 | 34 | -37.1 [-47.2, -27.0] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `kitchen.facade` | not stated | 89 | 0 | 42 | 42 | 0 | +47.2 [37.1, 57.3] | up | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `kitchen.size` | partly | 89 | 1 | 46 | 46 | 1 | +50.6 [39.3, 60.7] | up | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `unit.sanitary_count` | stated | 89 | 46 | 0 | 0 | 46 | -51.7 [-62.9, -41.6] | down | <1e-06 | <1e-06 | <1e-06 | <1e-06 | <1e-06 |
| `kitchen.width` | not stated | 89 | 3 | 27 | 27 | 3 | +27.0 [15.7, 37.1] | up | 8e-06 | 0.00056 | 6.3e-05 | 0.006 | 0.00036 |
| `kitchen.shape` | stated | 89 | 31 | 10 | 5 | 26 | -23.6 [-34.8, -12.4] | down | 0.00019 | 0.013 | 0.001 | 0.129 | 0.004 |
| `corridor.ends` | stated | 89 | 31 | 11 | 5 | 25 | -22.5 [-33.7, -11.2] | down | 0.00032 | 0.022 | 0.002 | 0.215 | 0.005 |
| `living.shape` | partly | 89 | 37 | 16 | 7 | 28 | -23.6 [-36.0, -11.2] | down | 0.00051 | 0.034 | 0.003 | 0.334 | 0.007 |
| `bathroom.second` | partly | 89 | 0 | 11 | 11 | 0 | +12.4 [5.6, 20.2] | up | 0.00098 | 0.064 | 0.006 | 0.640 | 0.012 |
| `arch.kitchen_dining` | not stated | 89 | 0 | 10 | 10 | 0 | +11.2 [5.6, 18.0] | up | 0.002 | 0.127 | 0.010 | 1.000 | 0.021 |
| `corridor width` | stated | 89 | 14 | 3 | 2 | 13 | -12.4 [-21.3, -4.5] | down | 0.007 | 0.473 | 0.036 | 1.000 | 0.070 |
| `arch.dining_only` | not stated | 89 | 0 | 7 | 7 | 0 | +7.9 [3.4, 13.5] | up | 0.016 | 0.984 | 0.065 | 1.000 | 0.115 |
| `arch.dining_private` | not stated | 89 | 0 | 7 | 7 | 0 | +7.9 [3.4, 13.5] | up | 0.016 | 0.984 | 0.065 | 1.000 | 0.115 |
| `arch.kitchen_over_living` | stated | 89 | 7 | 0 | 0 | 7 | -7.9 [-13.5, -3.4] | down | 0.016 | 0.984 | 0.065 | 1.000 | 0.115 |
| `storeroom.width` | not stated | 89 | 36 | 22 | 12 | 26 | -15.7 [-28.1, -3.4] | down | 0.034 | 1.000 | 0.133 | 1.000 | 0.202 |
| `arch.bedroom_entry` | stated | 89 | 8 | 1 | 1 | 8 | -7.9 [-14.6, -2.2] | down | 0.039 | 1.000 | 0.140 | 1.000 | 0.224 |
| `living.proportion` | stated | 89 | 8 | 1 | 1 | 8 | -7.9 [-14.6, -2.2] | down | 0.039 | 1.000 | 0.140 | 1.000 | 0.224 |
| `arch.living_fill` | not stated | 89 | 58 | 44 | 14 | 28 | -15.7 [-29.2, -1.1] | down | 0.044 | 1.000 | 0.150 | 1.000 | 0.244 |
| `arch.narrow_piece` | not stated | 89 | 63 | 51 | 10 | 22 | -13.5 [-25.8, -1.1] | down | 0.050 | 1.000 | 0.165 | 1.000 | 0.272 |
| `arch.facade_niche` | not stated | 89 | 36 | 24 | 11 | 23 | -13.5 [-25.8, -1.1] | down | 0.058 | 1.000 | 0.182 | 1.000 | 0.306 |
| `arch.corridor_leg` | partly | 89 | 25 | 15 | 7 | 17 | -11.2 [-21.3, -1.1] | down | 0.064 | 1.000 | 0.194 | 1.000 | 0.309 |
| `dining.width` | not stated | 89 | 0 | 4 | 4 | 0 | +4.5 [1.1, 9.0] | up | 0.125 | 1.000 | 0.353 | 1.000 | 0.468 |
| `unit.angles` | stated | 89 | 5 | 1 | 0 | 4 | -4.5 [-9.0, -1.1] | down | 0.125 | 1.000 | 0.353 | 1.000 | 0.468 |
| `corridor.size` | not stated | 89 | 21 | 29 | 17 | 9 | +9.0 [-2.2, 20.2] | holds 0 | 0.169 | 1.000 | 0.459 | 1.000 | 0.603 |
| `kitchen.bathroom` | partly | 89 | 5 | 1 | 1 | 5 | -4.5 [-10.1, 0.0] | holds 0 | 0.219 | 1.000 | 0.559 | 1.000 | 0.703 |
| `arch.living_pinch` | partly | 89 | 4 | 9 | 8 | 3 | +5.6 [-1.1, 13.5] | holds 0 | 0.227 | 1.000 | 0.559 | 1.000 | 0.703 |
| `bedroom.width` | not stated | 89 | 6 | 11 | 8 | 3 | +5.6 [-1.1, 12.4] | holds 0 | 0.227 | 1.000 | 0.559 | 1.000 | 0.703 |
| `bedroom.shape` | partly | 89 | 29 | 22 | 11 | 18 | -7.9 [-20.2, 4.5] | holds 0 | 0.265 | 1.000 | 0.634 | 1.000 | 0.765 |
| `arch.storeroom` | not stated | 89 | 15 | 10 | 8 | 13 | -5.6 [-14.6, 4.5] | holds 0 | 0.383 | 1.000 | 0.884 | 1.000 | 0.977 |
| `arch.living_proportion` | partly | 89 | 29 | 23 | 14 | 20 | -6.7 [-20.2, 5.6] | holds 0 | 0.392 | 1.000 | 0.884 | 1.000 | 0.984 |
| `storeroom.size` | partly | 89 | 19 | 14 | 11 | 16 | -5.6 [-16.9, 6.7] | holds 0 | 0.442 | 1.000 | 0.891 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 89 | 5 | 2 | 2 | 5 | -3.4 [-9.0, 2.2] | holds 0 | 0.453 | 1.000 | 0.891 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 89 | 10 | 6 | 6 | 10 | -4.5 [-13.5, 4.5] | holds 0 | 0.454 | 1.000 | 0.891 | 1.000 | 1.000 |
| `bathroom.shape` | not stated | 89 | 8 | 12 | 11 | 7 | +4.5 [-4.5, 13.5] | holds 0 | 0.481 | 1.000 | 0.891 | 1.000 | 1.000 |
| `corridor.width` | not stated | 89 | 15 | 19 | 11 | 7 | +4.5 [-4.5, 13.5] | holds 0 | 0.481 | 1.000 | 0.891 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 89 | 0 | 2 | 2 | 0 | +2.2 [0.0, 5.6] | holds 0 | 0.500 | 1.000 | 0.891 | 1.000 | 1.000 |
| `bedroom.size` | stated | 89 | 4 | 2 | 0 | 2 | -2.2 [-5.6, 0.0] | holds 0 | 0.500 | 1.000 | 0.891 | 1.000 | 1.000 |
| `tiling` | stated | 89 | 2 | 0 | 0 | 2 | -2.2 [-5.6, 0.0] | holds 0 | 0.500 | 1.000 | 0.891 | 1.000 | 1.000 |
| `living.width.built` | not stated | 89 | 19 | 23 | 12 | 8 | +4.5 [-5.6, 14.6] | holds 0 | 0.503 | 1.000 | 0.891 | 1.000 | 1.000 |
| `demising` | stated | 89 | 4 | 7 | 6 | 3 | +3.4 [-2.2, 10.1] | holds 0 | 0.508 | 1.000 | 0.891 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 89 | 39 | 43 | 16 | 12 | +4.5 [-6.7, 15.7] | holds 0 | 0.572 | 1.000 | 0.977 | 1.000 | 1.000 |
| `bathroom.proportion` | not stated | 89 | 5 | 8 | 8 | 5 | +3.4 [-4.5, 11.2] | holds 0 | 0.581 | 1.000 | 0.977 | 1.000 | 1.000 |
| `corridor.overwidth` | not stated | 89 | 10 | 13 | 9 | 6 | +3.4 [-5.6, 12.4] | holds 0 | 0.607 | 1.000 | 0.999 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 89 | 68 | 65 | 9 | 12 | -3.4 [-13.5, 6.7] | holds 0 | 0.664 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.outline` | not stated | 89 | 27 | 24 | 11 | 14 | -3.4 [-13.5, 6.7] | holds 0 | 0.690 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.area_order` | partly | 89 | 34 | 31 | 12 | 15 | -3.4 [-14.6, 7.9] | holds 0 | 0.701 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.programme` | stated | 89 | 9 | 7 | 6 | 8 | -2.2 [-10.1, 5.6] | holds 0 | 0.791 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 89 | 24 | 22 | 11 | 13 | -2.2 [-12.4, 9.0] | holds 0 | 0.839 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_boxy` | not stated | 89 | 32 | 30 | 13 | 15 | -2.2 [-13.5, 10.1] | holds 0 | 0.851 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 89 | 24 | 22 | 15 | 17 | -2.2 [-14.6, 10.1] | holds 0 | 0.860 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 89 | 1 | 1 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 89 | 2 | 3 | 2 | 1 | +1.1 [-2.2, 5.6] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 89 | 43 | 44 | 17 | 16 | +1.1 [-12.4, 13.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 89 | 66 | 67 | 13 | 12 | +1.1 [-10.1, 12.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 89 | 0 | 1 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 89 | 1 | 2 | 2 | 1 | +1.1 [-2.2, 4.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 89 | 18 | 17 | 13 | 14 | -1.1 [-12.4, 10.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `entrance door width` | stated | 89 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 89 | 2 | 3 | 2 | 1 | +1.1 [-2.2, 5.6] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 89 | 1 | 2 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 89 | 0 | 1 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 89 | 0 | 1 | 1 | 0 | +1.1 [0.0, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 89 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 89 | 1 | 1 | 1 | 1 | +0.0 [-3.4, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `wall thickness` | stated | 89 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## codex, comparison (b): unstated own tools to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `arch.kitchen_link` | not stated | 30 | 2 | 20 | 18 | 0 | +60.0 [43.3, 76.7] | up | 8e-06 | 0.00063 | 0.00043 | 0.006 | 0.00036 |
| `bathroom.main` | partly | 30 | 3 | 23 | 21 | 1 | +66.7 [46.7, 83.3] | up | 1.1e-05 | 0.00086 | 0.00043 | 0.008 | 0.00046 |
| `kitchen.facade` | not stated | 30 | 1 | 17 | 16 | 0 | +53.3 [36.7, 70.0] | up | 3.1e-05 | 0.002 | 0.00082 | 0.021 | 0.00092 |
| `arch.circulation` | stated | 30 | 13 | 0 | 0 | 13 | -43.3 [-60.0, -26.7] | down | 0.00024 | 0.019 | 0.004 | 0.164 | 0.004 |
| `access.no_room_as_passage` | partly | 30 | 17 | 2 | 1 | 16 | -50.0 [-70.0, -30.0] | down | 0.00028 | 0.021 | 0.004 | 0.183 | 0.004 |
| `kitchen.shape` | stated | 30 | 12 | 0 | 0 | 12 | -40.0 [-56.7, -23.3] | down | 0.00049 | 0.036 | 0.006 | 0.323 | 0.006 |
| `unit.sanitary_count` | stated | 30 | 11 | 0 | 0 | 11 | -36.7 [-53.3, -20.0] | down | 0.00098 | 0.071 | 0.011 | 0.640 | 0.012 |
| `corridor.ends` | stated | 30 | 10 | 0 | 0 | 10 | -33.3 [-50.0, -16.7] | down | 0.002 | 0.141 | 0.019 | 1.000 | 0.021 |
| `arch.living_fill` | not stated | 30 | 24 | 12 | 2 | 14 | -40.0 [-60.0, -16.7] | down | 0.004 | 0.297 | 0.037 | 1.000 | 0.042 |
| `bathroom.proportion` | not stated | 30 | 0 | 8 | 8 | 0 | +26.7 [13.3, 43.3] | up | 0.008 | 0.547 | 0.062 | 1.000 | 0.070 |
| `arch.kitchen_proportion` | stated | 30 | 7 | 0 | 0 | 7 | -23.3 [-40.0, -10.0] | down | 0.016 | 1.000 | 0.103 | 1.000 | 0.115 |
| `corridor share` | stated | 30 | 7 | 0 | 0 | 7 | -23.3 [-40.0, -10.0] | down | 0.016 | 1.000 | 0.103 | 1.000 | 0.115 |
| `storeroom.width` | not stated | 30 | 15 | 6 | 2 | 11 | -30.0 [-50.0, -10.0] | down | 0.022 | 1.000 | 0.136 | 1.000 | 0.155 |
| `arch.dining_only` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.154 | 1.000 | 0.190 |
| `arch.dining_private` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.154 | 1.000 | 0.190 |
| `arch.kitchen_dining` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.154 | 1.000 | 0.190 |
| `bathroom.shape` | not stated | 30 | 3 | 9 | 7 | 1 | +20.0 [3.3, 36.7] | up | 0.070 | 1.000 | 0.327 | 1.000 | 0.323 |
| `arch.corridor_leg` | partly | 30 | 9 | 3 | 2 | 8 | -20.0 [-40.0, 0.0] | holds 0 | 0.109 | 1.000 | 0.429 | 1.000 | 0.468 |
| `living.shape` | partly | 30 | 12 | 6 | 2 | 8 | -20.0 [-40.0, 0.0] | holds 0 | 0.109 | 1.000 | 0.429 | 1.000 | 0.468 |
| `arch.living_access` | not stated | 30 | 0 | 4 | 4 | 0 | +13.3 [3.3, 26.7] | up | 0.125 | 1.000 | 0.429 | 1.000 | 0.468 |
| `bathroom.second` | partly | 30 | 0 | 4 | 4 | 0 | +13.3 [3.3, 26.7] | up | 0.125 | 1.000 | 0.429 | 1.000 | 0.468 |
| `bedroom.shape` | partly | 30 | 11 | 6 | 1 | 6 | -16.7 [-33.3, 0.0] | holds 0 | 0.125 | 1.000 | 0.429 | 1.000 | 0.468 |
| `bedroom.width` | not stated | 30 | 1 | 5 | 4 | 0 | +13.3 [3.3, 26.7] | up | 0.125 | 1.000 | 0.429 | 1.000 | 0.468 |
| `bedroom.first` | not stated | 30 | 25 | 19 | 3 | 9 | -20.0 [-40.0, 0.0] | holds 0 | 0.146 | 1.000 | 0.461 | 1.000 | 0.530 |
| `unit.outline` | not stated | 30 | 12 | 6 | 3 | 9 | -20.0 [-40.0, 0.0] | holds 0 | 0.146 | 1.000 | 0.461 | 1.000 | 0.530 |
| `arch.corridor_boxy` | not stated | 30 | 7 | 11 | 5 | 1 | +13.3 [0.0, 30.0] | holds 0 | 0.219 | 1.000 | 0.665 | 1.000 | 0.703 |
| `living.proportion` | stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-23.3, 0.0] | holds 0 | 0.250 | 1.000 | 0.731 | 1.000 | 0.728 |
| `arch.narrow_piece` | not stated | 30 | 23 | 18 | 4 | 9 | -16.7 [-36.8, 6.7] | holds 0 | 0.267 | 1.000 | 0.753 | 1.000 | 0.765 |
| `arch.area_order` | partly | 30 | 10 | 6 | 3 | 7 | -13.3 [-33.3, 6.7] | holds 0 | 0.344 | 1.000 | 0.936 | 1.000 | 0.929 |
| `corridor.overwidth` | not stated | 30 | 3 | 6 | 4 | 1 | +10.0 [-3.3, 23.3] | holds 0 | 0.375 | 1.000 | 0.988 | 1.000 | 0.977 |
| `arch.storeroom` | not stated | 30 | 5 | 2 | 2 | 5 | -10.0 [-26.7, 6.7] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 30 | 8 | 5 | 2 | 5 | -10.0 [-26.7, 6.7] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 30 | 0 | 2 | 2 | 0 | +6.7 [0.0, 16.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.width` | not stated | 30 | 4 | 6 | 5 | 3 | +6.7 [-13.3, 23.3] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width.built` | not stated | 30 | 11 | 9 | 4 | 6 | -6.7 [-26.7, 13.3] | holds 0 | 0.754 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 30 | 15 | 17 | 7 | 5 | +6.7 [-16.7, 26.7] | holds 0 | 0.774 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 30 | 7 | 7 | 5 | 5 | +0.0 [-20.0, 20.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bedroom_entry` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 30 | 14 | 13 | 4 | 5 | -3.3 [-23.3, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 30 | 25 | 24 | 2 | 3 | -3.3 [-16.7, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 30 | 12 | 12 | 5 | 5 | +0.0 [-20.0, 20.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_proportion` | partly | 30 | 12 | 13 | 8 | 7 | +3.3 [-23.3, 26.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 30 | 4 | 3 | 3 | 4 | -3.3 [-20.0, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 30 | 4 | 5 | 3 | 2 | +3.3 [-10.0, 20.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.size` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor width` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.size` | not stated | 30 | 5 | 6 | 4 | 3 | +3.3 [-13.3, 20.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `demising` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `entrance door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.size` | partly | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.angles` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.programme` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `wall thickness` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## codex, comparison (c): unstated one attempt to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `bathroom.main` | partly | 30 | 4 | 23 | 19 | 0 | +63.3 [46.7, 80.0] | up | 4e-06 | 0.00032 | 0.00032 | 0.003 | 0.0002 |
| `kitchen.facade` | not stated | 30 | 0 | 17 | 17 | 0 | +56.7 [40.0, 73.3] | up | 1.5e-05 | 0.001 | 0.00059 | 0.010 | 0.00051 |
| `unit.sanitary_count` | stated | 30 | 15 | 0 | 0 | 15 | -50.0 [-66.7, -33.3] | down | 6.1e-05 | 0.005 | 0.002 | 0.042 | 0.001 |
| `arch.kitchen_link` | not stated | 30 | 3 | 20 | 18 | 1 | +56.7 [36.7, 76.7] | up | 7.6e-05 | 0.006 | 0.002 | 0.052 | 0.002 |
| `arch.circulation` | stated | 30 | 12 | 0 | 0 | 12 | -40.0 [-56.7, -23.3] | down | 0.00049 | 0.037 | 0.006 | 0.323 | 0.006 |
| `corridor.ends` | stated | 30 | 12 | 0 | 0 | 12 | -40.0 [-60.0, -23.3] | down | 0.00049 | 0.037 | 0.006 | 0.323 | 0.006 |
| `access.no_room_as_passage` | partly | 30 | 14 | 2 | 1 | 13 | -40.0 [-60.0, -20.0] | down | 0.002 | 0.134 | 0.017 | 1.000 | 0.021 |
| `corridor share` | stated | 30 | 10 | 0 | 0 | 10 | -33.3 [-50.0, -16.7] | down | 0.002 | 0.141 | 0.017 | 1.000 | 0.021 |
| `kitchen.shape` | stated | 30 | 10 | 0 | 0 | 10 | -33.3 [-50.0, -16.7] | down | 0.002 | 0.141 | 0.017 | 1.000 | 0.021 |
| `arch.kitchen_proportion` | stated | 30 | 8 | 0 | 0 | 8 | -26.7 [-43.3, -13.3] | down | 0.008 | 0.547 | 0.062 | 1.000 | 0.070 |
| `arch.dining_only` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.176 | 1.000 | 0.190 |
| `arch.dining_private` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.176 | 1.000 | 0.190 |
| `arch.kitchen_dining` | not stated | 30 | 0 | 6 | 6 | 0 | +20.0 [6.7, 36.7] | up | 0.031 | 1.000 | 0.176 | 1.000 | 0.190 |
| `corridor width` | stated | 30 | 6 | 0 | 0 | 6 | -20.0 [-33.3, -6.7] | down | 0.031 | 1.000 | 0.176 | 1.000 | 0.190 |
| `bathroom.proportion` | not stated | 30 | 2 | 8 | 7 | 1 | +20.0 [3.3, 36.7] | up | 0.070 | 1.000 | 0.347 | 1.000 | 0.323 |
| `bathroom.shape` | not stated | 30 | 3 | 9 | 7 | 1 | +20.0 [3.3, 36.7] | up | 0.070 | 1.000 | 0.347 | 1.000 | 0.323 |
| `bedroom.first` | not stated | 30 | 25 | 19 | 2 | 8 | -20.0 [-40.0, 0.0] | holds 0 | 0.109 | 1.000 | 0.494 | 1.000 | 0.468 |
| `storeroom.width` | not stated | 30 | 13 | 6 | 4 | 11 | -23.3 [-46.7, 0.0] | holds 0 | 0.118 | 1.000 | 0.494 | 1.000 | 0.468 |
| `arch.bedroom_entry` | stated | 30 | 4 | 0 | 0 | 4 | -13.3 [-26.7, -3.3] | down | 0.125 | 1.000 | 0.494 | 1.000 | 0.468 |
| `bathroom.second` | partly | 30 | 0 | 4 | 4 | 0 | +13.3 [3.3, 26.7] | up | 0.125 | 1.000 | 0.494 | 1.000 | 0.468 |
| `arch.corridor_facade` | not stated | 30 | 19 | 13 | 3 | 9 | -20.0 [-40.0, 0.0] | holds 0 | 0.146 | 1.000 | 0.524 | 1.000 | 0.530 |
| `arch.living_proportion` | partly | 30 | 7 | 13 | 9 | 3 | +20.0 [0.0, 40.0] | holds 0 | 0.146 | 1.000 | 0.524 | 1.000 | 0.530 |
| `arch.living_fill` | not stated | 30 | 18 | 12 | 4 | 10 | -20.0 [-43.3, 3.3] | holds 0 | 0.180 | 1.000 | 0.546 | 1.000 | 0.605 |
| `arch.corridor_leg` | partly | 30 | 8 | 3 | 2 | 7 | -16.7 [-33.3, 3.3] | holds 0 | 0.180 | 1.000 | 0.546 | 1.000 | 0.605 |
| `arch.living_size` | not stated | 30 | 8 | 3 | 2 | 7 | -16.7 [-33.3, 0.1] | holds 0 | 0.180 | 1.000 | 0.546 | 1.000 | 0.605 |
| `living.shape` | partly | 30 | 11 | 6 | 2 | 7 | -16.7 [-36.7, 3.3] | holds 0 | 0.180 | 1.000 | 0.546 | 1.000 | 0.605 |
| `storeroom.proportion` | not stated | 30 | 3 | 0 | 0 | 3 | -10.0 [-23.3, 0.0] | holds 0 | 0.250 | 1.000 | 0.731 | 1.000 | 0.728 |
| `bedroom.proportion` | partly | 30 | 9 | 5 | 3 | 7 | -13.3 [-33.3, 6.7] | holds 0 | 0.344 | 1.000 | 0.957 | 1.000 | 0.929 |
| `arch.living_access` | not stated | 30 | 1 | 4 | 4 | 1 | +10.0 [-3.3, 23.3] | holds 0 | 0.375 | 1.000 | 0.957 | 1.000 | 0.977 |
| `living.width.built` | not stated | 30 | 6 | 9 | 4 | 1 | +10.0 [-3.3, 23.3] | holds 0 | 0.375 | 1.000 | 0.957 | 1.000 | 0.977 |
| `arch.area_order` | partly | 30 | 10 | 6 | 4 | 8 | -13.3 [-36.7, 10.0] | holds 0 | 0.388 | 1.000 | 0.957 | 1.000 | 0.977 |
| `unit.outline` | not stated | 30 | 10 | 6 | 4 | 8 | -13.3 [-33.3, 10.0] | holds 0 | 0.388 | 1.000 | 0.957 | 1.000 | 0.977 |
| `arch.corridor_waste` | not stated | 30 | 27 | 24 | 2 | 5 | -10.0 [-26.7, 6.7] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.overwidth` | not stated | 30 | 3 | 6 | 5 | 2 | +10.0 [-6.7, 26.7] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.bedroom_to_wc` | partly | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 30 | 0 | 2 | 2 | 0 | +6.7 [0.0, 16.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.programme` | stated | 30 | 2 | 0 | 0 | 2 | -6.7 [-16.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 30 | 14 | 17 | 7 | 4 | +10.0 [-13.3, 33.3] | holds 0 | 0.549 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.narrow_piece` | not stated | 30 | 21 | 18 | 5 | 8 | -10.0 [-33.3, 13.3] | holds 0 | 0.581 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.storeroom` | not stated | 30 | 4 | 2 | 1 | 3 | -6.7 [-20.0, 6.7] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.width` | not stated | 30 | 3 | 5 | 3 | 1 | +6.7 [-6.7, 20.0] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 30 | 8 | 6 | 2 | 4 | -6.7 [-23.3, 6.7] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.width` | not stated | 30 | 8 | 6 | 2 | 4 | -6.7 [-23.3, 10.0] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_boxy` | not stated | 30 | 13 | 11 | 4 | 6 | -6.7 [-26.7, 13.3] | holds 0 | 0.754 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 30 | 8 | 7 | 2 | 3 | -3.3 [-20.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.bathroom_facade` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 30 | 12 | 12 | 4 | 4 | +0.0 [-16.7, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.size` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `corridor.size` | not stated | 30 | 6 | 6 | 3 | 3 | +0.0 [-16.7, 16.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `demising` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 30 | 0 | 1 | 1 | 0 | +3.3 [0.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `entrance door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.size` | partly | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.width` | not stated | 30 | 1 | 1 | 1 | 1 | +0.0 [-10.0, 10.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.proportion` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 30 | 5 | 5 | 2 | 2 | +0.0 [-13.3, 13.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.angles` | stated | 30 | 1 | 0 | 0 | 1 | -3.3 [-10.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `wall thickness` | stated | 30 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## qwen, comparison (a): unstated one attempt to round 1 one attempt (Table F15)

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `arch.kitchen_proportion` | stated | 88 | 36 | 14 | 3 | 25 | -25.0 [-35.2, -14.8] | down | 2.7e-05 | 0.002 | 0.002 | 0.019 | 0.00087 |
| `bedroom.facade` | stated | 88 | 15 | 0 | 0 | 15 | -17.0 [-25.0, -9.1] | down | 6.1e-05 | 0.005 | 0.002 | 0.042 | 0.001 |
| `bedroom.facade.reach` | stated | 88 | 15 | 0 | 0 | 15 | -17.0 [-25.0, -9.1] | down | 6.1e-05 | 0.005 | 0.002 | 0.042 | 0.001 |
| `corridor share` | stated | 88 | 19 | 2 | 1 | 18 | -19.3 [-28.4, -10.2] | down | 7.6e-05 | 0.006 | 0.002 | 0.052 | 0.002 |
| `access.every_room` | partly | 88 | 77 | 53 | 8 | 32 | -27.3 [-40.9, -14.8] | down | 0.00018 | 0.014 | 0.002 | 0.123 | 0.003 |
| `kitchen.size` | partly | 88 | 17 | 41 | 32 | 8 | +27.3 [14.8, 40.9] | up | 0.00018 | 0.014 | 0.002 | 0.123 | 0.003 |
| `arch.corridor_leg` | partly | 88 | 41 | 18 | 8 | 31 | -26.1 [-38.6, -13.6] | down | 0.00029 | 0.021 | 0.003 | 0.196 | 0.005 |
| `arch.circulation` | stated | 88 | 58 | 36 | 7 | 29 | -25.0 [-37.5, -12.5] | down | 0.00031 | 0.023 | 0.003 | 0.208 | 0.005 |
| `unit.sanitary_count` | stated | 88 | 29 | 7 | 7 | 29 | -25.0 [-37.5, -12.5] | down | 0.00031 | 0.023 | 0.003 | 0.208 | 0.005 |
| `unit.angles` | stated | 88 | 14 | 2 | 0 | 12 | -13.6 [-20.5, -6.8] | down | 0.00049 | 0.034 | 0.004 | 0.323 | 0.006 |
| `corridor width` | stated | 88 | 16 | 5 | 2 | 13 | -12.5 [-20.5, -5.7] | down | 0.007 | 0.510 | 0.053 | 1.000 | 0.070 |
| `arch.bathroom_facade` | not stated | 88 | 16 | 4 | 4 | 16 | -13.6 [-23.9, -4.5] | down | 0.012 | 0.804 | 0.076 | 1.000 | 0.100 |
| `arch.living_fill` | not stated | 88 | 43 | 28 | 9 | 24 | -17.0 [-29.5, -4.5] | down | 0.014 | 0.907 | 0.076 | 1.000 | 0.109 |
| `kitchen.facade` | not stated | 88 | 15 | 30 | 24 | 9 | +17.0 [4.5, 28.4] | up | 0.014 | 0.907 | 0.076 | 1.000 | 0.109 |
| `bedroom.size` | stated | 88 | 34 | 19 | 10 | 25 | -17.0 [-29.5, -3.4] | down | 0.017 | 1.000 | 0.088 | 1.000 | 0.121 |
| `bathroom.second` | partly | 88 | 7 | 17 | 15 | 5 | +11.4 [1.1, 20.5] | up | 0.041 | 1.000 | 0.198 | 1.000 | 0.235 |
| `corridor.ends` | stated | 88 | 27 | 15 | 9 | 21 | -13.6 [-25.0, -2.3] | down | 0.043 | 1.000 | 0.198 | 1.000 | 0.241 |
| `access.bedroom_to_wc` | partly | 88 | 49 | 36 | 12 | 25 | -14.8 [-28.4, -1.1] | down | 0.047 | 1.000 | 0.198 | 1.000 | 0.261 |
| `kitchen.width` | not stated | 88 | 13 | 25 | 22 | 10 | +13.6 [1.1, 25.0] | up | 0.050 | 1.000 | 0.198 | 1.000 | 0.272 |
| `storeroom.size` | partly | 88 | 29 | 17 | 10 | 22 | -13.6 [-26.1, -1.1] | down | 0.050 | 1.000 | 0.198 | 1.000 | 0.272 |
| `living.facade.reach` | stated | 88 | 5 | 0 | 0 | 5 | -5.7 [-11.4, -1.1] | down | 0.062 | 1.000 | 0.218 | 1.000 | 0.306 |
| `wall thickness` | stated | 88 | 5 | 0 | 0 | 5 | -5.7 [-11.4, -1.1] | down | 0.062 | 1.000 | 0.218 | 1.000 | 0.306 |
| `entrance door width` | stated | 88 | 17 | 8 | 5 | 14 | -10.2 [-19.3, 0.0] | holds 0 | 0.064 | 1.000 | 0.218 | 1.000 | 0.309 |
| `bathroom.main` | partly | 88 | 47 | 59 | 25 | 13 | +13.6 [0.0, 27.3] | holds 0 | 0.073 | 1.000 | 0.239 | 1.000 | 0.332 |
| `living.width.built` | not stated | 88 | 16 | 26 | 18 | 8 | +11.4 [0.0, 21.6] | holds 0 | 0.076 | 1.000 | 0.239 | 1.000 | 0.342 |
| `access.no_room_as_passage` | partly | 88 | 42 | 29 | 19 | 32 | -14.8 [-30.7, 1.1] | holds 0 | 0.092 | 1.000 | 0.270 | 1.000 | 0.410 |
| `dining.width` | not stated | 88 | 4 | 11 | 10 | 3 | +8.0 [0.0, 15.9] | holds 0 | 0.092 | 1.000 | 0.270 | 1.000 | 0.410 |
| `arch.bedroom_entry` | stated | 88 | 27 | 17 | 10 | 20 | -11.4 [-23.9, 0.0] | holds 0 | 0.099 | 1.000 | 0.279 | 1.000 | 0.436 |
| `arch.corridor_boxy` | not stated | 88 | 27 | 17 | 11 | 21 | -11.4 [-23.9, 1.1] | holds 0 | 0.110 | 1.000 | 0.300 | 1.000 | 0.468 |
| `corridor.size` | not stated | 88 | 23 | 14 | 9 | 18 | -10.2 [-21.6, 1.1] | holds 0 | 0.122 | 1.000 | 0.319 | 1.000 | 0.468 |
| `arch.living_access` | not stated | 88 | 0 | 4 | 4 | 0 | +4.5 [1.1, 9.1] | up | 0.125 | 1.000 | 0.319 | 1.000 | 0.468 |
| `arch.dining_only` | not stated | 88 | 12 | 20 | 15 | 7 | +9.1 [-1.1, 19.3] | holds 0 | 0.134 | 1.000 | 0.326 | 1.000 | 0.498 |
| `demising` | stated | 88 | 60 | 51 | 10 | 19 | -10.2 [-22.7, 1.1] | holds 0 | 0.136 | 1.000 | 0.326 | 1.000 | 0.504 |
| `arch.living_size` | not stated | 88 | 12 | 21 | 20 | 11 | +10.2 [-2.3, 22.7] | holds 0 | 0.150 | 1.000 | 0.338 | 1.000 | 0.537 |
| `corridor.width` | not stated | 88 | 26 | 17 | 11 | 20 | -10.2 [-22.7, 1.1] | holds 0 | 0.150 | 1.000 | 0.338 | 1.000 | 0.537 |
| `corridor.overwidth` | not stated | 88 | 10 | 4 | 4 | 10 | -6.8 [-15.9, 1.1] | holds 0 | 0.180 | 1.000 | 0.384 | 1.000 | 0.605 |
| `living.facade` | stated | 88 | 7 | 2 | 2 | 7 | -5.7 [-12.5, 0.0] | holds 0 | 0.180 | 1.000 | 0.384 | 1.000 | 0.605 |
| `bathroom.shape` | not stated | 88 | 19 | 11 | 11 | 19 | -9.1 [-21.6, 2.3] | holds 0 | 0.200 | 1.000 | 0.417 | 1.000 | 0.672 |
| `arch.kitchen_link` | not stated | 88 | 38 | 46 | 22 | 14 | +9.1 [-4.5, 21.6] | holds 0 | 0.243 | 1.000 | 0.492 | 1.000 | 0.728 |
| `bedroom.first` | not stated | 88 | 63 | 55 | 15 | 23 | -9.1 [-21.6, 4.5] | holds 0 | 0.256 | 1.000 | 0.505 | 1.000 | 0.743 |
| `bathroom.proportion` | not stated | 88 | 23 | 16 | 12 | 19 | -8.0 [-20.5, 4.5] | holds 0 | 0.281 | 1.000 | 0.526 | 1.000 | 0.799 |
| `unit.programme` | stated | 88 | 60 | 53 | 12 | 19 | -8.0 [-20.5, 3.4] | holds 0 | 0.281 | 1.000 | 0.526 | 1.000 | 0.799 |
| `tiling` | stated | 88 | 15 | 9 | 8 | 14 | -6.8 [-17.0, 3.4] | holds 0 | 0.286 | 1.000 | 0.526 | 1.000 | 0.806 |
| `arch.living_proportion` | partly | 88 | 34 | 27 | 14 | 21 | -8.0 [-20.5, 5.7] | holds 0 | 0.311 | 1.000 | 0.557 | 1.000 | 0.862 |
| `bedroom.width` | not stated | 88 | 30 | 23 | 15 | 22 | -8.0 [-21.6, 5.7] | holds 0 | 0.324 | 1.000 | 0.569 | 1.000 | 0.896 |
| `arch.dining_private` | not stated | 88 | 10 | 15 | 12 | 7 | +5.7 [-3.4, 14.8] | holds 0 | 0.359 | 1.000 | 0.617 | 1.000 | 0.968 |
| `living.shape` | partly | 88 | 26 | 20 | 13 | 19 | -6.8 [-19.3, 5.7] | holds 0 | 0.377 | 1.000 | 0.634 | 1.000 | 0.977 |
| `living.proportion` | stated | 88 | 12 | 8 | 4 | 8 | -4.5 [-12.5, 2.3] | holds 0 | 0.388 | 1.000 | 0.638 | 1.000 | 0.977 |
| `arch.narrow_piece` | not stated | 88 | 63 | 58 | 11 | 16 | -5.7 [-18.2, 5.7] | holds 0 | 0.442 | 1.000 | 0.713 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 88 | 12 | 8 | 7 | 11 | -4.5 [-13.6, 4.5] | holds 0 | 0.481 | 1.000 | 0.729 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 88 | 0 | 2 | 2 | 0 | +2.3 [0.0, 5.7] | holds 0 | 0.500 | 1.000 | 0.729 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 88 | 0 | 2 | 2 | 0 | +2.3 [0.0, 5.7] | holds 0 | 0.500 | 1.000 | 0.729 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 88 | 13 | 17 | 12 | 8 | +4.5 [-5.7, 14.8] | holds 0 | 0.503 | 1.000 | 0.729 | 1.000 | 1.000 |
| `escape length` | stated | 88 | 7 | 4 | 3 | 6 | -3.4 [-10.2, 3.4] | holds 0 | 0.508 | 1.000 | 0.729 | 1.000 | 1.000 |
| `exit count` | stated | 88 | 7 | 4 | 3 | 6 | -3.4 [-10.2, 3.4] | holds 0 | 0.508 | 1.000 | 0.729 | 1.000 | 1.000 |
| `arch.area_order` | partly | 88 | 15 | 11 | 9 | 13 | -4.5 [-15.9, 5.7] | holds 0 | 0.523 | 1.000 | 0.738 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 88 | 19 | 23 | 14 | 10 | +4.5 [-6.8, 14.8] | holds 0 | 0.541 | 1.000 | 0.750 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 88 | 22 | 19 | 12 | 15 | -3.4 [-14.8, 8.0] | holds 0 | 0.701 | 1.000 | 0.952 | 1.000 | 1.000 |
| `arch.storeroom` | not stated | 88 | 19 | 22 | 16 | 13 | +3.4 [-9.1, 14.8] | holds 0 | 0.711 | 1.000 | 0.952 | 1.000 | 1.000 |
| `living.width` | not stated | 88 | 5 | 3 | 3 | 5 | -2.3 [-8.0, 3.4] | holds 0 | 0.727 | 1.000 | 0.953 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 88 | 32 | 35 | 19 | 16 | +3.4 [-10.2, 17.0] | holds 0 | 0.736 | 1.000 | 0.953 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 88 | 48 | 45 | 20 | 23 | -3.4 [-18.2, 11.4] | holds 0 | 0.761 | 1.000 | 0.954 | 1.000 | 1.000 |
| `storeroom.width` | not stated | 88 | 47 | 50 | 23 | 20 | +3.4 [-11.4, 18.2] | holds 0 | 0.761 | 1.000 | 0.954 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 88 | 8 | 6 | 6 | 8 | -2.3 [-10.3, 5.7] | holds 0 | 0.791 | 1.000 | 0.976 | 1.000 | 1.000 |
| `unit access` | stated | 88 | 38 | 40 | 13 | 11 | +2.3 [-9.1, 12.5] | holds 0 | 0.839 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 88 | 31 | 33 | 15 | 13 | +2.3 [-10.2, 13.6] | holds 0 | 0.851 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 88 | 3 | 2 | 2 | 3 | -1.1 [-5.7, 3.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 88 | 34 | 33 | 22 | 23 | -1.1 [-17.0, 13.6] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 88 | 41 | 41 | 24 | 24 | +0.0 [-14.8, 14.8] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 88 | 2 | 3 | 3 | 2 | +1.1 [-3.4, 5.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 88 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 88 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 88 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 88 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.shape` | stated | 88 | 21 | 20 | 15 | 16 | -1.1 [-13.6, 10.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 88 | 6 | 6 | 6 | 6 | +0.0 [-8.0, 8.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 88 | 1 | 0 | 0 | 1 | -1.1 [-3.4, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 88 | 14 | 14 | 12 | 12 | +0.0 [-11.4, 10.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.outline` | not stated | 88 | 30 | 31 | 13 | 12 | +1.1 [-10.2, 12.5] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## qwen, comparison (b): unstated own tools to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `arch.circulation` | stated | 23 | 14 | 1 | 0 | 13 | -56.5 [-78.3, -39.1] | down | 0.00024 | 0.019 | 0.019 | 0.164 | 0.004 |
| `corridor width` | stated | 23 | 9 | 0 | 0 | 9 | -39.1 [-60.9, -21.7] | down | 0.004 | 0.305 | 0.103 | 1.000 | 0.040 |
| `unit.sanitary_count` | stated | 23 | 10 | 1 | 0 | 9 | -39.1 [-60.9, -17.4] | down | 0.004 | 0.305 | 0.103 | 1.000 | 0.040 |
| `arch.kitchen_proportion` | stated | 23 | 9 | 1 | 1 | 9 | -34.8 [-56.5, -13.0] | down | 0.021 | 1.000 | 0.424 | 1.000 | 0.151 |
| `bedroom.size` | stated | 23 | 6 | 0 | 0 | 6 | -26.1 [-43.5, -8.7] | down | 0.031 | 1.000 | 0.494 | 1.000 | 0.190 |
| `demising` | stated | 23 | 8 | 1 | 1 | 8 | -30.4 [-52.2, -8.7] | down | 0.039 | 1.000 | 0.514 | 1.000 | 0.224 |
| `arch.area_order` | partly | 23 | 5 | 11 | 8 | 2 | +26.1 [0.0, 47.8] | holds 0 | 0.109 | 1.000 | 0.760 | 1.000 | 0.468 |
| `access.every_room` | partly | 23 | 23 | 19 | 0 | 4 | -17.4 [-34.8, -4.3] | down | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `arch.bathroom_facade` | not stated | 23 | 4 | 0 | 0 | 4 | -17.4 [-34.8, -4.3] | down | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `bedroom.facade` | stated | 23 | 4 | 0 | 0 | 4 | -17.4 [-34.8, -4.3] | down | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `bedroom.facade.reach` | stated | 23 | 4 | 0 | 0 | 4 | -17.4 [-34.8, -4.3] | down | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `kitchen.shape` | stated | 23 | 6 | 1 | 1 | 6 | -21.7 [-43.5, 0.0] | holds 0 | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `living.proportion` | stated | 23 | 4 | 0 | 0 | 4 | -17.4 [-34.8, -4.3] | down | 0.125 | 1.000 | 0.760 | 1.000 | 0.468 |
| `corridor.size` | not stated | 23 | 4 | 9 | 7 | 2 | +21.7 [0.0, 43.5] | holds 0 | 0.180 | 1.000 | 0.887 | 1.000 | 0.605 |
| `corridor.width` | not stated | 23 | 6 | 11 | 7 | 2 | +21.7 [0.0, 43.5] | holds 0 | 0.180 | 1.000 | 0.887 | 1.000 | 0.605 |
| `kitchen.bathroom` | partly | 23 | 7 | 2 | 2 | 7 | -21.7 [-43.5, 0.0] | holds 0 | 0.180 | 1.000 | 0.887 | 1.000 | 0.605 |
| `bathroom.second` | partly | 23 | 1 | 5 | 5 | 1 | +17.4 [0.0, 39.1] | holds 0 | 0.219 | 1.000 | 0.940 | 1.000 | 0.703 |
| `arch.kitchen_link` | not stated | 23 | 11 | 16 | 8 | 3 | +21.7 [-4.3, 47.8] | holds 0 | 0.227 | 1.000 | 0.940 | 1.000 | 0.703 |
| `kitchen.size` | partly | 23 | 5 | 10 | 8 | 3 | +21.7 [-4.3, 47.8] | holds 0 | 0.227 | 1.000 | 0.940 | 1.000 | 0.703 |
| `access.bedroom_to_wc` | partly | 23 | 4 | 1 | 0 | 3 | -13.0 [-30.4, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `corridor share` | stated | 23 | 3 | 0 | 0 | 3 | -13.0 [-26.1, 0.0] | holds 0 | 0.250 | 1.000 | 0.940 | 1.000 | 0.728 |
| `arch.bedroom_entry` | stated | 23 | 8 | 4 | 2 | 6 | -17.4 [-39.1, 4.3] | holds 0 | 0.289 | 1.000 | 0.993 | 1.000 | 0.806 |
| `dining.width` | not stated | 23 | 6 | 2 | 2 | 6 | -17.4 [-39.1, 4.3] | holds 0 | 0.289 | 1.000 | 0.993 | 1.000 | 0.806 |
| `bathroom.proportion` | not stated | 23 | 4 | 8 | 7 | 3 | +17.4 [-8.7, 43.5] | holds 0 | 0.344 | 1.000 | 1.000 | 1.000 | 0.929 |
| `corridor.ends` | stated | 23 | 5 | 2 | 1 | 4 | -13.0 [-30.4, 4.3] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `corridor.overwidth` | not stated | 23 | 2 | 5 | 4 | 1 | +13.0 [-4.3, 30.4] | holds 0 | 0.375 | 1.000 | 1.000 | 1.000 | 0.977 |
| `access.no_room_as_passage` | partly | 23 | 14 | 10 | 4 | 8 | -17.4 [-47.8, 13.0] | holds 0 | 0.388 | 1.000 | 1.000 | 1.000 | 0.977 |
| `arch.corridor_waste` | not stated | 23 | 9 | 13 | 8 | 4 | +17.4 [-13.0, 47.8] | holds 0 | 0.388 | 1.000 | 1.000 | 1.000 | 0.977 |
| `arch.corridor_boxy` | not stated | 23 | 7 | 11 | 9 | 5 | +17.4 [-13.0, 47.8] | holds 0 | 0.424 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.facade` | not stated | 23 | 7 | 10 | 5 | 2 | +13.0 [-8.7, 34.8] | holds 0 | 0.453 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_pinch` | partly | 23 | 0 | 2 | 2 | 0 | +8.7 [0.0, 21.7] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `escape length` | stated | 23 | 2 | 0 | 0 | 2 | -8.7 [-21.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `exit count` | stated | 23 | 2 | 0 | 0 | 2 | -8.7 [-21.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.angles` | stated | 23 | 2 | 0 | 0 | 2 | -8.7 [-21.7, 0.0] | holds 0 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_leg` | partly | 23 | 9 | 6 | 3 | 6 | -13.0 [-39.1, 13.0] | holds 0 | 0.508 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.width` | not stated | 23 | 5 | 8 | 6 | 3 | +13.0 [-13.0, 39.1] | holds 0 | 0.508 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.shape` | partly | 23 | 2 | 4 | 3 | 1 | +8.7 [-8.7, 26.1] | holds 0 | 0.625 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 23 | 7 | 5 | 2 | 4 | -8.7 [-30.4, 13.0] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.main` | partly | 23 | 17 | 19 | 4 | 2 | +8.7 [-8.7, 30.4] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit access` | stated | 23 | 4 | 2 | 2 | 4 | -8.7 [-30.4, 13.0] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_proportion` | partly | 23 | 8 | 6 | 3 | 5 | -8.7 [-30.4, 17.4] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 23 | 3 | 5 | 5 | 3 | +8.7 [-13.2, 30.4] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 23 | 8 | 6 | 3 | 5 | -8.7 [-30.5, 17.4] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 23 | 1 | 1 | 1 | 1 | +0.0 [-13.0, 13.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_end` | not stated | 23 | 11 | 11 | 5 | 5 | +0.0 [-26.1, 26.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_facade` | not stated | 23 | 16 | 15 | 4 | 5 | -4.3 [-30.4, 21.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_only` | not stated | 23 | 5 | 5 | 4 | 4 | +0.0 [-21.7, 26.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_private` | not stated | 23 | 4 | 5 | 5 | 4 | +4.3 [-21.7, 30.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 23 | 0 | 1 | 1 | 0 | +4.3 [0.0, 13.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 23 | 8 | 8 | 2 | 2 | +0.0 [-17.4, 17.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 23 | 0 | 1 | 1 | 0 | +4.3 [0.0, 13.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_fill` | not stated | 23 | 8 | 7 | 3 | 4 | -4.3 [-26.1, 17.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.narrow_piece` | not stated | 23 | 16 | 16 | 6 | 6 | +0.0 [-30.4, 30.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.storeroom` | not stated | 23 | 10 | 9 | 4 | 5 | -4.3 [-30.4, 21.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bathroom.shape` | not stated | 23 | 1 | 2 | 2 | 1 | +4.3 [-8.7, 17.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 23 | 19 | 18 | 3 | 4 | -4.3 [-26.1, 17.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 23 | 10 | 11 | 7 | 6 | +4.3 [-26.1, 34.8] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.width` | not stated | 23 | 8 | 9 | 6 | 5 | +4.3 [-26.1, 30.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `entrance door width` | stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade` | stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.size` | stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width` | not stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.width.built` | not stated | 23 | 8 | 8 | 4 | 4 | +0.0 [-26.1, 26.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.proportion` | not stated | 23 | 6 | 7 | 4 | 3 | +4.3 [-17.4, 26.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 23 | 10 | 9 | 6 | 7 | -4.3 [-34.8, 26.1] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.width` | not stated | 23 | 16 | 17 | 5 | 4 | +4.3 [-21.7, 30.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `tiling` | stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.outline` | not stated | 23 | 4 | 4 | 1 | 1 | +0.0 [-13.0, 13.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `unit.programme` | stated | 23 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `wall thickness` | stated | 23 | 1 | 0 | 0 | 1 | -4.3 [-13.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

## qwen, comparison (c): unstated one attempt to round 1 grader, block 1

| Rule | Mark | n | Fail unstated | Fail round 1 | b | c | Difference [95% CI] | Boot | p | Holm p | BH q | Holm p, pooled 711 | BH q, pooled 711 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `unit.programme` | stated | 28 | 20 | 0 | 0 | 20 | -71.4 [-85.8, -53.6] | down | 2e-06 | 0.00016 | 0.00016 | 0.001 | 0.00011 |
| `demising` | stated | 28 | 20 | 3 | 0 | 17 | -60.7 [-78.6, -39.3] | down | 1.5e-05 | 0.001 | 0.00059 | 0.010 | 0.00051 |
| `access.bedroom_to_wc` | partly | 28 | 17 | 3 | 0 | 14 | -50.0 [-67.9, -32.1] | down | 0.00012 | 0.009 | 0.003 | 0.083 | 0.003 |
| `arch.circulation` | stated | 28 | 19 | 3 | 1 | 17 | -57.1 [-78.6, -35.7] | down | 0.00015 | 0.011 | 0.003 | 0.098 | 0.003 |
| `bedroom.size` | stated | 28 | 13 | 0 | 0 | 13 | -46.4 [-64.3, -28.6] | down | 0.00024 | 0.018 | 0.003 | 0.164 | 0.004 |
| `unit access` | stated | 28 | 15 | 2 | 0 | 13 | -46.4 [-64.3, -28.6] | down | 0.00024 | 0.018 | 0.003 | 0.164 | 0.004 |
| `kitchen.width` | not stated | 28 | 2 | 12 | 10 | 0 | +35.7 [17.9, 53.6] | up | 0.002 | 0.143 | 0.022 | 1.000 | 0.021 |
| `arch.kitchen_proportion` | stated | 28 | 9 | 1 | 0 | 8 | -28.6 [-46.4, -14.3] | down | 0.008 | 0.562 | 0.077 | 1.000 | 0.070 |
| `bathroom.main` | partly | 28 | 15 | 24 | 10 | 1 | +32.1 [14.3, 50.0] | up | 0.012 | 0.832 | 0.093 | 1.000 | 0.100 |
| `unit.outline` | not stated | 28 | 14 | 5 | 1 | 10 | -32.1 [-53.6, -10.7] | down | 0.012 | 0.832 | 0.093 | 1.000 | 0.100 |
| `kitchen.size` | partly | 28 | 5 | 15 | 12 | 2 | +35.7 [10.7, 57.1] | up | 0.013 | 0.893 | 0.093 | 1.000 | 0.107 |
| `kitchen.shape` | stated | 28 | 8 | 1 | 0 | 7 | -25.0 [-42.9, -10.7] | down | 0.016 | 1.000 | 0.103 | 1.000 | 0.115 |
| `unit.sanitary_count` | stated | 28 | 9 | 1 | 1 | 9 | -28.6 [-46.4, -10.7] | down | 0.021 | 1.000 | 0.131 | 1.000 | 0.151 |
| `corridor share` | stated | 28 | 6 | 0 | 0 | 6 | -21.4 [-35.7, -7.1] | down | 0.031 | 1.000 | 0.176 | 1.000 | 0.190 |
| `kitchen.facade` | not stated | 28 | 6 | 15 | 12 | 3 | +32.1 [7.1, 57.1] | up | 0.035 | 1.000 | 0.185 | 1.000 | 0.210 |
| `living.width.built` | not stated | 28 | 4 | 11 | 8 | 1 | +25.0 [7.1, 42.9] | up | 0.039 | 1.000 | 0.193 | 1.000 | 0.224 |
| `arch.area_order` | partly | 28 | 5 | 13 | 11 | 3 | +28.6 [3.6, 50.0] | up | 0.057 | 1.000 | 0.247 | 1.000 | 0.306 |
| `arch.bathroom_facade` | not stated | 28 | 5 | 0 | 0 | 5 | -17.9 [-32.1, -7.1] | down | 0.062 | 1.000 | 0.247 | 1.000 | 0.306 |
| `bedroom.facade` | stated | 28 | 5 | 0 | 0 | 5 | -17.9 [-32.1, -3.6] | down | 0.062 | 1.000 | 0.247 | 1.000 | 0.306 |
| `bedroom.facade.reach` | stated | 28 | 5 | 0 | 0 | 5 | -17.9 [-32.1, -3.6] | down | 0.062 | 1.000 | 0.247 | 1.000 | 0.306 |
| `entrance door width` | stated | 28 | 4 | 0 | 0 | 4 | -14.3 [-28.6, -3.6] | down | 0.125 | 1.000 | 0.449 | 1.000 | 0.468 |
| `unit.angles` | stated | 28 | 4 | 0 | 0 | 4 | -14.3 [-28.6, -3.6] | down | 0.125 | 1.000 | 0.449 | 1.000 | 0.468 |
| `bathroom.second` | partly | 28 | 2 | 7 | 7 | 2 | +17.9 [-3.6, 39.3] | holds 0 | 0.180 | 1.000 | 0.581 | 1.000 | 0.605 |
| `storeroom.proportion` | not stated | 28 | 2 | 7 | 7 | 2 | +17.9 [0.0, 35.7] | holds 0 | 0.180 | 1.000 | 0.581 | 1.000 | 0.605 |
| `bathroom.shape` | not stated | 28 | 6 | 2 | 1 | 5 | -14.3 [-32.1, 0.0] | holds 0 | 0.219 | 1.000 | 0.581 | 1.000 | 0.703 |
| `corridor.overwidth` | not stated | 28 | 3 | 7 | 5 | 1 | +14.3 [0.0, 32.1] | holds 0 | 0.219 | 1.000 | 0.581 | 1.000 | 0.703 |
| `arch.corridor_end` | not stated | 28 | 8 | 13 | 8 | 3 | +17.9 [-3.6, 39.3] | holds 0 | 0.227 | 1.000 | 0.581 | 1.000 | 0.703 |
| `arch.living_pinch` | partly | 28 | 8 | 3 | 3 | 8 | -17.9 [-39.3, 3.6] | holds 0 | 0.227 | 1.000 | 0.581 | 1.000 | 0.703 |
| `arch.storeroom` | not stated | 28 | 4 | 9 | 8 | 3 | +17.9 [-3.6, 39.3] | holds 0 | 0.227 | 1.000 | 0.581 | 1.000 | 0.703 |
| `corridor.ends` | stated | 28 | 8 | 3 | 3 | 8 | -17.9 [-39.3, 3.6] | holds 0 | 0.227 | 1.000 | 0.581 | 1.000 | 0.703 |
| `arch.kitchen_link` | not stated | 28 | 14 | 20 | 12 | 6 | +21.4 [-7.1, 46.4] | holds 0 | 0.238 | 1.000 | 0.581 | 1.000 | 0.728 |
| `living.proportion` | stated | 28 | 3 | 0 | 0 | 3 | -10.7 [-21.4, 0.0] | holds 0 | 0.250 | 1.000 | 0.581 | 1.000 | 0.728 |
| `living.size` | stated | 28 | 3 | 0 | 0 | 3 | -10.7 [-21.4, 0.0] | holds 0 | 0.250 | 1.000 | 0.581 | 1.000 | 0.728 |
| `tiling` | stated | 28 | 3 | 0 | 0 | 3 | -10.7 [-21.4, 0.0] | holds 0 | 0.250 | 1.000 | 0.581 | 1.000 | 0.728 |
| `arch.bedroom_entry` | stated | 28 | 10 | 5 | 4 | 9 | -17.9 [-42.9, 7.1] | holds 0 | 0.267 | 1.000 | 0.602 | 1.000 | 0.765 |
| `arch.corridor_leg` | partly | 28 | 13 | 9 | 3 | 7 | -14.3 [-35.7, 7.1] | holds 0 | 0.344 | 1.000 | 0.734 | 1.000 | 0.929 |
| `corridor.size` | not stated | 28 | 7 | 11 | 7 | 3 | +14.3 [-7.1, 35.7] | holds 0 | 0.344 | 1.000 | 0.734 | 1.000 | 0.929 |
| `arch.corridor_facade` | not stated | 28 | 14 | 18 | 8 | 4 | +14.3 [-10.7, 39.3] | holds 0 | 0.388 | 1.000 | 0.806 | 1.000 | 0.977 |
| `corridor.width` | not stated | 28 | 10 | 14 | 9 | 5 | +14.3 [-10.7, 39.3] | holds 0 | 0.424 | 1.000 | 0.836 | 1.000 | 1.000 |
| `bedroom.proportion` | partly | 28 | 10 | 14 | 10 | 6 | +14.3 [-14.3, 42.9] | holds 0 | 0.454 | 1.000 | 0.836 | 1.000 | 1.000 |
| `arch.entrance_dining` | not stated | 28 | 0 | 2 | 2 | 0 | +7.1 [0.0, 17.9] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `arch.kitchen_dining` | not stated | 28 | 8 | 6 | 0 | 2 | -7.1 [-17.9, 0.0] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `escape length` | stated | 28 | 0 | 2 | 2 | 0 | +7.1 [0.0, 17.9] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `exit count` | stated | 28 | 0 | 2 | 2 | 0 | +7.1 [0.0, 17.9] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `living.facade` | stated | 28 | 2 | 0 | 0 | 2 | -7.1 [-17.9, 0.0] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `living.width` | not stated | 28 | 2 | 0 | 0 | 2 | -7.1 [-17.9, 0.0] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `wall thickness` | stated | 28 | 2 | 0 | 0 | 2 | -7.1 [-17.9, 0.0] | holds 0 | 0.500 | 1.000 | 0.836 | 1.000 | 1.000 |
| `arch.facade_niche` | not stated | 28 | 6 | 9 | 6 | 3 | +10.7 [-10.7, 32.1] | holds 0 | 0.508 | 1.000 | 0.836 | 1.000 | 1.000 |
| `bathroom.proportion` | not stated | 28 | 5 | 8 | 7 | 4 | +10.7 [-10.7, 32.1] | holds 0 | 0.549 | 1.000 | 0.885 | 1.000 | 1.000 |
| `arch.corridor_boxy` | not stated | 28 | 10 | 13 | 8 | 5 | +10.7 [-14.3, 35.7] | holds 0 | 0.581 | 1.000 | 0.900 | 1.000 | 1.000 |
| `arch.corridor_waste` | not stated | 28 | 14 | 17 | 8 | 5 | +10.7 [-14.3, 35.7] | holds 0 | 0.581 | 1.000 | 0.900 | 1.000 | 1.000 |
| `storeroom.width` | not stated | 28 | 16 | 19 | 9 | 6 | +10.7 [-14.3, 35.7] | holds 0 | 0.607 | 1.000 | 0.923 | 1.000 | 1.000 |
| `arch.dining_private` | not stated | 28 | 4 | 6 | 3 | 1 | +7.1 [-7.1, 21.4] | holds 0 | 0.625 | 1.000 | 0.932 | 1.000 | 1.000 |
| `corridor width` | stated | 28 | 4 | 2 | 2 | 4 | -7.1 [-25.0, 10.7] | holds 0 | 0.688 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_size` | not stated | 28 | 6 | 8 | 5 | 3 | +7.1 [-10.7, 28.6] | holds 0 | 0.727 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.narrow_piece` | not stated | 28 | 22 | 20 | 4 | 6 | -7.1 [-28.6, 14.3] | holds 0 | 0.754 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.first` | not stated | 28 | 20 | 22 | 7 | 5 | +7.1 [-17.9, 32.1] | holds 0 | 0.774 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.no_room_as_passage` | partly | 28 | 12 | 10 | 6 | 8 | -7.1 [-32.1, 17.9] | holds 0 | 0.791 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_fill` | not stated | 28 | 11 | 9 | 6 | 8 | -7.1 [-32.2, 17.9] | holds 0 | 0.791 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.width` | not stated | 28 | 8 | 10 | 8 | 6 | +7.1 [-17.9, 32.1] | holds 0 | 0.791 | 1.000 | 1.000 | 1.000 | 1.000 |
| `access.every_room` | partly | 28 | 24 | 23 | 3 | 4 | -3.6 [-21.4, 14.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.balcony_access` | not stated | 28 | 1 | 1 | 1 | 1 | +0.0 [-10.7, 10.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.corridor_unneeded` | not stated | 28 | 0 | 1 | 1 | 0 | +3.6 [0.0, 10.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.dining_only` | not stated | 28 | 5 | 6 | 2 | 1 | +3.6 [-7.1, 14.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.island` | not stated | 28 | 0 | 1 | 1 | 0 | +3.6 [0.0, 10.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.kitchen_over_living` | stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_access` | not stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.living_proportion` | partly | 28 | 11 | 10 | 7 | 8 | -3.6 [-28.6, 21.4] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_dining` | not stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_kitchen` | not stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `arch.one_living` | not stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `bedroom.shape` | partly | 28 | 9 | 9 | 6 | 6 | +0.0 [-25.0, 25.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `dining.width` | not stated | 28 | 3 | 3 | 2 | 2 | +0.0 [-14.3, 14.3] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `geometry admission` | stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `kitchen.bathroom` | partly | 28 | 3 | 2 | 2 | 3 | -3.6 [-21.4, 10.7] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.facade.reach` | stated | 28 | 1 | 0 | 0 | 1 | -3.6 [-10.7, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `living.shape` | partly | 28 | 7 | 6 | 4 | 5 | -3.6 [-25.0, 17.9] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `room door width` | stated | 28 | 0 | 0 | 0 | 0 | +0.0 [0.0, 0.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| `storeroom.size` | partly | 28 | 9 | 10 | 5 | 4 | +3.6 [-17.9, 25.0] | holds 0 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
