import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
p1 = np.array([0.0, 6.37]); p2 = np.array([29.23, 61.33])
d = p2 - p1; d /= np.linalg.norm(d)
R = np.array([d, [d[1], -d[0]]])
def to_xy(p):
    q = R.T @ np.array(p); return (float(q[0]), float(q[1]))
FAC = 0.3
VL, VU = -2.70, 9.80
TI = 0.30
walls = []; labels = []; doors = []
def W(path, t): walls.append((path, t))
def L(at, typ, unit=None): labels.append((at, typ, unit))
def Dr(at, w, kind): doors.append((at, w, kind))
STAIR_V = (-1.60, 7.95)
for uu in (14.64,17.16,35.52,38.02,56.38,58.87):
    W([(uu, STAIR_V[0]), (uu, STAIR_V[1])], 0.2)

def seg(u0,u1): return min(u0,u1),max(u0,u1)

def unit35(u0, u1, unit, ent, bedrooms=2):
    lo,hi = seg(u0,u1)
    def X(t): return u0+t if ent=='left' else u1-t
    Lg=abs(u1-u0)
    vA,vB = 2.0,6.5
    k=X(5.5); b1=X(5.0); hr=X(Lg-2.35); vy1=X(1.2); bx=X(3.6); sx=X(5.7)
    # lower zone: living | kitchen(enclosed) ; balcony under kitchen
    W([(lo,vA),(hi,vA)],TI)
    W([(k,VL),(k,vA)],TI)
    W([(k,-0.6),(X(Lg),-0.6)],TI)
    L(((X(0)+k)/2,(VL+vA)/2),'living',unit)
    L(((k+X(Lg))/2,(-0.6+vA)/2),'kitchen',unit)
    L(((k+X(Lg))/2,(VL-0.6)/2),'balcony',unit)
    Dr((k,0.7),1.4,'room')          # living->kitchen
    Dr((k,-1.7),0.9,'room')         # living->balcony
    Dr((X(6.5),-0.6),0.9,'room')    # kitchen->balcony
    # upper bedrooms
    W([(lo,vB),(hi,vB)],TI)
    W([(b1,vB),(b1,VU)],TI)
    L(((X(0)+b1)/2,(vB+VU)/2),'bedroom',unit)
    if bedrooms==2:
        L(((b1+X(Lg))/2,(vB+VU)/2),'bedroom',unit)
        Dr((X(6.0),vB),0.9,'room')
    else:
        L(((b1+X(Lg))/2,(vB+VU)/2),'balcony',unit)
        Dr((b1,(vB+VU)/2),0.9,'room')
    Dr((X(2.5),vB),0.9,'room')
    # middle: L-hall + bath/stor/WC side by side below hall + end WC2
    W([(vy1,vA),(vy1,5.3)],TI)
    W([(min(vy1,hr),5.3),(max(vy1,hr),5.3)],TI)
    W([(hr,vA),(hr,vB)],TI)
    W([(bx,vA),(bx,5.3)],TI)
    W([(sx,vA),(sx,5.3)],TI)
    L(((bx+hr)/2,(5.3+vB)/2),'corridor',unit)
    L(((vy1+bx)/2,(vA+5.3)/2),'bathroom',unit)
    L(((bx+sx)/2,(vA+5.3)/2),'storeroom',unit)
    L(((sx+hr)/2,(vA+5.3)/2),'bathroom',unit)
    L(((hr+X(Lg))/2,(vA+vB)/2),'bathroom',unit)
    Dr((X(0.6),vA),0.9,'room')      # living->hall
    Dr((X(2.4),5.3),0.9,'room')     # hall->bath
    Dr((X(4.6),5.3),0.8,'room')     # hall->stor
    Dr((X(6.3),5.3),0.8,'room')     # hall->WC
    Dr((hr,(5.3+vB)/2),0.8,'room')  # hall->endWC2
    Dr((X(0),0.0),1.0,'entrance')


def unit25(fac, stair, unit):
    lo,hi=seg(fac,stair)
    def X(t): return stair+t if stair<fac else stair-t
    Lg=abs(fac-stair)
    vA=2.0; vTop=7.1
    k=X(5.5); b1=X(4.3); vc1=X(5.5)
    vlo,vhi=min(X(4.3),vc1),max(X(4.3),vc1)
    svc0=X(5.5); svc1=X(Lg); s0,s1=min(svc0,svc1),max(svc0,svc1)
    W([(lo,vA),(hi,vA)],TI)
    W([(k,VL),(k,vA)],TI)
    L(((X(0)+k)/2,(VL+vA)/2),'living',unit)
    L(((k+X(Lg))/2,(VL+vA)/2),'kitchen',unit)
    Dr((k,(VL+vA)/2),1.4,'room')
    W([(b1,vA),(b1,vTop)],TI)
    L(((X(0)+b1)/2,(vA+vTop)/2),'bedroom',unit)
    W([(vc1,vA),(vc1,vTop)],TI)
    L(((b1+vc1)/2,3.0),'corridor',unit)
    Dr((vc1,4.65),0.9,'room')
    W([(s0,4.0),(s1,4.0)],TI)
    W([(s0,5.3),(s1,5.3)],TI)
    L(((s0+s1)/2,(vA+4.0)/2),'bathroom',unit)
    L(((s0+s1)/2,(4.0+5.3)/2),'corridor',unit)
    L(((s0+s1)/2,(5.3+vTop)/2),'bathroom',unit)
    W([(lo,vTop),(hi,vTop)],TI)
    L(((lo+hi)/2,(vTop+VU)/2),'balcony',unit)
    Dr((X(0),0.0),1.0,'entrance')
    Dr((X(4.9),vA),0.9,'room')
    Dr((b1,(4.0+5.3)/2),0.9,'room')
    Dr((X(6.5),4.0),0.8,'room')
    Dr((X(6.5),5.3),0.8,'room')
    Dr((X(2.0),vTop),0.9,'room')
    Dr((X(6.5),vTop),0.9,'room')

unit35(5.0,14.64,0,'right',bedrooms=1)
unit35(17.16,26.30,1,'left')
unit35(26.30,35.52,2,'right')
unit35(38.02,47.10,3,'left')
unit35(47.10,56.38,5,'right')
unit35(58.87,68.5,4,'left',bedrooms=1)
W([(26.30,VL),(26.30,VU)],0.2)
W([(47.10,VL),(47.10,VU)],0.2)
for c in D['cores']:
    if c['type']=='shaft':
        poly=Polygon(c['polygon']); ring=poly.buffer(0.16).exterior.coords[:]
        W([tuple(np.array(R)@np.array(p)) for p in ring],0.20)

def build():
    facade=OUT.difference(OUT.buffer(-FAC,join_style=2))
    wp=[]
    for path,t in walls:
        xy=[to_xy(p) for p in path]
        if len(xy)>=2:
            a=np.array(xy[0]);b=np.array(xy[1]);dd=(b-a);dd=dd/(np.linalg.norm(dd)+1e-9);xy[0]=tuple(a-dd*0.06)
            c=np.array(xy[-1]);e=np.array(xy[-2]);dd2=(c-e);dd2=dd2/(np.linalg.norm(dd2)+1e-9);xy[-1]=tuple(c+dd2*0.06)
        wp.append(LineString(xy).buffer(max(t,0.08)/2,cap_style=1,join_style=1))
    wu=unary_union(wp)
    cores=unary_union([Polygon(c['polygon']) for c in D['cores']])
    free=OUT.difference(facade).difference(wu).difference(cores)
    return free,wu,facade,cores
free,wu,facade,cores=build()
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
assigned={}
for i,(at,typ,unit) in enumerate(labels):
    pt=Point(to_xy(at))
    for j,p in enumerate(polys):
        if p.contains(pt): assigned.setdefault(j,[]).append((typ,unit,i));break
unit_area={};unused=0;rep=[]
for j,p in enumerate(polys):
    labs=assigned.get(j,[])
    c=p.representative_point();uv=tuple(np.array(R)@np.array([c.x,c.y]))
    if not labs:
        unused+=p.area
        if p.area>0.3: rep.append(('UNUSED',None,round(p.area,2),round(uv[0],1),round(uv[1],1)))
        continue
    typ,unit,idx=labs[0]
    rep.append((typ,unit,round(p.area,2),round(uv[0],1),round(uv[1],1)))
    if unit is not None and typ!='balcony': unit_area[unit]=unit_area.get(unit,0)+p.area
print('UNUSED %.2f/39.68 coverage %.3f'%(unused,(OUT.area-unused)/OUT.area))
tg={0:71,1:82,2:82,3:83,4:73,5:82}
for u in sorted(tg):
    a=unit_area.get(u,0);print('unit',u,'net %.2f ratio %.3f'%(a,a/tg[u]))
for r in sorted(rep,key=lambda x:(x[1] if x[1] is not None else 99,x[0])): print('  ',r)

# ---- export layout.json ----
def r2(p):
    xy=to_xy(p); return [round(xy[0],2),round(xy[1],2)]
def clean(path):
    pts=[r2(p) for p in path]
    out=[]
    for q in pts:
        if not out or out[-1]!=q: out.append(q)
    if len(out)>2 and out[0]==out[-1]: out=out[:-1]  # closed ring: drop repeated closing pt
    return out
def ext(path):
    # extend open-path ends by 0.12 so walls penetrate facade / crossing walls
    p=[np.array(q) for q in path]
    if len(p)>=2 and (p[0]!=p[-1]).any():
        d0=p[0]-p[1]; d0=d0/(np.linalg.norm(d0)+1e-9); p[0]=p[0]+d0*0.12
        d1=p[-1]-p[-2]; d1=d1/(np.linalg.norm(d1)+1e-9); p[-1]=p[-1]+d1*0.12
    return [tuple(q) for q in p]
wallsex=[]
for path,t in walls:
    closed = (abs(path[0][0]-path[-1][0])<1e-6 and abs(path[0][1]-path[-1][1])<1e-6)
    if closed:
        pts=[r2(p) for p in path]; dd=[]
        for q in pts:
            if not dd or dd[-1]!=q: dd.append(q)
        if dd[0]!=dd[-1]: dd.append(dd[0])
        cp=dd
    else:
        cp=clean(ext(path))
    if len(cp)>=2: wallsex.append({"path":cp,"thickness":t})
outobj={"facade":FAC,
 "walls":wallsex,
 "labels":[{"at":r2(at),"type":typ,**({"unit":unit} if unit is not None else {})} for at,typ,unit in labels],
 "doors":[{"at":r2(at),"width":w,"kind":kind} for at,w,kind in doors]}
json.dump(outobj,open('/home/agent/work/layout.json','w'))
print('WROTE layout.json: walls',len(walls),'labels',len(labels),'doors',len(doors))
