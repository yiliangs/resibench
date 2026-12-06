import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline']); core = Polygon(data['cores'][0]['polygon'])
FAC = lay['facade']
inner = outline.buffer(-FAC, join_style=2)

wall_lines=[]; wall_bufs=[]
for w in lay['walls']:
    ls=LineString(w['path']); wall_lines.append(ls)
    if w['thickness']>0:
        wall_bufs.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
lines=[inner.boundary, core.boundary]+wall_lines
faces=list(polygonize(unary_union(lines)))
wu=unary_union(wall_bufs)

def face_of(p):
    pt=Point(p)
    for i,f in enumerate(faces):
        if f.covers(pt): return i,f
    return None,None

tot={}; used={}; info=[]
for lab in lay['labels']:
    fi,f=face_of(lab['at'])
    if f is None:
        print('LABEL NO FACE',lab); continue
    if fi in used: print('DUP',lab, used[fi])
    used[fi]=lab
    net=f.difference(wu).area
    fac=f.boundary.intersection(inner.boundary).length
    info.append((lab,net,fac,f))
    un=lab.get('unit')
    if un is not None and lab['type']!='balcony':
        tot[un]=tot.get(un,0)+net
print('NET TOTALS',{k:round(v,2) for k,v in tot.items()})
print('--- habitable facade check ---')
for lab,net,fac,f in info:
    if lab['type'] in ('living','bedroom','kitchen'):
        flag='OK' if fac>0.5 else '*** NO FACADE ***'
        print(f"{lab['type']:8s} u={lab.get('unit')} net={net:6.2f} facade_len={fac:5.2f} {flag}")
print('--- all rooms ---')
for lab,net,fac,f in info:
    print(f"{lab['type']:9s} u={lab.get('unit')} net={net:6.2f} fac={fac:5.2f}")
# room counts
from collections import Counter
for un in (0,1):
    c=Counter(lab['type'] for lab,_,_,_ in info if lab.get('unit')==un)
    rooms=c['bedroom']+c['living']+0.5*c['kitchen']
    print('unit',un,'rooms=',rooms,'counts=',dict(c))
# unused faces
for i,f in enumerate(faces):
    if i not in used and f.area>0.3 and not core.covers(f.representative_point()):
        print('unused',round(f.area,2),tuple(round(x,2) for x in f.centroid.coords[0]))
# doors: lie on a wall, connect two different faces
print('--- doors ---')
for d in lay['doors']:
    p=Point(d['at'])
    onw=[w for w in lay['walls'] if w['thickness']>0 and LineString(w['path']).distance(p)<0.03]
    # sample either side along wall normal
    conn=set()
    if onw:
        ls=LineString(onw[0]['path']); t=ls.project(p); pt=ls.interpolate(t)
        a=ls.interpolate(max(0,t-0.01)); b=ls.interpolate(min(ls.length,t+0.01))
        dx=b.x-a.x; dy=b.y-a.y; n=np.array([-dy,dx]); n=n/np.linalg.norm(n)
        for s in (0.25,-0.25):
            q=Point(pt.x+n[0]*s, pt.y+n[1]*s)
            fi,f=face_of(q.coords[0])
            if fi is not None: conn.add(fi)
    print(f"{d['kind']:8s} w={d['width']} onwall={bool(onw)} sides={len(conn)} at {d['at']}")
