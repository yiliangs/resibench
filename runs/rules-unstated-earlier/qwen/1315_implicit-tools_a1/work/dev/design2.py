import json
from geom import OUT, CORES, inner
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import unary_union

FAC = 0.25
AVAIL = inner(FAC).difference(unary_union(CORES))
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

seen_edges = set()
def unit(uid, regions, rects, doors, open_edges=()):
    E = AVAIL.intersection(unary_union(regions))
    open_set = set()
    for e in open_edges:
        open_set.add(tuple(sorted([tuple(e[0]), tuple(e[1])])))
    for (x0,y0,x1,y1,typ) in rects:
        clip = E.intersection(box(x0,y0,x1,y1))
        if clip.area < 0.3:
            continue
        rp = clip.representative_point()
        L.append({'at':[round(rp.x,2),round(rp.y,2)],'type':typ,'unit':uid})
        edges = [((x0,y0),(x1,y0)), ((x1,y0),(x1,y1)), ((x1,y1),(x0,y1)), ((x0,y1),(x0,y0))]
        for a,b in edges:
            key = tuple(sorted([a,b]))
            if key in seen_edges: continue
            m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            if E.boundary.distance(Point(m)) < 0.05:
                continue  # on envelope perimeter (facade/core/demising)
            seen_edges.add(key)
            t = 0.0 if key in open_set else 0.1
            wall([a,b], t)
    for d in doors:
        if d[0]=='RING0': ring_door(0,d[1],d[2])
        elif d[0]=='RING1': ring_door(1,d[1],d[2])
        else: door(*d)

X4 = 20.9; Y6 = 4.5
# global demising
vw(12.6,-1,9.3,0.15)
hw(10.6,-1,10.2,0.15); vw(10.2,9.3,10.6,0.15)
hw(19.5,-1,13.6,0.15)
hw(25.5,-1,6.4,0.15); hw(25.5,7.5,13.6,0.15); hw(27.2,-1,6.4,0.15); hw(29.0,7.5,13.6,0.15)
vw(X4,-1,9.05,0.15); vw(X4,9.05,10.4,0.15); hw(9.05,X4,28.66,0.15)
hw(Y6,31.0,39.2,0.15); vw(31.0,12.44,15.5,0.15)

# UNIT 0
unit(0, [box(-1,-1,12.6,9.3), box(-1,9.3,10.2,10.6)], [
 (2.0,2.2,12.6,6.0,'living'),
 (2.0,6.0,6.0,8.6,'bedroom'),
 (2.0,8.6,6.0,10.6,'bedroom'),
 (6.0,6.0,8.2,8.6,'corridor'),
 (6.0,8.6,8.2,10.6,'bathroom'),
 (8.2,6.0,10.4,8.6,'storeroom'),
 (8.2,8.6,10.4,10.6,'kitchen'),
 (10.4,6.0,12.6,9.3,'corridor'),
], [('RING0',11.6,9.3), (11.4,6.0,0.9), (10.4,7.3,0.8), (10.4,8.9,0.8),
    (7.1,6.0,0.9), (6.0,7.3,0.8), (7.1,8.6,0.7), (8.2,7.3,0.7), (9.3,8.6,0.8), (4.0,8.6,0.8)])

# UNIT 1
unit(1, [box(-1,10.6,13.6,19.5)], [
 (2.0,10.6,6.0,15.0,'bedroom'),
 (2.0,15.0,6.0,19.5,'bedroom'),
 (6.0,10.6,8.2,13.0,'corridor'),
 (6.0,13.0,8.2,15.0,'bathroom'),
 (6.0,15.0,8.2,19.5,'kitchen'),
 (8.2,10.6,13.6,16.5,'living'),
 (8.2,16.5,13.6,19.5,'storeroom'),
], [('RING0',10.2,11.0), (6.0,12.0,0.8), (6.0,17.0,0.8), (7.1,13.0,0.7),
    (7.1,15.0,0.8), (8.2,13.5,0.9), (8.2,18.0,0.7), (4.0,15.0,0.8)])

# UNIT 5
unit(5, [box(-1,19.5,13.6,25.5), box(-1,25.5,6.4,27.2), box(7.5,25.5,13.6,29.0)], [
 (2.0,19.5,6.0,22.5,'bedroom'),
 (2.0,22.5,6.0,25.5,'bedroom'),
 (6.0,19.5,8.5,22.5,'corridor'),
 (6.0,22.5,8.5,24.0,'bathroom'),
 (6.0,24.0,8.5,25.5,'kitchen'),
 (8.5,19.5,13.6,25.5,'living'),
 (8.5,25.5,13.6,29.0,'storeroom'),
 (2.0,25.5,6.4,27.2,'bedroom'),
], [('RING1',7.4,28.0), (6.0,21.0,0.8), (6.0,24.0,0.8), (7.2,22.5,0.7),
    (7.2,24.0,0.8), (8.5,21.0,0.9), (8.5,24.0,0.8), (8.5,27.0,0.7), (4.0,25.5,0.8)])

# UNIT 3
unit(3, [box(-1,29.0,13.6,39)], [
 (0.0,29.0,5.5,33.0,'bedroom'),
 (0.0,33.0,5.5,37.9,'bedroom'),
 (5.5,29.0,8.5,31.0,'corridor'),
 (5.5,31.0,8.5,33.0,'bathroom'),
 (5.5,33.0,8.5,35.5,'kitchen'),
 (5.5,35.5,8.5,37.9,'storeroom'),
 (8.5,29.0,13.6,33.0,'living'),
 (8.5,33.0,13.6,37.9,'dining'),
], [('RING1',5.6,29.8), (5.5,31.5,0.8), (5.5,35.0,0.8), (7.0,31.0,0.7),
    (7.0,33.0,0.8), (7.0,35.5,0.7), (8.5,31.0,0.9), (8.5,35.0,0.8), (2.5,33.0,0.8)])

# UNIT 4
unit(4, [box(12.6,-1,X4,10.4)], [
 (12.6,2.2,16.5,5.5,'bedroom'),
 (12.6,5.5,16.5,10.4,'bedroom'),
 (16.5,2.2,19.0,5.5,'living'),
 (16.5,5.5,19.0,7.5,'corridor'),
 (16.5,7.5,19.0,10.4,'bathroom'),
 (19.0,2.2,X4,5.5,'storeroom'),
 (19.0,5.5,X4,10.4,'kitchen'),
], [(X4,9.6,0.95,'entrance'), (16.5,3.5,0.8), (16.5,7.0,0.8), (17.7,5.5,0.9),
    (17.7,7.5,0.7), (19.0,6.5,0.8), (19.0,3.5,0.7)])

# UNIT 6
unit(6, [box(X4,-1,28.66,9.05), box(28.66,-1,31,6.53), box(31,-1,39.2,Y6)], [
 (X4,2.2,24.5,5.5,'bedroom'),
 (X4,5.5,24.5,9.05,'bedroom'),
 (24.5,2.2,26.5,5.5,'living'),
 (24.5,5.5,26.5,7.5,'corridor'),
 (24.5,7.5,26.5,9.05,'bathroom'),
 (26.5,2.2,28.66,5.5,'storeroom'),
 (26.5,5.5,28.66,9.05,'kitchen'),
 (28.66,2.2,31,6.53,'storeroom'),
 (31,2.2,39.2,Y6,'dining'),
], [(25.0,9.05,0.95,'entrance'), (24.5,3.5,0.8), (24.5,7.0,0.8), (25.5,5.5,0.9),
    (25.5,7.5,0.7), (26.5,6.5,0.8), (26.5,3.5,0.7), (28.66,4.0,0.7), (33.0,Y6,0.8)])

# UNIT 2
unit(2, [box(31,Y6,39.2,15.5)], [
 (31,Y6,34.5,9.5,'bedroom'),
 (31,9.5,34.5,12.6,'corridor'),
 (31,12.6,34.5,15.5,'bathroom'),
 (34.5,Y6,39.2,9.5,'living'),
 (34.5,9.5,39.2,12.6,'kitchen'),
 (34.5,12.6,39.2,15.5,'bedroom'),
], [(31.0,13.2,0.95,'entrance'), (34.5,7.0,0.8), (34.5,11.0,0.8), (34.5,14.0,0.8),
    (32.7,9.5,0.8), (32.7,12.6,0.7)])

# public corridors
L.append({'at':[25.0,9.6],'type':'corridor'})
ring_door(2,28.66,9.6)
L.append({'at':[29.3,13.5],'type':'corridor'})
ring_door(2,29.3,12.44)

json.dump({'facade':FAC,'walls':W,'labels':L,'doors':D}, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(W),'labels',len(L),'doors',len(D))
