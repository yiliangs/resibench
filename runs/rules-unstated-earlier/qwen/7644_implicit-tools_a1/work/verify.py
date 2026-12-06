import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize

data = json.load(open('input.json'))
lay = json.load(open('layout.json'))
outline = Polygon(data['outline'])
FAC = lay['facade']
interior = outline.difference(outline.boundary.buffer(FAC))
cores = [Polygon(c['polygon']) for c in data['cores']]
bands = []
for w in lay['walls']:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
solid = interior.difference(unary_union(bands)).difference(unary_union(cores))
zero = [LineString(w['path']) for w in lay['walls'] if w['thickness'] == 0]
faces = [f for f in polygonize(unary_union([solid.boundary]+zero)) if f.area > 0.3]
print('faces', len(faces))
lab = []
for l in lay['labels']:
    p = Point(l['at'])
    hit = [i for i,f in enumerate(faces) if f.contains(p)]
    if len(hit) != 1:
        print('BAD LABEL', l, 'hits', len(hit)); continue
    lab.append((hit[0], l))
nets = {}
for i,l in lab:
    if 'unit' in l: nets[l['unit']] = nets.get(l['unit'],0) + faces[i].area
for p in data['programme']:
    u = p['unit_index']; n = nets.get(u,0)
    print(f"unit {u} rooms {p['rooms']} target {p['net_area']} net {n:.2f} err {n-p['net_area']:+.2f} ({100*(n-p['net_area'])/p['net_area']:+.1f}%)")
# room counts
from collections import defaultdict
cnt = defaultdict(list)
for i,l in lab:
    if 'unit' in l: cnt[l['unit']].append(l['type'])
for u,ts in sorted(cnt.items()):
    full = sum(1 for t in ts if t in ('living','bedroom'))
    half = 0.5*sum(1 for t in ts if t=='kitchen')
    print('unit',u,'swiss rooms',full+half, ts)
# door connectivity
def face_at(p):
    for i,f in enumerate(faces):
        if f.contains(p): return i
    for k,c in enumerate(cores):
        if c.contains(p): return ('C',k)
    return None
adj = defaultdict(set)
for d in lay['doors']:
    p = Point(d['at'])
    # find wall containing point
    best = None
    for w in lay['walls']:
        ls = LineString(w['path'])
        if ls.distance(p) < 1e-6 + w['thickness']/2:
            best = w; break
    if best is None:
        print('DOOR NOT ON WALL', d); continue
    ls = LineString(best['path'])
    t = ls.interpolate(ls.project(p))
    # tangent
    pr = ls.project(p)
    a = ls.interpolate(max(0, pr-0.05)); b = ls.interpolate(min(ls.length, pr+0.05))
    tx, ty = b.x-a.x, b.y-a.y
    n = math.hypot(tx,ty)
    if n == 0: print('DOOR BAD TANGENT', d); continue
    nx, ny = -ty/n, tx/n
    off = best['thickness']/2 + 0.12
    f1 = face_at(Point(t.x+nx*off, t.y+ny*off))
    f2 = face_at(Point(t.x-nx*off, t.y-ny*off))
    if f1 is None or f2 is None or f1 == f2:
        print('DOOR DOES NOT CONNECT', d, f1, f2); continue
    adj[f1].add(f2); adj[f2].add(f1)
# map face -> label
fl = {i:l for i,l in lab}
for k,c in enumerate(cores): fl[('C',k)] = {'type':'staircase'}
# public nodes: corridor no unit, plus cores (treat as public)
pub = [i for i,l in lab if l['type']=='corridor' and 'unit' not in l] + [('C',k) for k in range(len(cores))]
def reach(start):
    seen={start}; st=[start]
    while st:
        c=st.pop()
        for nb in adj[c]:
            if nb not in seen: seen.add(nb); st.append(nb)
    return seen
for u,ts in sorted(cnt.items()):
    rooms = [i for i,l in lab if l.get('unit')==u]
    ent = [i for i in rooms if fl[i]['type']=='corridor']
    ok = True
    for r in rooms:
        rr = reach(r)
        if not any(fl[q]['type'] in ('corridor','staircase') and 'unit' not in fl[q] for q in rr):
            ok = False; print('UNIT',u,'room',fl[r]['type'],'cannot reach public corridor')
    print('unit',u,'connectivity ok' if ok else 'FAIL')
for p in pub:
    rr = reach(p)
    print('public node', p, 'reaches', sorted({fl[q]['type']+str(fl[q].get('unit')) for q in rr}))
# labels clear of cores / facade
for i,l in lab:
    p = Point(l['at'])
    if any(c.contains(p) for c in cores): print('LABEL IN CORE', l)
    if not interior.contains(p): print('LABEL OUTSIDE INTERIOR', l)
print('total labelled', round(sum(faces[i].area for i,l in lab),2), 'interior', round(interior.area,2))
