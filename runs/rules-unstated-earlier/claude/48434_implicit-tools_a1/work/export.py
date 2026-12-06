exec(open('/home/agent/work/geo.py').read())
L=json.load(open('/home/agent/work/local.json'))
def T(p): 
    x,y=RI(p); return [round(x,2),round(y,2)]
out={'facade':0.5,
 'walls':[{'path':[T(p) for p in w['path']],'thickness':w['thickness']} for w in L['walls']],
 'labels':[dict(l,at=T(l['at'])) for l in L['labels']],
 'doors':[dict(d,at=T(d['at'])) for d in L['doors']]}
# remap units: local A=0, D=1, B=2, C=3 already used directly
json.dump(out,open('/home/agent/work/layout.json','w'))
# verify in world coords
Ow=Polygon(D['outline']); Cw=unary_union([Polygon(c['polygon']) for c in D['cores']])
inner=Ow.buffer(-0.5,join_style=2)
W=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in out['walls']])
free=inner.difference(W).difference(Cw)
faces=list(free.geoms)
from collections import defaultdict
ua=defaultdict(float); used=set()
for l in out['labels']:
    hit=[i for i,f in enumerate(faces) if f.contains(Point(l['at']))]
    assert len(hit)==1 and hit[0] not in used, l
    used.add(hit[0]); ua[l.get('unit')]+=faces[hit[0]].area
for i,f in enumerate(faces):
    if i not in used: print('unlabelled',round(f.area,3))
print(dict((k,round(v,1)) for k,v in ua.items()))
for d in out['doors']:
    dist=min(LineString(w['path']).distance(Point(d['at'])) for w in out['walls'])
    if dist>0.02: print('door off wall',d,dist)
print('walls in cores:', [i for i,w in enumerate(out['walls']) if LineString(w['path']).buffer(w['thickness']/2,cap_style=2).intersection(Cw).area>0.01])
