import json, math
import build as b
import rooms as r
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union

b.P.update(F=0.2, a=4.8, m=11.9, b=40.0, cw=1.25, e=0.6)

# doors in rotated frame: (x, y, width, kind, unit_or_None)
DOORS = [
 (11.0, 17.15, 1.0, 'entrance', 0),
 (10.3, 13.5, 0.9, 'room', 0),
 (11.7, 12.3, 0.8, 'room', 0),
 (11.7, 14.0, 0.8, 'room', 0),
 (11.7, 16.0, 0.8, 'room', 0),
 (15.9, 17.0, 1.0, 'entrance', 1),
 (20.0, 16.6, 0.9, 'room', 1),
 (26.5, 16.6, 0.9, 'room', 1),
 (17.5, 18.17, 0.8, 'room', 1),
 (22.0, 18.17, 0.8, 'room', 1),
 (28.2, 17.3, 0.8, 'room', 1),
 (28.2, 15.0, 0.8, 'room', 1),
 (20.0, 11.9, 1.0, 'entrance', 2),
 (20.0, 10.9, 0.9, 'room', 2),
 (26.0, 10.9, 0.9, 'room', 2),
 (29.5, 10.9, 0.8, 'room', 2),
 (33.0, 9.5, 0.8, 'room', 2),
 (36.0, 9.5, 0.8, 'room', 2),
 (37.4, 9.5, 0.8, 'room', 2),
 (36.8, 10.2, 0.8, 'room', 2),
 (37.4, 13.4, 0.8, 'room', 2),
 (40.8, 12.7, 1.0, 'entrance', 3),
 (42.0, 12.2, 0.9, 'room', 3),
 (46.0, 12.2, 0.8, 'room', 3),
 (47.0, 12.7, 0.8, 'room', 3),
 (43.8, 15.0, 0.8, 'room', 3),
 (45.0, 15.0, 0.8, 'room', 3),
 (42.0, 17.0, 0.8, 'room', 3),
 (48.6, 16.0, 0.8, 'room', 3),
 (41.0, 18.0, 0.8, 'room', 3),
 (5.7, 18.4, 1.0, 'entrance', 4),
 (3.0, 18.4, 0.9, 'room', 4),
 (5.2, 21.0, 0.8, 'room', 4),
 (6.2, 20.0, 0.8, 'room', 4),
 (6.2, 22.5, 0.8, 'room', 4),
 (5.2, 23.5, 0.8, 'room', 4),
 (1.0, 23.5, 0.8, 'room', 4),
]

def g(p):
    x, y = b.unrot(p)
    return [round(x, 2), round(y, 2)]

def build_output():
    regs = b.regions(b.P)
    walls = r.all_walls(regs)
    # labels: rooms
    labels = []
    for u in r.ROOMS:
        for typ, poly in r.room_polys(u, regs):
            if poly.is_empty or poly.area < 0.3:
                continue
            pt = poly.representative_point()
            labels.append({'at': g(pt.coords[0]), 'type': typ, 'unit': u})
    # corridor labels: one per connected corridor face (computed below); placeholder main
    labels.append({'at': g((22.0, 12.5)), 'type': 'corridor'})
    out_walls = [{'path': [g(p) for p in coords], 'thickness': t} for coords, t, tag in walls]
    out_doors = [{'at': g((x, y)), 'width': w, 'kind': k} for x, y, w, k, u in DOORS]
    return {'facade': b.P['F'], 'walls': out_walls, 'labels': labels, 'doors': out_doors}, regs, walls

def verify(regs, walls):
    inner = b.ROUT.buffer(-b.P['F'])
    cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
    cores = unary_union([gg for t, gg in b.CORES])
    free = inner.difference(unary_union(cuts)).difference(cores)
    parts = [p for p in (free.geoms if hasattr(free, 'geoms') else [free]) if p.area > 0.3]
    print('faces:', len(parts))
    # check each unit region matches a face
    for u in r.ROOMS:
        ur = regs[f'u{u}'].difference(b.facade_band(b.P))
        # find faces whose representative point lies in unit region
        uf = [p for p in parts if ur.contains(p.representative_point())]
        print(f'u{u}: region_net {b.net_region(regs[f"u{u}"], walls, b.P).area:.1f} faces {len(uf)} facearea {sum(p.area for p in uf):.1f}')
    corr = regs['corridor'].difference(b.facade_band(b.P))
    cf = [p for p in parts if corr.contains(p.representative_point())]
    print('corridor faces', len(cf), 'areas', [round(p.area,1) for p in cf])
    return parts, cf

if __name__ == '__main__':
    out, regs, walls = build_output()
    parts, cf = verify(regs, walls)
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('wrote layout.json: walls', len(out['walls']), 'labels', len(out['labels']), 'doors', len(out['doors']))
