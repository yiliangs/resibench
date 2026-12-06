import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, linemerge
import shapely
from build import (FAC, WT, IT, LO, HI, clean, unit_polys, corridor_poly, w)
from plan import OUT, COREU, CORES, w, f
import rooms as R

def merge_rooms():
    return [{'unit': u, 'type': t, 'poly': p} for (u, t, p) in R.ROOMS]

def shared_edges(a, b):
    try:
        inter = a.boundary.intersection(b.boundary)
    except Exception:
        return []
    segs = []
    if inter.is_empty:
        return []
    parts = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for p in parts:
        if p.geom_type == 'LineString' and p.length > 0.25:
            segs.append(p)
        elif p.geom_type == 'MultiLineString':
            segs += [g for g in p.geoms if g.length > 0.25]
    return segs

def seg_mid(seg):
    p = seg.interpolate(0.5, normalized=True)
    return (p.x, p.y)

def ring_walls(poly, th):
    out = []
    geoms = poly.geoms if hasattr(poly, 'geoms') else [poly]
    for g in geoms:
        if g.geom_type != 'Polygon':
            continue
        for ring in [g.exterior] + list(g.interiors):
            cs = [[round(x, 2), round(y, 2)] for x, y in ring.coords]
            out.append({'path': cs, 'thickness': th})
    return out

# manual entrance doors: (unit, frameA u,v) on unit-corridor boundary wall
ENTR = {0: (19.0, LO-19.0), 1: (16.0, 10.5), 2: (26.0, LO-26.0),
        3: (35.0, LO-35.0), 4: (33.0, HI-33.0), 5: (41.4, -18.0)}

def build():
    rooms = merge_rooms()
    ups = unit_polys()
    corr = corridor_poly()
    walls = []
    for up in ups:
        walls += ring_walls(up, WT)
    walls += ring_walls(corr, WT)
    for c in CORES:
        walls += ring_walls(c, WT)
    # internal walls between rooms of same unit (exact grid edges)
    adj = {i: [] for i in range(len(rooms))}
    for i in range(len(rooms)):
        for j in range(i+1, len(rooms)):
            if rooms[i]['unit'] != rooms[j]['unit']:
                continue
            segs = shared_edges(rooms[i]['poly'], rooms[j]['poly'])
            if not segs:
                continue
            ti, tj = rooms[i]['type'], rooms[j]['type']
            open_kl = {ti, tj} == {'kitchen', 'living'}
            th = 0.0 if open_kl else IT
            for seg in segs:
                cs = [[round(x, 2), round(y, 2)] for x, y in seg.coords]
                walls.append({'path': cs, 'thickness': th})
            adj[i].append((j, segs, not open_kl))
            adj[j].append((i, segs, not open_kl))
    doors = []
    for u, (uu, vv) in ENTR.items():
        x, y = w(uu, vv)
        doors.append({'at': [round(x, 2), round(y, 2)], 'width': 1.0, 'kind': 'entrance'})
    # room doors BFS per unit rooted at hall
    for u in range(6):
        idxs = [i for i, r in enumerate(rooms) if r['unit'] == u]
        root = next((i for i in idxs if rooms[i]['type'] == 'corridor'), idxs[0])
        seen = {root}; stack = [root]
        while stack:
            cur = stack.pop()
            for (nb, segs, door) in adj[cur]:
                if nb in seen:
                    continue
                seen.add(nb); stack.append(nb)
                if door:
                    seg = max(segs, key=lambda s: s.length)
                    mx, my = seg_mid(seg)
                    doors.append({'at': [round(mx, 2), round(my, 2)], 'width': 0.85, 'kind': 'room'})
        if len(seen) != len(idxs):
            print('unit', u, 'disconnected', len(idxs)-len(seen))
    labels = []
    for r in rooms:
        p = r['poly'].representative_point()
        labels.append({'at': [round(p.x, 2), round(p.y, 2)], 'type': r['type'], 'unit': r['unit']})
    cp = corr.representative_point()
    labels.append({'at': [round(cp.x, 2), round(cp.y, 2)], 'type': 'corridor'})
    lay = {'facade': FAC, 'walls': walls, 'labels': labels, 'doors': doors}
    json.dump(lay, open('layout.json', 'w'))
    print('rooms', len(rooms), 'walls', len(walls), 'doors', len(doors))
    for u in range(6):
        rs = [r for r in rooms if r['unit'] == u]
        net = sum(r['poly'].area for r in rs if r['type'] != 'balcony')
        cnt = {}
        for r in rs:
            cnt[r['type']] = cnt.get(r['type'], 0) + 1
        rc = cnt.get('living', 0) + cnt.get('bedroom', 0) + 0.5*cnt.get('kitchen', 0)
        print(f'unit {u}: net~{net:.1f} rc {rc} {cnt}')
    return lay

if __name__ == '__main__':
    build()
