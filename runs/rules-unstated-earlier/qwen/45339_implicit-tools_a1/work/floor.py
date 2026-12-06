"""Build wall/label/door spec in rotated (s,t) frame -> world JSON, then check."""
import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString, MultiPolygon
from shapely.ops import unary_union
from geo import INP, OUT, CORES, PLATE, to_st, to_xy

FACADE = 0.3
CORE_POLYS = [Polygon(c['polygon']) for c in CORES]
FACADE_BAND = PLATE.difference(PLATE.buffer(-FACADE, join_style=2))
INNER = PLATE.buffer(-FACADE, join_style=2)
ST_PLATE = Polygon([to_st(p) for p in OUT])


def ext(pt, d, back=0.12):
    """extend a wall end from pt along direction d until `back` metres short of the outline"""
    import math as _m
    n = _m.hypot(*d)
    d = (d[0] / n, d[1] / n)
    ray = LineString([pt, (pt[0] + d[0] * 60, pt[1] + d[1] * 60)])
    inter = ray.intersection(ST_PLATE.boundary)
    pts = []
    if inter.is_empty:
        return pt
    gs = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in gs:
        cc = g.coords if hasattr(g, 'coords') else [g.coords[0]]
        for c in cc:
            dist = _m.hypot(c[0] - pt[0], c[1] - pt[1])
            if dist > 1e-6:
                pts.append(dist)
    if not pts:
        return pt
    dd = min(pts) - back
    return (round(pt[0] + d[0] * dd, 3), round(pt[1] + d[1] * dd, 3))


def build(walls, labels, doors):
    """walls: (path_st, thickness); labels: (pt_st, type, unit|None); doors: (pt_st, width, kind, dir_st)"""
    W = [{'path': [list(to_xy(p)) for p in path], 'thickness': th} for path, th in walls]
    L = []
    for pt, typ, unit in labels:
        d = {'at': list(to_xy(pt)), 'type': typ}
        if unit is not None:
            d['unit'] = unit
        L.append(d)
    D = [{'at': list(to_xy(pt)), 'width': w, 'kind': k} for pt, w, k, dr in doors]
    return {'facade': FACADE, 'walls': W, 'labels': L, 'doors': D}


def regions(spec):
    wp = []
    zero = []
    for w in spec['walls']:
        ls = LineString(w['path'])
        if w['thickness'] > 0:
            wp.append(ls.buffer(w['thickness'] / 2, cap_style=2, join_style=2))
        else:
            zero.append(ls)
    solid = unary_union(wp + CORE_POLYS + [FACADE_BAND])
    free = PLATE.difference(solid)
    if zero:
        free = free.difference(unary_union(zero).buffer(1e-6, cap_style=2))
    parts = [g for g in (free.geoms if hasattr(free, 'geoms') else [free]) if g.area > 0.05]
    return parts, solid


def report(spec, verbose=True):
    parts, solid = regions(spec)
    info = []
    for lab in spec['labels']:
        p = Point(lab['at'])
        hit = [g for g in parts if g.contains(p)]
        if len(hit) != 1:
            info.append((lab, None, len(hit)))
        else:
            info.append((lab, hit[0], 1))
    used = set()
    counted = set()
    lines = []
    tot = {}
    for lab, g, n in info:
        if g is None:
            lines.append(f"!! label {lab} hits {n} regions")
            continue
        used.add(id(g))
        facade_len = g.boundary.intersection(FACADE_BAND.buffer(0.001)).length
        bb = g.bounds
        stb = [to_st((bb[0], bb[1])), to_st((bb[2], bb[3]))]
        lines.append(f"{lab['type']:9s} u={str(lab.get('unit')):4s} area={g.area:6.2f} facade={facade_len:5.2f} st~{[(round(p[0],2),round(p[1],2)) for p in stb]}")
        k = lab.get('unit')
        if id(g) not in counted:
            counted.add(id(g))
            tot[k] = tot.get(k, 0) + g.area
    unlab = [g for g in parts if id(g) not in used]
    for g in unlab:
        lines.append(f"UNLABELLED area={g.area:6.2f} bounds={tuple(round(v,2) for v in g.bounds)} centroid={tuple(round(v,2) for v in g.centroid.coords[0])}")
    lines.append(f"totals: {({str(k): round(v,2) for k,v in tot.items()})}")
    lines.append(f"unused: {round(sum(g.area for g in unlab),2)}  labelled: {round(sum(v for v in tot.values()),2)}")
    if verbose:
        print('\n'.join(lines))
    return parts, info, unlab, tot


def name_map(spec, parts):
    nm = {}
    for lab in spec['labels']:
        p = Point(lab['at'])
        for i, g in enumerate(parts):
            if g.contains(p):
                nm[i] = (lab['type'], lab.get('unit'))
    return nm


def door_check(spec):
    parts, solid = regions(spec)
    nm = name_map(spec, parts)
    out = []
    for d in spec['doors']:
        p = Point(d['at'])
        # find wall containing point
        cand = [w for w in spec['walls'] if LineString(w['path']).distance(p) < 0.02 and w['thickness'] > 0]
        if not cand:
            out.append(f"!! door {d} not on a wall centreline")
            continue
        w = min(cand, key=lambda w: LineString(w['path']).distance(p))
        ls = LineString(w['path'])
        s = ls.project(p)
        # tangent
        eps = 0.01
        a = ls.interpolate(max(0, s - eps)); b = ls.interpolate(min(ls.length, s + eps))
        tx, ty = b.x - a.x, b.y - a.y
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        off = w['thickness'] / 2 + 0.06
        side = []
        for sgn in (1, -1):
            q = Point(p.x + sgn * nx * off, p.y + sgn * ny * off)
            hit = [i for i, g in enumerate(parts) if g.contains(q)]
            side.append(hit[0] if len(hit) == 1 else None)
        # opening ends clear of other walls / wall ends?
        ends = []
        for sgn in (1, -1):
            q = Point(p.x + sgn * tx * d['width'] / 2, p.y + sgn * ty * d['width'] / 2)
            ends.append(ls.distance(q) < 0.02 and 0.02 < ls.project(q) < ls.length - 0.02)
        out.append(f"door {d['kind']:8s} at {d['at']} w={d['width']} sides={[nm.get(s) for s in side]} ends_ok={ends}")
    print('\n'.join(out))
    return parts


def full_check(spec):
    """connectivity, daylight, demising, min sizes"""
    parts, solid = regions(spec)
    nm = name_map(spec, parts)
    problems = []
    seen_lab = {}
    for lab in spec['labels']:
        p = Point(lab['at'])
        hits = [i for i, g in enumerate(parts) if g.contains(p)]
        if len(hits) != 1:
            problems.append(f"label {lab} hits {len(hits)} regions")
            continue
        i = hits[0]
        if i in seen_lab:
            problems.append(f"two labels in one space: {seen_lab[i]} and {lab['type']} u{lab.get('unit')}")
        seen_lab[i] = lab['type']
    for i, g in enumerate(parts):
        if i not in nm:
            problems.append(f"unlabelled region {g.area:.2f} at {tuple(round(v,2) for v in g.centroid.coords[0])}")
    # graph edges from doors
    edges = []
    for d in spec['doors']:
        p = Point(d['at'])
        cand = [w for w in spec['walls'] if w['thickness'] > 0 and LineString(w['path']).distance(p) < 0.02]
        if not cand:
            problems.append(f"door {d['at']} not on a wall")
            continue
        w = min(cand, key=lambda w: LineString(w['path']).distance(p))
        ls = LineString(w['path'])
        s = ls.project(p)
        a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
        tx, ty = b.x - a.x, b.y - a.y
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        off = w['thickness'] / 2 + 0.05
        side = []
        for sgn in (1, -1):
            q = Point(p.x + sgn * nx * off, p.y + sgn * ny * off)
            hit = [i for i, g in enumerate(parts) if g.contains(q)]
            if len(hit) == 1:
                side.append(hit[0])
            elif any(cp.contains(q) for cp in CORE_POLYS):
                side.append('core')
            else:
                side.append(None)
        if None in side:
            problems.append(f"door {d['at']} side not in a room: {side}")
            continue
        # door must fit between wall junctions: check the opening rectangle is fully inside this wall
        for sgn in (1, -1):
            q = Point(p.x + sgn * tx * (d['width'] / 2 + 0.02), p.y + sgn * ty * (d['width'] / 2 + 0.02))
            if ls.distance(q) > 0.02:
                problems.append(f"door {d['at']} opening runs off its wall")
        edges.append((side[0], side[1], 'door', d['kind']))
    # open (zero thickness) adjacency
    for w in spec['walls']:
        if w['thickness'] > 0:
            continue
        ls = LineString(w['path'])
        n = max(2, int(ls.length / 0.2))
        for k in range(n):
            s = ls.length * (k + 0.5) / n
            p = ls.interpolate(s)
            a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
            tx, ty = b.x - a.x, b.y - a.y
            nn = math.hypot(tx, ty); tx, ty = tx / nn, ty / nn
            side = []
            for sgn in (1, -1):
                q = Point(p.x - sgn * ty * 0.01, p.y + sgn * tx * 0.01)
                hit = [i for i, g in enumerate(parts) if g.contains(q)]
                side.append(hit[0] if len(hit) == 1 else None)
            if None not in side and side[0] != side[1]:
                ti, ui = nm.get(side[0], ('?', None)); tj, uj = nm.get(side[1], ('?', None))
                if ui != uj:
                    problems.append(f"units {ui}/{uj} open across zero wall ({ti}/{tj})")
                else:
                    edges.append((side[0], side[1], 'open', None))
    for i in range(len(parts)):
        for j in range(i + 1, len(parts)):
            shared = parts[i].boundary.intersection(parts[j].boundary).length
            if shared > 0.05:
                ti, ui = nm.get(i, ('?', None)); tj, uj = nm.get(j, ('?', None))
                if ui != uj:
                    problems.append(f"units {ui}/{uj} touch openly over {shared:.2f} m ({ti}/{tj})")
    # core touching
    for i, g in enumerate(parts):
        for cp in CORE_POLYS:
            L = g.boundary.intersection(cp.boundary).length
            if L > 0.05:
                problems.append(f"{nm.get(i)} touches core directly over {L:.2f} m")
    # connectivity per unit
    import collections
    adj = collections.defaultdict(set)
    for i, j, k, kk in edges:
        adj[i].add(j); adj[j].add(i)
    pub = [i for i in nm if nm[i][1] is None]
    if not any('core' in adj[i] for i in pub):
        problems.append('public corridor has no door to a staircase core')
    for u in sorted({nm[i][1] for i in nm if nm[i][1] is not None}):
        ids = [i for i in nm if nm[i][1] == u]
        ent = [e for e in edges if e[3] == 'entrance' and (nm.get(e[0], (None, None))[1] == u or nm.get(e[1], (None, None))[1] == u)]
        if not ent:
            problems.append(f"unit {u} has no entrance door")
            continue
        start = ent[0][0] if nm.get(ent[0], (None, None))[1] == u else ent[0][1]
        seen = {start}; stack = [start]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen and nm.get(y, (None, None))[1] == u:
                    seen.add(y); stack.append(y)
        miss = [nm[i] for i in ids if i not in seen]
        if miss:
            problems.append(f"unit {u} unreachable rooms: {miss}")
    # public corridor reaches stair
    for i in pub:
        touch = any(parts[i].boundary.intersection(cp.buffer(0.25)).length > 0.3 for cp in CORE_POLYS)
        if not touch:
            problems.append(f"public corridor {i} does not touch a core")
    # daylight + sizes
    for i, g in enumerate(parts):
        t, u = nm.get(i, ('?', None))
        fl = g.boundary.intersection(FACADE_BAND.buffer(0.002)).length
        if t in ('living', 'bedroom', 'kitchen', 'dining') and fl < 1.2:
            problems.append(f"{t} u{u} lacks facade (only {fl:.2f} m)")
        if t == 'bedroom' and g.area < 10:
            problems.append(f"bedroom u{u} small: {g.area:.2f}")
        if t == 'living' and g.area < 16:
            problems.append(f"living u{u} small: {g.area:.2f}")
        if t == 'bathroom' and g.area < 3.0:
            problems.append(f"bathroom u{u} small: {g.area:.2f}")
        if t == 'kitchen' and g.area < 6:
            problems.append(f"kitchen u{u} small: {g.area:.2f}")
    # wall containment / core overlap
    for k, w in enumerate(spec['walls']):
        if w['thickness'] <= 0:
            continue
        wp = LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2, join_style=2)
        out = wp.difference(PLATE).area
        if out > 0.002:
            problems.append(f"wall {k} sticks out of the outline by {out:.3f} m2")
        for cp in CORE_POLYS:
            ov = wp.intersection(cp).area
            if ov > 0.004:
                problems.append(f"wall {k} overlaps a core by {ov:.3f} m2")
    # door opening clearance from other walls
    for d in spec['doors']:
        p = Point(d['at'])
        cand = [w for w in spec['walls'] if w['thickness'] > 0 and LineString(w['path']).distance(p) < 0.02]
        if not cand:
            continue
        w = min(cand, key=lambda w: LineString(w['path']).distance(p))
        ls = LineString(w['path'])
        s = ls.project(p)
        a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
        tx, ty = b.x - a.x, b.y - a.y
        n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
        nx, ny = -ty, tx
        hw = d['width'] / 2; ht = w['thickness'] / 2
        rect = Polygon([(p.x + sx * tx * hw + sy * nx * ht, p.y + sx * ty * hw + sy * ny * ht)
                        for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
        for w2 in spec['walls']:
            if w2 is w or w2['thickness'] <= 0:
                continue
            wp2 = LineString(w2['path']).buffer(w2['thickness'] / 2, cap_style=2, join_style=2)
            ov = rect.intersection(wp2).area
            if ov > 0.004:
                problems.append(f"door {d['at']} opening clashes with another wall ({ov:.3f} m2)")
    print('PROBLEMS:' if problems else 'no problems found')
    for p in problems:
        print(' -', p)
    return problems


def svg(spec, path='/home/agent/work/plan.svg', scale=26):
    parts, info, unlab, tot = report(spec, verbose=False)
    minx, miny, maxx, maxy = PLATE.bounds
    W = (maxx - minx) * scale + 40; H = (maxy - miny) * scale + 40
    def T(p):
        return (round((p[0] - minx) * scale + 20, 2), round((maxy - p[1]) * scale + 20, 2))
    def poly(g, fill, stroke='#333', sw=0.6, op=1.0):
        r = []
        gs = g.geoms if hasattr(g, 'geoms') else [g]
        for gg in gs:
            pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in gg.exterior.coords)
            r.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{op}"/>')
        return ''.join(r)
    cols = {'living': '#ffe9b0', 'kitchen': '#ffd0a0', 'dining': '#fff2c8', 'bedroom': '#cfe4ff',
            'bathroom': '#d6f2e8', 'corridor': '#e8e8e8', 'storeroom': '#e6d8f0', 'balcony': '#dff5c8'}
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}"><rect width="{W}" height="{H}" fill="white"/>']
    s.append(poly(PLATE, '#ffffff', '#000', 1.2))
    for lab, g, n in info:
        if g is None:
            continue
        c = cols.get(lab['type'], '#eee')
        if lab.get('unit') is None:
            c = '#dcdcdc'
        s.append(poly(g, c))
    for g in unlab:
        s.append(poly(g, '#ff9a9a'))
    for cp in CORE_POLYS:
        s.append(poly(cp, '#8a8a8a'))
    for w in spec['walls']:
        pts = ' '.join(f'{T(p)[0]},{T(p)[1]}' for p in w['path'])
        th = max(w['thickness'] * scale, 0.8)
        s.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{th}" stroke-linecap="butt"/>')
    for d in spec['doors']:
        x, y = T(d['at'])
        s.append(f'<circle cx="{x}" cy="{y}" r="{d["width"]*scale/2}" fill="none" stroke="{"#c00" if d["kind"]=="entrance" else "#06c"}" stroke-width="1.6"/>')
    for lab, g, n in info:
        pt = g.centroid if g is not None and g.contains(g.centroid) else Point(lab['at'])
        x, y = T((pt.x, pt.y))
        txt = lab['type'] + (f" {lab['unit']}" if lab.get('unit') is not None else ' pub')
        ar = f"{g.area:.1f}" if g is not None else '?'
        s.append(f'<text x="{x}" y="{y}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#111">{txt}</text>')
        s.append(f'<text x="{x}" y="{y+12}" font-size="10" font-family="sans-serif" text-anchor="middle" fill="#555">{ar}</text>')
    s.append('</svg>')
    open(path, 'w').write(''.join(s))


def dump(spec, path='/home/agent/work/layout.json'):
    open(path, 'w').write(json.dumps(spec))
