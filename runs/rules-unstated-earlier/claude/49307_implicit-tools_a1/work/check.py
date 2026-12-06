exec(open('/home/agent/work/build.py').read())
inner=OL.buffer(-F,join_style=2)
wb=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0])
free=inner.difference(wb).difference(unary_union(cores))
# zero walls: split
from shapely.ops import split
zl=[LineString(p) for p,t in walls if t==0]
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    np_=[]
    for g in parts:
        r=split(g,z); np_+=list(r.geoms)
    parts=np_
res={}
used=set()
for p,t,u in labels:
    hit=[i for i,g in enumerate(parts) if g.contains(Point(p))]
    if not hit: print('LABEL IN WALL',p,t,u); continue
    i=hit[0]
    if i in used: print('DUP space',p,t,u)
    used.add(i)
    g=parts[i]
    res.setdefault(u,[]).append((t,round(g.area,1)))
for u,v in res.items():
    tot=sum(a for t,a in v if t!='balcony')
    print(u,round(tot,1),v)
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
# doors: check both sides
for p,w,k in doors:
    pt=Point(p)
    sides=[i for i,g in enumerate(parts) if g.distance(pt)<0.2]
    if len(sides)<2: print('door bad',p,k,len(sides))
