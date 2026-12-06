import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from build import (P0, build, LABELS, DOORS, to_world, OUT, CORES, POLY_R, CORES_R)

R = lambda p: [round(c, 2) for c in to_world(p)]

def export(P):
    walls = [{"path": [R(p) for p in path], "thickness": th} for path, th in build(P)]
    labels = []
    for lab in LABELS:
        d = {"at": R(lab['at']), "type": lab['type']}
        if lab.get('unit') is not None:
            d["unit"] = lab['unit']
        labels.append(d)
    doors = [{"at": R(d[0]), "width": d[1], "kind": d[2]} for d in DOORS]
    return {"facade": P['F'], "walls": walls, "labels": labels, "doors": doors}

def verify(js):
    """independent check in world coordinates on the rounded output"""
    poly = Polygon(js_outline)
    F = js['facade']
    bands = [LineString(w['path']).buffer(w['thickness']/2.0, cap_style=2, join_style=2)
             for w in js['walls'] if w['thickness'] > 0]
    facade = poly.difference(poly.buffer(-F))
    cores = [Polygon(c[1]) for c in CORES]
    solid = unary_union(bands + [facade] + cores)
    free = poly.difference(solid)
    comps = [g for g in (free.geoms if free.geom_type == 'MultiPolygon' else [free]) if g.area > 1e-6]
    tot = {}; rows = []; used = set()
    for lab in js['labels']:
        pt = Point(lab['at'])
        hit = [i for i, g in enumerate(comps) if g.contains(pt)]
        if not hit:
            rows.append((lab, 0.0, 'LABEL IN WALL')); continue
        i = hit[0]; used.add(i); a = comps[i].area
        rows.append((lab, a, 'ok'))
        if 'unit' in lab:
            tot[lab['unit']] = tot.get(lab['unit'], 0) + a
    for lab, a, st in rows:
        print(f"  {lab['type']:10s} u{lab.get('unit','-')} {a:7.2f} {st}")
    print('  NET', {k: round(v, 2) for k, v in tot.items()})
    unlab = [(i, g.area) for i, g in enumerate(comps) if i not in used]
    print('  unlabeled', round(sum(a for _, a in unlab), 4),
          [(round(a, 3), tuple(round(x, 2) for x in comps[i].bounds)) for i, a in sorted(unlab, key=lambda x: -x[1])[:5]])
    # door check
    name = {}
    for lab in js['labels']:
        pt = Point(lab['at'])
        for i, g in enumerate(comps):
            if g.contains(pt):
                name[i] = f"{lab['type']}{lab.get('unit','')}"
    bad = 0
    for d, dr in zip(js['doors'], DOORS):
        u, v = dr[0]; ax = dr[3]; off = 0.25
        p1 = to_world((u-off, v) if ax == 'v' else (u, v-off))
        p2 = to_world((u+off, v) if ax == 'v' else (u, v+off))
        i1 = [i for i, g in enumerate(comps) if g.contains(Point(p1))]
        i2 = [i for i, g in enumerate(comps) if g.contains(Point(p2))]
        n1 = name.get(i1[0], 'core/wall') if i1 else 'WALL'
        n2 = name.get(i2[0], 'core/wall') if i2 else 'WALL'
        ok = bool(i1) and bool(i2) and i1[0] != i2[0]
        if not ok:
            bad += 1
            print('  door', d, n1, n2, '**CHECK**')
    print('  doors flagged:', bad)
    # wall endpoints inside plate?
    out = 0
    for w in js['walls']:
        for p in w['path']:
            if not poly.buffer(0.02).contains(Point(p)):
                out += 1; print('  endpoint outside plate', p)
    print('  endpoints outside:', out)
    return tot

js_outline = OUT
if __name__ == '__main__':
    js = export(P0)
    with open('/home/agent/work/layout.json', 'w') as f:
        json.dump(js, f, separators=(',', ':'))
    verify(js)
