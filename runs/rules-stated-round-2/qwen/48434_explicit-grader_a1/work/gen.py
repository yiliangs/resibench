import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely.affinity import rotate, translate

inp = json.load(open('/home/agent/work/input.json'))
local = json.load(open('/home/agent/work/local.json'))
theta = local['theta']
outline = Polygon(local['outline'])
cores = [(t, Polygon(c)) for t,c in local['cores']]
core_union = unary_union([c for _,c in cores])
FACADE = 0.30
inner = outline.buffer(-FACADE)
BIG=60
walls = []; labels = []; doors = []
def W(pts, t=0.15): walls.append((pts,t))
def L(u,v,typ,unit=None): labels.append((u,v,typ,unit))
def D(u,v,w,kind): doors.append((u,v,w,kind))

# ---------- core walls ----------
W([(10.34,8.56),(10.34,13.53)],0.20)
W([(10.34,8.56),(10.67,8.56),(10.67,6.83),(12.27,6.83),(12.27,8.56),(12.98,8.56)],0.20)
W([(12.98,8.56),(12.98,13.53)],0.20)
W([(10.34,13.53),(12.98,13.53)],0.20)
W([(30.26,8.4),(30.26,11.96)],0.20)
W([(32.89,7.03),(32.89,11.96)],0.20)
W([(30.26,11.96),(32.89,11.96)],0.20)
W([(30.26,7.03),(30.80,7.03),(30.80,5.24),(30.66,5.24),(30.66,4.76),(32.53,4.76),(32.53,5.24),(32.38,5.24),(32.38,7.03),(32.89,7.03)],0.20)
W([(38.66,8.14),(38.87,8.14),(38.87,8.60),(38.66,8.60),(38.66,8.14)],0.10)

# ---------- public corridor u12.98..30.26 v6.8..8.4 ----------
W([(12.98,6.8),(30.26,6.8)],0.20)
W([(12.98,8.4),(30.26,8.4)],0.20)
W([(12.98,6.8),(12.98,8.4)],0.20)
W([(30.26,6.8),(30.26,7.03)],0.20)
L(20.0,7.6,'corridor')

# ================= UNIT 0 (west, 4.5rm) =================
W([(10.34,-1),(10.34,8.56)],0.20)
W([(10.34,13.53),(10.34,BIG)],0.20)
# master bedroom3 u1..3.5 v2..8 ; living u3.5..8.5 v2..5.5 + u3.5..6 v5.5..8
W([(3.5,2.0),(3.5,10.0)],0.12)
W([(6.0,5.5),(10.34,5.5)],0.12)
W([(6.0,5.5),(6.0,8.0)],0.12)
W([(8.5,5.5),(8.5,8.0)],0.12)
W([(8.5,2.0),(8.5,5.5)],0.0)   # kitchen open living
W([(3.5,8.0),(8.5,8.0)],0.12)
# hall vert u8.5..10.34 v5.5..8 ; horiz u3.5..10.34 v8..10
W([(-1,10.0),(10.34,10.0)],0.12)
# b1 u3.5..6 v10..15 ; b2 u6..8.5 v10..15 ; bath2 u8.5..10.34 v10..12 ; storage v12..15
W([(5.0,10.0),(5.0,BIG)],0.12)
W([(8.5,10.0),(8.5,BIG)],0.12)
W([(8.5,12.0),(10.34,12.0)],0.12)
L(5.5,4.0,'living',0); L(9.4,3.5,'kitchen',0); L(7.2,6.8,'bathroom',0)
L(6.0,9.0,'corridor',0); L(2.0,5.0,'bedroom',0); L(3.0,12.0,'bedroom',0)
L(6.7,12.0,'bedroom',0); L(9.4,11.0,'bathroom',0); L(9.4,13.5,'storeroom',0)
D(10.34,8.8,1.0,'entrance'); D(4.5,8.0,0.9,'room'); D(7.2,8.0,0.9,'room')
D(3.5,5.0,0.9,'room'); D(3.0,10.0,0.9,'room'); D(6.7,10.0,0.9,'room')
D(9.4,10.0,0.9,'room'); D(8.5,13.5,0.9,'room'); D(9.4,5.5,0.9,'room')

# ================= UNIT 1 (east, 4.5rm) =================
W([(32.89,-1),(32.89,7.03)],0.20)
W([(32.89,11.96),(32.89,BIG)],0.20)
# kitchen u32.89..34.5 v2..5.5 open living ; living u34.5..42 v2..5.5 + u38.5..42 v5.5..7.8
W([(34.5,-1),(34.5,5.5)],0.0)
W([(34.5,5.5),(34.5,7.8)],0.12)
W([(34.5,5.5),(38.5,5.5)],0.12)
W([(36.5,5.5),(36.5,7.8)],0.12)
W([(38.5,5.5),(38.5,7.8)],0.12)
# hall vert u32.89..34.5 v7.8..9.3 ; horiz u34.5..41.5 v7.8..9.3
W([(32.89,7.8),(34.5,7.8)],0.12)
W([(34.5,7.8),(BIG,7.8)],0.12)
W([(32.89,9.3),(41.5,9.3)],0.12)
W([(41.5,7.8),(41.5,9.3)],0.12)
# master u38.5..42 v9.3..13.68 + u41.5..42 v7.8..9.3 ; b2 u35.7..38.5 v9.3.. ; b3 u32.89..35.7 v9.3..
W([(38.5,9.3),(38.5,BIG)],0.12)
W([(35.7,9.3),(35.7,BIG)],0.12)
L(39.5,4.0,'living',1); L(33.6,3.5,'kitchen',1); L(35.5,6.6,'bathroom',1)
L(37.5,6.6,'bathroom',1); L(36.0,8.6,'corridor',1); L(40.0,11.0,'bedroom',1)
L(37.0,11.5,'bedroom',1); L(34.2,11.5,'bedroom',1)
D(32.89,8.6,1.0,'entrance'); D(40.0,7.8,0.9,'room'); D(40.0,9.3,0.9,'room')
D(35.5,7.8,0.9,'room'); D(37.5,7.8,0.9,'room'); D(37.0,9.3,0.9,'room')
D(34.2,9.3,0.9,'room')

# ================= UNIT 2 (middle north, 3.5rm) entrance on corridor =================
W([(12.98,8.4),(12.98,BIG)],0.20)
W([(20.0,8.4),(20.0,BIG)],0.12)
W([(20.0,9.5),(26.25,9.5)],0.12)
W([(26.25,8.4),(26.25,9.5)],0.12)
# kitchen u12.98..17 v11..14.19 enclosed, door to living
W([(17.0,11.0),(17.0,BIG)],0.12)
W([(12.98,11.0),(17.0,11.0)],0.12)
W([(22.25,9.5),(22.25,BIG)],0.12)
W([(26.25,9.5),(26.25,BIG)],0.12)
L(18.5,10.0,'living',2); L(15.0,12.5,'kitchen',2); L(23.0,8.9,'corridor',2)
L(21.0,11.5,'bathroom',2); L(24.0,11.0,'bedroom',2); L(28.0,10.5,'bedroom',2)
D(23.0,8.4,1.0,'entrance'); D(15.0,11.0,1.3,'room'); D(20.0,8.9,0.9,'room')
D(21.0,9.5,0.9,'room'); D(24.0,9.5,0.9,'room'); D(26.25,8.9,0.9,'room')

# ================= UNIT 3 (middle south, 3.5rm) entrance on corridor =================
W([(10.34,6.83),(12.98,6.83)],0.20)
W([(12.98,-1),(12.98,6.8)],0.20)
W([(16.0,-1),(16.0,6.8)],0.12)
# living u16..23.7 v1.75..5.5 ; kitchen u23.7..27 v0.7..3.5 open living
W([(23.7,-1),(23.7,3.5)],0.0)
W([(23.7,3.5),(23.7,5.5)],0.12)
W([(23.7,3.5),(27.0,3.5)],0.12)
# bath u23.7..27 v3.5..5.5 ; hall u22..30.26 v5.5..6.8
W([(22.0,5.5),(30.26,5.5)],0.12)
W([(22.0,5.5),(22.0,6.8)],0.12)
W([(22.0,6.8),(30.26,6.8)],0.12)
W([(30.26,5.5),(30.26,7.03)],0.20)
# bedroom1 u12.98..16 ; bedroom2 u27..30.26 v0.7..5.5
W([(27.0,-1),(27.0,5.5)],0.12)
W([(30.26,-1),(30.26,5.5)],0.20)
L(19.0,4.0,'living',3); L(25.3,2.0,'kitchen',3); L(25.3,4.5,'bathroom',3)
L(25.0,6.2,'corridor',3); L(14.5,4.5,'bedroom',3); L(28.7,3.0,'bedroom',3)
D(24.5,6.8,1.0,'entrance'); D(23.0,5.5,0.9,'room'); D(26.0,5.5,0.9,'room')
D(29.5,5.5,0.9,'room'); D(16.0,4.5,0.9,'room')

# ================= build & check =================
def wall_poly(pts, t):
    if t == 0: return None
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)
wall_polys = [p for p in (wall_poly(pts,t) for pts,t in walls) if p]
wall_union = unary_union(wall_polys)
zero_lines = unary_union([LineString(pts) for pts,t in walls if t==0])
free = inner.difference(wall_union).difference(core_union)
polys = list(polygonize(unary_union([free.boundary, zero_lines])))
rooms = []
for p in polys:
    if p.area < 0.3: continue
    c = p.representative_point()
    if not inner.contains(c) or core_union.contains(c) or wall_union.contains(c): continue
    hit = None
    for (u,v,typ,unit) in labels:
        if p.contains(Point(u,v)): hit = (typ,unit); break
    rooms.append((p, hit))
print("=== ROOM AREAS ===")
unit_areas = {}
for p,hit in sorted(rooms, key=lambda r:-r[0].area):
    typ,unit = hit if hit else ('UNLABELED',None)
    print(f"{typ:12s} u{unit} area={p.area:6.2f}  c=({p.centroid.x:.1f},{p.centroid.y:.1f})")
    if unit is not None and typ!='balcony': unit_areas[unit]=unit_areas.get(unit,0)+p.area
print("unit net:", {k:round(v,1) for k,v in sorted(unit_areas.items())}, "targets 0:101 1:100 2:85 3:85")
covered = unary_union([wall_union, outline.difference(inner), core_union] + [p for p,h in rooms if h]).intersection(outline)
print("coverage", round(covered.area/outline.area,4))

def to_world(u,v):
    p = rotate(Point(u-21.15, v+17.58), math.degrees(theta), origin=(0,0))
    return [round(p.x,2), round(p.y,2)]
out = {"facade": FACADE,
       "walls": [{"path":[to_world(u,v) for u,v in pts], "thickness":t} for pts,t in walls],
       "labels": [{"at":to_world(u,v), "type":typ, **({"unit":unit} if unit is not None else {})} for u,v,typ,unit in labels],
       "doors": [{"at":to_world(u,v), "width":w, "kind":kind} for u,v,w,kind in doors]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print("wrote layout.json")
