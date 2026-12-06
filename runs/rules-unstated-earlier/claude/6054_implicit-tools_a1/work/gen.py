import json, sys
from frame import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
inp_outline=[[3.08, 26.49], [8.12, 32.6], [8.14, 32.63], [13.76, 28.0], [13.86, 27.91], [13.91, 27.87], [14.08, 27.73], [15.27, 26.75], [15.49, 26.56], [16.81, 25.48], [19.11, 23.58], [21.35, 21.74], [27.09, 17.0], [27.17, 16.93], [27.26, 16.86], [27.28, 16.85], [27.48, 16.69], [27.49, 16.7], [29.18, 15.3], [35.49, 10.1], [35.57, 10.04], [35.73, 9.9], [35.78, 9.87], [35.59, 9.64], [35.55, 9.67], [31.28, 4.5], [27.83, 0.31], [27.58, 0.01], [27.57, 0.0], [27.33, 0.2], [27.34, 0.21], [20.07, 6.21], [19.0, 7.09], [16.21, 9.39], [13.21, 11.86], [8.38, 15.84], [5.26, 18.42], [3.48, 19.88], [0.24, 22.56], [0.0, 22.76], [0.24, 23.05]]
cores=[[[13.89, 27.5], [15.93, 25.82], [13.62, 23.03], [13.61, 23.04], [13.49, 22.89], [13.5, 22.88], [12.74, 21.95], [10.7, 23.63]],
[[29.56, 14.61], [27.24, 11.79], [27.23, 11.81], [27.11, 11.66], [27.12, 11.65], [26.41, 10.79], [24.46, 12.4], [27.61, 16.22]],
[[9.64, 22.22], [10.67, 23.48], [11.8, 22.55], [10.77, 21.29]],
[[25.47, 11.28], [24.41, 10.0], [23.31, 10.91], [24.37, 12.19]]]
F=0.3; T=0.12; D=0.2  # facade, partition, demising
N=12.65; S=0.15; W=0.15; E=35.6
M=17.875
def mir(u): return 2*M-u
P=dict(X=11.0, vA=4.2, vB=8.5, b3=3.1, bathE=5.4, bathN=7.0, st=6.3, b12=4.3, liv2=6.0,
       h0=12.6, bath0E=15.3, hall0S=7.05, k0=13.6, b0=14.2)
P.update(json.loads(sys.argv[1]) if len(sys.argv)>1 else {})
walls=[]; labels=[]; doors=[]
def w(path,t,mirror=False):
    if mirror: path=[(mir(u),v) for u,v in path]
    walls.append((path,t))
def lab(p,typ,unit=None,mirror=False):
    if mirror: p=(mir(p[0]),p[1])
    labels.append((p,typ,unit))
def door(p,width,kind='room',mirror=False):
    if mirror: p=(mir(p[0]),p[1])
    doors.append((p,width,kind))
p=P
# party wall
w([(M,S),(M,N)],D)
# core A landing / demising
w([(7.6,N),(7.6,p['vA'])],D)
w([(10.44,N),(10.44,p['vA'])],D)
w([(W,p['vA']),(p['X'],p['vA']),(p['X'],S)],D)  # unit2 living/kitchen top & annex boundary (partly demising)
lab((9.9,5.0),'corridor')
door((7.6,5.0),1.0,'entrance'); door((10.44,5.0),1.0,'entrance')
# core B landing
w([(25.36,N),(25.36,p['vA'])],D)
w([(28.09,N),(28.09,p['vA'])],D)
w([(mir(p['X']),S),(mir(p['X']),p['vA']),(E,p['vA'])],D)
lab((27.5,5.0),'corridor')
door((25.36,5.0),1.0,'entrance'); door((28.09,5.0),1.0,'entrance')
for mr,uE,u0 in ((False,2,0),(True,3,1)):
    # ---- end unit (4.5)
    vA,vB=p['vA'],p['vB']
    w([(W,vB),(7.6,vB)],T,mr)
    w([(p['b3'],vA),(p['b3'],vB)],T,mr)
    w([(p['bathE'],vA),(p['bathE'],p['bathN']),(p['b3'],p['bathN'])],T,mr)
    w([(p['st'],vB),(p['st'],p['bathN']),(7.6,p['bathN'])],T,mr)
    w([(p['b12'],vB),(p['b12'],N)],T,mr)
    w([(p['liv2'],S),(p['liv2'],vA)],0,mr)
    lab((3.0,2.2),'living',uE,mr); lab(((p['liv2']+p['X'])/2,2.2),'kitchen',uE,mr)
    lab((1.6,6.3),'bedroom',uE,mr); lab(((p['b3']+p['bathE'])/2,5.6),'bathroom',uE,mr)
    lab((6.5,5.5),'corridor',uE,mr); lab((6.95,7.75),'storeroom',uE,mr)
    lab((2.2,10.5),'bedroom',uE,mr); lab((5.9,10.5),'bedroom',uE,mr)
    door((6.7,vA),0.9,'room',mr); door((p['b3'],7.75),0.8,'room',mr)
    door(((p['b3']+p['bathE'])/2,p['bathN']),0.8,'room',mr); door((p['st'],7.75),0.7,'room',mr)
    door((3.75,vB),0.8,'room',mr); door((5.4,vB),0.8,'room',mr)
    # ---- middle unit (3.5)
    w([(10.44,vB),(M,vB)],T,mr)
    w([(p['b0'],vB),(p['b0'],N)],T,mr)
    w([(p['X'],vA),(p['bath0E'],vA),(p['bath0E'],vB)],T,mr)
    w([(p['h0'],p['hall0S']),(p['bath0E'],p['hall0S'])],T,mr)
    w([(p['h0'],vA),(p['h0'],p['hall0S'])],T,mr)
    w([(p['k0'],S),(p['k0'],vA)],0,mr)
    lab(((p['X']+p['k0'])/2,2.2),'kitchen',u0,mr); lab((16.0,2.2),'living',u0,mr)
    lab(((10.44+p['h0'])/2,5.6),'corridor',u0,mr); lab(((p['h0']+p['bath0E'])/2,5.6),'bathroom',u0,mr)
    lab((12.3,10.5),'bedroom',u0,mr); lab((16.0,10.5),'bedroom',u0,mr)
    door(((p['X']+p['h0'])/2+0.1,vA),0.9,'room',mr); door(((p['h0']+p['bath0E'])/2,p['hall0S']),0.8,'room',mr)
    door((p['bath0E'],(p['hall0S']+vB)/2),0.9,'room',mr)
    door(((10.44+p['b0'])/2+0.6,vB),0.8,'room',mr); door((p['b0']+0.6,vB),0.8,'room',mr)

G=lambda q:[round(c,2) for c in toG(q)]
out={"facade":F,
 "walls":[{"path":[G(q) for q in path],"thickness":t} for path,t in walls],
 "labels":[dict({"at":G(q),"type":typ},**({"unit":un} if un is not None else {})) for q,typ,un in labels],
 "doors":[{"at":G(q),"width":wd,"kind":k} for q,wd,k in doors]}
json.dump(out,open('layout.json','w'))
# --- check
ol=Polygon(inp_outline); inner=ol.buffer(-F,join_style=2)
solids=[ol.difference(inner)]+[Polygon(c) for c in cores]
cuts=[]
for wd in out['walls']:
    ls=LineString(wd['path']); t=wd['thickness']
    if t>0: solids.append(ls.buffer(t/2,cap_style=2,join_style=2))
    else: cuts.append(ls.buffer(0.002,cap_style=2))
free=ol.difference(unary_union(solids+cuts))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot={}
used=set()
for l in out['labels']:
    pt=Point(l['at']); hit=[i for i,pg in enumerate(polys) if pg.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    a=polys[i].area; k=l.get('unit','pub'); tot[k]=tot.get(k,0)+a
    print(k,l['type'],round(a,2))
for i,pg in enumerate(polys):
    if i not in used and pg.area>0.05: print('unlabeled',round(pg.area,2),[round(c,2) for c in toL(pg.representative_point().coords[0])])
print({k:round(v,2) for k,v in tot.items()})
# door check
import math
def space_of(pt):
    for l in out['labels']:
        for i,pg in enumerate(polys):
            if pg.contains(Point(l['at'])) and pg.contains(pt): return (l['type'],l.get('unit'))
    return None
for dr in out['doors']:
    p=Point(dr['at']); best=None
    for wd in out['walls']:
        ls=LineString(wd['path'])
        if ls.distance(p)<0.01 and wd['thickness']>0: best=wd; break
    if not best: print('NO WALL',dr); continue
    ls=LineString(best['path']); s=ls.project(p); a=ls.interpolate(s-0.01); b=ls.interpolate(s+0.01)
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n; nx,ny=-dy,dx
    off=best['thickness']/2+0.03; res=[]
    for sg in (1,-1):
        sp=[space_of(Point(p.x+sg*nx*off+k*dx*dr['width']/2,p.y+sg*ny*off+k*dy*dr['width']/2)) for k in (-1,0,1)]
        res.append(sp[1] if len(set(sp))==1 else ('BAD',sp))
    print(dr['kind'],[round(c,2) for c in toL(dr['at'])],res)
