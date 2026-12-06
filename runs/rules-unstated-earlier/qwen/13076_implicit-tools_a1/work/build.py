import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

OUTLINE = [[3.32,13.36],[4.74,12.79],[4.82,12.99],[5.2,12.83],[6.51,12.3],[7.18,12.03],[7.8,11.79],[8.8,14.24],[9.14,15.07],[12.14,22.43],[12.54,23.43],[12.54,23.44],[12.86,23.31],[12.86,23.3],[15.62,22.2],[16.88,21.69],[16.75,21.36],[16.32,20.31],[17.24,19.94],[19.29,19.12],[19.66,20.04],[19.83,20.48],[20.16,20.35],[23.8,18.88],[23.78,18.82],[23.43,17.96],[23.44,17.95],[21.25,12.42],[18.65,5.84],[18.34,5.08],[18.19,5.14],[16.25,5.92],[16.02,6.01],[15.91,5.76],[15.79,5.46],[15.72,5.27],[15.67,5.14],[16.42,4.84],[17.06,4.58],[17.02,4.49],[15.37,0.37],[15.42,0.35],[15.38,0.26],[15.28,0.0],[10.63,1.87],[2.11,5.29],[2.11,5.3],[1.78,5.43],[1.95,5.84],[1.96,5.87],[0.12,6.6],[0.0,6.65],[2.7,13.61]]
CORES = [
 {"type":"elevator","polygon":[[16.31,11.19],[17.12,10.87],[16.56,9.48],[15.46,9.92],[16.02,11.33],[16.32,11.21]]},
 {"type":"shaft","polygon":[[17.04,9.29],[16.73,9.41],[17.29,10.8],[17.6,10.67]]},
 {"type":"staircase","polygon":[[15.85,11.39],[15.14,9.62],[13.52,10.27],[13.37,10.33],[13.03,9.51],[8.79,11.21],[8.85,11.37],[8.02,11.7],[9.02,14.15],[13.88,12.19]]},
]
dx, dy = 15.28-2.11, 0.0-5.29
L = math.hypot(dx,dy); ux,uy = dx/L,dy/L; vx,vy = -uy,ux
def to_xy(s,t): return (s*ux+t*vx, s*uy+t*vy)
def to_st(x,y): return (x*ux+y*uy, x*vx+y*vy)
outline = Polygon(OUTLINE)
core_polys = [Polygon(c["polygon"]) for c in CORES]
FACADE = 0.3

# ---- walls defined in frame (s,t) as polylines with thickness ----
# helper to add a straight frame wall
WALLS = []  # (list of (s,t), thickness)
def w(pts, th): WALLS.append((pts, th))

# ===== public corridor boundaries =====
# corridor south wall (unit0 north wall): t=12.37 from s=3.98 to east facade
w([(3.98,12.37),(15.4,12.37)], 0.15)
# corridor west wall at s=3.98 from t=12.37 up to stair (bedA east upper)
w([(3.98,12.37),(3.98,13.70)], 0.15)
# stair south face wall (corridor | stair core)
w([(3.98,13.68),(8.55,13.68)], 0.12)
# stair notch south face (t=14.57 s8.55..10.46) wall corridor|stair
w([(8.55,14.57),(10.47,14.57)], 0.12)
# elevator/shaft south face wall (lobby | cores) t=14.97 s8.55..12.36
w([(8.55,14.97),(12.36,14.97)], 0.12)
# west wall of elevator gap / stair east: s=10.47 t14.57..14.97 (lobby|stair east)
w([(10.47,14.57),(10.47,14.97)], 0.12)
# east corridor west wall s=12.36 only beside shaft t14.97..16.50 (below opens to lobby)
w([(12.36,14.97),(12.36,16.50)], 0.12)
# east corridor east wall s=13.68 t12.37..16.50 (corridor | unit1 hall)
w([(13.68,12.37),(13.68,16.50)], 0.12)
# unit1 south wall t=16.50 s2.84..13.68 (unit1 | cores + corridor)
w([(2.84,16.50),(13.68,16.50)], 0.15)
# unit1 hall east = facade; hall north open to unit1 main at t16.50 (no wall east of 13.68)

# ===== unit0 internal =====
# bedA/bedB divider t=9.9 s -2.7..3.98
w([(-2.7,9.9),(3.98,9.9)], 0.10)
# s=3.98 wall t5.5..12.37 (bedB|living lower, bedA|hall upper)
w([(3.98,5.5),(3.98,12.37)], 0.10)
# hall south wall t=8.5 s3.98..6.4 (hall|living)
w([(3.98,8.5),(6.4,8.5)], 0.10)
# hall east wall s=6.4 t8.5..9.9 (hall|living)
w([(6.4,8.5),(6.4,9.9)], 0.10)
# kitchen open separators (0 thickness): s=6.4 t9.9..12.37 (kitchen|hall), t=9.9 s6.4..9.0 (kitchen|living)
w([(6.4,9.9),(6.4,12.37)], 0.0)
w([(6.4,9.9),(9.0,9.9)], 0.0)
# bath walls: s=9.0 t9.9..12.37, s=11.4 t9.9..12.37, t=9.9 s9.0..11.4
w([(9.0,9.9),(9.0,12.37)], 0.10)
w([(11.4,9.9),(11.4,12.37)], 0.10)
w([(9.0,9.9),(11.4,9.9)], 0.10)
# storage walls: s=12.6 t9.9..11.55, t=9.9 s11.4..12.6
w([(12.6,9.9),(12.6,11.55)], 0.10)
w([(11.4,9.9),(12.6,9.9)], 0.10)
# living|balcony real wall s=10.5 t5.6..8.0 ; living|dining open s=10.5 t8.0..9.9
w([(10.5,5.6),(10.5,8.0)], 0.10)
w([(10.5,8.0),(10.5,9.9)], 0.0)
# unit0 balcony north wall t=8.0 s10.5..14.2 (balcony|dining)
w([(10.5,8.0),(14.2,8.0)], 0.10)

# ===== unit1 internal =====
# bedrooms west: s=6.3 t16.50..26.5 ; divider t=21.5 s2.84..6.3
w([(6.3,16.50),(6.3,26.5)], 0.07)
w([(2.84,21.5),(6.3,21.5)], 0.07)
# kitchen s6.3..9.3 t16.50..19.3 open to living: separators 0
w([(9.3,16.50),(9.3,19.3)], 0.0)
w([(6.3,19.3),(9.3,19.3)], 0.0)
# bath s9.3..11.8 t16.50..19.3
w([(11.8,16.50),(11.8,19.3)], 0.07)
w([(9.3,19.3),(11.8,19.3)], 0.07)
# storage s11.8..13.68 t16.50..19.3
w([(13.68,16.50),(13.68,19.3)], 0.07)
w([(11.8,19.3),(13.68,19.3)], 0.07)
# living/dining divider s=10.773 t19.3..26.5 (0) -> dining east part
w([(10.773,19.3),(10.773,26.5)], 0.0)
# hall strip | dining open separator t=19.3 s13.68..15.05
w([(13.68,19.3),(15.05,19.3)], 0.0)
# top recess is interior (living/dining extends north) - no wall

# ---- build geometry ----
def frame_wall_to_xy(pts):
    return [to_xy(s,t) for s,t in pts]

wall_geoms = []
wall_json = []
for pts,th in WALLS:
    xy = frame_wall_to_xy(pts)
    ls = LineString(xy)
    if th > 0:
        g = ls.buffer(th/2.0, cap_style=2, join_style=2)
        g = g.intersection(outline)
        wall_geoms.append(g)
    else:
        g = ls.buffer(0.0005, cap_style=2, join_style=2).intersection(outline)
        wall_geoms.append(g)
    # json path clipped to outline for endpoints
    clipped = ls.intersection(outline)
    if clipped.is_empty:
        path = xy
    elif clipped.geom_type == 'LineString':
        path = list(clipped.coords)
    elif clipped.geom_type == 'MultiLineString':
        path = list(max(clipped.geoms, key=lambda g:g.length).coords)
    else:
        path = xy
    path = [[round(x,2),round(y,2)] for x,y in path]
    wall_json.append({"path":path,"thickness":th})

free = outline.buffer(-FACADE)
for cp in core_polys:
    free = free.difference(cp)
for g in wall_geoms:
    free = free.difference(g)

# connected components
if free.geom_type == 'Polygon':
    comps = [free]
else:
    comps = list(free.geoms)
comps = [c for c in comps if c.area > 0.05]
print("num components", len(comps))
for i,c in enumerate(sorted(comps,key=lambda c:-c.area)):
    cx,cy = c.representative_point().coords[0]
    s,t = to_st(cx,cy)
    xs=[to_st(x,y)[0] for x,y in c.exterior.coords]; ts=[to_st(x,y)[1] for x,y in c.exterior.coords]
    print(f"comp {i}: area={c.area:.2f} frame=({s:.2f},{t:.2f}) s[{min(xs):.2f},{max(xs):.2f}] t[{min(ts):.2f},{max(ts):.2f}]")

# ---- labels (frame seeds) ----
LABELS = [
 (0.8,11.8,"bedroom",0),(0.8,8.0,"bedroom",0),(7.0,7.5,"living",0),
 (12.0,9.0,"dining",0),(5.2,10.6,"corridor",0),(7.7,11.1,"kitchen",0),
 (10.2,11.1,"bathroom",0),(12.0,11.1,"storeroom",0),(12.3,6.8,"balcony",0),
 (4.7,19.0,"bedroom",1),(4.7,23.8,"bedroom",1),(8.5,22.0,"living",1),
 (12.8,23.0,"dining",1),(14.3,15.0,"corridor",1),(7.8,17.9,"kitchen",1),
 (10.5,17.9,"bathroom",1),(12.7,17.9,"storeroom",1),
 (9.0,13.3,"corridor",None),
]
DOORS = [
 (5.2,12.37,1.0,"entrance"),(13.68,15.0,1.0,"entrance"),
 (6.2,13.68,1.2,"room"),(11.2,14.97,1.1,"room"),
 (3.98,11.0,0.85,"room"),(3.98,8.0,0.85,"room"),(5.2,8.5,0.9,"room"),
 (10.2,9.9,0.8,"room"),(12.0,9.9,0.8,"room"),(12.3,8.0,0.8,"room"),
 (6.3,20.5,0.85,"room"),(6.3,23.0,0.85,"room"),
 (10.5,19.3,0.8,"room"),(12.7,19.3,0.8,"room"),
]

label_json=[]; net={0:0.0,1:0.0}; assigned={}
for s,t,typ,unit in LABELS:
    x,y = to_xy(s,t); p=Point(x,y)
    hit=[i for i,c in enumerate(comps) if c.contains(p)]
    if len(hit)!=1:
        print("LABEL PROBLEM",typ,unit,"frame",s,t,"hits",hit); continue
    i=hit[0]
    if i in assigned: print("DUP LABEL comp",i,typ,unit,assigned[i])
    assigned[i]=(typ,unit)
    label_json.append({"at":[round(x,2),round(y,2)],"type":typ,**({"unit":unit} if unit is not None else {})})
    if unit is not None and typ!="balcony":
        net[unit]+=comps[i].area
print("NET unit0",round(net[0],2),"target 95 ; unit1",round(net[1],2),"target 110")
for i,c in enumerate(comps):
    if i not in assigned and c.area>0.3:
        print("UNLABELED comp",i,round(c.area,2))

door_json=[{"at":[round(to_xy(s,t)[0],2),round(to_xy(s,t)[1],2)],"width":wd,"kind":k} for s,t,wd,k in DOORS]
out={"facade":FACADE,"walls":wall_json,"labels":label_json,"doors":door_json}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print("wrote layout.json: walls",len(wall_json),"labels",len(label_json),"doors",len(door_json))

# ---- verify doors lie on a real wall centreline ----
realwalls=[(LineString(frame_wall_to_xy(pts)),th) for pts,th in WALLS if th>0]
for s,t,wd,k in DOORS:
    p=Point(to_xy(s,t))
    ok=[(ls.distance(p),th) for ls,th in realwalls if ls.distance(p)<=th/2+0.03]
    if not ok: print("DOOR NOT ON WALL",s,t,k)
# ---- verify labels clear of walls ----
for s,t,typ,unit in LABELS:
    p=Point(to_xy(s,t))
    if any(p.within(g) for g in wall_geoms): print("LABEL IN WALL",typ,unit)

# ---- SVG render ----
def svg_poly(poly, fill, stroke="#333", sw=0.02, op=1.0):
    parts=[]
    geoms=[poly] if poly.geom_type=='Polygon' else list(poly.geoms)
    for g in geoms:
        rings=[g.exterior]+list(g.interiors)
        d=""
        for r in rings:
            pts=[to_st(x,y) for x,y in r.coords]
            d+="M "+" L ".join(f"{a:.3f},{b:.3f}" for a,b in pts)+" Z "
        parts.append(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(parts)
S=24
def m(s,t): return (s, 28.0-t)
def svg_poly2(poly, fill, stroke="#333", sw=0.02, op=1.0):
    parts=[]
    geoms=[poly] if poly.geom_type=='Polygon' else list(poly.geoms)
    for g in geoms:
        for r in [g.exterior]+list(g.interiors):
            pts=[m(*to_st(x,y)) for x,y in r.coords]
            d="M "+" L ".join(f"{a:.3f},{b:.3f}" for a,b in pts)+" Z "
            parts.append(f'<path d="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"/>')
    return "".join(parts)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -1 20 30" width="{20*S}" height="{30*S}">']
svg.append(svg_poly2(outline,"#eee"))
for cp in core_polys: svg.append(svg_poly2(cp,"#bbb"))
colors={"living":"#cde","bedroom":"#dec","kitchen":"#fdc","bathroom":"#cdf","corridor":"#fdd","storeroom":"#edc","dining":"#dfe","balcony":"#efe"}
for i,c in enumerate(comps):
    if i in assigned:
        typ,unit=assigned[i]; svg.append(svg_poly2(c,colors.get(typ,"#fff"),op=0.95))
for g in wall_geoms: svg.append(svg_poly2(g,"#222",sw=0))
for s,t,wd,k in DOORS:
    a,b=m(s,t); svg.append(f'<circle cx="{a:.3f}" cy="{b:.3f}" r="0.13" fill="{"red" if k=="entrance" else "blue"}"/>')
for s,t,typ,unit in LABELS:
    a,b=m(s,t); svg.append(f'<text x="{a:.3f}" y="{b:.3f}" font-size="0.4" text-anchor="middle">{typ[:4]}{unit if unit is not None else ""}</text>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write("".join(svg))
print("svg written")
