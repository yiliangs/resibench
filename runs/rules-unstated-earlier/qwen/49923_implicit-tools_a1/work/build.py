import json, math, sys
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union
from geom import DATA, OUT, CORES, to_st, to_xy

FACADE = 0.3

def make(P):
    SW=P['SW']; SE=P['SE']; B01=P['B01']; B12=P['B12']; E5=P['E5']; B04=P['B04']
    walls=[]; labels=[]; doors=[]
    def W(path,th): walls.append((path,th))
    def L(at,typ,unit=None): labels.append((at,typ,unit))
    def D(at,width,kind): doors.append((at,width,kind))
    def fw(p1,p2,th,o):
        W([(p1[0]+o[0]*th/2,p1[1]+o[1]*th/2),(p2[0]+o[0]*th/2,p2[1]+o[1]*th/2)],th)
    ROOMS={
    0:[(10.9,12.95,0.42,3.45,'corridor'),(9.8,10.9,-7.0,3.45,'corridor'),
       (10.9,12.95,-7.0,-2.0,'bedroom'),(6.0,9.8,-7.0,-2.0,'bedroom'),
       (10.9,12.95,-2.0,0.42,'bathroom'),(6.0,9.8,-2.0,0.42,'storeroom'),
       (6.0,9.8,0.42,3.45,'kitchen'),(6.0,12.95,3.45,11.5,'living')],
    1:[(20.8,22.3,0.42,SW,'corridor'),(22.3,B12,0.42,SW,'kitchen'),
       (15.6,B12,-0.6,0.42,'corridor'),(B01,15.6,-7.0,0.42,'living'),
       (15.6,18.2,-7.0,-0.6,'bedroom'),(18.2,20.8,-7.0,-0.6,'bedroom'),
       (20.8,22.6,-3.5,-0.6,'bathroom'),(20.8,22.6,-7.0,-3.5,'storeroom'),
       (22.6,B12,-7.0,-0.6,'dining')],
    2:[(27.4,28.9,0.42,SW,'corridor'),(B12,27.4,0.42,SW,'kitchen'),
       (B12,32.6,-1.6,0.42,'corridor'),(B12,27.2,-7.5,-1.6,'bedroom'),
       (27.2,29.6,-7.5,-1.6,'bedroom'),(29.6,31.4,-4.6,-1.6,'bathroom'),
       (29.6,31.4,-7.5,-4.6,'storeroom'),(31.4,32.6,-7.5,-1.6,'dining'),
       (32.6,36.8,-7.5,0.42,'living')],
    3:[(36.84,38.9,-0.5,2.7,'corridor'),(36.84,38.9,-7.5,-0.5,'bedroom'),
       (36.84,38.9,2.7,SE,'bathroom'),(38.9,40.9,-7.5,-0.5,'bedroom'),
       (38.9,40.9,2.7,SE,'storeroom'),(38.9,40.9,-0.5,2.7,'living'),
       (40.9,42.95,-0.5,SE,'living'),(36.84,40.9,SE,11.5,'kitchen'),
       (40.9,42.95,SE,11.5,'living'),(40.9,42.95,-7.5,-0.5,'dining')],
    4:[(B04,14.6,SE,6.6,'corridor'),(B04,14.6,6.6,11.5,'kitchen'),
       (14.6,19.8,SE,11.5,'living'),(19.8,23.0,SE,11.5,'bedroom'),
       (23.0,24.9,SE,7.0,'bathroom'),(23.0,24.9,7.0,11.5,'storeroom')],
    5:[(35.2,36.84,SE,6.6,'corridor'),(34.8,36.84,6.6,11.5,'kitchen'),
       (30.4,35.2,SE,6.6,'living'),(30.4,34.8,6.6,11.5,'living'),
       (27.2,30.4,SE,11.5,'bedroom'),(24.9,27.2,SE,7.0,'bathroom'),
       (24.9,27.2,7.0,11.5,'storeroom')],
    }
    OPEN={(0,6,7),(3,6,9),(4,1,2),(5,1,3),(1,0,1),(2,0,1)}
    MERGE={(0,0,1),(1,0,2),(2,0,2),(2,7,8),(3,5,6),(3,6,8),(5,2,3)}
    for u,rooms in ROOMS.items():
        n=len(rooms)
        for i in range(n):
            s0,s1,t0,t1,ty=rooms[i]
            for j in range(i+1,n):
                a0,a1,b0,b1,_=rooms[j]
                if (u,i,j) in MERGE or (u,j,i) in MERGE: continue
                th=0.0 if (u,i,j) in OPEN or (u,j,i) in OPEN else 0.1
                if abs(s1-a0)<1e-6:
                    lo,hi=max(t0,b0),min(t1,b1)
                    if hi-lo>1e-6: W([(s1,lo),(s1,hi)],th)
                if abs(a1-s0)<1e-6:
                    lo,hi=max(t0,b0),min(t1,b1)
                    if hi-lo>1e-6: W([(s0,lo),(s0,hi)],th)
                if abs(t1-b0)<1e-6:
                    lo,hi=max(s0,a0),min(s1,a1)
                    if hi-lo>1e-6: W([(lo,t1),(hi,t1)],th)
                if abs(b1-t0)<1e-6:
                    lo,hi=max(s0,a0),min(s1,a1)
                    if hi-lo>1e-6: W([(lo,t0),(hi,t0)],th)
    # demising / core walls
    W([(B01,-7.5),(B01,0.42),(12.879,0.42),(12.879,0.663)],0.2)
    fw((12.979,0.663),(13.068,3.455),0.2,(-1,0))
    W([(12.968,3.455),(12.968,11.5)],0.2)
    W([(B01,0.42),(20.8,0.42)],0.15)
    fw((19.337,0.468),(19.385,1.868),0.15,(1,0))
    fw((18.101,1.904),(19.385,1.868),0.15,(0,1))
    fw((17.873,0.513),(17.962,3.305),0.15,(1,0))
    fw((17.962,3.305),(13.068,3.455),0.15,(0,1))
    W([(20.8,0.42),(20.8,SW)],0.15)
    W([(B12,-7.5),(B12,SW)],0.2)
    W([(28.9,0.42),(30.15,0.42),(30.15,-0.05),(31.66,-0.05),(31.66,0.007)],0.15)
    fw((31.732,0.082),(36.654,-0.064),0.15,(0,-1))
    W([(36.754,-7.5),(36.754,-0.064)],0.2)
    fw((36.654,-0.064),(36.739,2.706),0.2,(1,0))
    W([(36.839,2.706),(36.839,11.5)],0.2)
    W([(20.8,SW),(28.9,SW)],0.15)
    W([(12.968,SE),(36.839,SE)],0.15)
    W([(28.9,0.42),(28.9,SW)],0.15)
    fw((30.254,0.125),(30.295,1.517),0.15,(-1,0))
    fw((30.295,1.517),(31.593,1.483),0.15,(0,1))
    fw((31.732,0.082),(31.819,2.888),0.15,(-1,0))
    fw((31.819,2.888),(36.739,2.706),0.15,(0,1))
    W([(24.9,SE),(24.9,11.5)],0.2)
    # labels
    LAB=[
     ((11.9,1.9),'corridor',0),((11.9,-4.2),'bedroom',0),((8.3,-4.2),'bedroom',0),
     ((11.9,-0.8),'bathroom',0),((8.3,-0.8),'storeroom',0),((8.3,1.9),'kitchen',0),((9.9,6.6),'living',0),
     ((18.0,-0.1),'corridor',1),((23.5,2.0),'kitchen',1),((13.6,-3.0),'living',1),
     ((16.9,-3.5),'bedroom',1),((19.5,-3.5),'bedroom',1),((21.7,-2.0),'bathroom',1),
     ((21.7,-5.0),'storeroom',1),((23.7,-3.5),'dining',1),
     ((28.7,-0.6),'corridor',2),((26.1,2.0),'kitchen',2),((26.0,-4.5),'bedroom',2),
     ((28.4,-4.5),'bedroom',2),((30.5,-3.0),'bathroom',2),((30.5,-5.2),'storeroom',2),((34.6,-3.5),'living',2),
     ((37.9,1.1),'corridor',3),((37.9,-3.8),'bedroom',3),((37.9,(2.7+SE)/2),'bathroom',3),
     ((39.9,-3.8),'bedroom',3),((39.9,(2.7+SE)/2),'storeroom',3),((41.9,2.2),'living',3),
     ((39.9,(SE+8.5)/2),'kitchen',3),((41.9,-3.8),'dining',3),
     ((13.8,(SE+6.6)/2),'corridor',4),((13.8,8.2),'kitchen',4),((17.2,7.6),'living',4),
     ((21.4,7.6),'bedroom',4),((23.9,(SE+7)/2),'bathroom',4),((23.9,8.6),'storeroom',4),
     ((36.0,(SE+6.6)/2),'corridor',5),((35.2,8.0),'kitchen',5),((32.0,8.0),'living',5),
     ((28.8,7.6),'bedroom',5),((26.0,(SE+7)/2),'bathroom',5),((26.0,8.6),'storeroom',5),
     ((26.0,(SW+SE)/2),'corridor',None),
    ]
    for at,typ,unit in LAB: L(at,typ,unit)
    # doors
    DR=[
     ((12.92,2.0),1.0,'entrance'),((11.5,3.45),0.8,'room'),((9.8,2.0),0.8,'room'),
     ((11.9,0.42),0.7,'room'),((10.9,-4.2),0.8,'room'),
     ((9.8,-4.2),0.8,'room'),((9.8,-0.8),0.7,'room'),
     ((20.1,0.42),1.0,'entrance'),((15.6,-0.1),0.8,'room'),
     ((16.9,-0.6),0.8,'room'),((19.5,-0.6),0.8,'room'),((21.7,-0.6),0.7,'room'),
     ((21.7,-3.5),0.7,'room'),((23.7,-0.6),0.8,'room'),
     ((29.5,0.42),1.0,'entrance'),((26.0,-1.6),0.8,'room'),
     ((28.4,-1.6),0.8,'room'),((30.5,-1.6),0.7,'room'),((29.6,-5.2),0.7,'room'),
     ((32.0,-1.6),0.8,'room'),((32.6,-0.6),0.8,'room'),
     ((36.79,1.3),1.0,'entrance'),((37.9,-0.5),0.8,'room'),((37.9,2.7),0.7,'room'),
     ((38.9,1.1),0.8,'room'),((39.9,-0.5),0.8,'room'),((39.9,2.7),0.7,'room'),
     ((40.9,7.6),0.8,'room'),((41.9,-0.5),0.9,'room'),
     ((14.0,SE),1.0,'entrance'),((14.6,(SE+6.6)/2),0.8,'room'),((13.8,6.6),0.8,'room'),
     ((19.8,7.6),0.8,'room'),((23.0,(SE+7)/2),0.7,'room'),((23.0,8.6),0.7,'room'),
     ((35.8,SE),1.0,'entrance'),((35.2,(SE+6.6)/2),0.8,'room'),((36.0,6.6),0.8,'room'),
     ((30.4,7.6),0.8,'room'),((27.2,(SE+7)/2),0.7,'room'),((27.2,8.6),0.7,'room'),
     ((19.44,1.2),0.9,'room'),((30.9,1.59),0.9,'room'),((17.99,2.6),0.9,'room'),((31.7,2.2),0.9,'room'),
    ]
    for at,w,k in DR: D(at,w,k)
    return walls,labels,doors

def r2(p): return [round(p[0],2),round(p[1],2)]
def clip_path(xy):
    from shapely.geometry import LineString as LS, MultiLineString, Polygon as PG
    from shapely.ops import unary_union
    core_solid=unary_union([PG(c.exterior.coords) for c in CORES])
    region=OUT.difference(core_solid)
    g=LS(xy).intersection(region)
    segs=[]
    if g.is_empty: return []
    if isinstance(g,LS): segs=[list(g.coords)]
    elif isinstance(g,MultiLineString): segs=[list(x.coords) for x in g.geoms]
    else:
        for x in getattr(g,'geoms',[g]):
            if isinstance(x,LS): segs.append(list(x.coords))
    return [s for s in segs if len(s)>=2]
def to_json(walls,labels,doors):
    out={"facade":FACADE,"walls":[],"labels":[],"doors":[]}
    for path,th in walls:
        xy=[to_xy(p) for p in path]
        for seg in clip_path(xy):
            out["walls"].append({"path":[r2(p) for p in seg],"thickness":th})
    for at,typ,unit in labels:
        d={"at":r2(to_xy(at)),"type":typ}
        if unit is not None: d["unit"]=unit
        out["labels"].append(d)
    for at,w,k in doors:
        out["doors"].append({"at":r2(to_xy(at)),"width":w,"kind":k})
    return out

def simulate(walls,labels,doors,dump=False):
    fb=OUT.difference(OUT.buffer(-FACADE))
    wp=[LineString([to_xy(p) for p in path]).buffer(max(th,0.001)/2,cap_style=2,join_style=2) for path,th in walls]
    wu=unary_union(wp); cu=unary_union(CORES)
    free=OUT.difference(fb).difference(wu).difference(cu)
    comps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    cl={}
    for i,c in enumerate(comps):
        for at,typ,unit in labels:
            if c.contains(Point(to_xy(at))): cl[i]=(typ,unit); break
    areas={}; unl=[]
    for i,c in enumerate(comps):
        if i in cl:
            typ,unit=cl[i]; areas[(unit,typ)]=areas.get((unit,typ),0)+c.area
        elif c.area>0.25:
            unl.append((round(c.area,2),[round(v,2) for v in to_st(c.representative_point().coords[0])]))
    nets=[sum(v for (uu,t),v in areas.items() if uu==u) for u in range(6)]
    pub=sum(v for (uu,t),v in areas.items() if uu is None)
    if dump:
        for u in range(6):
            tgt=DATA['programme'][u]['net_area']
            print(f"unit {u}: {nets[u]:.1f} target {tgt} diff {nets[u]-tgt:+.1f}")
            for (uu,t),v in sorted(areas.items(),key=lambda kv:(kv[0][0] is None,kv[0][0] or 0,kv[0][1])):
                if uu==u: print(f"    {t}: {v:.1f}")
        print("public:",round(pub,1),"unlabeled:",unl)
    return nets,pub,unl,comps,cl

DEFAULT=dict(SW=4.1,SE=5.45,B01=12.5,B12=24.3,E5=38.2,B04=12.968)
if __name__=='__main__':
    P=dict(DEFAULT)
    for a in sys.argv[1:]:
        if '=' in a:
            k,v=a.split('='); P[k]=float(v)
    w,l,d=make(P)
    nets,pub,unl,comps,cl=simulate(w,l,d,dump=True)
    json.dump(to_json(w,l,d),open('layout.json','w'),indent=1)
    print("params",P)
    print("wrote layout.json")
