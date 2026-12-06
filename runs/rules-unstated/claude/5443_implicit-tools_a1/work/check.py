import sys
P1=float(sys.argv[1]) if len(sys.argv)>1 else 18.4
KA=15.6; SV=float(sys.argv[2]) if len(sys.argv)>2 else 5.6; BL=23.85; S2=float(sys.argv[3]) if len(sys.argv)>3 else 5.1; XE=float(sys.argv[4]) if len(sys.argv)>4 else 50.6
exec(open('build.py').read())
from shapely.ops import unary_union
from shapely.geometry import LinearRing
import collections
band=P.difference(P.buffer(-F,join_style=2))
cores=[Polygon([toL(p) for p in k['polygon']]) for k in D['cores']]
wg=[]
for path,t in walls:
    if t>0: wg.append(LineString(path).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(wg+[band]+cores)
free=P.difference(WU)
# zero walls split
zl=[LineString(p) for p,t in walls if t==0]
from shapely.ops import split
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    new=[]
    for pc in pieces:
        try: r=split(pc,z); new+=list(r.geoms)
        except Exception: new.append(pc)
    pieces=new
areas=collections.defaultdict(float); used=set(); res=[]
for at,typ,u in labels:
    pt=Point(at); hit=[i for i,pc in enumerate(pieces) if pc.contains(pt)]
    if not hit: print('LABEL NOT IN SPACE',at,typ,u); continue
    i=hit[0]
    if i in used: print('DUP LABEL',at,typ,u)
    used.add(i); areas[u]+=pieces[i].area; res.append((u,typ,round(pieces[i].area,1)))
for r in sorted(res,key=lambda r:(str(r[0]),r[1])): print(r)
un=[pc.area for i,pc in enumerate(pieces) if i not in used and pc.area>0.05]
print('unlabelled',[round(a,2) for a in un])
prog={p['unit_index']:p['net_area'] for p in [{"unit_index": 0, "net_area": 32}, {"unit_index": 1, "net_area": 66}, {"unit_index": 2, "net_area": 55}, {"unit_index": 3, "net_area": 51}, {"unit_index": 4, "net_area": 51}, {"unit_index": 5, "net_area": 55}, {"unit_index": 6, "net_area": 32}, {"unit_index": 7,"net_area": 49}, {"unit_index": 8, "net_area": 66}]}
for u in sorted(areas,key=str): print('unit',u,round(areas[u],1),prog.get(u), '%+.0f%%'%(100*(areas[u]/prog[u]-1)) if u in prog else '')
import pickle; pickle.dump((pieces,labels,walls,doors),open('/tmp/st.pkl','wb'))
