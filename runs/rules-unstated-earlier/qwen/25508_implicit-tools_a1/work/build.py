import json, math
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

outline = [[12.73,0.26],[12.69,0.0],[10.81,0.32],[10.8,0.27],[10.59,0.3],[7.31,0.87],[5.48,1.19],[5.36,1.21],[4.55,1.35],[0.0,2.14],[0.02,2.23],[0.07,2.52],[1.41,10.26],[2.55,16.82],[2.77,16.78],[2.94,16.75],[2.94,16.74],[5.3,16.33],[13.43,14.92],[13.42,14.84],[14.81,14.6],[15.18,14.54],[15.14,14.28],[15.12,14.28],[14.77,12.22],[14.66,12.24],[14.65,12.24],[14.62,12.02],[13.95,8.17],[13.55,8.24],[11.67,8.57],[11.62,8.26],[11.6,8.19],[11.54,7.85],[11.36,6.8],[11.74,6.74],[11.75,6.74],[11.71,6.54],[12.37,6.42],[13.04,6.31],[13.08,6.57],[13.32,6.53],[13.66,6.47],[13.46,5.33],[12.95,2.34],[13.06,2.32],[12.9,1.39],[12.7,0.27]]
P = Polygon(outline)
stair_pts = [[6.87,7.26],[5.74,7.45],[5.75,7.46],[5.65,7.47],[6.25,10.9],[7.78,10.63],[7.59,9.64],[7.19,9.72],[6.93,8.22],[6.94,8.22],[7.3,8.17],[7.16,7.2],[6.87,7.25]]
shaft_pts = [[6.69,3.58],[6.86,3.55],[6.49,1.41],[6.31,1.44],[6.64,3.34],[6.65,3.34]]
stair = Polygon(stair_pts); shaft = Polygon(shaft_pts)

FAC = 0.3
T_CORE = 0.2

def core_walls(pts, ext=0.25):
    poly = orient(Polygon(pts), sign=1.0)
    cs = list(poly.exterior.coords)[:-1]
    n = len(cs); out = []
    for i in range(n):
        ax,ay = cs[i]; bx,by = cs[(i+1)%n]
        dx,dy = bx-ax, by-ay
        L = math.hypot(dx,dy)
        if L < 0.02: continue
        ux,uy = dx/L, dy/L
        nx,ny = uy,-ux
        off = T_CORE/2 - 0.01
        p1 = (ax-ux*ext+nx*off, ay-uy*ext+ny*off)
        p2 = (bx+ux*ext+nx*off, by+uy*ext+ny*off)
        out.append({"path":[[round(p1[0],2),round(p1[1],2)],[round(p2[0],2),round(p2[1],2)]],"thickness":T_CORE})
    return out

walls = core_walls(stair_pts) + core_walls(shaft_pts) + [
    {"path": [[4.6,6.1],[13.4,6.1]], "thickness": 0.2},          # unit0 north / corridor south
    {"path": [[6.9,6.1],[6.9,7.3]], "thickness": 0.2},           # corridor west stub to stair
    {"path": [[10.8,11.3],[10.8,8.7],[12.9,8.7],[13.9,8.35]], "thickness": 0.2},  # corridor east
    {"path": [[6.2,11.3],[11.4,11.3]], "thickness": 0.2},        # corridor north / unit1 south + bath south
    {"path": [[1.2,8.8],[5.8,8.8]], "thickness": 0.2},           # unit0/unit1 west
    {"path": [[0.2,3.2],[3.6,3.2]], "thickness": 0.12},          # storage north
    {"path": [[3.6,1.7],[3.6,3.2]], "thickness": 0.12},          # storage/living strip
    {"path": [[4.6,1.4],[4.6,4.5]], "thickness": 0.0},           # living/kitchen open
    {"path": [[4.6,4.5],[4.6,6.1]], "thickness": 0.12},          # living/bath
    {"path": [[4.6,4.5],[7.05,4.5]], "thickness": 0.12},         # kitchen/bath
    {"path": [[6.61,0.99],[7.05,3.52],[7.05,6.1]], "thickness": 0.2},  # kitchen+bath / hall along shaft
    {"path": [[8.2,0.8],[8.2,6.1]], "thickness": 0.12},          # hall/bedrooms east
    {"path": [[8.2,3.2],[13.0,3.2]], "thickness": 0.12},         # bedroomA/bedroomB unit0
    {"path": [[6.2,10.9],[6.2,13.1]], "thickness": 0.12},        # unit1 bedroomA/kitchen
    {"path": [[8.6,11.3],[8.6,13.1]], "thickness": 0.0},         # kitchen/hall open unit1
    {"path": [[9.8,11.3],[9.8,13.5]], "thickness": 0.12},        # hall/bath unit1
    {"path": [[11.4,11.3],[11.4,13.5]], "thickness": 0.12},      # bath/bedroomB unit1
    {"path": [[9.8,13.5],[11.4,13.5]], "thickness": 0.12},       # bath north unit1
    {"path": [[2.0,13.1],[9.8,13.1]], "thickness": 0.12},        # living south unit1 (west)
    {"path": [[11.4,13.1],[14.8,13.1]], "thickness": 0.12},      # living south unit1 (east)
]

labels = [
    {"at":[2.6,5.6],"type":"living","unit":0},
    {"at":[5.4,2.3],"type":"kitchen","unit":0},
    {"at":[7.6,4.5],"type":"corridor","unit":0},
    {"at":[5.6,5.3],"type":"bathroom","unit":0},
    {"at":[1.8,2.7],"type":"storeroom","unit":0},
    {"at":[10.5,4.8],"type":"bedroom","unit":0},
    {"at":[10.3,1.9],"type":"bedroom","unit":0},
    {"at":[3.8,10.5],"type":"bedroom","unit":1},
    {"at":[7.3,12.2],"type":"kitchen","unit":1},
    {"at":[9.2,12.2],"type":"corridor","unit":1},
    {"at":[10.6,12.4],"type":"bathroom","unit":1},
    {"at":[12.6,10.0],"type":"bedroom","unit":1},
    {"at":[8.0,14.5],"type":"living","unit":1},
    {"at":[9.3,9.3],"type":"corridor"},
]

doors = [
    {"at":[7.6,6.1],"width":0.95,"kind":"entrance"},
    {"at":[9.2,11.3],"width":0.95,"kind":"entrance"},
    {"at":[7.16,9.0],"width":0.9,"kind":"room"},
    {"at":[7.05,5.5],"width":0.8,"kind":"room"},
    {"at":[7.05,4.2],"width":0.6,"kind":"room"},
    {"at":[8.2,2.0],"width":0.8,"kind":"room"},
    {"at":[8.2,4.8],"width":0.8,"kind":"room"},
    {"at":[2.5,3.2],"width":0.8,"kind":"room"},
    {"at":[9.8,12.2],"width":0.8,"kind":"room"},
    {"at":[4.5,13.1],"width":0.8,"kind":"room"},
    {"at":[12.5,13.1],"width":0.8,"kind":"room"},
    {"at":[9.2,13.1],"width":0.8,"kind":"room"},
]

def wall_band(w):
    if w["thickness"] == 0:
        return LineString(w["path"]).buffer(0.0005, cap_style=2)
    return LineString(w["path"]).buffer(w["thickness"]/2.0, cap_style=2, join_style=2)

inner = P.buffer(-FAC, join_style=2)
wall_union = unary_union([wall_band(w) for w in walls])
space = inner.difference(stair).difference(shaft).difference(wall_union)
polys = [g for g in (space.geoms if hasattr(space,'geoms') else [space]) if g.area > 0.0001]

unit_area = {0:0.0, 1:0.0}
print("num spaces:", len(polys))
for g in polys:
    labs = [l for l in labels if g.contains(Point(l["at"]))]
    if len(labs)==1:
        l = labs[0]; u = l.get("unit","public")
        print(f"{l['type']:10s} unit={u} area={g.area:6.2f}")
        if isinstance(u,int): unit_area[u]+=g.area
    else:
        print(f"PROBLEM labs={len(labs)} area={g.area:6.3f} bounds={tuple(round(v,2) for v in g.bounds)} pt={g.representative_point()}")
print("unit net:", {k:round(v,2) for k,v in unit_area.items()}, "targets 66/65")

def space_at(pt):
    if stair.contains(pt): return "stair"
    if shaft.contains(pt): return "shaft"
    if not inner.contains(pt): return "outside"
    for g in polys:
        if g.contains(pt):
            labs=[l for l in labels if g.contains(Point(l["at"]))]
            return (labs[0]["type"]+str(labs[0].get("unit",""))) if len(labs)==1 else "?"
    return "wall"

for d in doors:
    p = Point(d["at"])
    hits = [w for w in walls if w["thickness"]>0 and LineString(w["path"]).distance(p) <= w["thickness"]/2+0.001]
    if not hits:
        print("DOOR OFF WALL:", d); continue
    w = min(hits, key=lambda w: LineString(w["path"]).distance(p))
    ls = LineString(w["path"]); proj = ls.project(p)
    a = ls.interpolate(max(0,proj-0.01)); b = ls.interpolate(min(ls.length,proj+0.01))
    dx,dy = b.x-a.x,b.y-a.y; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    nx,ny=-dy,dx; off = 0.32
    s1 = Point(p.x+nx*off, p.y+ny*off); s2 = Point(p.x-nx*off, p.y-ny*off)
    print("door", d["at"], d["kind"], "walls:", len(hits), "->", space_at(s1), "|", space_at(s2))

json.dump({"facade":FAC,"walls":walls,"labels":labels,"doors":doors}, open("/home/agent/work/layout.json","w"))
