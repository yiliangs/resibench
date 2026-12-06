import math,json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
exec(open('rot.py').read().split('def r')[0])
c,s=math.cos(a),math.sin(a)
def G(p):
    x,y=p[0]-0.86,p[1]+3.41
    return [round(c*x+s*y,2),round(-s*x+c*y,2)]
D=0.25;P=0.12
W=[ ([(6.9,0.87),(6.9,7.0)],D),
 ([(0.15,7.0),(6.9,7.0)],P),([(6.9,7.0),(7.97,7.0)],D),
 ([(7.97,7.0),(7.97,11.16)],D),
 ([(10.64,2.9),(10.64,11.16)],D),
 ([(10.64,7.0),(18.46,7.0)],P),
 ([(0.15,4.45),(6.9,4.45)],P),([(6.9,4.45),(10.64,4.45)],D),
 ([(12.05,4.45),(18.46,4.45)],P),
 ([(12.05,0.87),(12.05,4.45)],P),
 ([(10.64,2.9),(12.05,2.9)],P),
 ([(3.4,0.87),(3.4,4.45)],P),
 ([(2.3,4.45),(2.3,7.0)],P),
 ([(5.3,5.8),(6.9,5.8)],P),([(5.3,5.8),(5.3,7.0)],P),
 ([(5.6,7.0),(5.6,11.16)],0),
 ([(15.1,0.87),(15.1,4.45)],P),
 ([(16.2,4.45),(16.2,7.0)],P),
 ([(14.0,5.75),(16.2,5.75)],P),([(14.0,5.75),(14.0,7.0)],P),
 ([(13.0,7.0),(13.0,11.16)],0),
]
L=[((1.8,2.5),'bedroom',0),((5.1,2.5),'bedroom',0),((1.3,5.7),'bathroom',0),((4.0,5.2),'corridor',0),
 ((6.1,6.4),'storeroom',0),((3.0,9.0),'living',0),((6.8,9.0),'kitchen',0),
 ((8.8,5.7),'corridor',None),
 ((8.8,2.5),'bedroom',1),((11.3,3.7),'corridor',1),((13.5,2.5),'bedroom',1),((16.7,2.5),'bedroom',1),
 ((12.0,5.5),'corridor',1),((15.1,6.4),'storeroom',1),((17.2,5.7),'bathroom',1),
 ((11.8,9.0),'kitchen',1),((15.6,9.0),'living',1)]
Dr=[((6.9,5.12),1.0,'entrance'),((10.64,5.7),1.0,'entrance'),
 ((2.85,4.45),0.8,'room'),((5.0,4.45),0.8,'room'),((2.3,5.7),0.8,'room'),((5.3,6.4),0.7,'room'),((4.0,7.0),0.9,'room'),
 ((10.64,3.7),0.8,'room'),((12.05,3.7),0.8,'room'),((15.65,4.45),0.8,'room'),((16.2,5.1),0.8,'room'),
 ((15.1,5.75),0.8,'room'),((11.8,7.0),0.9,'room')]
out={"facade":0.3,"walls":[{"path":[G(p) for p in w],"thickness":t} for w,t in W],
 "labels":[dict(at=G(p),type=t,**({} if u is None else {"unit":u})) for p,t,u in L],
 "doors":[{"at":G(p),"width":w,"kind":k} for p,w,k in Dr]}
json.dump(out,open('layout.json','w'))
# check
op=Polygon(O); inner=op.buffer(-0.3,join_style=2)
ws=unary_union([LineString([G(p) for p in w]).buffer(max(t,0.01)/2,cap_style=2) for w,t in W])
free=inner.difference(ws).difference(Polygon(C))
geoms=list(getattr(free,'geoms',[free]))
tot={}
for p,t,u in L:
    pt=Point(G(p)); g=[g for g in geoms if g.contains(pt)]
    ar=g[0].area if g else None
    print(t,u,round(ar,2) if ar else 'NONE')
    tot[u]=tot.get(u,0)+(ar or 0)
print(tot)
labelled=[g for g in geoms if any(g.contains(Point(G(p))) for p,_,_ in L)]
for g in geoms:
    if g not in labelled: print('unlabelled',round(g.area,2))
