import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split, polygonize
from shapely import affinity
from geom import DATA, outline, to_local, to_world

FACADE = 0.3

def wall_band(path, t):
    if t <= 0:
        return None
    ls = LineString(path)
    return ls.buffer(t / 2.0, cap_style=2, join_style=2)

def build(walls, labels, doors, verbose=True, O=None, core_polys=None):
    """walls/labels/doors in LOCAL coords. Returns report dict."""
    O = O if O is not None else outline
    inner = O.buffer(-FACADE, join_style=2)
    facade_band = O.difference(inner)
    cores = core_polys if core_polys is not None else [Polygon(c['polygon']) for c in DATA['cores']]
    bands = []
    zero_lines = []
    for w in walls:
        b = wall_band(w['path'], w['thickness'])
        if b is None:
            zero_lines.append(LineString(w['path']))
        else:
            bands.append(b)
    wall_union = unary_union(bands) if bands else Polygon()
    usable = inner.difference(wall_union)
    for c in cores:
        usable = usable.difference(c)
    # zero-thickness lines: hairline cut separates spaces, but they stay openly connected
    for zl in zero_lines:
        usable = usable.difference(zl.buffer(0.004, cap_style=2))
    comps = [g for g in (usable.geoms if usable.geom_type == 'MultiPolygon' else [usable]) if g.area > 0.05]
    # assign labels
    lab_of = {}
    for i, lab in enumerate(labels):
        p = Point(lab['at'])
        hit = [j for j, c in enumerate(comps) if c.covers(p)]
        if len(hit) != 1:
            lab_of[i] = None
            if verbose: print(f"LABEL {i} {lab} -> {len(hit)} components!!")
        else:
            lab_of[i] = hit[0]
    comp_labels = {}
    for i, j in lab_of.items():
        if j is not None:
            comp_labels.setdefault(j, []).append(labels[i])
    # open-plan edges across zero-thickness lines
    open_edges = []
    for zl in zero_lines:
        zb = zl.buffer(0.03, cap_style=2)
        touch = [j for j, c in enumerate(comps) if c.intersection(zb).area > 0.01]
        for a in range(len(touch)):
            for b in range(a + 1, len(touch)):
                open_edges.append((touch[a], touch[b]))
    # door connectivity
    edges = []
    for d in doors:
        p = np.array(d['at'], float)
        # find wall containing point
        best = None
        for w in walls:
            ls = LineString(w['path'])
            if ls.distance(Point(p)) < 0.06:
                best = w
                break
        if best is None:
            if verbose: print(f"DOOR {d} not on any wall")
            continue
        ls = LineString(best['path'])
        # direction at nearest point
        proj = ls.project(Point(p))
        eps = 0.05
        pa = np.array(ls.interpolate(max(0, proj - eps)).coords[0])
        pb = np.array(ls.interpolate(min(ls.length, proj + eps)).coords[0])
        dirv = pb - pa
        dirv /= np.linalg.norm(dirv)
        nrm = np.array([-dirv[1], dirv[0]])
        t = max(best['thickness'], 0.02) + 0.14
        hw = d['width'] / 2.0
        rect = Polygon([p - dirv * hw - nrm * t / 2, p + dirv * hw - nrm * t / 2,
                        p + dirv * hw + nrm * t / 2, p - dirv * hw + nrm * t / 2])
        touch = [j for j, c in enumerate(comps) if c.intersection(rect).area > 0.004]
        core_touch = [k for k, c in enumerate(cores) if c.intersection(rect).area > 0.004]
        edges.append((d, touch, core_touch))
        if verbose and len(touch) != 2 and not core_touch:
            print(f"DOOR {d} touches {len(touch)} comps, cores {core_touch}")
    # per-unit areas
    unit_areas = {}
    room_counts = {}
    for j, labs in comp_labels.items():
        for lab in labs:
            u = lab.get('unit')
            typ = lab['type']
            if u is not None and typ != 'balcony':
                unit_areas[u] = unit_areas.get(u, 0) + comps[j].area / len(labs)
            room_counts.setdefault(u, []).append(typ)
    unlabeled = [j for j in range(len(comps)) if j not in comp_labels]
    if verbose:
        print('--- components ---')
        for j, c in enumerate(comps):
            ls = comp_labels.get(j, [])
            print(j, round(c.area, 2), [ (l['type'], l.get('unit')) for l in ls ], 'centroid', [round(v,2) for v in c.centroid.coords[0]])
        print('--- unit net areas ---')
        for u in sorted(unit_areas):
            print(u, round(unit_areas[u], 2), 'target', DATA['programme'][u]['net_area'])
        print('unlabeled area:', round(sum(comps[j].area for j in unlabeled), 2))
    return dict(comps=comps, comp_labels=comp_labels, edges=edges, unit_areas=unit_areas,
                labels=labels, lab_of=lab_of, facade_band=facade_band, cores=cores, walls=walls,
                open_edges=open_edges)

def check_connectivity(rep):
    comps, edges = rep['comps'], rep['edges']
    comp_labels = rep['comp_labels']
    # graph
    adj = {j: set() for j in range(len(comps))}
    for d, touch, ct in edges:
        if len(touch) == 2:
            adj[touch[0]].add(touch[1]); adj[touch[1]].add(touch[0])
    for a, b in rep.get('open_edges', []):
        adj[a].add(b); adj[b].add(a)
    def unit_of(j):
        ls = comp_labels.get(j, [])
        us = set(l.get('unit') for l in ls)
        return us
    problems = []
    public = [j for j, ls in comp_labels.items() if any(l['type'] == 'corridor' and l.get('unit') is None for l in ls)]
    for u in range(DATA['units']):
        mine = [j for j, ls in comp_labels.items() if any(l.get('unit') == u for l in ls)]
        ent = [ (d,t) for d,t,ct in edges if d['kind'] == 'entrance' and len(t) == 2 and
                (any(l.get('unit') == u for l in comp_labels.get(t[0], [])) != any(l.get('unit') == u for l in comp_labels.get(t[1], []))) and
                (any(l.get('unit') == u for l in comp_labels.get(t[0], [])) or any(l.get('unit') == u for l in comp_labels.get(t[1], []))) ]
        if not ent:
            problems.append(f'unit {u}: no entrance door')
            continue
        start = None
        for d, t in ent:
            for j in t:
                if any(l.get('unit') == u for l in comp_labels.get(j, [])):
                    start = j
        seen = {start}; stack = [start]
        while stack:
            x = stack.pop()
            for y in adj[x]:
                if y not in seen and any(l.get('unit') == u for l in comp_labels.get(y, [])):
                    seen.add(y); stack.append(y)
        missing = [j for j in mine if j not in seen]
        if missing:
            problems.append(f'unit {u}: unreachable comps {[(comp_labels.get(j)) for j in missing]}')
        # entrance must connect to public corridor or staircase core
        okpub = False
        for d, t, ct in edges:
            if d['kind'] == 'entrance' and any(l.get('unit') == u for l in comp_labels.get(t[0], []) if t) :
                pass
        for d, t, ct in edges:
            if d['kind'] != 'entrance': continue
            us0 = any(l.get('unit') == u for l in comp_labels.get(t[0], [])) if len(t) > 0 else False
            us1 = any(l.get('unit') == u for l in comp_labels.get(t[1], [])) if len(t) > 1 else False
            if us0 != us1:
                other = t[1] if us0 else t[0]
                if other in public: okpub = True
        if not okpub:
            problems.append(f'unit {u}: entrance not to public corridor')
    # public corridor to staircase
    stair_idx = [k for k, c in enumerate(DATA['cores']) if c['type'] == 'staircase']
    stair_conn = any(ct and any(k in stair_idx for k in ct) and any(j in public for j in t) for d, t, ct in edges)
    if not stair_conn:
        problems.append('public corridor not connected to staircase via door')
    # daylight: bedrooms/living/kitchen touch facade band
    fb = rep['facade_band']
    for j, ls in comp_labels.items():
        for l in ls:
            if l['type'] in ('living', 'bedroom', 'kitchen') and l.get('unit') is not None:
                if comps[j].distance(fb) > 0.02:
                    problems.append(f"no facade: {l}")
    return problems
