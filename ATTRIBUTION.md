# Attribution

## The Modified Swiss Dwellings floors

The instances under `instances/` are derived from version 2 of the Modified Swiss Dwellings
(MSD) dataset, which is licensed under the Creative Commons Attribution 4.0 International
licence (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). They are redistributed here
under the same licence.

Source: Casper van Engelenburg, Fatemeh Mostafavi, Emanuel Kuhn, Yuntae Jeon, Michael Franzen,
Matthias Standfest, Jan van Gemert and Seyran Khademi. "MSD: A Benchmark Dataset for Floor Plan
Generation of Building Complexes." European Conference on Computer Vision (ECCV), 2024.
doi:10.1007/978-3-031-73636-0_4. Dataset (4TU.ResearchData): https://data.4tu.nl/datasets/e1d89cb5-6872-48fc-be63-aadd687ee6f9

Changes made: each instance restates what one MSD floor gives a designer (its outline, its
cores and its unit programme) in the benchmark's instance schema; the floor's own layout is not
included. The answers, grades and agent files under `runs/`, and the grades under `built/`, were
made from these instances.

The built plans in the answer format, under `instances/answers/`, are data derived from the same
MSD floors and are under the same licence.

The CC BY 4.0 licence applies to the instances and to those built plans. The rest of the data of
this set is under the same licence and everything under `code/` is under the MIT licence, as
`LICENCE.md` states.
