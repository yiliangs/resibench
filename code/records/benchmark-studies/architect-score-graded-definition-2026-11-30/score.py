"""Score the per-unit rows of measure.py with the graded architects' unit score of 2026-11-30.

Every band, step, point and constant comes from bands.json beside this file; the code holds none.

    python score.py rows.jsonl [more rows ...] --out units.jsonl [--plans plans.jsonl]
        per-unit scores with every cut (family, kind, value, step, points, share, takes), per-plan scores,
        and a summary line (units, disqualified share, share at 7 or more, mean)
    python score.py test rated-rows.jsonl --ratings rated-units.jsonl [--built built-rows.jsonl]
        the comparison with the first author's ratings (original and revised), the bias by column, the units 3 or more
        off, the count of units per cut kind and step, and the largest difference from the scores stored in
        the ratings file
    python score.py --tables
        the bands of bands.json as Markdown tables
"""
from __future__ import annotations

import sys

sys.dont_write_bytecode = True

import argparse  # noqa: E402
import json  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from pathlib import Path  # noqa: E402

HERE = Path(__file__).resolve().parent


def load_bands(path=None):
    return json.loads(Path(path or HERE / "bands.json").read_text(encoding="utf-8"))


class Ladder:
    def __init__(self, B):
        self.B = B
        self.steps = [s["step"] for s in B["ladder"]["steps"]]
        self.rank = {s: i for i, s in enumerate(self.steps)}
        self.points = {s["step"]: s["points"] for s in B["ladder"]["steps"]}
        self.eps = B["readings"]["tolerance"]

    def worse(self, a, b):
        return a if self.rank[a] >= self.rank[b] else b

    def milder(self, st, n):
        return self.steps[max(0, self.rank[st] - n)]

    def read(self, x, spec):
        """The step of value x under one band specification (readings in bands.json)."""
        e = self.eps
        if spec["reading"] == "at_least":
            for b, st in spec["bands"]:
                if x >= b - e:
                    return st
            return spec["otherwise"]
        if spec["reading"] == "up_to":
            bd, st = spec["bounds"], spec["steps"]
            if x <= bd[0] + e:
                return "none"
            for b, s in zip(bd[1:-1], st[:-1]):
                if x <= b + e:
                    return s
            return st[-2] if x < bd[-1] - e else st[-1]
        if spec["reading"] == "under":
            for b, st in spec["bands"]:
                if x < b:
                    return st
            return "none"
        raise ValueError(spec["reading"])


def get(row, path):
    x = row
    for k in path.split("."):
        x = (x or {}).get(k)
    return x


# ------------------------------------------------------------------ one unit

def shape_cuts(row, L, B, add):
    S = B["shape"]
    rcs = []
    for room, s in (row.get("rooms") or {}).items():
        t = s.get("type")
        if t not in S["rooms"] or "error" in s:
            continue
        rec = {"room": room, "type": t}
        d = None if s.get("inscribed_share") is None else round(1 - s["inscribed_share"], 3)
        rec["d"] = d
        st = L.read(d, S["rooms"][t]) if d is not None else "none"
        if t == "living":
            f = s.get("fill_mrr")
            if f is not None:
                st = L.worse(st, L.read(f, S["living_fill"]))
            if s.get("living_pinch_break"):
                st = L.worse(st, S["living_pinch"]["step"])
        arm = s.get("arm") or {}
        pr = S["passage_relief"]
        if (arm.get("ports", 0) >= pr["min_ports"] and (arm.get("disc_w") or 0) >= pr["min_width_m"] - L.eps
                and (arm.get("share") or 1) <= pr["max_share"] + L.eps and st != "none"):
            st = L.milder(st, pr["steps_milder"])
            rec["relief"] = True
        rec["driver"] = "shape"
        nw = (row.get("narrow") or {}).get(room)
        if nw is not None and nw.get("break"):
            fl = L.worse(S["narrow_floor"]["step"], L.read(nw.get("width") or 0.0, B["narrow_width"]))
            rec["narrow_width"] = nw.get("width")
            if L.rank[st] < L.rank[fl]:
                rec["driver"] = "narrow"
            st = L.worse(st, fl)
        rec["step"] = st
        rcs.append(rec)
    hit = [rc for rc in rcs if rc["step"] != "none"]
    if hit:
        w = max(hit, key=lambda rc: (L.rank[rc["step"]], rc["d"] or 0))
        add("shape", w["type"] + ("_narrow" if w["driver"] == "narrow" else ""),
            w["narrow_width"] if w["driver"] == "narrow" else w["d"], w["step"], room=w["room"])
        fr = S["further_rooms"]
        more = [rc["room"] for rc in hit if rc is not w and L.rank[rc["step"]] >= L.rank[fr["min_step"]]]
        if more:
            add("shape", "further_rooms", more, "extra", pts=min(fr["max_points"], fr["points_each"] * len(more)))
    return rcs


def narrow_cut(row, L, B, add):
    no = B["narrow_other_rooms"]
    nw = [(room, x) for room, x in (row.get("narrow") or {}).items()
          if room.split(" ")[0] in no["types"] and x.get("break")]
    if nw:
        room, x = min(nw, key=lambda rx: rx[1].get("width") or 0)
        add("narrow", room.split(" ")[0], x.get("width"), L.read(x.get("width") or 0.0, B["narrow_width"]), room=room)


def through_step(C, th, to):
    for r in C["through"]:
        if r["through"] == th and (r["reached"] == "*" or to in r["reached"]):
            return r["step"]
    return C["through_other_types"]["step"]


def access_cuts(row, L, B, add):
    C = B["connectivity"]
    A = row.get("access") or {}
    fails = set(row.get("fails") or [])
    s3, seen = [], set()
    for t in A.get("triples", []):
        k = (t["through"], t["to"])
        if k in seen:
            continue
        seen.add(k)
        st = through_step(C, *k)
        if st != "none":
            s3.append(("through_" + "_".join(k), f"{t['from']}-{t['through']}-{t['to']}", st))
    for b in A.get("balconies", []):     # a balcony joined to one room only is reached only through it
        if len(b["from"]) == 1:
            k = (b["from"][0], "balcony")
            if k not in seen:
                seen.add(k)
                st = through_step(C, *k)
                if st != "none":
                    s3.append(("through_" + "_".join(k), f"?-{k[0]}-balcony", st))
    est = C["entry"]["rules"].get(A.get("entry"), "none")
    if est != "none":
        s3.append(("entry_" + A["entry"], A["entry"], est))
    for s in C["statements"]:
        if s["statement"] in fails:
            s3.append((s["statement"], "fails", s["step"]))
    death = any(x[2] == "death" for x in s3)
    P = C["pairs"]
    for p in A.get("pairs", []):
        if p.get("joined") is not None:
            continue
        via = p.get("via")
        txt = " | ".join(via) if via else "no path"
        if p["pair"] == "kitchen-dining" and not (death and P["kitchen-dining"]["unless_death_in_family"]):
            s3.append(("pair_kitchen_dining", txt, P["kitchen-dining"]["not_joined"]))
        elif p["pair"] == "dining-living":
            if via and any(all(x == "corridor" for x in v.split("-")) for v in via):
                s3.append(("pair_dining_living_corridor", txt, P["dining-living"]["via_corridor_only"]))
            elif via and any("kitchen" in v.split("-") for v in via):
                s3.append(("pair_dining_living_kitchen", txt, P["dining-living"]["via_kitchen"]))
        elif p["pair"] == "kitchen-living" and not via:
            s3.append(("pair_kitchen_living_no_path", txt, P["kitchen-living"]["no_path"]))
    fb = C["fallback"]
    if fb["statement"] in fails and not any(L.rank[x[2]] >= L.rank["solid"] for x in s3):
        s3.append((fb["statement"] + "_fallback", "fails", fb["step"]))
    for kind, val, st in s3:
        if st != "none":
            add("connectivity", kind, val, st)


def quantity_cuts(row, L, B, add):
    for q in B["quantities"]:
        val, step = {}, "none"
        for p in q["parts"]:
            x = get(row, p["source"])
            if isinstance(x, dict):
                xs = [v for v in x.values() if v is not None]
                x = max(xs) if xs else None
            val[p["label"]] = x
            if x is not None:
                step = L.worse(step, L.read(x, p))
        add(q["family"], q["kind"], val if len(val) > 1 else next(iter(val.values())), step)
    for y in B["yes_no"]:
        x = get(row, y["source"])
        if x is not None and x is not False and (x is True or x >= y.get("min", 1)):
            add(y["family"], y["kind"], x, y["step"])
    fails = set(row.get("fails") or [])
    for f in B["flat"]:
        if f["statement"] in fails:
            add("flat", f["statement"], "fails", f["step"])


def score_unit(row, B, L=None):
    L = L or Ladder(B)
    cuts = []

    def add(family, kind, value, step, room=None, pts=None):
        if step == "none":
            return
        c = {"family": family, "kind": kind, "value": value, "step": step,
             "points": L.points[step] if pts is None else pts}
        if room:
            c["room"] = room
        cuts.append(c)
    rcs = shape_cuts(row, L, B, add)
    narrow_cut(row, L, B, add)
    access_cuts(row, L, B, add)
    quantity_cuts(row, L, B, add)
    Lad = B["ladder"]
    K, lo, hi = Lad["constant"]["value"], Lad["floor"]["value"], Lad["top"]["value"]
    dq = any(c["step"] == "death" for c in cuts)
    left = hi - lo
    for c in sorted(cuts, key=lambda c: -(c["points"] if c["step"] != "death" else -1)):
        p = c["points"] if c["step"] != "death" else 0
        c["share"] = round(p / K, 4)
        c["takes"] = round(left * p / K, 4)
        left -= left * p / K
    raw = lo + left
    sc = min(raw, Lad["death_cap"]["value"]) if dq else raw
    return {"score": round(sc, 4), "score_uncapped": round(raw, 4), "disqualified": dq,
            "cuts": cuts, "room_cuts": rcs}


# ------------------------------------------------------------------ files

def read_rows(paths):
    out = []
    for p in paths:
        out += [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]
    return out


def key(r):
    return (r["floor"], r["agent"], r["column"], r["unit_index"])


def score_rows(rows, B):
    L = Ladder(B)
    out = []
    for r in rows:
        base = {k: r.get(k) for k in ("column", "agent", "floor", "unit_index")}
        if "error" in r or r.get("unit_index") is None:
            out.append({**base, "error": r.get("error", "no unit")})
            continue
        out.append({**base, **score_unit(r, B, L)})
    return out


def plans_of(S):
    P = defaultdict(list)
    for s in S:
        if "error" not in s:
            P[(s["column"], s["agent"], s["floor"])].append(s)
    return [{"column": c, "agent": a, "floor": f, "units": len(v),
             "score": round(sum(x["score"] for x in v) / len(v), 4), "lowest": min(x["score"] for x in v),
             "disqualified": any(x["disqualified"] for x in v)} for (c, a, f), v in P.items()]


def summary(S):
    ok = [s for s in S if "error" not in s]
    n = len(ok)
    return (f"units {n}, errors {len(S) - n}, disqualified {sum(s['disqualified'] for s in ok) / n:.3f}, "
            f"score >= 7 {sum(s['score'] >= 7 for s in ok) / n:.3f}, mean {sum(s['score'] for s in ok) / n:.2f}")


# ------------------------------------------------------------------ test against the ratings

def figures(y, s, cols):
    import numpy as np
    from scipy.stats import pearsonr, spearmanr
    y, s = np.asarray(y, float), np.asarray(s, float)
    e = s - y
    hs, hy = s >= 7, y >= 7
    f = {"spearman": spearmanr(s, y).statistic, "pearson": pearsonr(s, y).statistic, "mae": np.abs(e).mean(),
         "signed": e.mean(), "agree7": (hs == hy).mean(),
         "2x2": (int((hs & hy).sum()), int((hs & ~hy).sum()), int((~hs & hy).sum()), int((~hs & ~hy).sum())),
         "within1": int((np.abs(e) <= 1).sum()), "within2": int((np.abs(e) <= 2).sum()),
         "off3": (int((e >= 3).sum()), int((e <= -3).sum()))}
    f["bias"] = {c: (int((np.array(cols) == c).sum()), float(e[np.array(cols) == c].mean()))
                 for c in ("built", "without", "with", "new")}
    return f


def kind_counts(S):
    return Counter(k for s in S if "error" not in s for k in {(c["family"], c["kind"], c["step"]) for c in s["cuts"]})


def test(rated_rows, ratings_path, built_rows, B):
    R = {key(x): x for x in read_rows([ratings_path])}
    S = {key(s): s for s in score_rows(rated_rows, B) if "error" not in s}
    ks = [k for k in R if k in S]
    print(f"rated units {len(R)}, scored {len(ks)}, missing {sorted(set(R) - set(S))}")
    diff = [(abs(S[k]["score"] - R[k]["score"]), k) for k in ks if R[k].get("score") is not None]
    if diff:
        print(f"largest difference from the stored score: {max(diff)[0]:.4f} at {max(diff)[1]}; "
              f"units over 0.01: {sum(d > 0.01 for d, _ in diff)}")
    cols = [R[k]["column"] for k in ks]
    s = [S[k]["score"] for k in ks]
    dq = [S[k]["disqualified"] for k in ks]
    print("")
    print("ratings | Spearman | Pearson | MAE | signed | agreement at 7 | 2 by 2 | within 1 | within 2 | 3 or more off "
          "(high/low) | disqualified (rated under 7 / 7 or more)")
    print("---|---|---|---|---|---|---|---|---|---|---")
    figs = {}
    for lab, fld in (("original", "rating"), ("four revised", "rating_revised")):
        y = [R[k][fld] if R[k].get(fld) is not None else R[k]["rating"] for k in ks]
        f = figs[lab] = figures(y, s, cols)
        t = f["2x2"]
        d0 = sum(1 for a, b in zip(dq, y) if a and b < 7)
        d1 = sum(1 for a, b in zip(dq, y) if a and b >= 7)
        print(f"{lab} | {f['spearman']:.3f} | {f['pearson']:.3f} | {f['mae']:.2f} | {f['signed']:+.2f} | "
              f"{f['agree7']:.3f} | {t[0]}, {t[1]}, {t[2]}, {t[3]} | {f['within1']} | {f['within2']} | "
              f"{sum(f['off3'])} ({f['off3'][0]}/{f['off3'][1]}) | {d0} / {d1}")
    print("")
    print("column | units | signed, original | signed, four revised")
    print("---|---|---|---")
    for c in ("built", "without", "with", "new"):
        print(f"{c} | {figs['original']['bias'][c][0]} | {figs['original']['bias'][c][1]:+.2f} | "
              f"{figs['four revised']['bias'][c][1]:+.2f}")
    print("")
    print("Units 3 or more off (score minus rating, original and four revised):")
    for k in ks:
        r, x = R[k], S[k]
        yr = r.get("rating_revised") if r.get("rating_revised") is not None else r["rating"]
        if abs(x["score"] - r["rating"]) >= 3 or abs(x["score"] - yr) >= 3:
            cl = ", ".join(f"{c['kind']} {c['step']} {c['takes']:.2f}" for c in x["cuts"]) or "none"
            print(f"- {k[0]} {k[1]} {k[2]} unit {k[3]}: rating {r['rating']}, revised {yr}, score {x['score']:.2f}; "
                  f"cuts: {cl}")
    rk = defaultdict(list)
    for k in ks:
        for kk in {(c["family"], c["kind"], c["step"]) for c in S[k]["cuts"]}:
            rk[kk].append(R[k]["rating"])
    bk, BS = Counter(), []
    if built_rows:
        BS = score_rows(built_rows, B)
        bk = kind_counts(BS)
        print("")
        print("Built units: " + summary(BS))
    print("")
    print("family | kind | step | rated units | their ratings | built units")
    print("---|---|---|---|---|---")
    order = {s: i for i, s in enumerate(Ladder(B).steps + ["extra"])}
    for kk in sorted(set(rk) | set(bk), key=lambda k: (k[0], k[1], order[k[2]])):
        print(f"{kk[0]} | {kk[1]} | {kk[2]} | {len(rk.get(kk, []))} | "
              f"{', '.join(str(v) for v in sorted(rk.get(kk, []))) or '-'} | {bk.get(kk, 0)}")


# ------------------------------------------------------------------ the bands as tables

def fmt(b):
    """A bound with at least two decimals (0.10, 0.025, 1.40)."""
    s = f"{b:.3f}".rstrip("0")
    return s + "0" * max(0, 2 - len(s.split(".")[1]))


def band_cells(spec, steps):
    """Text of each step's range for one band specification."""
    cell = {s: "never" for s in steps}
    if spec["reading"] == "at_least":
        bs = spec["bands"]
        for i, (b, st) in enumerate(bs):
            cell[st] = f"{fmt(b)} or more" if i == 0 else f"{fmt(b)} to {fmt(bs[i - 1][0])}"
        cell[spec["otherwise"]] = f"under {fmt(bs[-1][0])}"
    elif spec["reading"] == "up_to":
        bd, st = spec["bounds"], spec["steps"]
        cell["none"] = f"up to {fmt(bd[0])}"
        for i, s in enumerate(st):
            cell[s] = f"{fmt(bd[i])} or more" if i == len(st) - 1 else f"{fmt(bd[i])} to {fmt(bd[i + 1])}"
    return cell


def tables(B):
    L = Ladder(B)
    steps = L.steps
    out = []
    Lad = B["ladder"]
    out += ["Ladder", "", "step | points | basis", "---|---|---"]
    for s in Lad["steps"]:
        out.append(f"{s['step']} | {'disqualifies' if s.get('disqualifies') else s['points']} | {s['basis']}")
    out += ["", "constant | value | basis", "---|---|---"]
    for k in ("constant", "floor", "top", "death_cap"):
        out.append(f"{k.replace('_', ' ')} | {Lad[k]['value']} | {Lad[k]['basis']}")
    out.append(f"formula | {Lad['formula']['text']} | {Lad['formula']['basis']}")
    out.append(f"plan | {Lad['plan']['text']} | {Lad['plan']['basis']}")
    hdr = "| " + " | ".join(steps) + " | basis"
    sep = "---|" * (len(steps) + 1) + "---"
    S = B["shape"]
    out += ["", f"Shape of a main room ({S['quantity']})", "", "room " + hdr, sep]
    for t, spec in S["rooms"].items():
        c = band_cells(spec, steps)
        out.append(f"{t} | " + " | ".join(c[s] for s in steps) + f" | {spec['basis']}")
    out += ["", "Shape modifiers", "", "rule | setting | basis", "---|---|---"]
    out.append(f"living fill | {'; '.join(f'under {fmt(b)}: at least {st}' for b, st in S['living_fill']['bands'])} | "
               f"{S['living_fill']['basis']}")
    out.append(f"living pinch | at least {S['living_pinch']['step']} | {S['living_pinch']['basis']}")
    pr = S["passage_relief"]
    out.append(f"passage relief | arm with {pr['min_ports']} or more doors or openings, {fmt(pr['min_width_m'])} m or wider, "
               f"{fmt(pr['max_share'])} of the room or less: {pr['steps_milder']} step milder | {pr['basis']}")
    out.append(f"narrow piece in a main room | at least {S['narrow_floor']['step']}, or the narrow-width step if worse | "
               f"{S['narrow_floor']['basis']}")
    fr = S["further_rooms"]
    out.append(f"further main rooms | {fr['points_each']} point for each further main room at {fr['min_step']} or worse, "
               f"at most {fr['max_points']} | {fr['basis']}")
    nw = B["narrow_width"]
    out += ["", f"Narrow width ({nw['quantity']}; main rooms through the shape cut, {', '.join(B['narrow_other_rooms']['types'])} "
            f"once per unit)", "", "quantity " + hdr, sep]
    c = band_cells(nw, steps)
    out.append("narrowest width, m | " + " | ".join(c[s] for s in steps) + f" | {nw['basis']}")
    C = B["connectivity"]
    out += ["", "Connectivity: a room reached only through another", "", "through room | room reached | step | basis",
            "---|---|---|---"]
    for r in C["through"]:
        out.append(f"{r['through']} | {'anything else' if r['reached'] == '*' else ', '.join(r['reached'])} | "
                   f"{r['step']} | {r['basis']}")
    out.append(f"any other type | anything | {C['through_other_types']['step']} | {C['through_other_types']['basis']}")
    out += ["", "Connectivity: entry room, pairs, statements", "", "rule | step | basis", "---|---|---"]
    out.append("entry room: " + ", ".join(f"{k} {v}" for k, v in C["entry"]["rules"].items()) + f" | by room | {C['entry']['basis']}")
    P = C["pairs"]
    out.append(f"kitchen and dining not joined directly (unless a death cut of the family applies) | "
               f"{P['kitchen-dining']['not_joined']} | {P['kitchen-dining']['basis']}")
    out.append(f"dining and living not joined directly: through corridors only / through the kitchen | "
               f"{P['dining-living']['via_corridor_only']} / {P['dining-living']['via_kitchen']} | {P['dining-living']['basis']}")
    out.append(f"kitchen and living with no path | {P['kitchen-living']['no_path']} | {P['kitchen-living']['basis']}")
    for s in C["statements"]:
        out.append(f"{s['statement']} fails on the unit | {s['step']} | {s['basis']}")
    out.append(f"{C['fallback']['statement']} fails and {C['fallback']['when'].split(' and ', 1)[1]} | "
               f"{C['fallback']['step']} | {C['fallback']['basis']}")
    out += ["", "Sizes and proportions (one cut per kind; a kind with two readings takes the worse)", "",
            "kind | quantity " + hdr, "---|" + sep]
    for q in B["quantities"]:
        for p in q["parts"]:
            c = band_cells(p, steps)
            out.append(f"{q['kind']} | {p['label']} | " + " | ".join(c[s] for s in steps) + f" | {p['basis']}")
    out += ["", "Yes or no cuts", "", "kind | when | step | basis", "---|---|---|---"]
    for y in B["yes_no"]:
        out.append(f"{y['kind']} | {y['text']} | {y['step']} | {y['basis']}")
    out += ["", "Flat cuts (the statement fails on the unit)", "", "statement | step | basis", "---|---|---"]
    for f in B["flat"]:
        out.append(f"{f['statement']} | {f['step']} | {f['basis']}")
    out += ["", f"Statements with no cost of their own ({B['no_cost_basis']})", "", "statement | read by", "---|---"]
    for n in B["no_cost"]:
        out.append(f"{n['statement']} | {n['read_by']}")
    out += ["", f"Placement: {B['placement']['text']} ({B['placement']['basis']})."]
    # a line that is not a table row and stands before a blank line is a table title
    return "\n".join(f"**{x}**" if x and "|" not in x and i + 1 < len(out) and out[i + 1] == "" else x
                     for i, x in enumerate(out))


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        ap = argparse.ArgumentParser()
        ap.add_argument("cmd")
        ap.add_argument("rows", nargs="+")
        ap.add_argument("--ratings", required=True)
        ap.add_argument("--built", nargs="*")
        ap.add_argument("--bands")
        a = ap.parse_args()
        B = load_bands(a.bands)
        test(read_rows(a.rows), a.ratings, read_rows(a.built) if a.built else None, B)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("rows", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--plans")
    ap.add_argument("--bands")
    ap.add_argument("--tables", action="store_true")
    a = ap.parse_args()
    B = load_bands(a.bands)
    if a.tables:
        print(tables(B))
        return
    S = score_rows(read_rows(a.rows), B)
    if a.out:
        with Path(a.out).open("w", encoding="utf-8") as fh:
            for s in S:
                fh.write(json.dumps(s) + "\n")
    if a.plans:
        with Path(a.plans).open("w", encoding="utf-8") as fh:
            for p in plans_of(S):
                fh.write(json.dumps(p) + "\n")
    print(summary(S))


if __name__ == "__main__":
    main()
