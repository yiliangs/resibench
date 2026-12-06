import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INP['outline'])

def core_polys():
    ps = []
    for c in INP['cores']:
        p = c['polygon']
        if isinstance(p, dict):
            ps.append(Polygon(p['exterior'], p.get('holes', [])))
        else:
            ps.append(Polygon(p))
    return ps

CORES = core_polys()

def wall_band(w):
    t = w['thickness']
    path = w['path']
    if t == 0:
        return LineString(path).buffer(0.004, cap_style=2, join_style=2)
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

def components(layout, eps=0.004):
    f = layout['facade']
    inner = OUTLINE.buffer(-f, join_style=2)
    bands = [wall_band(w) for w in layout['walls']]
    used = inner
    for c in CORES:
        used = used.difference(c)
    for b in bands:
        used = used.difference(b)
    polys = []
    if used.is_empty:
        return polys, inner
    geoms = list(used.geoms) if isinstance(used, (MultiPolygon,)) else [used]
    for g in geoms:
        if isinstance(g, Polygon) and g.area > 0.02:
            polys.append(g)
    return polys, inner

def evaluate(layout, verbose=True):
    polys, inner = components(layout)
    labels = layout['labels']
    assign = {}
    problems = []
    for i, lab in enumerate(labels):
        pt = Point(lab['at'])
        hit = [j for j, p in enumerate(polys) if p.covers(pt)]
        if len(hit) != 1:
            problems.append(f"label {i} {lab} hits {len(hit)} components")
        else:
            j = hit[0]
            if j in assign:
                problems.append(f"component {j} labeled twice: {assign[j]} and {lab}")
            assign[j] = lab
    totals = {}
    rows = []
    for j, p in enumerate(polys):
        lab = assign.get(j)
        if lab is None:
            problems.append(f"UNLABELED component area={p.area:.2f} bounds={tuple(round(v,2) for v in p.bounds)} rep={p.representative_point().coords[0]}")
            rows.append((None, None, p.area, 0.0, p.bounds))
            continue
        u = lab.get('unit')
        t = lab['type']
        if t != 'balcony':
            key = u if u is not None else 'public'
            totals[key] = totals.get(key, 0) + p.area
        # facade contact for habitable rooms
        touch = p.buffer(0.02).intersection(inner.boundary).length
        rows.append((u, t, p.area, touch, p.bounds))
    if verbose:
        for u, t, a, touch, b in sorted(rows, key=lambda r: (str(r[0]), str(r[1]))):
            print(f"unit={str(u):6} {str(t):10} area={a:7.2f} facade={touch:5.2f} bounds={tuple(round(v,2) for v in b)}")
        print("TOTALS:", {k: round(v, 2) for k, v in sorted(totals.items(), key=lambda kv: str(kv[0]))})
        for pr in problems:
            print("PROBLEM:", pr)
    return totals, problems, rows, polys, assign

def door_check(layout):
    polys, inner = components(layout)
    msgs = []
    for d in layout['doors']:
        pt = Point(d['at'])
        # find wall containing point
        onwall = None
        for w in layout['walls']:
            t = w['thickness']
            ls = LineString(w['path'])
            if ls.distance(pt) <= t/2 + 0.02:
                onwall = w
                break
        if onwall is None:
            msgs.append(f"door {d} not on any wall")
            continue
        # perpendicular direction: find nearest segment
        ls = LineString(onwall['path'])
        coords = list(ls.coords)
        best = None
        for a, b in zip(coords[:-1], coords[1:]):
            seg = LineString([a, b])
            dd = seg.distance(pt)
            if best is None or dd < best[0]:
                best = (dd, a, b)
        _, a, b = best
        dx, dy = b[0]-a[0], b[1]-a[1]
        L = (dx*dx+dy*dy)**0.5
        nx, ny = -dy/L, dx/L
        off = onwall['thickness']/2 + 0.06
        p1 = Point(d['at'][0]+nx*off, d['at'][1]+ny*off)
        p2 = Point(d['at'][0]-nx*off, d['at'][1]-ny*off)
        def comp(p):
            for j, poly in enumerate(polys):
                if poly.covers(p):
                    return j
            return None
        c1, c2 = comp(p1), comp(p2)
        msgs.append(f"door {d['at']} w={d['width']} {d['kind']}: comps {c1} <-> {c2}")
    return msgs

if __name__ == '__main__':
    layout = json.load(open(sys.argv[1]))
    evaluate(layout)
    print("--- doors ---")
    for m in door_check(layout):
        print(m)
