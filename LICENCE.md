# Licence

The data of this set is released under the Creative Commons Attribution 4.0 International
licence (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/):

- the run table `runs.jsonl`, the answers, the grades and the grader calls under `runs/`, and the
  grades of the built plans under `built/`;
- the files the agents wrote, under `runs/<batch>/<vendor>/<run>/work/`;
- the prompt templates and the rendered prompts under `prompts/`, and the rules under `rules/`;
- the results table `RESULTS.md`;
- the instances under `instances/`, which are derived from the Modified Swiss Dwellings dataset
  and redistributed under its own licence, CC BY 4.0, with the attribution that `ATTRIBUTION.md`
  gives;
- the built plans in the answer format, under `instances/answers/`, which are data derived from the
  same dataset and carry the same licence.

The files the agents wrote are machine-generated output of three products (Claude Code, Codex CLI
and Qwen Code, as the README names them), each run under its vendor's terms, which give the user
the rights in the output.

Everything under `code/` is released under the MIT licence (`code/LICENSE`): the grader at freeze 18
with its clause file, the harness, the number scripts and the records those scripts read. The prompt
templates and the clause file are in both places, under the licence of the folder each copy is in.

To cite the set, credit the authors of the benchmark and, for the instances, the authors of MSD.
