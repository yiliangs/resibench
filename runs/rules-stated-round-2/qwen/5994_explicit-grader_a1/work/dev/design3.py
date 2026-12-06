import sys, math, json, pickle
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform as sh_transform, polygonize
from geom import outline, cores, DATA
import design2 as d2
L2W=d2.L2W; U2W=d2.U2W; W2L=d2.W2L; W2U=d2.W2U; FAC=d2.FAC
interior=d2.interior
# territory polys per unit (union of design2 faces)
terrpoly={}
for (name,unit),fs in d2.groups.items():
    if unit is not None: terrpoly[unit]=unary_union(fs)
pubcorr=unary_union([f for (n,u),fs in d2.groups.items() if n=='corridor' for f in fs])

# room cuts per unit (local) + label fn(local x,y)->type
def T(segs,tw): return [LineString([sh_transform(tw,Point(a)).coords[0],sh_transform(tw,Point(b)).coords[0]]) for a,b in segs]
specs={}
def lab1(x,y):
    if x<20.5: return 'bedroom'
    if x<24.8: return 'living' if y<2.0 else 'corridor'
    if y<-3.5: return 'kitchen'
    if y<1.5: return 'bathroom'
    if y<4.0: return 'storeroom'
    return 'corridor'
specs[1]=('L',[
 ((20.5,-8),(20.5,6.8)),((22.5,2),(22.5,6.8)),((24.8,-8),(24.8,6.8)),
 ((15,3.0),(22.5,3.0)),((15,-0.8),(22.5,-0.8)),((15,-4.4),(20.5,-4.4)),
 ((20.5,2.0),(24.8,2.0)),((24.8,-3.5),(28.17,-3.5)),((24.8,-1.0),(28.17,-1.0)),
 ((24.8,1.5),(28.17,1.5)),((24.8,4.0),(28.17,4.0))],lab1)
def lab2(x,y):
    if y<-2.0: return 'living' if x<33.0 else 'bedroom'
    if x<31.5: return 'kitchen'
    if x<34.0: return 'bathroom'
    return 'corridor'
specs[2]=('L',[
 ((33.0,-8),(33.0,1.71)),((31.5,-2),(31.5,1.71)),((34.0,-2),(34.0,1.71)),((28.17,-2.0),(36.3,-2.0))],lab2)
def lab0(x,y):
    if x<21.5: return 'living'
    if x<28.5: return 'bedroom'
    if x<32.0: return 'kitchen'
    if x<34.5: return 'bathroom'
    return 'corridor'
specs[0]=('L',[
 ((21.5,7.5),(21.5,12.88)),((25.0,7.5),(25.0,12.88)),((28.5,7.5),(28.5,12.88)),
 ((32.0,7.5),(32.0,12.88)),((34.5,7.5),(34.5,12.88))],lab0)
def lab5(x,y):
    if x<17.3: return 'bedroom'
    if y>=28.5: return 'living'
    if x>=21.0: return 'bathroom'
    if y<25.5: return 'kitchen'
    return 'corridor'
specs[5]=('U',[
 ((17.3,23),(17.3,35.39)),((21.0,23),(21.0,28.5)),((13.8,31.5),(17.3,31.5)),((13.8,27.8),(17.3,27.8)),
 ((17.3,28.5),(24.1,28.5)),((21.0,26.0),(24.1,26.0)),((17.3,25.5),(21.0,25.5))],lab5)
def lab3(x,y):
    if y>=29.5: return 'living' if x<30.5 else 'bedroom'
    if x<29.0: return 'kitchen'
    if x<31.5: return 'bathroom'
    return 'corridor'
specs[3]=('U',[
 ((30.5,25.96),(30.5,35.39)),((29.0,25.96),(29.0,29.5)),((31.5,25.96),(31.5,29.5)),((25.35,29.5),(35.5,29.5))],lab3)
def lab4(x,y):
    if x<17.3: return 'bedroom'
    if x<24.1: return 'living' if y<19.0 else ('kitchen' if x<21.0 else 'bathroom')
    if x<30.0: return 'corridor'
    return 'storeroom'
specs[4]=('U',[
 ((17.3,14),(17.3,23)),((21.0,19),(21.0,23)),((13.8,18.5),(17.3,18.5)),
 ((17.3,19.0),(24.1,19.0)),((30.0,14),(30.0,18.7)),((25.35,14),(25.35,18.7))],lab4)

roomfaces=[]  # (unit,type,worldpoly)
for u,(fr,cuts,lab) in specs.items():
    tw=L2W if fr=='L' else U2W; w2= W2L if fr=='L' else W2U
    tp=terrpoly[u]
    ext=[]
    for (a,b) in cuts:
        dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy); ux,uy=dx/Ln,dy/Ln
        ext.append(((a[0]-ux*8,a[1]-uy*8),(b[0]+ux*8,b[1]+uy*8)))
    wc=T(ext,tw)
    fs=[f for f in polygonize(unary_union([tp.boundary]+wc)) if f.area>0.05 and tp.contains(f.representative_point())]
    for f in fs:
        c=sh_transform(w2,f.representative_point())
        t=lab(c.x,c.y)
        roomfaces.append((u,t,f))
# leftover territory not covered by rooms -> check
for u,tp in terrpoly.items():
    covered=unary_union([f for (uu,t,f) in roomfaces if uu==u])
    left=tp.difference(covered)
    if left.area>0.5: print('U',u,'uncovered',round(left.area,2))
pickle.dump((roomfaces,pubcorr,terrpoly),open('/home/agent/work/dev/roomfaces.pkl','wb'))
from collections import defaultdict
ar=defaultdict(float)
for (u,t,f) in roomfaces: ar[(u,t)]+=f.area
for k in sorted(ar): print(k,round(ar[k],1))
