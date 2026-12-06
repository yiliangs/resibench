import math, json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from geo import *

def frame(ang, ox, oy):
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a)); n = (-math.sin(a), math.cos(a))
    def P(s, t):
        return (round(ox + u[0]*s + n[0]*t, 2), round(oy + u[1]*s + n[1]*t, 2))
    return P
L = frame(40.0, 13.76, 0.0)
R = frame(45.0, 30.32, 11.41)
def rect(P, s0, s1, t0, t1):
    return Polygon([P(s0,t0), P(s1,t0), P(s1,t1), P(s0,t1)])

A01 = 8.0; U45 = 16.0; COREND = 17.5
corSE = [L(-1,10.6), L(14,10.6), R(7,11.0), R(2,11.0), R(2,11.0), R(16,11.0), R(16,12.0), R(COREND,12.0)]
corNW = [L(-1,14.0), L(8.6,14.0), L(8.6,14.2), L(13.1,14.2), L(13.1,13.0), L(14,13.0),
         R(7,12.63), R(9.69,12.63), R(9.69,14.61), R(11.91,14.61), R(11.91,12.63), R(COREND,12.63)]
COR = Polygon(corSE + corNW[::-1])
COR = unary_union([COR, rect(R,-1,2,11.0,12.63), rect(R,2,16,11.0,12.63), rect(R,16,17.5,12.0,12.63), rect(R,-1,2.0,-1,11.0), rect(R,-1,2.0,10.9,11.1)])
if not COR.is_valid: COR = COR.buffer(0)
plate = OUTLINE
coreU = unary_union([Polygon(c.exterior) for c in CORES])
COR = unary_union([COR, rect(R,11.91,12.6,12.63,26.0), rect(R,7.41,11.91,16.0,26.0).difference(coreU)])
leftover = plate.difference(COR).difference(coreU)
SEhalf = unary_union([rect(L,-1,30,-5,11.4), rect(R,-1,30,-5,11.8),
                      Polygon([L(14,11.4), R(7,11.8), R(7,-5), L(14,-5)])])
SE = leftover.intersection(SEhalf); NW = leftover.difference(SEhalf)
Bse=(30.5,13.0); Bnw=(16.9,28.8)
def halfplane(left=True):
    dx,dy = Bnw[0]-Bse[0], Bnw[1]-Bse[1]; nx,ny = -dy,dx
    if not left: nx,ny=-nx,-ny
    b=200
    return Polygon([Bse,Bnw,(Bnw[0]+nx*b,Bnw[1]+ny*b),(Bse[0]+nx*b,Bse[1]+ny*b)])
LEFT=halfplane(True); RIGHT=halfplane(False)
def Lle(s): return Polygon([L(s-200,-10),L(s,-10),L(s,40),L(s-200,40)])
def Lge(s): return Polygon([L(s,-10),L(s+200,-10),L(s+200,40),L(s,40)])
def Rle(s): return Polygon([R(s-200,-10),R(s,-10),R(s,40),R(s-200,40)])
def Rge(s): return Polygon([R(s,-10),R(s+200,-10),R(s+200,40),R(s,40)])
zone2bound = unary_union([Lle(8.55), rect(L,8.55,10.17,15.76,40)])
zones = {
 0: SE.intersection(Lle(A01)),
 1: SE.intersection(Lle(19.3)).difference(Lle(A01)),
 2: NW.intersection(zone2bound),
 3: NW.intersection(Lge(13.03)).intersection(Rle(7.41)),
 4: SE.difference(Lle(19.3)).intersection(Rle(U45)),
 5: unary_union([NW.intersection(Rge(11.91)), SE.intersection(Rge(U45))]),
}

WALLS=[]; LABELS=[]; DOORS=[]
def addwall(pts, t):
    WALLS.append({'path':[[round(x,2),round(y,2)] for x,y in pts],'thickness':t})
def seg_clip(p0, p1, poly):
    inter = LineString([p0,p1]).intersection(poly)
    gs = list(inter.geoms) if hasattr(inter,'geoms') else [inter]
    return [list(g.coords) for g in gs if g.geom_type=='LineString' and g.length>0.05]
def framewall(P, orient, c, a, b, t, zone):
    p0 = P(c,a) if orient=='s' else P(a,c)
    p1 = P(c,b) if orient=='s' else P(b,c)
    for seg in seg_clip(p0,p1,zone): addwall(seg,t)
def room(P,s0,s1,t0,t1,typ,unit,zone):
    poly = rect(P,s0,s1,t0,t1).intersection(zone)
    if poly.area<0.5: return
    c = poly.representative_point()
    LABELS.append({'at':[round(c.x,2),round(c.y,2)],'type':typ,'unit':unit})
def door(P,s,t,kind,width=0.9):
    x,y = P(s,t); DOORS.append({'at':[x,y],'width':width,'kind':kind})

def boundary_walls(poly, t):
    if poly.geom_type != 'Polygon': return
    for r in [poly.exterior]+list(poly.interiors):
        cs=list(r.coords)
        for i in range(len(cs)-1):
            p0,p1=cs[i],cs[i+1]
            if p0==p1: continue
            mid=Point((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
            if OUTLINE.exterior.distance(mid)<0.05: continue
            addwall([p0,p1],t)
seen=set(); out=[]
def flush():
    global WALLS
    for w in WALLS:
        key=tuple(sorted(tuple(p) for p in w['path']))
        if key in seen: continue
        seen.add(key); out.append(w)
    WALLS=out
for u,z in zones.items():
    for p in (list(z.geoms) if hasattr(z,'geoms') else [z]): boundary_walls(p,0.2)
cp = COR.intersection(plate)
for p in (list(cp.geoms) if hasattr(cp,'geoms') else [cp]): boundary_walls(p,0.2)
flush()
LABELS.append({'at':[round(L(3,12.3)[0],2),round(L(3,12.3)[1],2)],'type':'corridor'})
door(L,10.5,14.2,'room',1.2)   # corridor -> staircase 1
door(R,10.8,14.61,'room',1.2)  # corridor -> staircase 2

# ---- unit 0 (2.5) L SE
z=zones[0]
room(L,-0.5,4.0,-0.5,5.6,'living',0,z); room(L,4.0,8.2,-0.5,5.6,'bedroom',0,z)
room(L,-0.5,3.0,5.6,12.0,'kitchen',0,z); room(L,3.0,5.6,5.6,12.0,'corridor',0,z)
room(L,5.6,8.2,5.6,8.2,'bathroom',0,z); room(L,5.6,8.2,8.2,12.0,'storeroom',0,z)
framewall(L,'t',5.6,-0.5,3.0,0.0,z); framewall(L,'t',5.6,3.0,8.2,0.12,z)
framewall(L,'s',4.0,-0.5,5.6,0.12,z); framewall(L,'s',3.0,5.6,12.0,0.12,z)
framewall(L,'s',5.6,5.6,12.0,0.12,z); framewall(L,'t',8.2,5.6,8.2,0.12,z)
door(L,4.3,10.6,'entrance',1.0); door(L,3.5,5.6,'room'); door(L,4.8,5.6,'room')
door(L,5.6,6.9,'room'); door(L,5.6,9.5,'room')
# ---- unit 1 (3.5) L SE
z=zones[1]
room(L,8.0,12.5,-0.5,5.6,'living',1,z); room(L,12.5,16.2,-0.5,5.6,'bedroom',1,z)
room(L,16.2,18.3,-0.5,5.6,'bedroom',1,z)
room(L,8.0,11.0,5.6,12.0,'kitchen',1,z)
room(L,11.0,18.3,8.0,12.0,'corridor',1,z); room(L,11.0,14.0,5.6,8.0,'corridor',1,z)
room(L,14.0,16.2,5.6,8.0,'bathroom',1,z); room(L,16.2,18.3,5.6,8.0,'storeroom',1,z)
framewall(L,'t',5.6,8.0,11.0,0.0,z); framewall(L,'t',5.6,11.0,18.3,0.12,z)
framewall(L,'s',12.5,-0.5,5.6,0.12,z); framewall(L,'s',16.2,-0.5,8.0,0.12,z)
framewall(L,'s',11.0,5.6,12.0,0.12,z); framewall(L,'t',8.0,11.0,18.3,0.12,z)
framewall(L,'s',14.0,5.6,8.0,0.12,z); door(L,12.5,10.6,'entrance',1.0); door(L,11.8,5.6,'room'); door(L,13.2,5.6,'room')
door(L,17.2,5.6,'room'); door(L,15.0,8.0,'room'); door(L,17.2,8.0,'room'); door(L,12.5,8.0,'room')
# ---- unit 2 (2.5) L NW
z=zones[2]
room(L,-0.5,3.4,18.5,24.0,'living',2,z); room(L,3.4,10.3,18.5,24.0,'bedroom',2,z)
room(L,-0.5,3.0,14.0,18.5,'kitchen',2,z); room(L,3.0,5.6,14.0,18.5,'corridor',2,z)
room(L,5.6,10.17,16.5,18.5,'bathroom',2,z); room(L,5.6,10.17,14.0,16.5,'storeroom',2,z)
framewall(L,'t',18.5,-0.5,3.0,0.0,z); framewall(L,'t',18.5,3.0,10.3,0.12,z)
framewall(L,'s',3.4,18.5,24.0,0.12,z); framewall(L,'s',3.0,14.0,18.5,0.12,z)
framewall(L,'s',5.6,14.0,18.5,0.12,z); framewall(L,'t',16.5,5.6,10.17,0.12,z)
door(L,4.3,14.0,'entrance',1.0); door(L,3.2,18.5,'room'); door(L,4.8,18.5,'room')
door(L,5.6,17.5,'room'); door(L,5.6,15.0,'room')
# ---- unit 3 (3.5) NW middle, east of stair1
z=zones[3]
room(L,13.03,16.6,17.0,26.0,'bedroom',3,z)
room(L,16.6,21.0,17.0,26.0,'living',3,z)
room(L,21.0,26.0,17.0,26.0,'bedroom',3,z)
room(L,16.6,19.0,16.0,17.0,'kitchen',3,z)
room(L,13.03,16.6,12.5,16.0,'corridor',3,z); room(L,16.6,21.0,14.0,16.0,'corridor',3,z)
room(L,13.03,16.6,16.0,17.0,'corridor',3,z)
room(L,19.0,26.0,16.0,17.0,'bathroom',3,z); room(L,21.0,26.0,14.0,16.0,'storeroom',3,z)
room(L,16.6,26.0,12.5,14.0,'storeroom',3,z)
framewall(L,'t',17.0,13.03,16.6,0.12,z); framewall(L,'t',17.0,16.6,19.0,0.0,z)
framewall(L,'t',17.0,19.0,26.0,0.12,z)
framewall(L,'s',16.6,12.5,14.0,0.12,z); framewall(L,'s',16.6,14.0,16.0,0.12,z); framewall(L,'s',16.6,16.0,26.0,0.12,z)
framewall(L,'s',21.0,17.0,26.0,0.12,z)
framewall(L,'t',16.0,13.03,26.0,0.12,z); framewall(L,'s',19.0,16.0,17.0,0.12,z)
framewall(L,'s',21.0,14.0,16.0,0.12,z); framewall(L,'t',14.0,16.6,26.0,0.12,z)
door(L,13.6,13.0,'entrance',1.0); door(L,14.8,17.0,'room'); door(L,14.5,16.0,'room'); door(L,16.6,15.0,'room'); door(L,17.5,16.0,'room')
door(L,20.0,16.0,'room'); door(L,23.0,17.0,'room'); door(L,21.0,15.0,'room'); door(L,18.0,14.0,'room')
# ---- unit 4 (5.5) R SE
z=zones[4]
room(R,2.0,6.1,-0.5,5.8,'living',4,z); room(R,6.1,8.7,-0.5,5.8,'bedroom',4,z)
room(R,8.7,11.3,-0.5,5.8,'bedroom',4,z); room(R,11.3,13.9,-0.5,5.8,'bedroom',4,z)
room(R,13.9,16.0,-0.5,5.8,'bedroom',4,z)
room(R,2.0,5.0,5.8,11.5,'kitchen',4,z)
room(R,5.0,16.0,5.8,8.4,'corridor',4,z); room(R,8.0,11.0,8.4,11.5,'corridor',4,z)
room(R,11.0,13.7,8.4,11.5,'bathroom',4,z); room(R,13.7,16.0,8.4,11.5,'bathroom',4,z)
room(R,5.0,8.0,8.4,11.5,'storeroom',4,z)
framewall(R,'t',5.8,2.0,5.0,0.0,z); framewall(R,'t',5.8,5.0,16.0,0.12,z)
for ss in (6.1,8.7,11.3,13.9): framewall(R,'s',ss,-0.5,5.8,0.12,z)
framewall(R,'s',5.0,5.8,11.5,0.12,z); framewall(R,'t',8.4,5.0,16.0,0.12,z)
framewall(R,'s',8.0,8.4,11.5,0.12,z); framewall(R,'s',11.0,8.4,11.5,0.12,z)
framewall(R,'s',13.7,8.4,11.5,0.12,z)
door(R,9.5,11.0,'entrance',1.0); door(R,5.5,5.8,'room'); door(R,7.4,5.8,'room')
door(R,9.8,5.8,'room'); door(R,12.6,5.8,'room'); door(R,15.0,5.8,'room')
door(R,12.3,8.4,'room'); door(R,14.9,8.4,'room'); door(R,6.5,8.4,'room'); door(R,9.5,8.4,'room')
# ---- unit 5 (5.5) R NW NE + SE far
z=zones[5]
room(R,12.6,14.6,16.0,26.0,'living',5,z); room(R,14.6,16.0,16.0,26.0,'bedroom',5,z)
room(R,16.0,22.0,16.0,26.0,'bedroom',5,z)
room(R,16.0,18.8,-0.5,5.8,'bedroom',5,z); room(R,18.8,21.6,-0.5,5.8,'bedroom',5,z)
room(R,12.6,14.5,12.63,16.0,'kitchen',5,z)
room(R,14.5,21.6,12.63,16.0,'corridor',5,z)
room(R,16.0,21.6,5.8,8.4,'corridor',5,z); room(R,16.0,18.8,8.4,12.5,'bathroom',5,z); framewall(R,'t',16.0,12.6,14.5,0.0,z); framewall(R,'t',16.0,14.5,26.0,0.12,z)
framewall(R,'s',14.6,16.0,26.0,0.12,z); framewall(R,'s',16.0,16.0,26.0,0.12,z)
framewall(R,'s',14.5,12.63,16.0,0.12,z)
framewall(R,'t',8.4,16.0,21.6,0.12,z); framewall(R,'t',5.8,16.0,21.6,0.12,z)
framewall(R,'t',12.5,16.0,18.8,0.12,z); framewall(R,'s',18.8,8.4,12.5,0.12,z)
framewall(R,'s',18.8,-0.5,5.8,0.12,z)
door(R,15.5,12.63,'entrance',1.0); door(R,14.5,15.5,'room'); door(R,15.3,16.0,'room'); door(R,19.4,16.0,'room'); door(R,17.4,5.8,'room')
door(R,20.2,5.8,'room'); door(R,17.4,8.4,'room'); door(R,20.2,8.4,'room'); 
DOORS.append({'at':[26.08,14.24],'width':0.9,'kind':'room'})
_pp = spaces({'facade':0.3,'walls':WALLS,'labels':LABELS,'doors':DOORS})
_ii = [label_space(_pp, l['at']) for l in LABELS]
for _i,_p in enumerate(_pp):
    if _i not in _ii and _p.area > 5:
        _c = _p.representative_point()
        LABELS.append({'at':[round(_c.x,2),round(_c.y,2)],'type':'corridor'})
layout={'facade':0.3,'walls':WALLS,'labels':LABELS,'doors':DOORS}
json.dump(layout, open('/home/agent/work/layout.json','w'))
polys,idx,areas,ua,adj,di = analyse(layout)
print('targets', {p['unit_index']:p['net_area'] for p in INP['programme']})
import view
view.png(layout,'/home/agent/work/plan.png',show_areas=True)
