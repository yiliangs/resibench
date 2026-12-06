import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union
from shapely.prepared import prep
INP=json.load(open('/home/agent/work/input.json')); L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(INP['outline']); FAC=L['facade']
inner=outline.buffer(-FAC,join_style=2); facade_band=outline.difference(inner)
cores=[Polygon(c['polygon']) for c in INP['cores']]; coreU=unary_union(cores)
wps=[]
for w in L['walls']:
    ln=LineString(w['path']); wps.append(ln.buffer(max(w['thickness']/2,0.001),cap_style=2,join_style=2))
WU=unary_union(wps)
free=inner.difference(WU).difference(coreU)
regions=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
preps=[prep(g) for g in regions]
def reg(pt):
    for i,p in enumerate(preps):
        if p.contains(pt): return i
    return None
# labels
print('=== rooms ===')
unit_rooms={}
for lab in L['labels']:
    pt=Point(lab['at']); r=reg(pt)
    if r is None: print('LABEL NOT IN REGION',lab); continue
    g=regions[r]; un=lab.get('unit'); typ=lab['type']
    fac_contact=g.boundary.intersection(facade_band).length
    print(f"u{un} {typ:10s} area={g.area:6.2f} facade_contact={fac_contact:5.2f}")
    unit_rooms.setdefault(un,[]).append((typ,g.area,fac_contact))
# door validity: door point must lie on a wall centerline within width
print('=== door check ===')
bad=0
for dr in L['doors']:
    pt=Point(dr['at']); ok=False
    for w in L['walls']:
        ln=LineString(w['path'])
        if ln.distance(pt)<0.06:
            # project to find available segment length around point
            ok=True; break
    if not ok:
        # core door maybe on core wall
        bad+=1; print('door not on wall?',dr)
print('doors not on wall:',bad,'total doors',len(L['doors']))
# max thickness
print('max wall thickness',max(w['thickness'] for w in L['walls']),'facade',FAC)
# coverage
used=unary_union(regions+[coreU,facade_band,WU])
print('coverage %',round(used.intersection(outline).area/outline.area*100,2))
# habitable facade check
print('=== habitable without facade ===')
for un,rs in unit_rooms.items():
    if un is None: continue
    for typ,a,fc in rs:
        if typ in ('living','bedroom','kitchen','dining') and fc<0.5:
            print(f'u{un} {typ} area{a:.1f} NO FACADE')
