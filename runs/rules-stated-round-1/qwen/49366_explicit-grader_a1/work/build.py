import math, json, sys
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from geom import OUTLINE, STAIR_EXT, STAIR_HOLE, ELEV, to_st, to_xy, C, S

FAC = 0.45
outline = Polygon(OUTLINE)
stair = Polygon(STAIR_EXT, [STAIR_HOLE])
elev = Polygon(ELEV)
cores = unary_union([stair, elev])

def st_line(pts):
    return [to_xy(p) for p in pts]

WALLS_ST = []
def W(pts, th=0.45):
    WALLS_ST.append((pts, th))

# ---- corridor / unit demising ----
W([[12.10,3.80],[20.26,3.80]], 0.45)          # unit0 / corridor
W([[12.10,6.60],[23.13,6.60]], 0.45)          # unit1 / corridor
# ---- unit0 / core + bedrooms spine ----
W([[20.26,-8.58],[20.26,3.80]], 0.45)         # core left + living/bedrooms
W([[20.26,-0.53],[25.11,-0.53]], 0.45)        # core bottom
# ---- unit0 internal ----
W([[15.0,-2.6],[15.0,3.80]], 0.45)            # hall right / kitchen+bath
W([[15.0,0.6],[20.26,0.6]], 0.45)             # kitchen bottom
W([[18.0,-1.6],[18.0,0.6]], 0.45)             # bath/storage
W([[19.1,-1.6],[19.1,0.6]], 0.45)             # split storage0
W([[15.0,-1.6],[20.26,-1.6]], 0.45)           # bath+storage bottom / living
W([[12.62,-2.6],[15.0,-2.6]], 0.45)           # hall/living (door)
W([[20.26,-4.3],[25.11,-4.3]], 0.45)          # bed1/bed2
W([[13.8,-2.6],[13.8,-1.4]], 0.45)            # hall closet right
W([[12.62,-1.4],[13.8,-1.4]], 0.45)           # hall closet top
# ---- unit1 internal ----
W([[19.5,6.60],[19.5,12.2]], 0.45)            # living right / kitchen+bath
W([[19.5,9.72],[24.20,9.72]], 0.45)           # kitchen/bath
W([[12.5,12.2],[17.0,12.2]], 0.45)            # bedroom bottom
W([[19.5,12.2],[24.20,12.2]], 0.45)           # bath/storage1 top
W([[17.0,12.2],[17.0,18.24]], 0.45)           # bedroom right / living-ext
W([[20.8,12.2],[20.8,18.24]], 0.45)           # storage1 left / unused
W([[20.8,14.4],[24.20,14.4]], 0.45)           # storage1 top (unused above)

# doors in (s,t): (point, width, kind)
DOORS_ST = [
    ((13.5,3.80),1.0,'entrance'),   # unit0 -> corridor
    ((14.0,6.60),1.0,'entrance'),   # unit1 -> corridor
    ((15.0,2.0),0.8,'room'),        # hall/kitchen0
    ((15.0,-0.5),0.8,'room'),       # hall/bath0
    ((14.4,-2.6),0.8,'room'),       # hall/living0
    ((13.2,-1.4),0.8,'room'),       # hall/closet0
    ((20.26,-6.5),0.8,'room'),      # living0/bed1
    ((20.26,-3.4),0.8,'room'),      # living0/bed2
    ((18.0,-0.5),0.8,'room'),       # bath0/storage0a
    ((19.1,-0.5),0.8,'room'),       # storage0a/storage0b
    ((19.5,8.0),0.8,'room'),        # living1/kitchen1
    ((19.5,11.0),0.8,'room'),       # living1/bath1
    ((14.5,12.2),0.8,'room'),       # living1/bedroom1
    ((20.8,13.4),0.8,'room'),       # living1/storage1
]

LABELS_ST = [
    ((13.8,1.0),'corridor',0),
    ((17.6,2.2),'kitchen',0),
    ((16.5,-0.5),'bathroom',0),
    ((18.5,-0.5),'storeroom',0),
    ((19.7,-0.5),'storeroom',0),
    ((13.2,-2.0),'storeroom',0),
    ((22.7,-6.5),'bedroom',0),
    ((22.7,-2.4),'bedroom',0),
    ((16.0,-6.0),'living',0),
    ((18.0,5.2),'corridor',None),
    ((15.5,9.0),'living',1),
    ((21.3,8.0),'kitchen',1),
    ((21.6,11.0),'bathroom',1),
    ((14.8,15.0),'bedroom',1),
    ((22.5,13.4),'storeroom',1),
]

def build(walls_st, fac):
    bands = []
    for pts, th in walls_st:
        ls = LineString(st_line(pts))
        r = 0.0005 if th <= 0 else th/2
        bands.append(ls.buffer(r, cap_style=2, join_style=2))
    wallband = unary_union(bands)
    facade = outline.difference(outline.buffer(-fac))
    solid = unary_union([wallband, facade, cores])
    free = outline.difference(solid)
    comps = [g for g in (free.geoms if isinstance(free, MultiPolygon) else [free]) if g.area > 1e-6]
    return wallband, facade, solid, comps

def r2(p):
    return [round(p[0],2), round(p[1],2)]

def report(walls_st, fac, labels_st):
    wallband, facade, solid, comps = build(walls_st, fac)
    print(f"facade {facade.area:.2f}  wallband {wallband.area:.2f}  cores {cores.area:.2f}")
    labels = [(to_xy(p), typ, u) for p,typ,u in labels_st]
    assigned = {}
    for i,g in enumerate(comps):
        hit = None
        for (xy,typ,u) in labels:
            if g.contains(Point(xy)):
                hit = (typ,u); break
        assigned[i] = hit
        cx,cy = to_st(g.representative_point().coords[0])
        print(f"  comp {i}: area {g.area:7.3f}  ({cx:6.2f},{cy:6.2f})  {hit}")
    nets = {}; corr=0.0; unused=0.0
    for i,g in enumerate(comps):
        h = assigned[i]
        if h is None: unused += g.area
        elif h[0]=='corridor' and h[1] is None: corr += g.area
        else: nets[h[1]] = nets.get(h[1],0)+g.area
    lab_polys = unary_union([g for i,g in enumerate(comps) if assigned[i]])
    cov = unary_union([wallband, facade, cores, lab_polys]).intersection(outline).area
    print("nets:", {k:round(v,2) for k,v in nets.items()})
    print(f"corridor {corr:.2f} (cap {0.087*outline.area:.2f})  unused {unused:.2f}  coverage {cov/outline.area*100:.2f}%")
    return comps, assigned

def write_json():
    walls = [{"path":[r2(to_xy(p)) for p in pts], "thickness":th} for pts,th in WALLS_ST]
    labels = []
    for p,typ,u in LABELS_ST:
        d = {"at":r2(to_xy(p)), "type":typ}
        if u is not None: d["unit"]=u
        labels.append(d)
    doors = [{"at":r2(to_xy(p)), "width":w, "kind":k} for p,w,k in DOORS_ST]
    obj = {"facade":FAC, "walls":walls, "labels":labels, "doors":doors}
    with open("layout.json","w") as f:
        json.dump(obj,f)
    print("wrote layout.json")

if __name__ == "__main__":
    report(WALLS_ST, FAC, LABELS_ST)
    write_json()
