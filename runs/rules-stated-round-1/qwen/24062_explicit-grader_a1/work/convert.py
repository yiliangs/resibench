import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import STRtree

def wall_poly(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def convert(outline_pts, cores, layout):
    outline = Polygon(outline_pts)
    fac = layout['facade']
    interior = outline.buffer(-fac, join_style=2)
    walls = [wall_poly(w['path'], w['thickness']) for w in layout['walls']]
    core_polys = []
    for c in cores:
        p = c['polygon']
        if isinstance(p, dict):
            core_polys.append(Polygon(p['exterior'], p.get('holes', [])))
        else:
            core_polys.append(Polygon(p))
    solid = [w for w in walls if w.geom_type == 'Polygon'] + core_polys
    zero = [w for w in walls if w.geom_type != 'Polygon']
    blockers = unary_union(solid) if solid else Polygon()
    lines = [interior.boundary] + zero
    for g in solid:
        lines.append(g.boundary)
    noded = unary_union(lines)
    cand = list(polygonize(noded))
    parts = []
    for p in cand:
        rp = p.representative_point()
        if not interior.covers(rp):
            continue
        if not blockers.is_empty and blockers.covers(rp):
            continue
        parts.append(p)
    rooms = []
    for lab in layout['labels']:
        pt = Point(lab['at'])
        hit = [p for p in parts if p.covers(pt)]
        if not hit:
            rooms.append({'label': lab, 'poly': None, 'area': 0.0})
        else:
            p = max(hit, key=lambda q: q.area)
            rooms.append({'label': lab, 'poly': p, 'area': p.area})
    return outline, interior, parts, rooms, core_polys, walls

def report(outline_pts, cores, layout, verbose=True):
    outline, interior, parts, rooms, core_polys, walls = convert(outline_pts, cores, layout)
    labeled = unary_union([r['poly'] for r in rooms if r['poly'] is not None])
    wall_area = unary_union([w for w in walls if w.geom_type == 'Polygon']).intersection(outline).area
    core_area = unary_union(core_polys).intersection(outline).area
    facade_band = outline.difference(interior)
    covered = unary_union([labeled, facade_band, unary_union([w for w in walls if w.geom_type=='Polygon']).intersection(outline), unary_union(core_polys).intersection(outline)])
    unused = outline.area - covered.area
    if verbose:
        print('outline %.2f interior %.2f walls %.2f cores %.2f unused %.2f (%.1f%%)' % (
            outline.area, interior.area, wall_area, core_area, unused, 100*unused/outline.area))
        for r in rooms:
            lab = r['label']
            print('  %-10s u=%s  area %.2f  %s' % (lab['type'], lab.get('unit'), r['area'], 'MISSING' if r['poly'] is None else ''))
        # unlabeled parts
        for p in parts:
            if not any(r['poly'] is not None and r['poly'].equals(p) for r in rooms):
                print('  UNLABELED part area %.3f at %s' % (p.area, [round(v,2) for v in p.representative_point().coords[0]]))
    return rooms, unused

if __name__ == '__main__':
    ex_outline = [[0,0],[14,0],[14,9],[0,9]]
    ex = {"facade": 0.2,
     "walls": [{"path": [[6, 0], [6, 9]], "thickness": 0.2},
               {"path": [[11.5, 0], [11.5, 9]], "thickness": 0.2},
               {"path": [[0, 4.5], [6, 4.5]], "thickness": 0.12},
               {"path": [[6, 5.5], [11.5, 5.5]], "thickness": 0.12},
               {"path": [[9, 5.5], [9, 9]], "thickness": 0.12},
               {"path": [[6, 3.5], [11.5, 3.5]], "thickness": 0}],
     "labels": [{"at": [3, 2.3], "type": "living", "unit": 0},
                {"at": [3, 6.7], "type": "bedroom", "unit": 0},
                {"at": [8.7, 1.8], "type": "kitchen", "unit": 0},
                {"at": [8.7, 4.5], "type": "corridor", "unit": 0},
                {"at": [7.5, 7.2], "type": "bathroom", "unit": 0},
                {"at": [10.2, 7.2], "type": "storeroom", "unit": 0},
                {"at": [12.7, 4.5], "type": "corridor"}],
     "doors": [{"at": [11.5, 4.5], "width": 1.0, "kind": "entrance"},
               {"at": [6, 4.0], "width": 0.8, "kind": "room"},
               {"at": [6, 5.0], "width": 0.8, "kind": "room"},
               {"at": [7.5, 5.5], "width": 0.8, "kind": "room"},
               {"at": [10.2, 5.5], "width": 0.8, "kind": "room"}]}
    rooms, unused = report(ex_outline, [], ex)
    print('unit0 net', sum(r['area'] for r in rooms if r['label'].get('unit') == 0))
