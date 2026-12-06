import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely.prepared import prep
from geom import P, CORES, PROGRAMME

L = json.load(open('/home/agent/work/layout.json'))
F = L['facade']
outline = P
interior = outline.buffer(-F)
bands=[]; zero=[]
for w in L['walls']:
    ls = LineString(w['path']); t=w['thickness']
    assert t <= 0.45, ('wall too thick', t)
    if t==0: zero.append(ls)
    else: bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
assert F <= 0.45
wu = unary_union(bands) if bands else Polygon()
avail = interior.difference(CORES).difference(wu)
if zero: avail = split(avail, unary_union(zero))
polys=[]
def col(g):
    if g.geom_type=='Polygon': polys.append(g)
    elif hasattr(g,'geoms'):
        for gg in g.geoms: col(gg)
col(avail)
# label assignment
labels=L['labels']
cells=[]
for p in polys:
    lab=None
    for ll in labels:
        if p.covers(Point(ll['at'])):
            lab=ll; break
    cells.append((p,lab))
# check label points clear of walls/facade
for ll in labels:
    pt=Point(ll['at'])
    assert interior.covers(pt), ('label outside interior', ll)
    assert not wu.covers(pt), ('label in wall', ll)
    assert not CORES.covers(pt), ('label in core', ll)
# unit areas + room counts
from collections import defaultdict
ua=defaultdict(float); rooms=defaultdict(list); corr=0.0; unl=0.0
for p,lab in cells:
    if lab is None: unl+=p.area; continue
    if lab['type']=='corridor' and 'unit' not in lab: corr+=p.area
    else:
        ua[lab['unit']]+=p.area; rooms[lab['unit']].append((lab['type'],round(p.area,2)))
print('NET AREAS:')
for u in PROGRAMME:
    i=u['unit_index']
    print(f"  unit {i}: {ua[i]:.2f} / {u['net_area']}  ({ua[i]-u['net_area']:+.2f})  rooms={sorted(rooms[i])}")
print('public corridor', round(corr,2), 'unlabeled', round(unl,2))
covered = sum(p.area for p,l in cells if l) + CORES.area + wu.area + (outline.area-interior.area)
print('coverage %', round(100*covered/outline.area,2))
# room convention check
def full_rooms(rs):
    n=sum(1 for t,a in rs if t in ('living','bedroom','dining'))
    n+=0.5*sum(1 for t,a in rs if t=='kitchen')
    return n
for u in PROGRAMME:
    fr=full_rooms(rooms[u['unit_index']])
    print(f"  unit {u['unit_index']} Swiss rooms computed {fr} expected {u['rooms']}", 'OK' if abs(fr-u['rooms'])<1e-6 else 'MISMATCH')
# door checks
def space_at(pt):
    for p,lab in cells:
        if p.covers(pt): return lab
    return None
print('DOORS:')
wallsegs=[(LineString(w['path']),w['thickness']) for w in L['walls']]
for d in L['doors']:
    pt=Point(d['at'])
    # find wall door sits on
    on=None
    for ls,t in wallsegs:
        if ls.distance(pt) <= t/2+0.02:
            on=(ls,t); break
    if on is None:
        # facade?
        if outline.exterior.distance(pt) <= F+0.02: on=('facade',F)
    assert on is not None, ('door not on wall', d)
    ls,t = on if on[0]!='facade' else (outline.exterior,F)
    # perpendicular direction
    # find nearest segment direction
    if on[0]=='facade':
        # sample along normal using buffer difference
        pass
    # sample two sides
    import numpy as np
    # get tangent at nearest point
    npnt = ls.interpolate(ls.project(pt))
    eps=0.05
    p1=ls.interpolate(max(0,ls.project(pt)-eps)); p2=ls.interpolate(min(ls.length,ls.project(pt)+eps))
    tx,ty = p2.x-p1.x, p2.y-p1.y
    nl=math.hypot(tx,ty) or 1
    nx,ny = -ty/nl, tx/nl
    off = (t/2 if on[0]!='facade' else F/2)+0.15
    a=Point(pt.x+nx*off, pt.y+ny*off); b=Point(pt.x-nx*off, pt.y-ny*off)
    la=space_at(a); lb=space_at(b)
    def tag(l): return (l['type']+('/u'+str(l['unit']) if 'unit' in l else '/pub')) if l else ('CORE' if CORES.covers(a) else 'None')
    print(f"  {d['kind']:8s} w{d['width']} at{d['at']}  sides: {tag(la)} | {tag(lb)}")
