import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import geo
F=0.4
O=Polygon([geo.loc(p) for p in geo.O])
cores=[Polygon([geo.loc(p) for p in k['polygon']]) for k in geo.d['cores']]
W=[]  # (path, t)
def w(path,t=0.12): W.append((path,t))
# public
w([[0,11.59],[31,11.59]],0.26)                       # W1 north of corridor/stairs
w([[11.6,7.41],[11.6,10.05],[18.56,10.05],[18.56,7.37]],0.2)  # corridor south + lobbies
w([[5.81,11.6],[5.81,10.04],[6.8,10.04],[6.8,7.41]],0.24)   # left core west
w([[5.81,7.41],[11.6,7.41]],0.24)                   # left core south
w([[8.6,8.9],[10.1,8.9]],0.16)                      # left slot
w([[18.56,7.37],[26.0,7.37]],0.22)                  # right core south / hall1 top
w([[20.06,8.88],[21.55,8.88]],0.18)                 # right slot
w([[24.27,7.37],[24.27,11.6]],0.22)                 # right core east
# unit 0
w([[15.4,-1],[15.4,10.1]],0.25)
w([[-1,5.6],[15.4,5.6]],0.15)
w([[5.49,-1],[5.49,5.6]],0.15)
w([[9.0,-1],[9.0,5.6]],0.15)
w([[12.2,-1],[12.2,5.6]],0.15)
w([[5.81,5.6],[5.81,7.41]],0.12)
w([[5.81,7.41],[5.81,10.04]],0.12)
w([[13.2,5.6],[13.2,10.1]],0.12)
w([[13.2,7.6],[15.4,7.6]],0.12)
# unit 1
w([[15.4,5.6],[18.56,5.6]],0)
w([[18.56,5.6],[31,5.6]],0.15)
w([[18.56,5.6],[18.56,7.37]],0.2)
w([[20.2,-1],[20.2,5.6]],0.15)
w([[24.68,-1],[24.68,5.6]],0.15)
w([[22.6,5.6],[22.6,3.6],[24.68,3.6]],0.12)
w([[26.0,5.6],[26.0,9.6]],0.12)
w([[24.27,9.6],[31,9.6]],0.15)
# unit 3
w([[4.2,11.6],[4.2,19]],0.15)
w([[4.2,14.0],[5.8,14.0],[5.8,11.6]],0.12)
w([[10.1,11.6],[10.1,19]],0.12)
w([[10.1,13.4],[12.6,13.4]],0.12)
w([[12.6,11.6],[12.6,19]],0.25)
# unit 2
w([[16.6,11.6],[16.6,19]],0.15)
w([[16.6,13.3],[20.6,13.3],[20.6,11.6]],0.12)
w([[18.4,11.6],[18.4,13.3]],0.12)
w([[20.6,13.3],[24.9,13.3]],0)
w([[24.9,11.6],[24.9,19]],0.15)

L=[]
def lab(x,y,t,u=None): L.append(((x,y),t,u))
lab(10.8,10.8,'corridor')
# u0
lab(3,3.5,'bedroom',0);lab(7,3,'bedroom',0);lab(10.5,3,'bedroom',0);lab(13.8,3,'kitchen',0)
lab(3,8,'living',0);lab(9,6.5,'corridor',0);lab(14.3,8.8,'bathroom',0);lab(14.3,6.6,'bathroom',0);lab(6.3,8.7,'storeroom',0)
# u1
lab(17.8,3,'living',1);lab(17,8,'kitchen',1);lab(21.5,2,'bedroom',1);lab(23.6,4.6,'bathroom',1)
lab(27,3,'bedroom',1);lab(22,6.5,'corridor',1);lab(25.1,8.5,'bathroom',1);lab(27.4,7.5,'bedroom',1);lab(27,10.5,'balcony',1)
# u2
lab(14.5,13.5,'bedroom',2);lab(17.5,12.4,'corridor',2);lab(19.5,12.4,'bathroom',2);lab(22.5,12.4,'kitchen',2)
lab(20,15,'living',2);lab(27,14,'bedroom',2)
# u3
lab(2.5,14.5,'bedroom',3);lab(5,12.8,'bathroom',3);lab(7.5,14,'living',3);lab(11.3,12.5,'corridor',3);lab(11.3,15,'kitchen',3)
D=[]
def door(x,y,wd=0.8,k='room'): D.append(((x,y),wd,k))
door(12.4,10.1,1.0,'entrance');door(19.36,7.37,1.0,'entrance');door(17.5,11.6,1.0,'entrance');door(11.35,11.6,1.0,'entrance')
# u0
door(3.5,5.6);door(7.4,5.6);door(10.6,5.6);door(12.7,5.6);door(5.81,6.5);door(13.2,6.6,0.7);door(13.2,8.8,0.7);door(6.3,7.41,0.7)
# u1
door(19.4,5.6,0.9);door(21.5,5.6);door(25.3,5.6);door(23.6,3.6,0.7);door(25.1,7.37,0.7);door(26.0,6.5);door(27.4,9.6,0.9)
# u2
door(16.6,12.5);door(17.5,13.3,0.9);door(18.4,12.4,0.7);door(24.9,14.8)
# u3
door(10.1,12.5);door(11.35,13.4);door(4.2,15.2);door(5.0,14.0,0.7)

def clip(path):
    ls=LineString(path).intersection(O)
    if ls.geom_type!='LineString': 
        ls=max(ls.geoms,key=lambda g:g.length)
    return [list(c) for c in ls.coords]

def faces():
    inner=O.buffer(-F,join_style=2)
    wl=[LineString(clip(p)).buffer(t/2,cap_style=3,join_style=2) for p,t in W if t>0]
    free=inner.difference(unary_union(wl+cores))
    # zero walls split
    from shapely.ops import split
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for p,t in W:
        if t==0:
            ln=LineString(p); ng=[]
            for g in geoms:
                r=split(g,ln); ng+=list(r.geoms)
            geoms=ng
    return geoms
if __name__=='__main__':
    G=faces()
    used=set(); tot={}
    for (pt,t,u) in L:
        P=Point(pt); hit=[i for i,g in enumerate(G) if g.contains(P)]
        if not hit: print('LABEL MISS',pt,t,u); continue
        i=hit[0]; used.add(i); a=G[i].area
        mb=G[i].minimum_rotated_rectangle; 
        print(f'{t:10s} u{u} area {a:6.2f}  bounds {[round(b,2) for b in G[i].bounds]}')
        if t!='balcony' and u is not None: tot[u]=tot.get(u,0)+a
        if u is None: tot['corr']=tot.get('corr',0)+a
    for i,g in enumerate(G):
        if i not in used and g.area>0.05: print('unlabeled',round(g.area,2),[round(b,2) for b in g.bounds])
    print({k:round(v,1) for k,v in tot.items()})
    out={"facade":F,"walls":[{"path":[geo.glob(q) for q in clip(p)],"thickness":t} for p,t in W],
         "labels":[{"at":geo.glob(pt),"type":t,**({"unit":u} if u is not None else {})} for pt,t,u in L],
         "doors":[{"at":geo.glob(pt),"width":wd,"kind":k} for pt,wd,k in D]}
    open('layout.json','w').write(json.dumps(out))
