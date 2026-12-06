"""Escape-route probe on MSD v2 floors (VKF Brandschutzrichtlinie 16-15).

Part A grades the escape-route length of every unit on ten test floors on a
raster geodesic. Part B tabulates how floors without a STAIRCASE area relate
to their building, to a direct exit, and to a corridor.

  python -E -P benchmark/egress/egress_probe.py --part-a [--cell 0.1]
  python -E -P benchmark/egress/egress_probe.py --part-b

Run from the repository root. Outputs go to benchmark/egress/out/ and the
Part A figures to benchmark/egress/figures/.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSV_PATH = Path("data/msd/v2/mds_V2_5.372k.csv")
SPLIT_PATH = Path("data/msd/v2/split_listing.txt")
OUT = HERE / "out"
FIG = HERE / "figures"

COLUMNS = ["floor_id", "building_id", "unit_id", "unit_usage", "entity_type",
           "entity_subtype", "roomtype", "geom", "elevation"]
NON_ROOM = {"SHAFT", "COLUMN", "VOID"}
CORE_SUBTYPES = {"CORRIDOR", "CORRIDORS_AND_HALLS", "STAIRCASE", "ELEVATOR"}
CORE_ROOMTYPES = {"Corridor", "Stairs"}
CORRIDOR_SUBTYPES = {"CORRIDOR", "CORRIDORS_AND_HALLS"}
DOOR_BUF = 0.02      # m, door polygons are buffered by this to join rooms
TOUCH_BUF = 0.05     # m, entrance-door-to-unit and door-to-zone tests (as msd-floor)
SAMPLE = 0.25        # m, sample grid for the farthest point
LIMIT_ONE = 35.0     # m, one vertical escape route
LIMIT_TWO = 50.0     # m, two or more
EXIT_BUF = 0.1       # m, Part B exterior-ring buffer
WORKERS = 4  # no clause: worker pool size, not a rule (agent judgment: it changes run time, not a result)


# ---------------------------------------------------------------- loading

def load(limit_floors=None):
    import pandas as pd
    df = pd.read_csv(CSV_PATH, usecols=COLUMNS,
                     dtype={"unit_usage": "string", "entity_type": "string",
                            "entity_subtype": "string", "roomtype": "string",
                            "geom": "string"})
    df["floor_id"] = df["floor_id"].astype(int)
    floors = {}
    meta = {}
    for fid, g in df.groupby("floor_id", sort=True):
        if limit_floors is not None and int(fid) not in limit_floors:
            continue
        rows = list(zip(
            [_uid(u) for u in g["unit_id"].tolist()],
            g["unit_usage"].fillna("").tolist(),
            g["entity_type"].fillna("").tolist(),
            g["entity_subtype"].fillna("").tolist(),
            g["roomtype"].fillna("").tolist(),
            g["geom"].fillna("").tolist(),
        ))
        floors[int(fid)] = rows
        a = g[g["entity_type"] == "area"]
        meta[int(fid)] = {"building_id": int(g["building_id"].iloc[0]),
                          "elevation": float(a["elevation"].min()) if len(a) else float("nan")}
    return floors, meta


def load_split():
    split = {}
    for line in SPLIT_PATH.read_text().splitlines():
        line = line.strip()
        if line:
            split[int(line.rsplit("/", 1)[1].split(".")[0])] = (
                "test" if "/test/" in line else "train")
    return split


def _uid(u):
    if u is None:
        return None
    try:
        if u != u:
            return None
    except TypeError:
        pass
    return int(u)


# ---------------------------------------------------------------- floor parse

def parse_floor(rows):
    """Geometry and roles of one floor, shared by both parts."""
    import shapely
    geoms = shapely.from_wkt([r[5] for r in rows], on_invalid="ignore")
    out = {"rooms": {}, "public": [], "doors": [], "edoors": [], "seps": [],
           "areas": []}
    for i, (u, usage, et, st, rt, _) in enumerate(rows):
        g = geoms[i]
        if g is None or g.is_empty:
            continue
        if not g.is_valid:
            g = g.buffer(0)
        if et == "area":
            out["areas"].append(g)
            if usage == "RESIDENTIAL" and u is not None and st not in NON_ROOM:
                out["rooms"].setdefault(u, []).append((st, rt, g))
            elif usage == "PUBLIC":
                out["public"].append((st, rt, g))
            elif usage == "RESIDENTIAL" and u is not None:
                out["rooms"].setdefault(u, [])
        elif et == "separator":
            out["seps"].append(g)
        elif et == "opening" and st == "DOOR":
            out["doors"].append(g)
        elif et == "opening" and st == "ENTRANCE_DOOR":
            out["edoors"].append(g)
    # deduplicate entrance doors by geometry (normalized, 1 mm), as msd-floor (a')
    seen, ded = set(), []
    for g in out["edoors"]:
        k = shapely.set_precision(g, 0.001).normalize().wkt
        if k not in seen:
            seen.add(k)
            ded.append(g)
    out["edoors"] = ded
    return out


def is_core(st, rt):
    return st in CORE_SUBTYPES or rt in CORE_ROOMTYPES


# ---------------------------------------------------------------- Part A

def select_floors(floors, split, seed=0, scope="ten"):
    import shapely
    buckets = {k: [] for k in (2, 3, 4, 5, 6)}
    eligible = 0
    for fid, rows in floors.items():
        if scope != "all-eligible" and split.get(fid) != "test":
            continue
        if not any(r[1] == "PUBLIC" and r[2] == "area" and r[3] == "STAIRCASE" for r in rows):
            continue
        p = parse_floor(rows)
        units = [u for u in p["rooms"] if p["rooms"][u]]
        if len(units) < 2:
            continue
        core = [g for st, rt, g in p["public"] if is_core(st, rt)]
        core_u = shapely.union_all(core) if core else None
        ok = True
        for u in units:
            ru = shapely.union_all([g for _, _, g in p["rooms"][u]])
            n = sum(1 for d in p["edoors"]
                    if d.buffer(TOUCH_BUF).intersects(ru)
                    and core_u is not None and d.buffer(TOUCH_BUF).intersects(core_u))
            if n != 1:
                ok = False
                break
        if not ok:
            continue
        eligible += 1
        buckets[min(len(units), 6)].append(fid)
    if scope != "ten":
        return sorted(f for b in buckets.values() for f in b), eligible, {k: len(v) for k, v in buckets.items()}
    rng = random.Random(seed)
    pick = []
    for k in (2, 3, 4, 5, 6):
        b = sorted(buckets[k])
        pick += rng.sample(b, min(2, len(b)))
    return pick, eligible, {k: len(v) for k, v in buckets.items()}


def raster(polys, x0, y0, nx, ny, cell):
    """Boolean mask of cell centers covered by any polygon."""
    import numpy as np
    import shapely
    xs = x0 + (np.arange(nx) + 0.5) * cell
    ys = y0 + (np.arange(ny) + 0.5) * cell
    X, Y = np.meshgrid(xs, ys)  # shape (ny, nx)
    m = np.zeros((ny, nx), bool)
    for g in polys:
        if g is None or g.is_empty:
            continue
        bx0, by0, bx1, by1 = g.bounds
        i0 = max(0, int((bx0 - x0) / cell) - 1); i1 = min(nx, int((bx1 - x0) / cell) + 2)
        j0 = max(0, int((by0 - y0) / cell) - 1); j1 = min(ny, int((by1 - y0) / cell) + 2)
        if i0 >= i1 or j0 >= j1:
            continue
        shapely.prepare(g)
        m[j0:j1, i0:i1] |= shapely.contains_xy(g, X[j0:j1, i0:i1], Y[j0:j1, i0:i1])
    return m


# 16-neighbourhood: offset (dj, di), length in cells, cells the step must not cut
STEPS = [
    ((0, 1), 1.0, []), ((1, 0), 1.0, []),
    ((1, 1), math.sqrt(2), [(0, 1), (1, 0)]),
    ((1, -1), math.sqrt(2), [(0, -1), (1, 0)]),
    ((1, 2), math.sqrt(5), [(0, 1), (1, 1)]),
    ((2, 1), math.sqrt(5), [(1, 0), (1, 1)]),
    ((1, -2), math.sqrt(5), [(0, -1), (1, -1)]),
    ((2, -1), math.sqrt(5), [(1, 0), (1, -1)]),
]


def build_graph(mask, cell):
    import numpy as np
    from scipy.sparse import coo_matrix
    ny, nx = mask.shape
    idx = -np.ones(mask.shape, np.int64)
    n = int(mask.sum())
    idx[mask] = np.arange(n)
    rows, cols, w = [], [], []
    for (dj, di), L, cuts in STEPS:
        ok = mask.copy()
        # shift helper: value at (j+a, i+b), False outside
        def sh(a, b):
            s = np.zeros_like(mask)
            js, je = max(0, -a), min(ny, ny - a)
            is_, ie = max(0, -b), min(nx, nx - b)
            s[js:je, is_:ie] = mask[js + a:je + a, is_ + b:ie + b]
            return s
        ok &= sh(dj, di)
        for a, b in cuts:
            ok &= sh(a, b)
        j, i = np.nonzero(ok)
        rows.append(idx[j, i]); cols.append(idx[j + dj, i + di])
        w.append(np.full(len(j), L * cell))
    r = np.concatenate(rows); c = np.concatenate(cols); ww = np.concatenate(w)
    G = coo_matrix((ww, (r, c)), shape=(n, n)).tocsr()
    return G, idx


def grade_unit(args):
    """Escape-route length for one unit. Returns a record and the drawn path."""
    import numpy as np
    import shapely
    from scipy.sparse.csgraph import dijkstra

    fid, u, p, cell = args
    t0 = time.perf_counter()
    rec = {"floor_id": fid, "unit_id": u}
    rooms = [g for _, _, g in p["rooms"][u]]
    ru = shapely.union_all(rooms)
    corridor = [g for st, rt, g in p["public"] if st in CORRIDOR_SUBTYPES]
    stairs = [g for st, rt, g in p["public"] if st == "STAIRCASE"]
    core = [g for st, rt, g in p["public"] if is_core(st, rt)]
    core_u = shapely.union_all(core) if core else None
    corr_u = shapely.union_all(corridor) if corridor else None
    other_units = shapely.union_all([g for v, rs in p["rooms"].items() if v != u
                                     for _, _, g in rs]) if len(p["rooms"]) > 1 else None

    ed = [d for d in p["edoors"] if d.buffer(TOUCH_BUF).intersects(ru)
          and core_u is not None and d.buffer(TOUCH_BUF).intersects(core_u)]
    rec["entrance_doors"] = len(ed)
    edoor = ed[0] if ed else None
    edb = edoor.buffer(DOOR_BUF) if edoor is not None else None

    # unit doors: touch this unit, and neither a corridor/stair zone nor another unit
    unit_doors, excluded = [], 0
    pub_u = shapely.union_all([g for _, _, g in p["public"]]) if p["public"] else None
    for d in p["doors"]:
        db = d.buffer(DOOR_BUF)
        if not db.intersects(ru):
            continue
        if (pub_u is not None and db.intersects(pub_u)) or (
                other_units is not None and db.intersects(other_units)):
            excluded += 1
            continue
        unit_doors.append(db)
    rec["unit_doors"] = len(unit_doors)
    rec["unit_doors_excluded"] = excluded

    # corridor doors: touch a corridor or stair zone, touch no residential room
    res_all = shapely.union_all([g for rs in p["rooms"].values() for _, _, g in rs])
    cs_u = shapely.union_all(corridor + stairs) if (corridor or stairs) else None
    corr_doors = []
    if cs_u is not None:
        for d in p["doors"]:
            db = d.buffer(DOOR_BUF)
            if db.intersects(cs_u) and not db.intersects(res_all):
                corr_doors.append(db)

    reason = None
    if edoor is None:
        reason = "unit door not on corridor"
    door_on_corr = edoor is not None and corr_u is not None and edoor.buffer(TOUCH_BUF).intersects(corr_u)
    door_on_stair = edoor is not None and any(edoor.buffer(TOUCH_BUF).intersects(s) for s in stairs)
    if reason is None and not corridor and not door_on_stair:
        reason = "no corridor zone"
    if reason is None and not door_on_corr and not door_on_stair:
        reason = "unit door not on corridor or stair"  # touches elevator or other core only
    rec["door_on_corridor"] = int(door_on_corr)
    rec["door_on_stair"] = int(door_on_stair)

    # raster domain
    parts = rooms + unit_doors + ([edb] if edb is not None else []) + corridor + corr_doors + stairs
    bx0, by0, bx1, by1 = shapely.union_all(parts).bounds
    x0, y0 = bx0 - 2 * cell, by0 - 2 * cell
    nx = int(math.ceil((bx1 - x0) / cell)) + 2
    ny = int(math.ceil((by1 - y0) / cell)) + 2
    m_unit = raster(rooms + unit_doors, x0, y0, nx, ny, cell)
    m_rooms = raster(rooms, x0, y0, nx, ny, cell)
    m_door = raster([edb], x0, y0, nx, ny, cell) if edb is not None else np.zeros((ny, nx), bool)
    m_corr = raster(corridor + corr_doors, x0, y0, nx, ny, cell)
    stair_masks = [raster([s], x0, y0, nx, ny, cell) for s in stairs]
    m_stairs = np.zeros((ny, nx), bool)
    for sm in stair_masks:
        m_stairs |= sm
    mask = m_unit | m_door | m_corr | m_stairs

    # connectivity on the same 16-neighbour graph that measures the path (no corner cutting)
    from scipy.sparse.csgraph import connected_components
    G0, idx0 = build_graph(m_unit | m_corr | m_stairs, cell)
    _, lab0 = connected_components(G0, directed=False)
    unit_c = set(lab0[idx0[m_rooms & (idx0 >= 0)]].tolist())
    stair_c = set(lab0[idx0[m_stairs & (idx0 >= 0)]].tolist())
    rec["leak_without_door"] = int(bool(unit_c & stair_c))
    G1, idx1 = build_graph(m_unit | m_door, cell)
    _, lab1 = connected_components(G1, directed=False)
    door_lab = set(lab1[idx1[m_door & (idx1 >= 0)]].tolist())
    unreachable, unreach_area, unrastered = 0, 0.0, 0
    for g in rooms:
        rm = raster([g], x0, y0, nx, ny, cell) & (idx1 >= 0)
        if not rm.any():
            unrastered += 1
            continue
        if not (set(lab1[idx1[rm]].tolist()) & door_lab):
            unreachable += 1
            unreach_area += g.area
    rec["rooms"] = len(rooms)
    rec["rooms_unreachable"] = unreachable
    rec["rooms_unreachable_area"] = round(unreach_area, 2)
    rec["rooms_unrastered"] = unrastered

    # sample points on a 0.25 m grid inside the unit's rooms
    sx = np.arange(bx0 + SAMPLE / 2, bx1, SAMPLE)
    sy = np.arange(by0 + SAMPLE / 2, by1, SAMPLE)
    SX, SY = np.meshgrid(sx, sy)
    SX, SY = SX.ravel(), SY.ravel()
    shapely.prepare(ru)
    inside = shapely.contains_xy(ru, SX, SY)
    SX, SY = SX[inside], SY[inside]
    outdoor = [g for st, _, g in p["rooms"][u] if st in ("BALCONY", "TERRACE")]
    if outdoor:
        ou = shapely.union_all(outdoor); shapely.prepare(ou)
        is_out = shapely.contains_xy(ou, SX, SY)
    else:
        is_out = np.zeros(len(SX), bool)
    ci = np.clip(((SX - x0) / cell).astype(int), 0, nx - 1)
    cj = np.clip(((SY - y0) / cell).astype(int), 0, ny - 1)
    rec["samples"] = int(len(SX))

    G, idx = build_graph(mask, cell)
    sidx = idx[cj, ci]
    valid = sidx >= 0
    rec["samples_off_raster"] = int((~valid).sum())

    D, preds = [], []
    if reason is None:
        for sm in stair_masks:
            src = idx[sm & mask]
            src = src[src >= 0]
            if len(src) == 0:
                D.append(None); preds.append(None); continue
            dist, pr, _ = dijkstra(G, directed=False, indices=src, min_only=True,
                                   return_predecessors=True)
            D.append(dist); preds.append(pr)
    # per stair, the distance at each valid sample point
    reach = []  # (stair index, per-sample distances)
    door_cells = idx[m_door & mask]
    door_cells = door_cells[door_cells >= 0]
    for k, dist in enumerate(D):
        if dist is None:
            continue
        ds = np.where(valid, dist[np.where(valid, sidx, 0)], np.inf)
        # a stair counts as reachable when the unit's reachable samples reach it
        if np.isfinite(ds).any():
            reach.append((k, ds))
    rec["stairs_on_floor"] = len(stairs)
    rec["stairs_reachable"] = len(reach)
    # stairs grouped by touching (no wall between): diagnostic count of distinct routes
    if reach:
        rs = [stairs[k].buffer(TOUCH_BUF) for k, _ in reach]
        groups = shapely.union_all(rs)
        rec["stair_groups_reachable"] = len(getattr(groups, "geoms", [groups]))
    else:
        rec["stair_groups_reachable"] = 0

    path_xy = None
    if reason is None and not reach:
        stair_touch = any(corr_u is not None and s.buffer(TOUCH_BUF).intersects(corr_u)
                          for s in stairs)
        reason = ("corridor reached from the unit door touches no STAIRCASE"
                  + ("" if not stair_touch else " (a stair touches another corridor piece)"))
    if reason is None:
        M = np.vstack([ds for _, ds in reach])  # (stairs, samples)
        Ms = np.sort(M, axis=0)
        first = Ms[0]
        fin = np.isfinite(first)
        rec["samples_unreached"] = int((~fin).sum())
        j = int(np.argmax(np.where(fin, first, -1)))
        rec["len_nearest"] = round(float(first[j]), 2)
        fi = fin & ~is_out
        rec["len_nearest_indoor"] = round(float(first[np.argmax(np.where(fi, first, -1))]), 2) if fi.any() else ""
        rec["worst_on_balcony"] = int(bool(is_out[j]))
        if len(reach) >= 2:
            sec = Ms[1]
            f2 = np.isfinite(sec)
            rec["len_second"] = round(float(sec[np.argmax(np.where(f2, sec, -1))]), 2) if f2.any() else ""
        else:
            rec["len_second"] = ""
        # path from the worst sample to its nearest stair
        k = int(np.argmin(M[:, j]))
        pr = preds[reach[k][0]]
        node = int(sidx[j])
        inv = np.argwhere(mask)  # node -> (j, i) in idx order
        pts, in_unit = [], 0.0
        prev = None
        unit_flat = m_unit[mask]
        while node >= 0:
            jj, ii = inv[node]
            xy = (x0 + (ii + 0.5) * cell, y0 + (jj + 0.5) * cell)
            if prev is not None and unit_flat[node] and unit_flat[prev_node]:
                in_unit += math.dist(prev, xy)
            pts.append(xy)
            prev, prev_node = xy, node
            node = int(pr[node])
        rec["len_in_unit"] = round(in_unit, 2)
        path_xy = pts
        lim = LIMIT_TWO if len(reach) >= 2 else LIMIT_ONE
        rec["limit"] = lim
        rec["verdict"] = "pass" if first[j] <= lim else "fail"
        # diagnostic verdict when touching stair polygons count as one route
        lim_g = LIMIT_TWO if rec["stair_groups_reachable"] >= 2 else LIMIT_ONE
        rec["verdict_grouped"] = "pass" if first[j] <= lim_g else "fail"
        rec["worst_point"] = f"{SX[j]:.2f},{SY[j]:.2f}"
        rec["reason"] = ""
    else:
        rec["verdict"] = "not gradable"
        rec["verdict_grouped"] = "not gradable"
        rec["reason"] = reason
    rec["cells"] = int(mask.sum())
    rec["t_unit"] = round(time.perf_counter() - t0, 3)
    return rec, path_xy


def draw_floor(fid, p, recs, paths, cell):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP

    def add(ax, g, **kw):
        for poly in getattr(g, "geoms", [g]):
            if poly.geom_type != "Polygon":
                continue
            ax.add_patch(MP(list(poly.exterior.coords), closed=True, **kw))

    fig, ax = plt.subplots(figsize=(10, 10))
    for s in p["seps"]:
        add(ax, s, fc="#444444", ec="none")
    cmap = plt.get_cmap("tab10")
    for n, (u, rs) in enumerate(sorted(p["rooms"].items())):
        for _, _, g in rs:
            add(ax, g, fc=cmap(n % 10), alpha=0.18, ec=cmap(n % 10), lw=0.5)
    for st, rt, g in p["public"]:
        if st in CORRIDOR_SUBTYPES:
            add(ax, g, fc="#7fb3e6", alpha=0.6, ec="#2d6fb3", lw=0.6)
        elif st == "STAIRCASE":
            add(ax, g, fc="#f0a040", alpha=0.8, ec="#a05a00", lw=0.8)
        elif st == "ELEVATOR":
            add(ax, g, fc="#bbbbbb", alpha=0.8, ec="#666666", lw=0.6)
    for d in p["doors"]:
        add(ax, d, fc="#ffffff", ec="#888888", lw=0.3)
    for d in p["edoors"]:
        add(ax, d, fc="#00aa00", ec="#006600", lw=0.5)
    for r in recs:
        path = paths.get(r["unit_id"])
        if path:
            xs, ys = zip(*path)
            ax.plot(xs, ys, color="#d00000", lw=1.4)
            ax.plot(xs[0], ys[0], "o", color="#d00000", ms=4)
            ax.annotate(f"u{r['unit_id']}: {r['len_nearest']} m ({r['verdict']})",
                        (xs[0], ys[0]), fontsize=7, color="#900000",
                        xytext=(3, 3), textcoords="offset points")
        elif r["verdict"] == "not gradable":
            c = shapely_centroid(p, r["unit_id"])
            ax.annotate(f"u{r['unit_id']}: not gradable", c, fontsize=7, color="#555555")
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.set_title(f"MSD floor {fid}: longest escape path per unit (red), corridors blue, "
                 f"stairs orange, entrance doors green; raster {cell} m", fontsize=9)
    FIG.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIG / f"floor_{fid}.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def shapely_centroid(p, u):
    import shapely
    c = shapely.union_all([g for _, _, g in p["rooms"][u]]).centroid
    return (c.x, c.y)


def part_a(cell, seed, figures, scope="ten", floor_list=None):
    t0 = time.perf_counter()
    floors, meta = load()
    split = load_split()
    tl = time.perf_counter() - t0
    if scope == "list":
        pick, eligible, buckets = list(floor_list), len(floor_list), {}
    else:
        pick, eligible, buckets = select_floors(floors, split, seed, scope)
    ts = time.perf_counter() - t0 - tl
    tasks, parsed = [], {}
    for fid in pick:
        p = parse_floor(floors[fid])
        parsed[fid] = p
        for u in sorted(u for u in p["rooms"] if p["rooms"][u]):
            tasks.append((fid, u, p, cell))
    t1 = time.perf_counter()
    with ProcessPoolExecutor(WORKERS) as ex:
        results = list(ex.map(grade_unit, tasks, chunksize=8 if "eligible" in scope else 1))
    tg = time.perf_counter() - t1
    recs = [r for r, _ in results]
    paths = {(r["floor_id"], r["unit_id"]): pth for r, pth in results}
    OUT.mkdir(parents=True, exist_ok=True)
    tag = f"{scope}_cell{cell:g}"
    keys = sorted({k for r in recs for k in r})
    for r in recs:
        r["split"] = split.get(r["floor_id"], "")
    lead = ["floor_id", "split", "unit_id", "verdict", "reason", "len_nearest", "len_nearest_indoor", "len_second",
            "len_in_unit", "limit", "stairs_on_floor", "stairs_reachable",
            "stair_groups_reachable", "verdict_grouped"]
    keys = lead + [k for k in keys if k not in lead]
    with open(OUT / f"partA_units_{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in recs:
            w.writerow(r)
    tf = 0.0
    if figures and scope in ("ten", "list"):
        t2 = time.perf_counter()
        for fid in pick:
            fr = [r for r in recs if r["floor_id"] == fid]
            draw_floor(fid, parsed[fid], fr,
                       {r["unit_id"]: paths[(fid, r["unit_id"])] for r in fr}, cell)
        tf = time.perf_counter() - t2
    info = {"cell": cell, "seed": seed, "pick": pick, "eligible": eligible,
            "buckets": buckets, "t_load": tl, "t_select": ts, "t_grade": tg,
            "t_figures": tf, "units": len(recs), "scope": scope}
    (OUT / f"partA_run_{tag}.json").write_text(json.dumps(info, indent=1))
    if scope in ("ten", "list"):
        report_a(recs, info)
    else:
        report_scope(recs, info)


def report_scope(recs, info):
    print(f"Part A, scope {info['scope']}: cell {info['cell']} m; eligible floors {info['eligible']} "
          f"by unit-count bucket {info['buckets']}; units {len(recs)}")
    print(f"load {info['t_load']:.1f} s, select {info['t_select']:.1f} s, grade "
          f"{info['t_grade']:.1f} s wall ({WORKERS} workers)")
    for name, S in (("all", recs), ("test", [r for r in recs if r["split"] == "test"]),
                    ("train", [r for r in recs if r["split"] == "train"])):
        if not S:
            continue
        n = len(S)
        c = Counter(r["verdict"] for r in S)
        cg = Counter(r["verdict_grouped"] for r in S)
        fl = len({r["floor_id"] for r in S})
        L = sorted(r["len_nearest"] for r in S if r.get("len_nearest") not in (None, ""))
        Li = sorted(r["len_nearest_indoor"] for r in S if r.get("len_nearest_indoor") not in (None, ""))
        q = lambda xs, f: xs[int(f * (len(xs) - 1))] if xs else float("nan")
        print()
        print(f"#### Split {name}: {fl:,} floors, {n:,} units")
        print()
        print("| measure | value |")
        print("|---|---|")
        for v in ("pass", "fail", "not gradable"):
            print(f"| {v} | {_p(c[v], n)} |")
        print(f"| fail, touching stair polygons merged into one route | {_p(cg['fail'], n)} |")
        g = n - c["not gradable"]
        print(f"| fail among gradable | {_p(c['fail'], g)} |")
        print(f"| length to nearest stair p50 / p90 / p99 / max (m) | {q(L, .5):.2f} / {q(L, .9):.2f} / {q(L, .99):.2f} / {L[-1] if L else float('nan'):.2f} |")
        print(f"| same, start points excluding balconies and terraces, p50 / p90 / max (m) | {q(Li, .5):.2f} / {q(Li, .9):.2f} / {Li[-1] if Li else float('nan'):.2f} |")
        print(f"| worst start point on a balcony or terrace | {_p(sum(1 for r in S if r.get('worst_on_balcony')), g)} |")
        print(f"| units over 35 m to the nearest stair (any stair count) | {_p(len([x for x in L if x > LIMIT_ONE]), g)} |")
        print(f"| two or more stairs reachable | {_p(sum(1 for r in S if r['stairs_reachable'] >= 2), g)} |")
        print(f"| units with a room not reachable through doors | {_p(sum(1 for r in S if r['rooms_unreachable']), n)} |")
        print(f"| units where a stair is reachable with the entrance door removed (leak) | {_p(sum(r['leak_without_door'] for r in S), n)} |")
        print(f"| units with a non-entrance door to a public zone or another unit (excluded) | {_p(sum(1 for r in S if r['unit_doors_excluded']), n)} |")
        print()
        print("| not-gradable reason | units |")
        print("|---|---|")
        for k, v in Counter(r["reason"] for r in S if r["verdict"] == "not gradable").most_common():
            print(f"| {k} | {_p(v, n)} |")
    F = sorted((r for r in recs if r["verdict"] == "fail"), key=lambda r: -r["len_nearest"])
    print()
    print(f"Failing units (longest first, up to 20 of {len(F)})")
    print()
    print("| floor | split | unit | nearest (m) | indoor start (m) | in unit (m) | limit | stairs reachable | stair groups |")
    print("|---|---|---|---|---|---|---|---|---|")
    for r in F[:20]:
        print(f"| {r['floor_id']} | {r['split']} | {r['unit_id']} | {r['len_nearest']} | {r.get('len_nearest_indoor', '')} | "
              f"{r['len_in_unit']} | {r['limit']} | {r['stairs_reachable']} | {r['stair_groups_reachable']} |")
    ts = [r["t_unit"] for r in recs]
    print()
    print(f"Per-unit compute time mean / median / max: {statistics.mean(ts):.3f} / {statistics.median(ts):.3f} / {max(ts):.3f} s")


def report_a(recs, info):
    print(f"Part A: cell {info['cell']} m, seed {info['seed']}; eligible test floors "
          f"{info['eligible']} by unit-count bucket {info['buckets']}; picked {info['pick']}")
    print(f"load {info['t_load']:.1f} s, select {info['t_select']:.1f} s, grade "
          f"{info['t_grade']:.1f} s wall ({WORKERS} workers), figures {info['t_figures']:.1f} s")
    print()
    print("| floor_id | units | stairs on floor | pass | fail | not gradable | max length (m) | mean time per unit (s) |")
    print("|---|---|---|---|---|---|---|---|")
    tot = Counter()
    for fid in info["pick"]:
        fr = [r for r in recs if r["floor_id"] == fid]
        c = Counter(r["verdict"] for r in fr)
        lens = [r["len_nearest"] for r in fr if r.get("len_nearest") not in (None, "")]
        mx = f"{max(lens):.2f}" if lens else "n/a"
        mt = statistics.mean(r["t_unit"] for r in fr)
        print(f"| {fid} | {len(fr)} | {fr[0]['stairs_on_floor']} | {c['pass']} | {c['fail']} | "
              f"{c['not gradable']} | {mx} | {mt:.2f} |")
        tot.update(c)
    lens = [r["len_nearest"] for r in recs if r.get("len_nearest") not in (None, "")]
    print(f"| total | {len(recs)} | | {tot['pass']} | {tot['fail']} | {tot['not gradable']} | "
          f"{max(lens) if lens else 'n/a'} | {statistics.mean(r['t_unit'] for r in recs):.2f} |")
    print()
    print("Per unit")
    print()
    print("| floor | unit | verdict | nearest (m) | indoor start (m) | second (m) | in unit (m) | limit | stairs reachable | stair groups | grouped verdict | rooms unreachable | door excl. | leak | reason |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in recs:
        print(f"| {r['floor_id']} | {r['unit_id']} | {r['verdict']} | {r.get('len_nearest', '')} | {r.get('len_nearest_indoor', '')} | "
              f"{r.get('len_second', '')} | {r.get('len_in_unit', '')} | {r.get('limit', '')} | "
              f"{r['stairs_reachable']} | {r['stair_groups_reachable']} | {r['verdict_grouped']} | "
              f"{r['rooms_unreachable']}/{r['rooms']} | {r['unit_doors_excluded']} | "
              f"{r['leak_without_door']} | {r['reason']} |")
    print()
    print("Diagnostics:",
          "units with an unreachable room", sum(1 for r in recs if r["rooms_unreachable"]),
          "| units leaking without door", sum(r["leak_without_door"] for r in recs),
          "| units with samples unreached", sum(1 for r in recs if r.get("samples_unreached")),
          "| samples off raster", sum(r["samples_off_raster"] for r in recs),
          "of", sum(r["samples"] for r in recs))


# ---------------------------------------------------------------- Part B

def probe_b(item):
    import shapely
    fid, rows = item
    p = parse_floor(rows)
    stair_any = sum(1 for r in rows if r[2] == "area" and r[3] == "STAIRCASE")
    stair_pub = sum(1 for r in rows if r[2] == "area" and r[3] == "STAIRCASE" and r[1] == "PUBLIC")
    res_stair = any((r[3] == "STAIRCASE" or r[4] == "Stairs") and r[1] == "RESIDENTIAL" for r in rows)
    pub_stair_any = any((r[3] == "STAIRCASE" or r[4] == "Stairs") and r[1] == "PUBLIC" for r in rows)
    corr = any(st == "CORRIDOR" for st, _, _ in p["public"])
    outline = shapely.union_all(p["areas"] + p["seps"])
    filled = shapely.union_all([shapely.Polygon(q.exterior)
                                for q in getattr(outline, "geoms", [outline])
                                if q.geom_type == "Polygon"])
    ring = shapely.union_all([shapely.LineString(q.exterior.coords)
                              for q in getattr(filled, "geoms", [filled])
                              if q.geom_type == "Polygon"]).buffer(EXIT_BUF)
    shapely.prepare(ring)
    ext_e = sum(1 for d in p["edoors"] if ring.intersects(d))
    ext_d = sum(1 for d in p["doors"] if ring.intersects(d))
    pub = shapely.union_all([g for _, _, g in p["public"]]) if p["public"] else None
    ext_e_out = sum(1 for d in p["edoors"] if ring.intersects(d)
                    and (pub is None or not d.buffer(TOUCH_BUF).intersects(pub)))
    corr_g = [g for st, _, g in p["public"] if st == "CORRIDOR"]
    elev_g = [g for st, _, g in p["public"] if st == "ELEVATOR"]
    corr_elev = int(bool(corr_g and elev_g and shapely.union_all(corr_g).buffer(0.3).intersects(
        shapely.union_all(elev_g))))
    return {"floor_id": fid, "stair_any": stair_any, "stair_public": stair_pub,
            "res_stair": int(res_stair), "pub_stair_rows": int(pub_stair_any),
            "public_corridor": int(corr), "edoors": len(p["edoors"]),
            "exit_edoors": ext_e, "exit_doors": ext_d, "exit_edoors_no_public": ext_e_out,
            "corridor_next_to_elevator": corr_elev}


def part_b():
    t0 = time.perf_counter()
    floors, meta = load()
    tl = time.perf_counter() - t0
    t1 = time.perf_counter()
    with ProcessPoolExecutor(WORKERS) as ex:
        recs = list(ex.map(probe_b, list(floors.items()), chunksize=32))
    tp = time.perf_counter() - t1
    by_b = {}
    for r in recs:
        m = meta[r["floor_id"]]
        r["building_id"] = m["building_id"]
        r["elevation"] = m["elevation"]
        by_b.setdefault(m["building_id"], []).append(r)
    for b, rs in by_b.items():
        emin = min(x["elevation"] for x in rs)
        has_st = any(x["stair_any"] > 0 for x in rs)
        for x in rs:
            x["building_floors"] = len(rs)
            x["elev_rel"] = round(x["elevation"] - emin, 2)
            x["lowest"] = int(x["elevation"] == emin)
            x["lowest_tied"] = int(sum(1 for y in rs if y["elevation"] == emin) > 1)
            x["sibling_has_stair"] = int(any(y["stair_any"] > 0 for y in rs
                                             if y["floor_id"] != x["floor_id"]))
            x["building_has_stair"] = int(has_st)
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "partB_floors.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0]))
        w.writeheader()
        w.writerows(recs)
    print(f"Part B: {len(recs)} floors, {len(by_b)} buildings; load {tl:.1f} s, probe {tp:.1f} s wall ({WORKERS} workers)")
    report_b(recs)


def _p(n, d):
    return f"{n:,} / {d:,} ({100 * n / d:.1f}%)" if d else f"{n} / 0"


def report_b(recs):
    for name, sel in (("no STAIRCASE area of any usage", lambda r: r["stair_any"] == 0),
                      ("with a STAIRCASE area", lambda r: r["stair_any"] > 0)):
        S = [r for r in recs if sel(r)]
        d = len(S)
        multi = [r for r in S if r["building_floors"] >= 2]
        print()
        print(f"### Floors {name} (n = {d:,})")
        print()
        print("| measure | value |")
        print("|---|---|")
        print(f"| (1) another floor of the same building has a STAIRCASE area | {_p(sum(r['sibling_has_stair'] for r in S), d)} |")
        print(f"| (1) building has only this floor in MSD | {_p(sum(1 for r in S if r['building_floors'] == 1), d)} |")
        print(f"| (2) an ENTRANCE_DOOR touches the exterior ring (direct exit) | {_p(sum(1 for r in S if r['exit_edoors'] > 0), d)} |")
        print(f"| (2') a DOOR touches the exterior ring (diagnostic) | {_p(sum(1 for r in S if r['exit_doors'] > 0), d)} |")
        print(f"| (2'') an ENTRANCE_DOOR touches the exterior ring and no PUBLIC area (diagnostic) | {_p(sum(1 for r in S if r['exit_edoors_no_public'] > 0), d)} |")
        print(f"| (3) has a PUBLIC CORRIDOR area | {_p(sum(r['public_corridor'] for r in S), d)} |")
        print(f"| (3') a PUBLIC CORRIDOR lies within 0.3 m of a PUBLIC ELEVATOR (diagnostic) | {_p(sum(r['corridor_next_to_elevator'] for r in S), d)} |")
        print(f"| (4) lowest floor of its building (all) | {_p(sum(r['lowest'] for r in S), d)} |")
        print(f"| (4) lowest floor, buildings with >= 2 floors in MSD | {_p(sum(r['lowest'] for r in multi), len(multi))} |")
        print(f"| (4) lowest floor tied with another floor at the same elevation | {_p(sum(1 for r in S if r['lowest'] and r['lowest_tied']), d)} |")
        print(f"| (4) elevation relative to building minimum, p50 / p90 (m) | "
              f"{statistics.median(r['elev_rel'] for r in S):.2f} / "
              f"{sorted(r['elev_rel'] for r in S)[int(0.9 * (d - 1))]:.2f} |")
        print(f"| absolute elevation < 0 / = 0 / > 0 | "
              f"{sum(1 for r in S if r['elevation'] < 0):,} / {sum(1 for r in S if r['elevation'] == 0):,} / "
              f"{sum(1 for r in S if r['elevation'] > 0):,} |")
        print(f"| RESIDENTIAL row with Stairs roomtype or STAIRCASE subtype | {_p(sum(r['res_stair'] for r in S), d)} |")
        print()
        print("Cross-tabulation, (1) another floor of the building has a STAIRCASE by (2) direct exit by ENTRANCE_DOOR")
        print()
        print("| | direct exit | no direct exit | total |")
        print("|---|---|---|---|")
        for lab, v in (("sibling has stair", 1), ("no sibling with stair", 0)):
            a = sum(1 for r in S if r["sibling_has_stair"] == v and r["exit_edoors"] > 0)
            b = sum(1 for r in S if r["sibling_has_stair"] == v and r["exit_edoors"] == 0)
            print(f"| {lab} | {a:,} | {b:,} | {a + b:,} |")
        a = sum(1 for r in S if r["exit_edoors"] > 0)
        print(f"| total | {a:,} | {d - a:,} | {d:,} |")
        print()
        print("Cross-tabulation, (1) by (2'') direct exit by an ENTRANCE_DOOR touching no PUBLIC area")
        print()
        print("| | direct exit | no direct exit | total |")
        print("|---|---|---|---|")
        for lab, v in (("sibling has stair", 1), ("no sibling with stair", 0)):
            a = sum(1 for r in S if r["sibling_has_stair"] == v and r["exit_edoors_no_public"] > 0)
            b = sum(1 for r in S if r["sibling_has_stair"] == v and r["exit_edoors_no_public"] == 0)
            print(f"| {lab} | {a:,} | {b:,} | {a + b:,} |")
        print()
        print("Same as the first cross-tabulation, restricted to floors that are not the lowest of a multi-floor building")
        print()
        T = [r for r in S if not (r["lowest"] or r["building_floors"] == 1)]
        print("| | direct exit | no direct exit | total |")
        print("|---|---|---|---|")
        for lab, v in (("sibling has stair", 1), ("no sibling with stair", 0)):
            a = sum(1 for r in T if r["sibling_has_stair"] == v and r["exit_edoors"] > 0)
            b = sum(1 for r in T if r["sibling_has_stair"] == v and r["exit_edoors"] == 0)
            print(f"| {lab} | {a:,} | {b:,} | {a + b:,} |")
    n = len(recs)
    res = sum(r["res_stair"] for r in recs)
    res_only = sum(1 for r in recs if r["res_stair"] and not r["pub_stair_rows"])
    print()
    print(f"Floors with a Stairs roomtype or STAIRCASE subtype on a RESIDENTIAL row: {_p(res, n)}; "
          f"of these with no PUBLIC stair row at all: {_p(res_only, n)}")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part-a", action="store_true")
    ap.add_argument("--part-b", action="store_true")
    ap.add_argument("--cell", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-figures", action="store_true")
    ap.add_argument("--scope", choices=["ten", "test-eligible", "all-eligible", "list"], default="ten")
    ap.add_argument("--floors", type=lambda t: [int(x) for x in t.split(",")], default=None,
                    help="with --scope list: comma-separated floor ids (figures for inspection)")
    a = ap.parse_args()
    if a.part_a:
        part_a(a.cell, a.seed, not a.no_figures, a.scope, a.floors)
    if a.part_b:
        part_b()


if __name__ == "__main__":
    main()
