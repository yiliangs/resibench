import json, sys
from geom import OUT, CORES, inner
from shapely.geometry import box, LineString, Point, Polygon
from shapely.ops import unary_union

FAC = 0.25
INN = inner(FAC)
AVAIL = INN.difference(unary_union(CORES))
FB = OUT.difference(INN)
CU = unary_union(CORES)
W, L, D = [], [], []
def wall(pts, t=0.1):
    W.append({'path': [[round(x,2), round(y,2)] for x,y in pts], 'thickness': t})
def hw(y,x0,x1,t=0.1): wall([(x0,y),(x1,y)],t)
def vw(x,y0,y1,t=0.1): wall([(x,y0),(x,y1)],t)
def door(x,y,w=0.9,k='room'): D.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
RINGS={}
def core_ring(ci,t=0.18):
    off = CORES[ci].buffer(t/2+0.015, join_style=1).exterior
    cen = CORES[ci].centroid
    pts=[]
    for x,y in off.coords:
        import math as _m
        cand=[(fx,fy) for fx in (_m.floor(x*100)/100, _m.ceil(x*100)/100) for fy in (_m.floor(y*100)/100, _m.ceil(y*100)/100)]
        bx,by=max(cand,key=lambda p:(p[0]-cen.x)**2+(p[1]-cen.y)**2)
        pts.append([round(bx,2),round(by,2)])
    RINGS[ci]=pts; W.append({'path':pts,'thickness':t})
def ring_door(ci,x,y,w=0.95):
    ls=LineString(RINGS[ci]+[RINGS[ci][0]]); p=ls.interpolate(ls.project(Point(x,y))); door(p.x,p.y,w,'entrance')
core_ring(0); core_ring(1, t=0.22); core_ring(2)

Y01=float(sys.argv[1]) if len(sys.argv)>1 else 11.4
Y15=float(sys.argv[2]) if len(sys.argv)>2 else 19.5
Y53=float(sys.argv[3]) if len(sys.argv)>3 else 29.0
X4 =float(sys.argv[4]) if len(sys.argv)>4 else 20.9
Y6 =float(sys.argv[5]) if len(sys.argv)>5 else 4.5

seen=set()
def unit(uid, regions, rects, pairs, entrance=None, open_edges=()):
    E = AVAIL.intersection(unary_union(regions))
    openset = set(tuple(sorted([tuple(a),tuple(b)])) for a,b in open_edges)
    clips=[]
    for (x0,y0,x1,y1,typ) in rects:
        clip = E.intersection(box(x0,y0,x1,y1))
        if clip.geom_type not in ('Polygon','MultiPolygon'):
            gs = [g for g in getattr(clip,'geoms',[]) if g.geom_type in ('Polygon','MultiPolygon')]
            clip = unary_union(gs) if gs else Polygon()
        clips.append(clip)
        if clip.area < 0.3: continue
        rp = clip.representative_point()
        L.append({'at':[round(rp.x,2),round(rp.y,2)],'type':typ,'unit':uid})
        for a,b in [((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))]:
            key=tuple(sorted([a,b]))
            if key in seen: continue
            seg = LineString([a,b]).intersection(E.buffer(0.12)).difference(CU)
            if seg.is_empty or seg.length < 0.1: continue
            mp=Point(((a[0]+b[0])/2,(a[1]+b[1])/2))
            if any(c.buffer(0.18).covers(mp) for c in CORES): continue
            seen.add(key)
            t = 0.0 if key in openset else 0.1
            parts = seg.geoms if seg.geom_type in ('MultiLineString','GeometryCollection') else [seg]
            for g in parts:
                if g.geom_type=='LineString' and g.length>=0.1: wall(list(g.coords), t)
    if entrance:
        if entrance[0] is None: door(entrance[1], entrance[2], 0.95, 'entrance')
        else: ring_door(*entrance)
    for (i,j,w) in pairs:
        if clips[i] is None or clips[j] is None or clips[i].is_empty or clips[j].is_empty:
            print('EMPTY CLIP', uid, i, j); continue
        shared = clips[i].boundary.intersection(clips[j].boundary)
        if shared is None or shared.is_empty or shared.length < 0.2:
            print('NO SHARED EDGE', uid, i, j); continue
        parts = shared.geoms if shared.geom_type in ('MultiLineString','GeometryCollection') else [shared]
        parts = [p for p in parts if p.geom_type=='LineString' and p.length>0.2]
        if not parts:
            print('NO SHARED EDGE', uid, i, j); continue
        g = max(parts, key=lambda p:p.length)
        m = g.interpolate(g.length/2)
        door(m.x, m.y, w)

vw(12.6,-1,9.3,0.15)
hw(9.3,10.2,11.0,0.15)
hw(Y01,-1,10.2,0.15); vw(10.2,9.3,Y01,0.15)
hw(Y15,-1,13.6,0.15)
hw(25.0,8.5,13.6,0.15); hw(27.05,2.6,6.4,0.15); hw(Y53,7.3,13.6,0.15)
vw(X4,-1,8.3,0.15); vw(X4,8.3,10.4,0.15); hw(8.3,X4,28.66,0.15)
hw(Y6,31.0,39.2,0.15); vw(31.0,Y6,6.45,0.15)

unit(0,[box(-1,-1,12.6,9.3),box(-1,9.3,10.2,Y01)],[
 (4.6,1.5,10.4,5.0,'living'),(10.4,1.5,12.6,6.2,'kitchen'),(10.4,6.2,12.6,9.3,'corridor'),
 (2.4,5.0,6.2,8.7,'bedroom'),(2.0,8.7,9.8,Y01,'bedroom'),(6.2,7.0,10.4,8.7,'corridor'),
 (6.2,5.0,8.3,7.0,'bathroom'),(8.3,5.0,10.4,7.0,'storeroom')],
 [(2,1,0.9),(2,7,0.7),(7,6,0.7),(6,5,0.7),(5,3,0.8),(5,4,0.8),(3,0,0.8)],
 entrance=(0,11.6,9.3))

unit(1,[box(-1,Y01,13.6,Y15)],[
 (2,Y01,6,15.5,'bedroom'),(2,15.5,6,Y15,'bedroom'),(6,Y01,8.2,13.5,'bathroom'),
 (6,13.5,8.2,Y15,'corridor'),(8.2,Y01,13.6,16.5,'living'),(8.2,17.8,10.4,Y15,'storeroom'),
 (10.4,16.5,13.6,Y15,'kitchen')],
 [(4,3,0.9),(3,0,0.8),(3,1,0.8),(3,2,0.7),(3,5,0.7),(5,6,0.8)],
 entrance=(0,10.2,12.5))

unit(5,[box(-1,Y15,13.6,25.5),box(-1,25.5,6.4,27.05),box(7.5,25.5,13.6,Y53)],[
 (2,Y15,6,22.5,'bedroom'),(2,22.5,6,27.05,'bedroom'),
 (6,Y15,7.4,25.5,'corridor'),(7.4,Y15,13.6,22.45,'living'),(7.4,22.45,13.6,25.0,'kitchen'),
 (7.0,25.5,8.5,Y53,'corridor'),(8.5,25.0,13.6,28.2,'bedroom'),(8.5,28.2,13.6,Y53,'bathroom'),(7.4,25.0,8.5,25.5,'corridor')],
 [(5,6,0.8),(5,7,0.7),(2,4,0.8),(2,0,0.8),(2,1,0.8),(2,3,0.9),(2,8,0.9),(8,5,0.9)],
 entrance=(1,7.4,28))

unit(3,[box(-1,Y53,13.6,39)],[
 (0,Y53,5.5,33,'bedroom'),(0,33,5.5,37.9,'bedroom'),(5.5,Y53,8.5,31,'corridor'),
 (5.5,31,8.5,33,'bathroom'),(5.5,33,8.5,34.2,'corridor'),(5.5,34.2,8.5,37.9,'kitchen'),
 (8.5,Y53,13.6,35.5,'living'),(8.5,35.5,13.6,37.9,'storeroom')],
 [(2,6,0.9),(2,0,0.8),(2,3,0.7),(3,4,0.8),(4,1,0.8),(4,5,0.8),(4,6,0.9),(6,7,0.7)],
 entrance=(1,5.6,29.8))

unit(4,[box(12.6,-1,X4,10.4)],[
 (12.6,0.0,16.0,5.5,'bedroom'),(12.6,5.5,16.5,10.4,'bedroom'),(16.0,0.0,19,5.5,'living'),
 (16.5,5.5,19,7.5,'corridor'),(16.5,7.5,19,10.4,'bathroom'),(19,0.0,X4,5.5,'storeroom'),
 (19,5.5,X4,10.4,'kitchen')],
 [(6,3,0.9),(3,2,0.9),(3,4,0.7),(3,1,0.8),(2,0,0.8),(2,5,0.7)],
 entrance=(None,X4,9.0))

unit(6,[box(X4,-1,28.66,8.3),box(28.66,-1,31,6.53),box(31,-1,39.2,Y6)],[
 (X4,0.0,23.0,6.0,'bedroom'),(31,0.0,39.2,Y6,'bedroom'),(24.5,5.5,26.5,8.3,'corridor'),
 (26.5,5.5,28.66,8.3,'bathroom'),(23.0,0.0,26.5,5.5,'living'),(26.5,0.0,28.66,5.5,'kitchen'),
 (X4,6.0,23.0,8.3,'storeroom'),(23.0,5.5,24.5,8.3,'corridor'),(28.66,0.0,31,6.53,'corridor')],
 [(2,3,0.7),(2,4,0.9),(5,8,0.8),(4,0,0.8),(8,1,0.8),(4,5,0.8),(7,2,0.9),(7,6,0.7)],
 entrance=(None,25,8.3))

unit(2,[box(30.92,Y6,39.2,15.5),box(27.6,12.6,30.92,15.5)],[
 (30.92,Y6,34.5,7.6,'storeroom'),(30.92,7.6,34.5,9.6,'bathroom'),(30.92,9.6,34.5,11.6,'corridor'),(30.92,11.6,34.3,15.5,'bedroom'),
 (34.5,Y6,39.2,9.6,'living'),(34.5,9.6,39.2,11.6,'kitchen'),(34.3,11.6,39.2,15.5,'bedroom'),(27.6,12.6,30.92,15.5,'storeroom')],
 [(2,1,0.7),(2,3,0.8),(2,5,0.8),(5,6,0.8),(3,7,0.7),(4,5,0.8),(1,0,0.7)],
 entrance=(2,31.05,10.6))

L.append({'at':[25,8.9],'type':'corridor'}); ring_door(2,28.66,8.9)

json.dump({'facade':FAC,'walls':W,'labels':L,'doors':D}, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(W),'labels',len(L),'doors',len(D))
