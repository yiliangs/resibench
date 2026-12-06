import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import build

L = json.load(open('layout.json'))
outline = Polygon(build.OUTLINE)
inner = outline.buffer(-L['facade'])
cores = []
for c in build.CORES:
    p = c['polygon']
    cores.append(Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p))
core = unary_union(cores)

wp = []
wp_open = []
zero = []
for w in L['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        b = ls.buffer(w['thickness']/2, cap_style=2, join_style=2)
        wp.append(b); wp_open.append(b)
    else:
        zero.append(ls)
        wp.append(ls.buffer(0.015, cap_style=2, join_style=2))
solid = inner.difference(unary_union(wp)).difference(core)
parts = [p for p in solid.geoms if p.area > 0.05]

# match labels
from collections import defaultdict
unit_area = defaultdict(float)
matched = 0
multi = 0
for lab in L['labels']:
    pt = Point(lab['at'])
    hit = [p for p in parts if p.contains(pt)]
    if len(hit) != 1:
        print('LABEL problem', lab, 'hits', len(hit)); continue
    p = hit[0]
    matched += 1
    if lab['type'] != 'balcony' and 'unit' in lab:
        unit_area[lab['unit']] += p.area
# detect multi-label parts
for p in parts:
    labs = [lab for lab in L['labels'] if p.contains(Point(lab['at']))]
    if len(labs) > 1:
        multi += 1
        print('MULTI-LABEL space', round(p.area,2), [(l['type'],l.get('unit')) for l in labs])
print('matched labels', matched, '/', len(L['labels']), 'multi', multi)
targets = {0:87,1:72,2:87,3:99}
for u in sorted(targets):
    print(f'unit {u}: {unit_area[u]:.2f} target {targets[u]} diff {unit_area[u]-targets[u]:+.2f}')

# connectivity with doors open
door_polys = []
for d in L['doors']:
    cx, cy = d['at']; w = d['width']
    # find wall direction near door
    best = None
    for wl in L['walls']:
        if wl['thickness'] <= 0: continue
        ls = LineString(wl['path'])
        if ls.distance(Point(cx,cy)) < wl['thickness']/2 + 0.02:
            # direction
            coords = list(ls.coords)
            # nearest segment
            nd = 1e9; seg = None
            for a,b in zip(coords[:-1],coords[1:]):
                sa=Point(a); sb=Point(b)
                t = max(0,min(1, ((cx-a[0])*(b[0]-a[0])+(cy-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2+1e-12)))
                px,py = a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])
                dd = math.hypot(cx-px,cy-py)
                if dd<nd: nd=dd; seg=(a,b)
            a,b=seg; dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy); dx,dy=dx/Ln,dy/Ln
            best=(dx,dy); break
    if best is None:
        print('DOOR no wall', d); continue
    dx,dy=best; nx,ny=-dy,dx
    hw=w/2; hd=0.3
    door_polys.append(Polygon([(cx+dx*hw+nx*hd,cy+dy*hw+ny*hd),(cx+dx*hw-nx*hd,cy+dy*hw-ny*hd),(cx-dx*hw-nx*hd,cy-dy*hw-ny*hd),(cx-dx*hw+nx*hd,cy-dy*hw+ny*hd)]))
walls_open = unary_union(wp_open).difference(unary_union(door_polys))
free = inner.difference(walls_open).difference(core)
comp = [p for p in free.geoms if p.area > 0.5]
print('big components with doors open:', len(comp), [round(p.area,1) for p in comp])
# each label in big component?
big = comp[0] if comp else None
for lab in L['labels']:
    if big and not big.contains(Point(lab['at'])):
        print('LABEL not in main component', lab)
print('verify done')
