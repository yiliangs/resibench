import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely

data = json.loads(open('/home/agent/work/dev/input.json').read())
lay = json.loads(open('/home/agent/work/dev/layout_local.json').read())
out = Polygon(data['outline'])
inner = out.buffer(-lay['facade'])
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])

walls = lay['walls']
bands = []
for w in walls:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
wallU = unary_union(bands)
# cut doors
for d in lay['doors']:
    p = np.array(d['at'])
    best = None; bd = 1e9
    for w in walls:
        ls = LineString(w['path'])
        dist = ls.distance(Point(p))
        if dist < bd: bd = dist; best = w
    ls = LineString(best['path'])
    # direction at nearest point
    np_ = ls.interpolate(ls.project(Point(p)))
    eps = 0.05
    a = np.array(ls.interpolate(max(0, ls.project(Point(p))-eps)).coords[0])
    b = np.array(ls.interpolate(min(ls.length, ls.project(Point(p))+eps)).coords[0])
    dirv = (b-a); dirv /= np.linalg.norm(dirv)
    n = np.array([-dirv[1], dirv[0]])
    hw = d['width']/2; ht = best['thickness']/2 + 0.03
    c = np.array(np_.coords[0])
    rect = Polygon([c-dirv*hw-n*ht, c+dirv*hw-n*ht, c+dirv*hw+n*ht, c-dirv*hw+n*ht])
    wallU = wallU.difference(rect)
free = inner.difference(wallU).difference(cores)
regs = [r for r in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if r.area > 0.05]
print('components after doors:', len(regs))
for r in sorted(regs, key=lambda x:-x.area):
    labs = [l for l in lay['labels'] if r.contains(Point(l['at']))]
    tag = ','.join(f"{l['type']}{l.get('unit','')}" for l in labs) or 'NONE'
    print(round(r.area,1), tag)
