"""Wall-format converter: a floor stated as walls, space labels and doors (the output format of
prompt_output.md, the only format a participant writes), turned into the answer the grader
reads. See DESIGN.md beside this file.

The instrument makes no design decision. It computes geometry from what the file states and the
instance fixes (outline, given cores) and reports facts; it never suggests a fix. Its
bookkeeping (what it does that the model would otherwise do by arithmetic) is listed in
DESIGN.md and in BOOKKEEPING below.

  python -E benchmark/walls/walls.py convert <fid> given <walls.json> --out <answer.json> [--instances-dir DIR]
  python -E benchmark/walls/walls.py check <fid> given <walls.json> [--instances-dir DIR]

`convert` writes the answer and prints the converter report; `check` prints the report alone.
Malformed input exits with code 2 and one error line. grade_spec() is the one path from a
participant's text to a grade: parse, convert, grade, with the converter's defect counts.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
V1 = HERE.parent

JOIN_TOL = 0.01      # m, two wall ends this close are one corner (mitred); an end this close to
                     # another wall, a core, the facade or the outline touches it
DOOR_REACH = 1.0     # m, a door spans its wall to the nearest labelled space within this on each side
WALL_TOL = 0.02      # m, a door point this far outside a wall's band still counts as on that wall
SNAP = 1e-7          # m, working grid; collapses floating-point slivers between abutting bands
                     # (the answer's coordinates are then on OUT_GRID)
SMALL_FACE = 0.01    # m2, unlabelled faces below this are counted, not listed
LINE_REACH = 0.002   # m, a zero-thickness boundary is extended by this at both ends
LINE_T = 2e-6        # m, the hairline width a zero-thickness boundary cuts with
OUT_GRID = 1e-4      # m, the answer's coordinate grid
MITRE_MIN_DEG = 15.0  # corners sharper than this get no mitre patch (it would be a long spike)
END_TOL = 0.02       # m, a band end whose space ahead is closed off by other solids within this
                     # distance is extended to meet them (reported); the grader's own angle
                     # simplification scale. At 0.05 it cut a 4 cm tip of a built room between
                     # two structural ends (floor 9191 given) and moved its verdict
STRIP_DEG = 15.0     # degrees, a space's corner sharper than this is reported as a thin strip
STRIP_EDGE = 0.10    # m, a space's edge shorter than this is reported as a thin strip


BOOKKEEPING = [
    "facade: the exterior wall band is the outline offset inward by the stated facade thickness "
    "(mitred corners)",
    "walls: each wall path is a band of its stated thickness centred on the path (flat ends, "
    "mitred bends); a path that ends where it starts is a closed ring with no ends; a thickness "
    "of 0 is a boundary with no wall",
    "corners: where two wall ends meet (within 0.01 m) the outer corner between their bands is "
    "filled (mitre), unless the angle is under 15 degrees",
    "the given cores of the instance are added as they are given",
    "wall ends: where a wall's end face stops short of other walls, cores, the facade band or "
    "the outline that close the space in front of it within 0.02 m, that gap is filled as wall; "
    "the report lists each such end and the distance",
    "rooms: each labelled space is the region bounded by walls, cores, the facade band and "
    "zero-thickness boundaries that contains the label point",
    "the answer carries every wall band and the facade band with its stated thickness, so the "
    "grader counts walls as covered floor and checks their thickness",
    "doors: a door is a rectangle of the stated width along the wall under its point, spanning "
    "that wall from the labelled space on one side to the labelled space on the other; the "
    "answer's from/to fields name those two spaces",
    "output coordinates are rounded to 0.0001 m",
]


def _load(name, path):
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def grader():
    return _load("frontier_v1_grade", V1 / "grade.py")


class FormatError(Exception):
    """The wall-format file cannot be read; the message says where."""


# ---------------------------------------------------------------- parsing

def _num(v, where, lo=None, strict=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise FormatError(f"{where}: expected a number, got {json.dumps(v)[:40]}")
    if lo is not None and (v <= lo if strict else v < lo):
        raise FormatError(f"{where}: must be {'greater than' if strict else 'at least'} {lo}, got {v}")
    return float(v)


def _pt(v, where):
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise FormatError(f"{where}: expected a point [x, y], got {json.dumps(v)[:40]}")
    return (_num(v[0], where), _num(v[1], where))


def parse_spec(text, inst):
    """The validated wall-format dict, or FormatError naming the first problem."""
    G = grader()
    try:
        sub = G.first_json(text) if isinstance(text, str) else text
    except ValueError:
        sub = None
    if not isinstance(sub, dict):
        raise FormatError("the file is not a JSON object")
    for k in ("facade", "walls", "labels", "doors"):
        if k not in sub:
            raise FormatError(f"missing key '{k}'")
    for k in ("walls", "labels", "doors"):
        if not isinstance(sub[k], list):
            raise FormatError(f"'{k}' must be a list")
    out = {"facade": _num(sub["facade"], "facade", 0), "walls": [], "labels": [], "doors": []}
    for i, w in enumerate(sub["walls"]):
        where = f"walls[{i}]"
        if not isinstance(w, dict) or "path" not in w or "thickness" not in w:
            raise FormatError(f"{where}: expected {{\"path\": [[x, y], ...], \"thickness\": t}}")
        if not isinstance(w["path"], list) or len(w["path"]) < 2:
            raise FormatError(f"{where}: path needs at least two points")
        path = [_pt(p, f"{where}.path[{j}]") for j, p in enumerate(w["path"])]
        thickness = _num(w["thickness"], f"{where}.thickness", 0)
        # A point equal to the one before it is dropped, and a wall left with one point is dropped,
        # since it draws nothing (author decision, 2026-12-02, fix the mechanical errors of the
        # instrument: a repeated point is a no-op of the drawing and rounding to two decimals
        # produces it, so the verdict must not depend on it).
        path = [p for j, p in enumerate(path) if j == 0 or math.dist(path[j - 1], p) > 0]
        if len(path) >= 2:
            out["walls"].append({"path": path, "thickness": thickness})
    n = inst["units"]
    for i, lb in enumerate(sub["labels"]):
        where = f"labels[{i}]"
        if not isinstance(lb, dict) or "at" not in lb or "type" not in lb:
            raise FormatError(f"{where}: expected {{\"at\": [x, y], \"type\": ..., \"unit\": k}}")
        t, u = lb["type"], lb.get("unit")
        at = _pt(lb["at"], f"{where}.at")
        if t in G.CORE_TYPES:
            raise FormatError(f"{where}: cores are given on this floor; do not label them")
        elif t in G.TYPES:
            if u is None and t != "corridor":
                raise FormatError(f"{where}: a {t} needs a unit")
            if u is not None and (isinstance(u, bool) or not isinstance(u, int) or not 0 <= u < n):
                raise FormatError(f"{where}: unit must be an integer from 0 to {n - 1}, got {json.dumps(u)}")
        else:
            raise FormatError(f"{where}: unknown type {json.dumps(t)}; allowed: {', '.join(G.TYPES)}")
        out["labels"].append({"at": at, "type": t, "unit": u})
    for i, d in enumerate(sub["doors"]):
        where = f"doors[{i}]"
        if not isinstance(d, dict) or not {"at", "width", "kind"} <= set(d):
            raise FormatError(f"{where}: expected {{\"at\": [x, y], \"width\": w, \"kind\": "
                              f"\"entrance\" or \"room\"}}")
        if d["kind"] not in ("entrance", "room"):
            raise FormatError(f"{where}: kind must be \"entrance\" or \"room\"")
        out["doors"].append({"at": _pt(d["at"], f"{where}.at"),
                             "width": _num(d["width"], f"{where}.width", 0, strict=True),
                             "kind": d["kind"]})
    return out


# ---------------------------------------------------------------- geometry

def _parts(g):
    if g is None or g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    return [q for q in getattr(g, "geoms", []) for q in _parts(q)]


def _closed(path):
    """True when the path ends where it starts and encloses a valid ring: a wall with no ends."""
    from shapely.geometry import Polygon
    return (len(path) >= 4 and math.dist(path[0], path[-1]) <= JOIN_TOL
            and Polygon(path[:-1]).is_valid)


def _band(path, t):
    from shapely.geometry import LineString, Polygon
    if _closed(path):
        ring = Polygon(path[:-1])
        return ring.buffer(t / 2, join_style="mitre", mitre_limit=10.0).difference(
            ring.buffer(-t / 2, join_style="mitre", mitre_limit=10.0))
    return LineString(path).buffer(t / 2, cap_style="flat", join_style="mitre", mitre_limit=10.0)


def _end_fill(p, u, t, S, outline):
    """(gap polygon, depth) in front of a band's end face (p the end point, u pointing out of
    the wall, t the band width) when S and the outline close that gap within END_TOL: the free
    part of the strip END_TOL long ahead of the end face that touches the face and does not
    reach the strip's far side. None when the face already meets S across its whole width or
    the space ahead stays open."""
    from shapely.geometry import LineString, Polygon
    n = (-u[1], u[0])
    a = (p[0] + t / 2 * n[0], p[1] + t / 2 * n[1])
    b = (p[0] - t / 2 * n[0], p[1] - t / 2 * n[1])
    fa = (a[0] + END_TOL * u[0], a[1] + END_TOL * u[1])
    fb = (b[0] + END_TOL * u[0], b[1] + END_TOL * u[1])
    import shapely
    face, far = LineString([a, b]), LineString([fa, fb])
    # on the working grid: the strip shares edges with S, which overlay without a grid can
    # fail to resolve (GEOS dimension and noding errors on 23 built floors)
    from shapely.geometry import MultiPolygon
    strip = MultiPolygon(_parts(shapely.intersection(Polygon([a, b, fb, fa]), outline, grid_size=SNAP)))
    free = shapely.difference(strip, MultiPolygon(_parts(S)), grid_size=SNAP)
    gaps = [q for q in _parts(free) if q.area > 1e-9 and q.distance(face) <= 1e-6]
    if not gaps or any(q.distance(far) <= 1e-6 for q in gaps):
        return None
    depth = max((x - p[0]) * u[0] + (y - p[1]) * u[1] for q in gaps for x, y in q.exterior.coords)
    return shapely.union_all(gaps, grid_size=SNAP), depth


def _extend(path, r):
    """The path as a LineString with both ends pushed out by r along their end segments."""
    from shapely.geometry import LineString
    if _closed(path):
        return LineString(path)
    (p0, u0), (p1, u1) = _ends(path)
    pts = [list(q) for q in path]
    pts[0] = [p0[0] + r * u0[0], p0[1] + r * u0[1]]
    pts[-1] = [p1[0] + r * u1[0], p1[1] + r * u1[1]]
    return LineString(pts)


def _ends(path):
    """(end point, unit direction pointing out of the wall) for both ends."""
    (x0, y0), (x1, y1) = path[0], path[1]
    (xa, ya), (xb, yb) = path[-2], path[-1]
    d0, d1 = math.dist(path[0], path[1]), math.dist(path[-2], path[-1])
    return [((x0, y0), ((x0 - x1) / d0, (y0 - y1) / d0)), ((xb, yb), ((xb - xa) / d1, (yb - ya) / d1))]


def _mitre_patch(p, u1, t1, u2, t2):
    """The outer corner between two bands that end at p (u1, u2 point out of each wall's end):
    the overlap of their infinite strips lying beyond both ends."""
    from shapely.geometry import LineString, Polygon
    cos = u1[0] * u2[0] + u1[1] * u2[1]   # the walls' bodies run along -u1 and -u2
    ang = math.degrees(math.acos(max(-1.0, min(1.0, cos))))
    if ang < MITRE_MIN_DEG or ang > 180 - 1e-6:
        return None
    L = 4 * max(t1, t2) / math.sin(math.radians(min(ang, 180 - ang)))

    def strip(u, t):
        return LineString([(p[0] - L * u[0], p[1] - L * u[1]),
                           (p[0] + L * u[0], p[1] + L * u[1])]).buffer(t / 2, cap_style="flat")

    def ahead(u):   # the half-plane beyond the end, as a large square
        n = (-u[1], u[0])
        return Polygon([(p[0] + L * n[0], p[1] + L * n[1]), (p[0] - L * n[0], p[1] - L * n[1]),
                        (p[0] - L * n[0] + 2 * L * u[0], p[1] - L * n[1] + 2 * L * u[1]),
                        (p[0] + L * n[0] + 2 * L * u[0], p[1] + L * n[1] + 2 * L * u[1])])
    return strip(u1, t1).intersection(strip(u2, t2)).intersection(ahead(u1)).intersection(ahead(u2))


def _ring(coords):
    return [[round(x, 4), round(y, 4)] for x, y in list(coords)[:-1]]


def poly_json(g):
    ext = _ring(g.exterior.coords)
    if not g.interiors:
        return ext
    return {"exterior": ext, "holes": [_ring(h.coords) for h in g.interiors]}


def _fmt(p):
    return f"({p[0]:g}, {p[1]:g})"


def _sharp(g):
    """(corners, short edges) of a polygon on every ring (holes read from the room's side):
    corners under STRIP_DEG as (point, interior angle in degrees, length of the edge before,
    length of the edge after), and the number of edges under STRIP_EDGE that touch none of them."""
    from shapely.geometry.polygon import orient
    corners, short = [], 0
    for q in _parts(g):
        q = orient(q, 1.0)
        for ring in (q.exterior, *q.interiors):
            xs = list(ring.coords)[:-1]
            n = len(xs)
            sharp = set()
            for k in range(n):
                (x0, y0), (x1, y1), (x2, y2) = xs[k - 1], xs[k], xs[(k + 1) % n]
                a = math.degrees(math.atan2(y0 - y1, x0 - x1) - math.atan2(y2 - y1, x2 - x1)) % 360.0
                if a < STRIP_DEG:
                    sharp.add(k)
                    corners.append(((x1, y1), a, math.dist((x0, y0), (x1, y1)),
                                    math.dist((x1, y1), (x2, y2))))
            short += sum(1 for k in range(n) if math.dist(xs[k], xs[(k + 1) % n]) < STRIP_EDGE
                         and k not in sharp and (k + 1) % n not in sharp)
    return corners, short


def strips(g, simplify):
    """([(corner, simplified)], short edge count): the sharp corners of g as emitted, then those
    that appear only after the grader's simplification by `simplify` m (simplified True); and
    the edges of g as emitted under STRIP_EDGE that touch no listed corner of g as emitted."""
    raw, short = _sharp(g)
    keys = {(round(p[0], 3), round(p[1], 3)) for p, *_ in raw}
    simp = [c for c in _sharp(g.simplify(simplify))[0]
            if (round(c[0][0], 3), round(c[0][1], 3)) not in keys]
    return [(c, False) for c in raw] + [(c, True) for c in simp], short


@dataclass
class Report:
    rooms: list = field(default_factory=list)       # (name, type, unit or None, area)
    units: list = field(default_factory=list)       # (unit, net area, target)
    unlabelled: list = field(default_factory=list)  # {"at": [x, y], "area": a}
    small_unlabelled: int = 0
    unlabelled_area: float = 0.0                    # m2, every unlabelled face, small ones included
    bad_labels: list = field(default_factory=list)
    labels_in_no_space: int = 0                     # of bad_labels: in a wall, core or outside
    second_labels: int = 0                          # of bad_labels: in a face already labelled
    dangling: list = field(default_factory=list)    # (wall index, [x, y], opening to the nearest solid in m)
    extended: list = field(default_factory=list)    # (wall description, [x, y], gap closed in m)
    bad_doors: list = field(default_factory=list)
    doors: list = field(default_factory=list)       # (i, kind, width, from, to)
    contacts: list = field(default_factory=list)    # (unit space, other space, distance, [x, y], length)
    contact_tol: float = 0.02                       # the grader's WALL
    strips: list = field(default_factory=list)      # (space, (point, angle, edge before, edge after), simplified)
    short_edges: int = 0                            # edges under STRIP_EDGE at no listed corner
    cut_off: list = field(default_factory=list)     # (unit, space, [x, y] a point inside it)
    strip_simplify: float = 0.02                    # the grader's ANGLE_SIMPLIFY

    def defects(self):
        """The format defects by kind, as raw counts (no verdict): what a run record carries so
        that an analysis can tell output the converter could not read as intended from a
        design that fails a check."""
        return {"dangling_ends": len(self.dangling),
                "labels_in_no_space": self.labels_in_no_space,
                "second_labels": self.second_labels,
                "unlabelled_faces": len(self.unlabelled) + self.small_unlabelled,
                "unlabelled_area": round(self.unlabelled_area, 4),
                "refused_doors": len(self.bad_doors)}

    def text(self):
        L = ["converter report (facts of geometry only)", "", "spaces:"]
        for name, t, u, a in self.rooms:
            L.append(f"  {name}: {t}, {a:.2f} m2")
        L.append("units (net area, balconies excluded, beside the programme target):")
        for u, net, tgt in self.units:
            dev = f"{(net - tgt) / tgt * 100:+.1f} per cent" if tgt else "no target"
            L.append(f"  unit {u}: {net:.2f} m2, target {tgt} m2 ({dev})")
        L.append("doors:")
        for i, k, w, a, b in self.doors:
            L.append(f"  doors[{i}] {k} {w:g} m: {a} | {b}")
        L.append(f"unlabelled faces: {len(self.unlabelled)}"
                 + (f" (and {self.small_unlabelled} under {SMALL_FACE} m2 not listed)"
                    if self.small_unlabelled else ""))
        for f in self.unlabelled:
            L.append(f"  face at {_fmt(f['at'])}, {f['area']:.2f} m2")
        L.append(f"labels not placed: {len(self.bad_labels)}")
        L += [f"  {s}" for s in self.bad_labels]
        L.append(f"dangling wall ends: {len(self.dangling)}")
        L += [f"  walls[{wi}] end at {_fmt(p)} stops short: it leaves an opening of {g:.2f} m "
              f"to the nearest wall, core or facade" for wi, p, g in self.dangling]
        L.append(f"contacts with no wall between (a unit's space closer than {self.contact_tol:g} m "
                 f"to a space of another unit, a public corridor or a core): {len(self.contacts)}")
        L += [f"  {a} | {b}: {d:.3f} m apart at {_fmt([round(p[0], 3), round(p[1], 3)])}, "
              f"over {s:.2f} m" for a, b, d, p, s in self.contacts]
        L.append(f"thin strips (corners under {STRIP_DEG:g} degrees): {len(self.strips)}")
        for nm, (p, a, e1, e2), simp in self.strips:
            pre = f"after the grader's {self.strip_simplify:g} m simplification, " if simp else ""
            L.append(f"  {nm}: {pre}corner of {a:.1f} degrees at {_fmt(p)}, between edges of "
                     f"{e1:.3f} m and {e2:.3f} m")
        L.append(f"  edges under {STRIP_EDGE:g} m at no listed corner: {self.short_edges} (not listed)")
        L.append(f"wall ends extended to the wall ahead (gap under {END_TOL:g} m): "
                 f"{len(self.extended)}")
        L += [f"  {w} end at {_fmt(p)} extended by {d:.3f} m" for w, p, d in self.extended]
        L.append(f"doors not placed: {len(self.bad_doors)}")
        L += [f"  {s}" for s in self.bad_doors]
        L.append("spaces no door and no zero-thickness boundary joins to the rest of their unit "
                 f"(the unit's largest group of joined spaces): {len(self.cut_off)}")
        L += [f"  {nm} at ({p[0]:.2f}, {p[1]:.2f})" for _, nm, p in self.cut_off]
        return "\n".join(L)


def _fixed(inst):
    """(outline, given core polygons with types): all the instance contributes to the drawing."""
    import shapely
    from shapely.geometry import Polygon
    G = grader()
    out = Polygon(inst["outline"])
    if not out.is_valid:
        out = max(_parts(out.buffer(0)), key=lambda q: q.area)
    cores = []
    for c in inst["cores"]:
        g = G.to_poly(c["polygon"])
        cores.append((c["type"], g if g.is_valid else shapely.make_valid(g)))
    return out, cores


def convert(inst, spec):
    """(answer dict in the grader's schema, Report). spec is parse_spec's output, or a raw dict
    that parse_spec accepts."""
    import shapely
    from shapely.geometry import LineString, Point, Polygon
    spec = parse_spec(spec, inst)  # idempotent on its own output
    outline, cores = _fixed(inst)
    rep = Report()

    # every wall the floor has: (path, thickness), all drawn by the model
    walls = [(w["path"], w["thickness"]) for w in spec["walls"]]
    own = {}   # the solid each wall contributes (band, mitre patches, end fills), for the answer
    for wi, (p, t) in enumerate(walls):
        if t > 0:
            own[wi] = [_band(p, t)]
    solid = [g for gs in own.values() for g in gs]
    fac = spec["facade"]
    inner = outline.buffer(-fac, join_style="mitre", mitre_limit=10.0) if fac > 0 else outline
    if fac > 0:
        solid.append(outline.difference(inner))
    # mitre patches where two wall ends meet
    ends = [(p, u, t, wi) for wi, (path, t) in enumerate(walls) if t > 0 and not _closed(path)
            for p, u in _ends(path)]
    for i in range(len(ends)):
        for j in range(i + 1, len(ends)):
            (p1, u1, t1, w1), (p2, u2, t2, w2) = ends[i], ends[j]
            if w1 != w2 and math.dist(p1, p2) <= JOIN_TOL:
                m = _mitre_patch(p1, u1, t1, u2, t2)
                if m is not None and not m.is_empty:
                    solid.append(m)
                    own[w1].append(m)
    solid += [g for _, g in cores]
    # a zero-thickness boundary cuts as a hairline band LINE_T wide, extended by LINE_REACH at
    # both ends so that an end drawn on a wall face or another boundary meets it despite
    # rounding; the hairline vanishes when the answer is rounded to 0.001 m
    solid += [_extend(p, LINE_REACH).buffer(LINE_T / 2, cap_style="flat") for p, t in walls if t == 0]
    S = shapely.union_all(solid) if solid else Polygon()
    # wall ends that stop just short of the walls ahead: the gap is closed and reported
    filled, fills = set(), []
    for p, u, t, wi in ends:
        hit = _end_fill(p, u, t, S, outline)
        if hit is not None:
            fills.append(hit[0])
            own[wi].append(hit[0])
            filled.add((wi, p))
            rep.extended.append((f"walls[{wi}]", [p[0], p[1]], hit[1]))
    if fills:
        from shapely.geometry import MultiPolygon
        S = shapely.union_all([MultiPolygon(_parts(g)) for g in (S, *fills)], grid_size=SNAP)
    free = shapely.set_precision(outline.difference(S), SNAP)
    faces = [f for f in _parts(free) if f.area > 1e-9]
    # each face on the answer's 0.001 m grid; snap rounding closes the hairlines of
    # zero-thickness boundaries and keeps the polygon valid
    snapped = []
    for f in faces:
        ps = _parts(shapely.set_precision(f, OUT_GRID).simplify(2 * OUT_GRID))
        if ps:
            snapped.append((f, max(ps, key=lambda q: q.area)))
    faces = [f for f, _ in snapped]
    out_poly = [q for _, q in snapped]

    # labels
    owner = {}
    for li, lb in enumerate(spec["labels"]):
        pt = Point(lb["at"])
        hit = [fi for fi, f in enumerate(faces) if f.covers(pt)]
        desc = f"labels[{li}] {lb['type']}" + (f" of unit {lb['unit']}" if lb["unit"] is not None else "")
        if not hit:
            where = ("in a given core" if any(g.covers(pt) for _, g in cores) else
                     "outside the outline" if not outline.covers(pt) else "inside a wall")
            rep.bad_labels.append(f"{desc} at {_fmt(lb['at'])} lies in no space ({where})")
            rep.labels_in_no_space += 1
            continue
        fi = hit[0]
        if fi in owner:
            rep.bad_labels.append(f"{desc} at {_fmt(lb['at'])} falls in a face already labelled "
                                  f"by labels[{owner[fi]}]")
            rep.second_labels += 1
            continue
        owner[fi] = li

    # names: "unit k type [n]", "corridor [n]"
    def base(lb):
        return f"unit {lb['unit']} {lb['type']}" if lb["unit"] is not None else "corridor"
    placed = sorted(owner.items(), key=lambda kv: kv[1])
    count = {}
    for _, li in placed:
        count[base(spec["labels"][li])] = count.get(base(spec["labels"][li]), 0) + 1
    seen, name = {}, {}
    for fi, li in placed:
        b = base(spec["labels"][li])
        seen[b] = seen.get(b, 0) + 1
        name[fi] = b if count[b] == 1 else f"{b} {seen[b]}"

    units = [{"unit_index": k, "rooms": []} for k in range(inst["units"])]
    corridors = []
    for fi, li in placed:
        lb, f = spec["labels"][li], out_poly[fi]
        rep.rooms.append((name[fi], lb["type"], lb["unit"], f.area))
        if lb["unit"] is None:
            corridors.append(poly_json(f))
        else:
            units[lb["unit"]]["rooms"].append({"type": lb["type"], "polygon": poly_json(f)})
    for fi, f in enumerate(faces):
        if fi in owner:
            continue
        rep.unlabelled_area += f.area
        if f.area < SMALL_FACE:
            rep.small_unlabelled += 1
        else:
            p = f.representative_point()
            rep.unlabelled.append({"at": [round(p.x, 2), round(p.y, 2)], "area": f.area})
    for q in inst["programme"]:
        k = q["unit_index"]
        net = sum(a for _, t, u, a in rep.rooms if u == k and t != "balcony")
        rep.units.append((k, net, q["net_area"]))

    # dangling wall ends (drawn walls only): an end touches when its end face (the end point
    # for a zero-thickness boundary) comes within JOIN_TOL of another solid or the outline
    others_cache = {}
    for wi, (path, t) in enumerate(walls):
        if _closed(path):
            continue
        rest = [(_band(p, tt) if tt > 0 else LineString(p)) for wj, (p, tt) in enumerate(walls)
                if wj != wi]
        if fac > 0:
            rest.append(outline.difference(inner))
        rest += [g for _, g in cores]
        R = others_cache.setdefault(wi, shapely.union_all(rest) if rest else None)
        for e, u in _ends(path):
            if (wi, e) in filled:
                continue
            pt = Point(e)
            n = (-u[1], u[0])
            face = (LineString([(e[0] + t / 2 * n[0], e[1] + t / 2 * n[1]),
                                (e[0] - t / 2 * n[0], e[1] - t / 2 * n[1])]) if t > 0 else pt)
            gap = min(outline.exterior.distance(face),
                      R.distance(face) if R is not None else math.inf)
            if gap > JOIN_TOL and outline.covers(pt):
                rep.dangling.append((wi, [e[0], e[1]], gap))

    ncore = {}
    for t, _ in cores:
        ncore[t] = ncore.get(t, 0) + 1
    seen_c, core_names = {}, []
    for t, _ in cores:
        seen_c[t] = seen_c.get(t, 0) + 1
        core_names.append(t if ncore[t] == 1 else f"{t} {seen_c[t]}")

    # contacts: a unit's space closer than the grader's WALL to a space of another unit, a
    # public corridor or a core, measured on the emitted polygons (what the grader reads)
    from shapely.ops import nearest_points
    G = grader()
    rep.contact_tol, rep.strip_simplify = G.WALL, G.ANGLE_SIMPLIFY
    sp = []   # (name, unit or None, polygon)
    for fi, li in placed:
        lb = spec["labels"][li]
        sp.append((name[fi], lb["unit"], out_poly[fi]))
    sp += [(core_names[k], None, g) for k, (_, g) in enumerate(cores)]
    for i, (na, ua, ga) in enumerate(sp):
        if ua is None:
            continue
        for j, (nb, ub, gb) in enumerate(sp):
            if j == i or ub == ua or (ub is not None and j < i):
                continue
            d = ga.distance(gb)
            if d < G.WALL:
                pa, pb = nearest_points(ga, gb)
                along = gb.boundary.intersection(ga.buffer(G.WALL)).length
                rep.contacts.append((na, nb, d, [(pa.x + pb.x) / 2, (pa.y + pb.y) / 2], along))
    # thin strips: sharp corners and short edges of each labelled space
    for fi, _ in placed:
        cs, short = strips(out_poly[fi], G.ANGLE_SIMPLIFY)
        rep.strips += [(name[fi], c, simp) for c, simp in cs]
        rep.short_edges += short

    # doors
    def unl(f):
        p = f.representative_point()
        return f"unlabelled face at ({p.x:.2f}, {p.y:.2f})"
    labelled_sp = ([(faces[fi], name[fi]) for fi, _ in placed]
                   + [(g, core_names[k]) for k, (_, g) in enumerate(cores)])
    unlabelled_sp = [(f, unl(f)) for fi, f in enumerate(faces) if fi not in name]
    door_out = []
    carriers = [(LineString(p), t) for p, t in walls if t > 0]
    if fac > 0:
        mid = outline.buffer(-fac / 2, join_style="mitre", mitre_limit=10.0)
        carriers += [(LineString(list(q.exterior.coords)), fac) for q in _parts(mid)]

    def side(pt, nx, ny):
        """(distance, name) of what the door reaches on one side: the nearest labelled space,
        else the nearest unlabelled face, else the outside, within DOOR_REACH."""
        ray = LineString([(pt.x, pt.y), (pt.x + DOOR_REACH * nx, pt.y + DOOR_REACH * ny)])
        for group in (labelled_sp, unlabelled_sp):
            hit = None
            for g, nm in group:
                if g.intersects(ray):
                    s = pt.distance(g.intersection(ray))
                    if hit is None or s < hit[0]:
                        hit = (s, nm)
            if hit is not None:
                return hit
        if ray.intersects(outline.exterior):
            return (pt.distance(ray.intersection(outline.exterior)), "outside")
        return None

    for di, d in enumerate(spec["doors"]):
        pt, w = Point(d["at"]), d["width"]
        under = sorted(((ln.distance(pt) - t / 2, k) for k, (ln, t) in enumerate(carriers)
                        if ln.distance(pt) - t / 2 <= WALL_TOL))   # deepest first
        if not under:
            rep.bad_doors.append(f"doors[{di}] {d['kind']} at {_fmt(d['at'])} is not on a wall")
            continue
        found, why = None, None
        for _, k in under:   # the wall under the point; where walls meet, the first that spans two spaces
            cs = list(carriers[k][0].coords)
            segs = [LineString([cs[j], cs[j + 1]]) for j in range(len(cs) - 1)]
            (x0, y0), (x1, y1) = min(segs, key=lambda s: s.distance(pt)).coords
            L = math.hypot(x1 - x0, y1 - y0)
            ux, uy = (x1 - x0) / L, (y1 - y0) / L
            nx, ny = -uy, ux
            hits = [side(pt, nx, ny), side(pt, -nx, -ny)]
            if None in hits:
                why = why or f"no space within {DOOR_REACH:g} m on one side of its wall"
            elif hits[0][1] == hits[1][1]:
                why = why or f"both sides are the same space ({hits[0][1]})"
            else:
                found = (ux, uy, nx, ny, hits)
                break
        if found is None:
            rep.bad_doors.append(f"doors[{di}] {d['kind']} at {_fmt(d['at'])}: {why}")
            continue
        ux, uy, nx, ny, ((s1, a), (s2, b)) = found
        h = w / 2
        cx, cy = pt.x, pt.y
        poly = [(cx - h * ux + s1 * nx, cy - h * uy + s1 * ny), (cx + h * ux + s1 * nx, cy + h * uy + s1 * ny),
                (cx + h * ux - s2 * nx, cy + h * uy - s2 * ny), (cx - h * ux - s2 * nx, cy - h * uy - s2 * ny)]
        # unrounded, so that the opening keeps exactly the stated width
        door_out.append({"kind": d["kind"], "polygon": [[x, y] for x, y in poly],
                         "from": a, "to": b})
        rep.doors.append((di, d["kind"], w, a, b))

    # cut off: per unit, the spaces outside the unit's largest group of spaces joined by doors
    # and open connections, by the grader's own room graph (unit_room_graph)
    from collections import Counter
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    dgeoms = [G.door_geom(d)[0] for d in door_out]
    for k in range(inst["units"]):
        mine = [(name[fi], out_poly[fi]) for fi, li in placed
                if spec["labels"][li]["unit"] == k]
        n = len(mine)
        if n < 2:
            continue
        E = G.unit_room_graph([g for _, g in mine], dgeoms)
        Gm = coo_matrix(([1] * len(E), ([a for a, _ in E], [b for _, b in E])), shape=(n, n))
        nc, lab = connected_components(Gm, directed=False)
        if nc > 1:
            big = Counter(lab).most_common(1)[0][0]
            for a in range(n):
                if lab[a] != big:
                    p = mine[a][1].representative_point()
                    rep.cut_off.append((k, mine[a][0], [p.x, p.y]))

    # the walls as built: each drawn wall's solid (band, mitre patches it starts, end fills) and
    # the facade band, inside the outline, each with its stated thickness; the grader counts
    # them as covered floor and checks the thickness
    wall_out = []
    for wi, gs in own.items():
        for q in _parts(shapely.union_all(gs).intersection(outline)):
            if q.area > 1e-9:
                wall_out.append({"name": f"walls[{wi}]", "thickness": walls[wi][1],
                                 "polygon": poly_json(q)})
    if fac > 0:
        for q in _parts(outline.difference(inner)):
            wall_out.append({"name": "facade", "thickness": fac, "polygon": poly_json(q)})
    ans = {"units": units, "corridors": corridors, "doors": door_out, "walls": wall_out}
    return ans, rep


# ---------------------------------------------------------------- command line

def _instance(fid, cond, instances_dir):
    p = Path(instances_dir) / f"{fid}_{cond}.json"
    if not p.exists():
        raise FormatError(f"no instance file {p}")
    return json.loads(p.read_text(encoding="utf-8"))


NO_ANSWER = "no answer file exists"
NO_ANSWER_IN_TIME = "no answer in time"


def grade_spec(inst, text, cell=0.05, timed_out=False, ruleset=None):
    """The one path from a participant's text to a grade: parse_spec, convert, grade.evaluate.
    (evaluate result with a "format" entry, converted answer or None, Report or None).

    format holds the converter's defect counts (Report.defects) beside parse_error and
    converter_error. A text parse_spec refuses is graded as a parse failure at the grader's
    parse step with parse_spec's message; a floor the converter cannot build is the same, its
    error under converter_error. Nothing is repaired or rejected on geometry here. text None
    means the participant left no answer file; it is a parse failure with the message NO_ANSWER,
    or NO_ANSWER_IN_TIME when the run was stopped at the time limit (timed_out). An instance that carries structural walls raises ValueError: the wall-format prompt does not
    show them, so the output cannot be graded fairly against them. ruleset is grade.evaluate's."""
    _refuse_hidden_walls(inst)
    G = grader()
    fmt = {"parse_error": None, "converter_error": None}
    ans = rep = None
    try:
        if text is None:
            raise FormatError(NO_ANSWER_IN_TIME if timed_out else NO_ANSWER)
        ans, rep = convert(inst, parse_spec(text, inst))
    except FormatError as e:
        fmt["parse_error"] = str(e)
    except Exception as e:  # noqa: BLE001  a geometry the converter cannot handle
        fmt["converter_error"] = f"{type(e).__name__}: {e}"
    if ans is None:
        why = fmt["parse_error"] or f"the converter could not build this floor ({fmt['converter_error']})"
        r = G.evaluate(inst, "", cell, parse_error=why, ruleset=ruleset)
    else:
        fmt.update(rep.defects())
        r = G.evaluate(inst, json.dumps(ans), cell, ruleset=ruleset)
    r["format"] = fmt
    return r, ans, rep


def _refuse_hidden_walls(inst):
    if inst.get("structural_walls"):
        raise ValueError(
            f"instance {inst.get('floor_id')} {inst.get('condition')} carries structural walls that "
            "the wall-format prompt does not show, so it cannot be graded fairly; grade an instance "
            "set built without them (instances/rerun150)")


def grade_built(inst, ans, cell=0.05, ruleset=None):
    """The one path from a built floor to a grade: its reference layout `ans` (answers/<fid>.json)
    restated in the wall format by reverse.py, then grade_spec, exactly as a participant's answer
    reaches the grader (the first author, 2026-11-15). Grading the room polygons directly gives the walls
    between them no credit, so the exact tiling check would fail.
    (grade_spec's evaluate result, converted answer, Report, the wall-format dict).
    An instance that carries structural walls raises ValueError, as in grade_spec."""
    _refuse_hidden_walls(inst)
    G = grader()
    sys.modules.setdefault("walls", sys.modules[__name__])   # reverse.py does `from walls import`
    spec = _load("frontier_v1_walls_reverse", HERE / "reverse.py").reverse(ans, inst, G)
    r, out, rep = grade_spec(inst, json.dumps(spec), cell, ruleset=ruleset)
    return r, out, rep, spec


def convert_file(fid, cond, wall_path, out_path, instances_dir=V1 / "instances"):
    inst = _instance(fid, cond, instances_dir)
    try:
        text = Path(wall_path).read_text(encoding="utf-8", errors="replace")
    except OSError as e:
        raise FormatError(f"cannot read {wall_path}: {e.strerror}") from None
    spec = parse_spec(text, inst)
    ans, rep = convert(inst, spec)
    Path(out_path).write_text(json.dumps(ans), encoding="utf-8")
    return ans, rep


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("convert")
    c.add_argument("fid", type=int)
    c.add_argument("cond", choices=["given"])
    c.add_argument("walls")
    c.add_argument("--out", required=True)
    c.add_argument("--instances-dir", default=str(V1 / "instances"))
    k = sub.add_parser("check", help="the converter report of a draft only: geometry facts, no grade")
    k.add_argument("fid", type=int)
    k.add_argument("cond", choices=["given"])
    k.add_argument("walls")
    k.add_argument("--instances-dir", default=str(V1 / "instances"))
    a = ap.parse_args(argv)
    try:
        if a.cmd == "check":
            inst = _instance(a.fid, a.cond, a.instances_dir)
            try:
                text = Path(a.walls).read_text(encoding="utf-8", errors="replace")
            except OSError as e:
                raise FormatError(f"cannot read {a.walls}: {e.strerror}") from None
            _, rep = convert(inst, parse_spec(text, inst))
        else:
            _, rep = convert_file(a.fid, a.cond, a.walls, a.out, a.instances_dir)
    except FormatError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except Exception as e:  # noqa: BLE001  a geometry the converter cannot handle
        print(f"error: the converter could not build this floor ({type(e).__name__}: {e})",
              file=sys.stderr)
        return 2
    print(rep.text())
    return 0


if __name__ == "__main__":
    sys.exit(main())
