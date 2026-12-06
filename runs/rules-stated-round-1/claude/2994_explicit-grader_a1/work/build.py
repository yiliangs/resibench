import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
T=25
P=Polygon(d['outline']); PL=affinity.rotate(P,-T,origin=(0,0))
F=0.45
def yb(x):  # outline y range at x (local)
    g=PL.intersection(LineString([(x,-10),(x,20)]))
    return g.bounds[1], g.bounds[3]
def xb(y):
    g=PL.intersection(LineString([(-10,y),(50,y)]))
    return g.bounds[0], g.bounds[2]
h=F/2
def V(x,y0=None,y1=None,t=0.12):
    lo,hi=yb(x)
    return {'path':[[x, lo+h if y0 is None else y0],[x, hi-h if y1 is None else y1]],'thickness':t}
def H(y,x0=None,x1=None,t=0.12):
    lo,hi=xb(y)
    return {'path':[[lo+h if x0 is None else x0, y],[hi-h if x1 is None else x1, y]],'thickness':t}
W=[];LB=[];D=[]
# lobbies
W.append(V(13.64,t=0.2)); W.append(V(19.02,t=0.2))
LB+= [((14.2,3.4),'corridor',None),((18.3,3.4),'corridor',None)]
# ---- unit 0
W.append(V(8.0,y0=3.0))                 # bedroom east wall
W.append(H(3.0,x1=13.64))               # living/bed/hall south line
W.append(H(4.6,x0=8.0,x1=13.64))        # hall north
W.append(V(10.13,y0=4.6,y1=6.86))
W.append({'path':[[9.82,6.86],[10.44,6.86],[10.44,7.65],[9.82,7.65],[9.82,6.86]],'thickness':0.1})
W.append(V(10.13,y1=3.0))               # living/kitchen
LB+=[((6,1),'living',0),((11.9,1),'kitchen',0),((10.8,3.8),'corridor',0),((5.8,5.2),'bedroom',0),((9.0,5.8),'bathroom',0),((11.9,5.8),'storeroom',0)]
D+=[((13.64,3.8),0.95,'entrance'),((9.0,3.0),0.8,'room'),((12.0,3.0),0.8,'room'),((8.0,3.8),0.8,'room'),((9.0,4.6),0.8,'room'),((12.0,4.6),0.8,'room')]
# ---- unit 1
W.append(H(5.85,x0=19.02,x1=27.5,t=0.3))   # shaft wall
W.append(V(23.085,y0=5.85,t=0.15))
W.append(V(25.4,y0=5.85))
W.append(V(27.5,y0=4.9))
W.append(H(3.5,x0=19.02,x1=31.4,t=0.15))
W.append(H(4.9,x0=27.5,x1=31.4))
W.append(V(31.4,y0=3.5))
W.append(V(34.6,y0=3.5))
W.append({'path':[[31.4,3.5],[34.6,3.5]],'thickness':0})
for x in (22.9,26.6,30.2): W.append(V(x,y1=3.5))
W.append({'path':[[31.86,7.2],[32.56,7.2],[32.56,7.95],[31.86,7.95],[31.86,7.2]],'thickness':0.1})
LB+=[((21,1.5),'bedroom',1),((24.7,1.5),'bedroom',1),((28.4,1.5),'bedroom',1),((34,1.5),'living',1),((29.4,6.3),'bedroom',1),((33,5),'kitchen',1),
     ((21,6.9),'bathroom',1),((24.2,6.9),'bathroom',1),((26.4,6.9),'storeroom',1),((23,4.6),'corridor',1)]
D+=[((19.02,4.6),1.0,'entrance'),((19.7,5.85),0.8,'room'),((24.2,5.85),0.8,'room'),((26.4,5.85),0.8,'room'),
    ((21,3.5),0.8,'room'),((24.7,3.5),0.8,'room'),((28.4,3.5),0.8,'room'),((29.4,4.9),0.8,'room'),((30.8,3.5),0.8,'room')]
def R(p):
    q=affinity.rotate(Point(p),T,origin=(0,0)); return [round(q.x,2),round(q.y,2)]
out={'facade':F,'walls':[{'path':[R(p) for p in w['path']],'thickness':w['thickness']} for w in W],
     'labels':[dict(at=R(a),type=t,**({'unit':u} if u is not None else {})) for a,t,u in LB],
     'doors':[{'at':R(a),'width':wd,'kind':k} for a,wd,k in D]}
json.dump(out,open('layout.json','w'))
# local area estimate
inner=PL.buffer(-F,join_style=2)
bands=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in W if w['thickness']>0])
cores=unary_union([affinity.rotate(Polygon(c['polygon']),-T,origin=(0,0)) for c in d['cores']])
free=inner.difference(bands).difference(cores)
from shapely.ops import polygonize
lines=unary_union([LineString(w['path']) for w in W if w['thickness']==0]+[free.boundary])
cells=[c for c in polygonize(lines) if free.buffer(1e-6).contains(c.representative_point())]
tot={}
for a,t,u in LB:
    c=[c for c in cells if c.contains(Point(a))]
    ar=c[0].area if c else -1
    print(u,t,round(ar,2)); tot[u]=tot.get(u,0)+(ar if t!='balcony' else 0)
print(tot)
