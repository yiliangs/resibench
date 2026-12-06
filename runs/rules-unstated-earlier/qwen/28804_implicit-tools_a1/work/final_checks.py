import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline']); core = Polygon(data['cores'][0]['polygon'])
FAC=lay['facade']; inner=outline.buffer(-FAC,join_style=2)
wl=[LineString(w['path']) for w in lay['walls']]
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0])
faces=list(polygonize(unary_union([inner.boundary,core.boundary]+wl)))
def face_of(p):
    for f in faces:
        if f.covers(Point(p)): return f
    return None
inner_band = inner.boundary.buffer(0.04)
print('--- facade access (tolerant) & label clearance ---')
ok=True
for lab in lay['labels']:
    f=face_of(lab['at'])
    if f is None: print('NO FACE',lab); ok=False; continue
    fac=f.boundary.intersection(inner_band).length
    p=Point(lab['at'])
    clear = (not wb.contains(p)) and inner.covers(p)
    need = lab['type'] in ('living','bedroom','kitchen')
    flag=''
    if need and fac<0.5: flag='*** NEEDS FACADE ***'; ok=False
    if not clear: flag+=' *** LABEL IN WALL ***'; ok=False
    print(f"{lab['type']:9s} u={lab.get('unit')} fac={fac:5.2f} clear={clear} {flag}")
print('--- door width fit (clear span along wall between junctions) ---')
for d in lay['doors']:
    p=Point(d['at'])
    cand=[w for w in lay['walls'] if w['thickness']>0 and LineString(w['path']).distance(p)<0.03]
    w=cand[0]; ls=LineString(w['path']); t=ls.project(p)
    a=ls.interpolate(max(0,t-d['width']/2)); b=ls.interpolate(min(ls.length,t+d['width']/2))
    others=unary_union([LineString(x['path']).buffer(x['thickness']/2,cap_style=2,join_style=2)
                        for x in lay['walls'] if x['thickness']>0 and LineString(x['path']).distance(p)>=0.03])
    clash=others.contains(a) or others.contains(b)
    print(f"{d['kind']:8s} w={d['width']} span_clash={clash} at {d['at']}")
print('ALL OK' if ok else 'ISSUES FOUND')
