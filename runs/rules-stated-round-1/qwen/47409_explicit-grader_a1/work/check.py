import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import strtree
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
F = lay['facade']
cores = [Polygon(c['polygon']) for c in data['cores']]
coreU = unary_union(cores)

inner = outline.buffer(-F, join_style=2, mitre_limit=10)
facade_band = outline.difference(inner)

wpolys = []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t <= 0:
        p = ls.buffer(0.001, cap_style=2, join_style=2)
    else:
        p = ls.buffer(t/2, cap_style=2, join_style=2, mitre_limit=10)
    wpolys.append(p)
wallU = unary_union(wpolys)

free = outline.difference(facade_band).difference(coreU).difference(wallU)
cells = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.02]
print('n cells', len(cells))

# assign labels
assigned = {}
for lb in lay['labels']:
    pt = Point(lb['at'])
    hit = [i for i,c in enumerate(cells) if c.contains(pt)]
    if len(hit)!=1:
        # maybe label inside wall band -> find nearest cell
        print('LABEL PROBLEM', lb, 'hits', len(hit))
        continue
    i = hit[0]
    if i in assigned:
        print('DUPLICATE LABEL in cell', i, assigned[i], lb)
    assigned[i] = lb

prog = {p['unit_index']:p for p in data['programme']}
net = {u:0.0 for u in prog}
counts = {u:{} for u in prog}
print('\n--- cells ---')
for i,c in enumerate(cells):
    lb = assigned.get(i)
    if lb is None:
        print('UNUSED cell area %.2f centroid %s'%(c.area, [round(v,2) for v in c.centroid.coords[0]]))
        continue
    ty = lb['type']; un = lb.get('unit')
    print('cell %2d %-10s unit %s area %6.2f'%(i,ty,un,c.area))
    if un is not None and ty!='balcony':
        net[un]+=c.area
        counts[un][ty]=counts[un].get(ty,0)+1

print('\n--- programme ---')
for u,p in prog.items():
    rooms = counts[u].get('bedroom',0)+counts[u].get('living',0)+0.5*counts[u].get('kitchen',0)
    tgt=p['net_area']
    print('unit %d rooms %.1f (want %.1f) net %.2f (want %d, %+.1f%%) %s'%(u,rooms,p['rooms'],net[u],tgt,100*(net[u]-tgt)/tgt,counts[u]))

covered = unary_union([inner.difference(coreU), coreU, wallU]).intersection(outline)
# coverage: rooms+corridors+cores+doors+walls
lab_area = sum(c.area for i,c in enumerate(cells) if i in assigned)
cov = lab_area + coreU.area + wallU.intersection(outline).area + facade_band.area
print('\ncoverage approx %.2f / %.2f = %.1f%%'%(cov, outline.area, 100*cov/outline.area))
unused = sum(c.area for i,c in enumerate(cells) if i not in assigned)
print('unused %.2f (%.1f%%)'%(unused, 100*unused/outline.area))

# door connectivity
print('\n--- entrance doors vs stairs ---')
stairs = [Polygon(c['polygon']) for c in data['cores'] if c['type']=='staircase']
for d in lay['doors']:
    if d['kind']!='entrance': continue
    pt = Point(d['at'])
    ds = [round(s.distance(pt),3) for s in stairs]
    print('entrance', d['at'], 'dist to stairs', ds)
print('\n--- doors ---')
for d in lay['doors']:
    pt = Point(d['at'])
    # find wall containing
    on = [j for j,p in enumerate(wpolys) if p.distance(pt) < 0.02]
    # find cells within width/2 along wall
    nb = [i for i,c in enumerate(cells) if c.distance(pt) < d['width']/2+0.15]
    nbs = [(i, assigned.get(i,{}).get('type','UNUSED'), assigned.get(i,{}).get('unit')) for i in nb]
    print('door %-8s at %s w %.2f walls %s near %s'%(d['kind'],d['at'],d['width'],on,nbs))
