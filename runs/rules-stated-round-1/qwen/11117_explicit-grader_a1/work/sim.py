import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
F = lay['facade']
facade = outline.difference(outline.buffer(-F, join_style=2))
cores = [Polygon(c['polygon']) for c in data['cores']]

def wall_band(w):
    ls = LineString(w['path'])
    t = w['thickness']
    if t == 0:
        return None
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

bands = [b for b in (wall_band(w) for w in lay['walls']) if b is not None]
wall_union = unary_union(bands)
zero_lines = [LineString(w['path']) for w in lay['walls'] if w['thickness'] == 0]

solids = unary_union([facade, wall_union] + cores)
faces = outline.difference(solids)
polys = list(faces.geoms) if hasattr(faces, 'geoms') else [faces]
# split faces along zero-thickness open-plan lines
if zero_lines:
    zl = unary_union(zero_lines)
    newpolys = []
    for poly in polys:
        parts = poly.difference(zl.buffer(0.001, cap_style=2))
        if hasattr(parts, 'geoms'):
            newpolys.extend(parts.geoms)
        else:
            newpolys.append(parts)
    polys = newpolys

# assign labels
assigned = []
for poly in polys:
    lab = None
    for l in lay['labels']:
        if poly.contains(Point(l['at'])):
            lab = l; break
    assigned.append((poly, lab))

units = {}
corridor_area = 0
unused = 0
print('=== faces ===')
for poly, lab in assigned:
    if lab is None:
        unused += poly.area
        print('UNUSED area %.2f centroid %s' % (poly.area, [round(c,1) for c in poly.centroid.coords[0]]))
        continue
    typ = lab['type']; u = lab.get('unit')
    print('%-10s unit=%s area=%.2f' % (typ, u, poly.area))
    if typ == 'corridor' and u is None:
        corridor_area += poly.area
    elif u is not None and typ != 'balcony':
        units.setdefault(u, 0)
        units[u] += poly.area

print('=== unit nets ===')
tot = 0
for u in sorted(units):
    t = data['programme'][u]['net_area']
    print('unit %d net %.2f target %d  %+.1f%%' % (u, units[u], t, 100*(units[u]-t)/t))
    tot += units[u]
print('total net', round(tot,1))
print('corridor area %.2f  cap %.2f (%.1f%%)' % (corridor_area, 0.087*data['plate_area'], 100*corridor_area/data['plate_area']))
covered = sum(p.area for p,_ in assigned) + solids.intersection(outline).area
print('unused %.2f  coverage %.1f%%' % (unused, 100*covered/outline.area))
