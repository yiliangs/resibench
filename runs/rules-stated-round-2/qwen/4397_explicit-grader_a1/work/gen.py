import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from geom import outline_r, cores_r, unrot, DATA

FAC = 0.2
CELLS = []
def rm(u0,v0,u1,v1,t,u,rid=None):
    CELLS.append((u0,v0,u1,v1,t,u,rid or t))
def pub(u0,v0,u1,v1):
    CELLS.append((u0,v0,u1,v1,'corridor',None,'pub'))

# U0 (4.5)
rm(-0.43,2.7,3.5,5.8,'bedroom',0,'b3'); rm(-0.43,5.8,3.5,9.0,'bedroom',0,'bA')
rm(3.5,2.7,5.0,8.0,'corridor',0,'h0'); rm(3.5,8.0,7.0,9.0,'corridor',0,'h0')
rm(5.0,2.7,7.0,6.0,'kitchen',0,'k0'); rm(5.0,6.0,7.0,8.0,'bathroom',0,'ba1')
rm(7.0,2.7,11.5,9.0,'living',0,'l0')
rm(11.5,2.7,16.35,6.0,'bedroom',0,'b1'); rm(13.5,6.0,16.35,9.0,'bedroom',0,'b1')
rm(11.5,6.0,13.5,9.0,'bathroom',0,'ba2')
# U1 (4.5)
rm(5.8,9.0,13.0,11.48,'dining',1,'d1')
rm(13.0,9.0,16.35,11.48,'kitchen',1,'k1')
rm(11.64,11.48,12.9,14.6,'corridor',1,'hB')
rm(12.9,11.48,16.35,14.6,'bedroom',1,'b3')
rm(5.8,14.6,7.0,19.0,'corridor',1,'hC')
rm(7.0,14.6,9.2,16.4,'bathroom',1,'ba2')
rm(7.0,16.4,9.2,18.0,'bathroom',1,'ba1')
rm(9.2,14.6,14.7,19.0,'living',1,'l1'); rm(7.0,18.0,9.2,19.0,'living',1,'l1')
rm(5.8,19.0,10.7,22.8,'bedroom',1,'b2'); rm(10.7,19.0,14.7,22.8,'bedroom',1,'b1')
# U6 (4.5)
rm(3.1,9.0,4.3,13.0,'corridor',6,'h6s')
rm(-0.43,9.0,3.1,13.0,'bedroom',6,'b3')
rm(-0.43,13.0,4.3,14.49,'kitchen',6,'k6')
rm(0.17,14.49,4.3,21.2,'living',6,'l6')
rm(3.1,21.2,4.3,27.2,'corridor',6,'h6n')
rm(0.17,21.2,3.1,25.5,'bedroom',6,'b1')
rm(0.17,25.5,3.1,27.2,'bathroom',6,'ba2')
rm(0.17,27.2,4.3,34.2,'bedroom',6,'b2')
rm(0.17,34.2,4.3,36.32,'bathroom',6,'ba1')
# U2 (3.5)
rm(5.8,22.8,7.0,30.0,'corridor',2,'h2')
rm(7.0,22.8,12.95,26.1,'living',2,'l2')
rm(7.0,26.1,9.3,27.8,'bathroom',2,'ba1')
rm(9.3,26.1,12.95,27.8,'kitchen',2,'k2')
rm(7.0,27.8,9.4,32.5,'bedroom',2,'b2'); rm(9.4,27.8,12.95,32.5,'bedroom',2,'b1')
# U4 (3.5)
rm(5.8,32.5,6.8,36.2,'corridor',4,'h4')
rm(6.8,32.5,8.8,34.5,'bathroom',4,'baS')
rm(6.8,34.5,8.8,36.0,'kitchen',4,'k4')
rm(8.8,32.5,12.95,36.0,'living',4,'l4')
rm(7.35,36.0,10.4,40.6,'bedroom',4,'b1')
rm(10.4,36.0,12.95,40.0,'bedroom',4,'b2'); rm(11.0,40.0,12.95,42.6,'bedroom',4,'b2')
rm(7.35,40.6,11.0,44.1,'bathroom',4,'baN')
rm(11.0,42.6,12.95,44.1,'storeroom',4,'st4')
rm(5.8,40.2,7.35,41.84,'storeroom',4,'st4b')
# U3 (2.5)
rm(0.17,38.83,4.3,41.5,'kitchen',3,'k3')
rm(0.17,41.5,2.2,44.1,'bathroom',3,'ba1')
rm(2.2,41.5,4.3,44.1,'corridor',3,'h3')
rm(0.17,44.1,5.0,48.5,'living',3,'l3')
rm(0.17,48.5,5.0,52.75,'bedroom',3,'b1')
# U5 (2.5)
rm(5.1,45.0,8.0,46.9,'corridor',5,'h5')
rm(8.0,45.0,12.95,49.4,'living',5,'l5')
rm(5.1,46.9,8.0,49.4,'kitchen',5,'k5')
rm(5.1,49.4,10.0,52.75,'bedroom',5,'b1')
rm(10.0,49.4,12.95,51.0,'bathroom',5,'ba1')
rm(10.0,51.0,12.95,52.75,'storeroom',5,'st5')

pub(4.3,9.0,5.8,11.48)
pub(4.3,14.2,5.8,36.32)
pub(6.05,36.2,7.35,38.9)
pub(4.3,38.9,7.35,40.2)
pub(4.3,38.9,5.8,44.1)
pub(4.3,42.8,6.0,44.1)
pub(5.1,44.1,12.7,45.0)

OPEN = {('k0','l0'),('k1','d1'),('k6','l6'),('k2','l2'),('k4','l4'),('k5','l5')}

rects = [(box(u0,v0,u1,v1),(t,u,rid)) for (u0,v0,u1,v1,t,u,rid) in CELLS]
core_u = unary_union(cores_r)
def classify(p1,p2):
    mx,my=(p1[0]+p2[0])/2,(p1[1]+p2[1])/2
    dx,dy=p2[0]-p1[0],p2[1]-p1[1]; L=math.hypot(dx,dy)
    nx,ny=-dy/L*0.02,dx/L*0.02
    def find(pt):
        for r,(t,u,rid) in rects:
            if r.covers(pt): return (t,u,rid)
        if core_u.covers(pt): return ('core',None,None)
        if not outline_r.covers(pt): return ('out',None,None)
        return ('gap',None,None)
    return find(Point(mx+nx,my+ny)),find(Point(mx-nx,my-ny))
walls={}
def addwall(p1,p2,th):
    if math.hypot(p2[0]-p1[0],p2[1]-p1[1])<0.02: return
    k=tuple(sorted([tuple(p1),tuple(p2)])); walls[k]=max(walls.get(k,0),th)
xs=sorted(set([c[0] for c in CELLS]+[c[2] for c in CELLS]))
ys=sorted(set([c[1] for c in CELLS]+[c[3] for c in CELLS]))
def subdivide(p1,p2):
    if abs(p1[0]-p2[0])<1e-9:
        x=p1[0]; lo,hi=sorted([p1[1],p2[1]])
        pts=[lo]+[y for y in ys if lo+1e-6<y<hi-1e-6]+[hi]
        return [((x,pts[i]),(x,pts[i+1])) for i in range(len(pts)-1)]
    y=p1[1]; lo,hi=sorted([p1[0],p2[0]])
    pts=[lo]+[x for x in xs if lo+1e-6<x<hi-1e-6]+[hi]
    return [((pts[i],y),(pts[i+1],y)) for i in range(len(pts)-1)]
for (u0,v0,u1,v1,t,u,rid) in CELLS:
    cs=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    for i in range(4):
        for p1,p2 in subdivide(cs[i],cs[(i+1)%4]):
            A,B=classify(p1,p2); ta,ua,ra=A; tb,ub,rb=B
            if ta=='out' or tb=='out': continue
            if ta=='corridor' and tb=='corridor' and ua is None and ub is None: continue
            if ra==rb and ua==ub and ra is not None and ta!='corridor': continue
            if ua==ub and ua is not None and ra!=rb and ((ra,rb) in OPEN or (rb,ra) in OPEN):
                addwall(p1,p2,0.0); continue
            if ta=='core' or tb=='core': addwall(p1,p2,0.12); continue
            if ua!=ub: addwall(p1,p2,0.12); continue
            addwall(p1,p2,0.1)
for c in cores_r:
    if c.area < 1.0:
        ring=c.buffer(0.07,join_style=2); co=list(ring.exterior.coords)
        for i in range(len(co)-1): addwall(co[i],co[i+1],0.12)
segs=[(k[0],k[1],th) for k,th in walls.items()]
wall_list=[{"path":[list(a),list(b)],"thickness":th} for a,b,th in segs]

# labels per connected component of same (unit,rid)
from collections import defaultdict
groups=defaultdict(list)
for idx,(u0,v0,u1,v1,t,u,rid) in enumerate(CELLS):
    if u is None: continue
    groups[(u,rid)].append(idx)
def nowall_between(i,j):
    a=CELLS[i]; b=CELLS[j]; ra=box(a[0],a[1],a[2],a[3]); rb=box(b[0],b[1],b[2],b[3])
    inter=ra.intersection(rb)
    if inter.area>1e-9: return True
    # share edge?
    sh=ra.boundary.intersection(rb.boundary)
    if sh.length<0.05: return False
    # check wall on shared edge
    for k,th in walls.items():
        if th<=0: continue
        wl=LineString([k[0],k[1]])
        if wl.intersection(sh).length>0.05: return False
    return True
labels=[]
for (u,rid),idxs in groups.items():
    parent={i:i for i in idxs}
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a in range(len(idxs)):
        for b in range(a+1,len(idxs)):
            i,j=idxs[a],idxs[b]
            if nowall_between(i,j): parent[find(i)]=find(j)
    comps=defaultdict(list)
    for i in idxs: comps[find(i)].append(i)
    t=CELLS[idxs[0]][4]
    for comp in comps.values():
        poly=unary_union([box(CELLS[i][0],CELLS[i][1],CELLS[i][2],CELLS[i][3]) for i in comp])
        pt=poly.representative_point()
        labels.append({"at":[pt.x,pt.y],"type":t,"unit":u})
for pt in [(5.05,20.0),(5.05,10.2),(6.7,37.5),(5.05,43.0),(5.0,39.5)]:
    labels.append({"at":list(pt),"type":"corridor"})

DOORS=[
 (4.5,9.0,0.95,'entrance'),(5.8,16.0,0.95,'entrance'),(4.3,10.0,0.95,'entrance'),
 (5.8,24.0,0.95,'entrance'),(5.8,34.0,0.95,'entrance'),(4.8,44.1,0.95,'entrance'),
 (5.5,45.0,0.95,'entrance'),
 # U0
 (3.5,4.5,0.8,'room'),(3.5,7.5,0.8,'room'),(5.0,4.5,0.8,'room'),(5.0,7.0,0.8,'room'),
 (7.0,8.5,0.8,'room'),(11.5,4.5,0.8,'room'),(11.5,7.5,0.8,'room'),(12.5,6.0,0.8,'room'),
 # U1
 (12.0,11.48,0.8,'room'),(12.0,14.6,0.8,'room'),(12.9,13.0,0.8,'room'),(7.0,15.5,0.8,'room'),
 (7.0,17.0,0.8,'room'),(7.0,18.5,0.8,'room'),(9.0,19.0,0.8,'room'),(12.5,19.0,0.8,'room'),
 # U6
 (3.1,11.0,0.8,'room'),(3.5,13.0,0.8,'room'),(3.5,21.2,0.8,'room'),
 (3.1,23.0,0.8,'room'),(3.1,26.0,0.8,'room'),(2.0,25.5,0.8,'room'),
 (3.5,27.2,0.8,'room'),(2.0,34.2,0.8,'room'),
 # U2
 (7.0,24.0,0.8,'room'),(7.0,27.0,0.8,'room'),(7.0,29.0,0.8,'room'),(11.0,27.8,0.8,'room'),
 # U4
 (6.8,33.5,0.8,'room'),(6.8,35.2,0.8,'room'),(9.0,36.0,0.8,'room'),(11.5,36.0,0.8,'room'),
 (9.0,40.6,0.8,'room'),(11.0,41.0,0.8,'room'),(12.0,42.6,0.8,'room'),(7.35,40.4,0.8,'room'),
 # U3
 (2.2,42.5,0.8,'room'),(3.0,41.5,0.8,'room'),(3.0,44.1,0.8,'room'),(2.5,48.5,0.8,'room'),
 # U5
 (8.0,46.0,0.8,'room'),(6.5,46.9,0.8,'room'),(9.0,49.4,0.8,'room'),
 (10.0,50.2,0.8,'room'),(10.0,52.0,0.8,'room'),(11.0,49.4,0.8,'room'),
]
doors=[{"at":[u,v],"width":w,"kind":k} for u,v,w,k in DOORS]
def tr(p):
    x,y=unrot(p); return [round(x,2),round(y,2)]
out={"facade":FAC,
 "walls":[{"path":[tr(p) for p in w["path"]],"thickness":w["thickness"]} for w in wall_list],
 "labels":[{"at":tr(l["at"]),**({"unit":l["unit"]} if l.get("unit") is not None else {}),"type":l["type"]} for l in labels],
 "doors":[{"at":tr(d["at"]),"width":d["width"],"kind":d["kind"]} for d in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
