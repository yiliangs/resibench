import json, sys
from geom import OUT, CORES, inner
from shapely.geometry import box, Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union

FAC = 0.25
AVAIL = inner(FAC).difference(unary_union(CORES))
FB = OUT.difference(inner(FAC))
W, L, D = [], [], []
def wall(pts, t=0.1):
    W.append({'path': [[round(x,2), round(y,2)] for x,y in pts], 'thickness': t})
def hw(y,x0,x1,t=0.1): wall([(x0,y),(x1,y)],t)
def vw(x,y0,y1,t=0.1): wall([(x,y0),(x,y1)],t)
def door(x,y,w=0.9,k='room'): D.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
RINGS={}
def core_ring(ci,t=0.15):
    ring = CORES[ci].buffer(t/2, join_style=2)
    pts=[[round(x,2),round(y,2)] for x,y in list(ring.exterior.coords)[:-1]]
    RINGS[ci]=pts
    W.append({'path':pts,'thickness':t})
def ring_door(ci,x,y,w=0.95):
    ls=LineString(RINGS[ci]+[RINGS[ci][0]])
    p=ls.interpolate(ls.project(Point(x,y)))
    door(p.x,p.y,w,'entrance')
core_ring(0); core_ring(1); core_ring(2)

# tunable boundaries
Y01 = float(sys.argv[1]) if len(sys.argv)>1 else 11.4   # u0/u1
Y15 = float(sys.argv[2]) if len(sys.argv)>2 else 19.5   # u1/u5
Y53 = float(sys.argv[3]) if len(sys.argv)>3 else 29.0   # u5 east strip / u3
X4  = float(sys.argv[4]) if len(sys.argv)>4 else 20.9   # u4/u6
Y6  = float(sys.argv[5]) if len(sys.argv)>5 else 4.5    # u6/u2 east

seen=set()
def unit(uid, regions, rects, doors, open_edges=()):
    E = AVAIL.intersection(unary_union(regions))
    openset = set(tuple(sorted([tuple(a),tuple(b)])) for a,b in open_edges)
    for (x0,y0,x1,y1,typ) in rects:
        clip = E.intersection(box(x0,y0,x1,y1))
        if clip.area < 0.3: continue
        rp = clip.representative_point()
        L.append({'at':[round(rp.x,2),round(rp.y,2)],'type':typ,'unit':uid})
        for a,b in [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]:
            key=tuple(sorted([a,b]))
            if key in seen: continue
            seg = LineString([a,b]).intersection(E)
            if seg.is_empty or seg.length < 0.1: continue
            m=((a[0]+b[0])/2,(a[1]+b[1])/2)
            mp=Point(m)
            if FB.buffer(0.02).covers(mp) or any(c.buffer(0.02).covers(mp) for c in CORES): continue
            seen.add(key)
            t = 0.0 if key in openset else 0.1
            geoms = seg.geoms if seg.geom_type=='MultiLineString' else [seg]
            for g in geoms:
                if g.length>=0.1: wall(list(g.coords), t)
    for d in doors:
        if isinstance(d[0],str): ring_door(int(d[0]), d[1], d[2])
        else: door(*d)

# global demising
vw(12.6,-1,9.3,0.15)
hw(Y01,-1,10.2,0.15); vw(10.2,9.3,Y01,0.15)
hw(Y15,-1,13.6,0.15)
hw(25.5,-1,6.4,0.15); hw(25.5,7.5,13.6,0.15); hw(27.2,-1,6.4,0.15); hw(Y53,7.5,13.6,0.15)
vw(X4,-1,9.05,0.15); vw(X4,9.05,10.4,0.15); hw(9.05,X4,28.66,0.15)
hw(Y6,31.0,39.2,0.15); vw(31.0,Y6,6.53,0.15); vw(31.0,12.44,15.5,0.15)

# UNIT 0
unit(0,[box(-1,-1,12.6,9.3),box(-1,9.3,10.2,Y01)],[
 (2,2.2,10.4,6,'living'),
 (10.4,2.2,12.6,6,'kitchen'),
 (10.4,6,12.6,9.3,'corridor'),
 (2,6,6,8.6,'bedroom'),
 (2,8.6,6,Y01,'bedroom'),
 (6,6,8.2,Y01,'corridor'),
 (8.2,6,10.4,8.6,'bathroom'),
 (8.2,8.6,10.4,Y01,'storeroom'),
],[('0',11.6,9.3),(11.5,6,0.9),(10.4,7.3,0.7),(8.2,7.3,0.7),(7,6,0.9),(6,7.3,0.8),(6,10,0.8),(8.2,10,0.7)],
 open_edges=[((10.4,2.2),(10.4,6))])

# UNIT 1
unit(1,[box(-1,Y01,13.6,Y15)],[
 (2,Y01,6,15.5,'bedroom'),
 (2,15.5,6,Y15,'bedroom'),
 (6,Y01,8.2,13.5,'bathroom'),
 (6,13.5,8.2,Y15,'corridor'),
 (8.2,Y01,13.6,16.5,'living'),
 (8.2,16.5,10.4,Y15,'storeroom'),
 (10.4,16.5,13.6,Y15,'kitchen'),
],[('0',10.2,12.5),(8.2,14.5,0.9),(6,14.5,0.8),(6,17.5,0.8),(7,13.5,0.7),(8.2,18,0.7)],
 open_edges=[((10.4,16.5),(13.6,16.5))])

# UNIT 5
unit(5,[box(-1,Y15,13.6,25.5),box(-1,25.5,6.4,27.2),box(7.5,25.5,13.6,Y53)],[
 (2,Y15,6,22.5,'bedroom'),
 (2,22.5,6,25.5,'bedroom'),
 (2,25.5,6.4,27.2,'bedroom'),
 (6,Y15,8.5,22.5,'corridor'),
 (6,22.5,8.5,24,'bathroom'),
 (6,24,8.5,25.5,'storeroom'),
 (8.5,Y15,13.6,22.5,'living'),
 (8.5,22.5,13.6,25.5,'kitchen'),
 (7.5,25.5,8.5,Y53,'corridor'),
 (8.5,25.5,13.6,Y53,'storeroom'),
],[('1',7.4,28),(8,25.5,0.8),(8.5,21,0.9),(6,21,0.8),(6,24,0.8),(7.2,22.5,0.7),(7.2,24,0.7),(8.5,24,0.8),(8.5,27,0.7),(4,25.5,0.8)],
 open_edges=[((8.5,22.5),(13.6,22.5))])

# UNIT 3
unit(3,[box(-1,Y53,13.6,39)],[
 (0,Y53,5.5,33,'bedroom'),
 (0,33,5.5,37.9,'bedroom'),
 (5.5,Y53,8.5,31,'corridor'),
 (5.5,31,8.5,33,'bathroom'),
 (5.5,33,8.5,35.5,'storeroom'),
 (5.5,35.5,8.5,37.9,'kitchen'),
 (8.5,Y53,13.6,33,'living'),
 (8.5,33,13.6,37.9,'dining'),
],[('1',5.6,29.8),(8.5,31,0.9),(5.5,31.5,0.8),(5.5,35,0.8),(7,31,0.7),(7,33,0.7),(7,35.5,0.8),(2.5,33,0.8)],
 open_edges=[((8.5,33),(13.6,33))])

# UNIT 4
unit(4,[box(12.6,-1,X4,10.4)],[
 (12.6,2.2,16.5,5.5,'bedroom'),
 (12.6,5.5,16.5,10.4,'bedroom'),
 (16.5,2.2,19,5.5,'living'),
 (16.5,5.5,19,7.5,'corridor'),
 (16.5,7.5,19,10.4,'bathroom'),
 (19,2.2,X4,5.5,'storeroom'),
 (19,5.5,X4,10.4,'kitchen'),
],[(X4,9.6,0.95,'entrance'),(16.5,3.5,0.8),(16.5,7,0.8),(17.7,5.5,0.9),(17.7,7.5,0.7),(19,6.5,0.8),(19,3.5,0.7)],
 open_edges=[((19,5.5),(19,7.5))])

# UNIT 6
unit(6,[box(X4,-1,28.66,9.05),box(28.66,-1,31,6.53),box(31,-1,39.2,Y6)],[
 (X4,2.2,24.5,5.5,'bedroom'),
 (X4,5.5,24.5,9.05,'bedroom'),
 (24.5,5.5,26.5,7.5,'corridor'),
 (24.5,7.5,26.5,9.05,'bathroom'),
 (24.5,2.2,26.5,5.5,'dining'),
 (26.5,2.2,28.66,5.5,'kitchen'),
 (26.5,5.5,28.66,9.05,'storeroom'),
 (28.66,2.2,31,6.53,'corridor'),
 (31,2.2,39.2,Y6,'living'),
],[(25,9.05,0.95,'entrance'),(24.5,3.5,0.8),(24.5,7,0.8),(25.5,5.5,0.9),(25.5,7.5,0.7),(26.5,6.5,0.8),(28.66,4,0.8)],
 open_edges=[((26.5,2.2),(26.5,5.5)),((31,2.2),(31,Y6))])

# UNIT 2
unit(2,[box(31,Y6,39.2,15.5)],[
 (31,Y6,34.5,9.5,'bathroom'),
 (31,9.5,34.5,12.6,'corridor'),
 (31,12.6,34.5,15.5,'bedroom'),
 (34.5,Y6,39.2,9.5,'living'),
 (34.5,9.5,39.2,12.6,'kitchen'),
 (34.5,12.6,39.2,15.5,'bedroom'),
],[(31,11,0.95,'entrance'),(34.5,11,0.8),(36,12.6,0.8),(32.7,9.5,0.7),(32.7,12.6,0.8)],
 open_edges=[((34.5,9.5),(39.2,9.5))])

L.append({'at':[25,9.6],'type':'corridor'}); ring_door(2,28.66,9.6)
L.append({'at':[29.3,13.5],'type':'corridor'}); ring_door(2,29.3,12.44)

json.dump({'facade':FAC,'walls':W,'labels':L,'doors':D}, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(W),'labels',len(L),'doors',len(D))
