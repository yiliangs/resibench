import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import get_parts
from analyze2 import inp, toloc

lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
F = lay['facade']
inner = outline.buffer(-F, join_style=2)

bands = []
zero = []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    if t == 0:
        zero.append(ls)
        bands.append(ls.buffer(0.0005, cap_style=2))
    else:
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
solid = unary_union(bands + cores)
free = inner.difference(solid)
comps = [g for g in get_parts(free) if g.area > 0.05]
print('components:', len(comps))

def comp_at(p):
    pt = Point(p)
    for i, c in enumerate(comps):
        if c.contains(pt):
            return i
    return None

info = {}
unlabelled = []
for i, c in enumerate(comps):
    info[i] = {'area': c.area, 'label': None}
for l in lay['labels']:
    i = comp_at(l['at'])
    if i is None:
        print('LABEL IN WALL/NOT FOUND:', l)
        continue
    if info[i]['label'] is not None:
        print('DOUBLE LABEL comp', i, info[i]['label'], l)
    info[i]['label'] = l
for i, c in enumerate(comps):
    if info[i]['label'] is None:
        unlabelled.append((i, round(c.area, 2), [round(v,2) for v in toloc(list(c.centroid.coords)[0])]))
print('unlabelled comps (idx, area, local centroid):', unlabelled)

# adjacency via doors and zero-thickness walls
adj = {i: set() for i in range(len(comps))}
def connect(p1, p2, tag):
    a, b = comp_at(p1), comp_at(p2)
    if a is None or b is None:
        print('DOOR/OPEN side miss', tag, p1, p2, a, b)
        return
    if a != b:
        adj[a].add(b); adj[b].add(a)

for d in lay['doors']:
    p = np.array(d['at'])
    best = None
    for w in lay['walls']:
        ls = LineString(w['path'])
        dist = ls.distance(Point(p))
        if dist <= max(w['thickness']/2, 0.01) + 0.02:
            if best is None or dist < best[0]:
                best = (dist, w)
    if best is None:
        print('DOOR NOT ON WALL:', d); continue
    w = best[1]
    ls = LineString(w['path'])
    s = ls.project(Point(p))
    eps = 0.01
    p1 = ls.interpolate(max(s-eps, 0)); p2 = ls.interpolate(min(s+eps, ls.length))
    tang = np.array([p2.x-p1.x, p2.y-p1.y]); tang /= np.linalg.norm(tang)
    nrm = np.array([-tang[1], tang[0]])
    off = max(w['thickness']/2, 0.001) + 0.04
    connect(p + nrm*off, p - nrm*off, d)
    # door must fit within wall segment span? check opening ends stay on wall
    for sgn in (-1, 1):
        e = Point(p + tang*sgn*d['width']/2)
        if ls.distance(e) > max(w['thickness']/2, 0.01) + 0.02:
            print('DOOR OVERFLOWS WALL:', d)

for ls in zero:
    for f in np.linspace(0.05, 0.95, 15):
        p = ls.interpolate(f, normalized=True)
        p1 = ls.interpolate(max(f-0.01, 0), normalized=True)
        p2 = ls.interpolate(min(f+0.01, 1), normalized=True)
        tang = np.array([p2.x-p1.x, p2.y-p1.y]); tang /= np.linalg.norm(tang)
        nrm = np.array([-tang[1], tang[0]])
        connect(np.array(p.coords[0]) + nrm*0.02, np.array(p.coords[0]) - nrm*0.02, 'open')

# public corridor comps
pub = [i for i in range(len(comps)) if info[i]['label'] and info[i]['label']['type'] == 'corridor' and 'unit' not in info[i]['label']]
print('public corridor comps:', [(i, round(info[i]['area'],2)) for i in pub])
# corridor touches staircase?
stair = cores[2]
for i in pub:
    print('corridor', i, 'dist to stair', round(comps[i].distance(stair), 3), 'dist to elevator', round(comps[i].distance(cores[0]),3))

# BFS from public corridor
seen = set(pub)
stack = list(pub)
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen:
            seen.add(y); stack.append(y)

prog = {p['unit_index']: p for p in inp['programme']}
tot = {}
print('\n--- rooms ---')
for i in range(len(comps)):
    l = info[i]['label']
    if l is None: continue
    loc = toloc(list(comps[i].centroid.coords)[0])
    reach = 'OK' if i in seen else 'UNREACHABLE'
    print(f"comp {i:2d} u={l.get('unit','-')} {l['type']:9s} area={comps[i].area:6.2f} centroid_local={loc} {reach}")
    if 'unit' in l:
        tot.setdefault(l['unit'], 0)
        tot[l['unit']] += comps[i].area

print('\n--- unit totals ---')
for u, p in prog.items():
    a = tot.get(u, 0)
    print(f"unit {u}: net {a:.2f} target {p['net_area']} diff {100*(a-p['net_area'])/p['net_area']:+.1f}%")

# demising: unit comps must not touch cores or other units
print('\n--- demising ---')
for i in range(len(comps)):
    l = info[i]['label']
    if l is None or 'unit' not in l: continue
    for ci, c in enumerate(cores):
        dd = comps[i].distance(c)
        if dd < 0.02:
            print('UNIT TOUCHES CORE', i, l, ci, round(dd,3))
    for j in range(i+1, len(comps)):
        lj = info[j]['label']
        if lj is None or 'unit' not in lj: continue
        if lj['unit'] != l['unit'] and comps[i].distance(comps[j]) < 0.02:
            print('UNITS TOUCH', i, j, l, lj)

# entrance doors per unit
ent = {}
for d in lay['doors']:
    if d['kind'] == 'entrance':
        p = np.array(d['at'])
        # find comps on both sides
        for w in lay['walls']:
            ls = LineString(w['path'])
            if ls.distance(Point(p)) <= max(w['thickness']/2,0.01)+0.02:
                s = ls.project(Point(p)); eps=0.01
                p1 = ls.interpolate(max(s-eps,0)); p2 = ls.interpolate(min(s+eps,ls.length))
                tang = np.array([p2.x-p1.x,p2.y-p1.y]); tang/=np.linalg.norm(tang)
                nrm = np.array([-tang[1],tang[0]]); off = w['thickness']/2+0.04
                a,b = comp_at(p+nrm*off), comp_at(p-nrm*off)
                for x in (a,b):
                    if x is not None and info[x]['label'] and 'unit' in info[x]['label']:
                        ent.setdefault(info[x]['label']['unit'], []).append(x)
                break
print('entrance doors units:', {u: len(v) for u,v in ent.items()})
used = sum(c.area for i,c in enumerate(comps) if info[i]['label'])
print('labelled area', round(used,2), 'inner area', round(inner.area,2), 'unused', round(inner.area-used-sum(c.area for c in cores if True)*0,2))
