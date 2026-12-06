"""The random test set of the wall format: 10 instances drawn from the paper set's stored Opus
one-attempt (zs) runs, the development instances excluded. Reads only the instance ids of the
stored results, never their verdicts or tokens. Fixed seed; the draw is never repeated with
another seed. A second draw (seed 20261113) takes 10 of the instances with 8 units or more,
less the development instances and the first draw, or all of them when fewer than 10.

  python -E benchmark/walls/draw.py   (prints both draws: the first, and the large-floor draw)
"""
import gzip
import json
import random
from pathlib import Path

V1 = Path(__file__).resolve().parent.parent
SEED = 20261112
DEV = {"9372_given", "1313_given", "8032_given", "5181_free", "119_free"}


def pool():
    with gzip.open(V1.parent / "records" / "frontier-v1" / "full" / "results.jsonl.gz", "rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    ids = {f"{r['floor_id']}_{r['condition']}" for r in rows if r["model"] == "opus" and r["mode"] == "zs"}
    return ids


def instance(key):
    return json.loads((V1 / "instances" / f"{key}.json").read_text(encoding="utf-8"))


def draw():
    ids = pool()
    assert len(ids) == 150, len(ids)
    return random.Random(SEED).sample(sorted(ids - DEV), 10)


SEED_LARGE = 20261113
MIN_UNITS = 8


def large_pool():
    """Instances with a stored Opus zs run and MIN_UNITS units or more (read from the instance
    data), less the development instances and the first draw."""
    return {k for k in pool() - DEV - set(draw()) if instance(k)["units"] >= MIN_UNITS}


def draw_large():
    p = sorted(large_pool())
    return p if len(p) < 10 else random.Random(SEED_LARGE).sample(p, 10)


if __name__ == "__main__":
    for title, keys in (("first draw (seed 20261112)", draw()),
                        (f"large draw (seed 20261113, pool {len(large_pool())})", draw_large())):
        print(title)
        for key in keys:
            inst = instance(key)
            print(f"  {key}: units {inst['units']}, plate {inst['plate_area']:.1f} m2, "
                  f"structural walls {len(inst['structural_walls'])}, condition {inst['condition']}")
