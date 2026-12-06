import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from geom import outline, cores, to_global, to_local, INPUT

FACADE = 0.3
interior = outline.buffer(-FACADE, join_style=2)

# walls: (path_local, thickness)
W = []
def wall(pts, th=0.12):
    W.append((pts, th))

# ---- public / demising / core walls ----
# Core0 s[13.71,16.13] t[1.662,6.646]; H1 below it
wall([[13.71,-5.7],[13.71,6.75]], 0.2)   # unit0 | H1/core0
wall([[16.13,-5.7],[16.13,6.75]], 0.2)   # H1/core0 | unit1
wall([[13.71,1.662],[16.13,1.662]], 0.2) # H1 | core0
# D12
wall([[23.5,-5.7],[23.5,7.1]], 0.2)
# Core1 s[31.248,33.708] t[0.268,5.19]; unit2 strip below; H2 east
wall([[31.248,0.268],[31.248,5.6]], 0.2)  # unit2 | core1 west
wall([[31.248,0.268],[33.708,0.268]], 0.2) # unit2 strip | core1 south
wall([[33.708,-4.5],[33.708,5.6]], 0.2)   # unit2 strip/core1 | H2
wall([[34.91,-7.1],[34.91,5.6]], 0.2)      # H2 | unit3
wall([[31.248,-7.1],[31.248,-4.5]], 0.2)   # unit2 bed3 | H2 south leg
wall([[31.248,-4.5],[33.708,-4.5]], 0.2)   # H2 south leg north

# ---- UNIT 0 (s<13.71) ----
wall([[4.4,2.2],[13.71,2.2]], 0.12)
wall([[4.4,0.9],[13.71,0.9]], 0.12)
wall([[8.2,-4.1],[8.2,0.9]], 0.12)
wall([[11.2,-5.7],[11.2,0.9]], 0.12)
wall([[7.8,0.9],[7.8,2.2]], 0.12)      # bath | corridor
wall([[10.2,2.2],[10.2,6.75]], 0.0)    # living | dining/kitchen open
wall([[10.2,3.7],[13.71,3.7]], 0.0)    # dining | kitchen open

# ---- UNIT 1 (16.13..23.5) ----
wall([[16.13,2.4],[21.0,2.4]], 0.12)
wall([[16.13,1.1],[18.4,1.1]], 0.12)   # bath north
wall([[16.13,-0.5],[19.6,-0.5]], 0.12) # bed1 north
wall([[18.4,-0.5],[18.4,1.1]], 0.12)   # bath | corridor ext
wall([[19.6,-5.7],[19.6,0.4]], 0.12)   # bed1 | bed2 / corridor
wall([[19.6,0.4],[23.5,0.4]], 0.12)   # bed2 north
wall([[21.0,0.4],[21.0,6.75]], 0.0)    # open living/dining/kitchen
wall([[21.0,3.7],[23.5,3.7]], 0.0)    # dining | kitchen open

# ---- UNIT 2 (23.5..31.248 + strip) ----
wall([[23.5,2.2],[31.248,2.2]], 0.12)
wall([[23.5,0.9],[29.9,0.9]], 0.12)
wall([[25.6,0.9],[25.6,2.2]], 0.12)    # bath | corridor
wall([[26.3,-5.3],[26.3,0.9]], 0.12)   # bed1 | bed2
wall([[28.9,-7.1],[28.9,0.9]], 0.12)   # bed2 | bed3/corridor
wall([[28.2,2.2],[28.2,5.3]], 0.0)     # living | kitchen open
wall([[28.9,-2.7],[33.708,-2.7]], 0.12)# bed3 north / ensuite
wall([[29.9,-2.7],[29.9,0.9]], 0.12)   # storage | corridor ext
wall([[31.248,-2.7],[31.248,0.268]], 0.12) # bed3/corridor | ensuite  (core west below)

# ---- UNIT 3 (s>34.91) ----
wall([[34.91,1.7],[39.5,1.7]], 0.12)
wall([[34.91,0.4],[37.2,0.4]], 0.12)    # bath north
wall([[34.91,-1.5],[42.3,-1.5]], 0.12)  # bed1/bed2/storage north
wall([[37.2,-1.5],[37.2,0.4]], 0.12)   # bath | corridor ext
wall([[38.0,-7.1],[38.0,-1.5]], 0.12)  # bed1 | bed2
wall([[39.5,-1.5],[39.5,0.4]], 0.12)   # corridor ext | storage
wall([[39.5,0.4],[43.3,0.4]], 0.12)    # storage north / kitchen
wall([[39.5,0.4],[39.5,5.3]], 0.0)     # open living/dining/kitchen
wall([[39.5,3.0],[42.2,3.0]], 0.0)     # dining | kitchen open

# labels: (seed_local, type, unit)  unit None = public
L = []
def lab(s,t,typ,unit=None):
    L.append(((s,t),typ,unit))

# public
lab(14.9,-2.0,"corridor")        # H1
lab(34.3,-3.0,"corridor")        # H2 (incl. south leg)
# unit0
lab(7.0,4.5,"living",0)
lab(12.0,2.9,"dining",0)
lab(12.0,5.2,"kitchen",0)
lab(6.0,1.5,"bathroom",0)
lab(10.0,1.5,"corridor",0)
lab(6.8,-2.0,"bedroom",0)
lab(9.7,-2.0,"bedroom",0)
lab(12.4,-3.0,"bedroom",0)
# unit1
lab(18.5,4.5,"living",1)
lab(22.3,5.2,"dining",1)
lab(22.3,2.0,"kitchen",1)
lab(17.8,-3.0,"bedroom",1)
lab(21.5,-2.0,"bedroom",1)
lab(17.2,0.3,"bathroom",1)
lab(19.0,1.7,"corridor",1)
# unit2
lab(26.0,3.7,"living",2)
lab(29.7,3.7,"kitchen",2)
lab(24.6,1.5,"bathroom",2)
lab(28.0,1.5,"corridor",2)
lab(25.0,-2.5,"bedroom",2)
lab(27.6,-2.5,"bedroom",2)
lab(31.0,-4.5,"bedroom",2)
lab(32.5,-1.2,"bathroom",2)
lab(29.4,-1.0,"storeroom",2)
# unit3
lab(37.0,3.5,"living",3)
lab(40.8,4.2,"dining",3)
lab(40.8,1.7,"kitchen",3)
lab(36.3,-4.0,"bedroom",3)
lab(40.0,-3.2,"bedroom",3)
lab(36.0,-0.5,"bathroom",3)
lab(38.3,1.0,"corridor",3)
lab(40.8,-0.5,"storeroom",3)

# doors: (local point, width, kind)
D = []
def door(s,t,w=0.9,kind="room"):
    D.append(((s,t),w,kind))
# public
door(14.9,1.662,1.0,"room")     # H1 -> stair0
door(33.708,2.5,1.0,"room")     # H2 -> stair1
# unit0
door(13.71,1.5,1.0,"entrance")
door(9.0,2.2,0.9); door(12.0,2.2,0.9)
door(7.8,1.5,0.8)
door(7.0,0.9,0.9); door(9.7,0.9,0.9); door(12.4,0.9,0.9)
# unit1
door(16.13,1.8,1.0,"entrance")
door(18.5,2.4,0.9)
door(17.3,1.1,0.8)
door(19.0,-0.5,0.9); door(20.3,0.4,0.9)
# unit2
door(31.248,1.5,1.0,"entrance")
door(26.0,2.2,0.9)
door(25.6,1.5,0.8)
door(25.95,0.9,0.8); door(27.6,0.9,0.9)
door(30.5,-2.7,0.9); door(32.4,-2.7,0.8)
door(29.9,-1.0,0.8)
# unit3
door(34.91,1.0,1.0,"entrance")
door(37.0,1.7,0.9)
door(36.0,0.4,0.8)
door(37.6,-1.5,0.9); door(38.6,-1.5,0.9)
door(39.5,-0.5,0.8)

def compute():
    bufs = [LineString(p).buffer(th/2, cap_style=2, join_style=2) for p,th in W if th>0]
    solid = unary_union(bufs + cores)
    faces = interior.difference(solid)
    polys = list(faces.geoms) if hasattr(faces,'geoms') else [faces]
    # split by zero-thickness lines
    zeros = [LineString(p) for p,th in W if th==0]
    out=[]
    for poly in polys:
        parts=[poly]
        for z in zeros:
            np=[]
            for pp in parts:
                if pp.intersects(z):
                    try:
                        r=split(pp,z)
                        np.extend([g for g in r.geoms if g.area>1e-6])
                    except Exception:
                        np.append(pp)
                else:
                    np.append(pp)
            parts=np
        out.extend(parts)
    return out

def report():
    polys = compute()
    used=set()
    totals={}
    rows=[]
    for seed,typ,unit in L:
        pt=Point(seed)
        hit=None
        for i,p in enumerate(polys):
            if p.contains(pt):
                hit=i;break
        if hit is None:
            rows.append((typ,unit,seed,"NO FACE",0))
            continue
        used.add(hit)
        a=polys[hit].area
        key=unit
        totals[key]=totals.get(key,0)+a
        rows.append((typ,unit,seed,"ok",a))
    print("=== labelled faces ===")
    for typ,unit,seed,st,a in rows:
        print(f"  u{unit} {typ:10s} {st:8s} area={a:6.2f}  seed={seed}")
    print("=== unit totals (target) ===")
    tgt={0:86,1:74,2:87,3:73}
    for u in [0,1,2,3]:
        print(f"  unit{u}: {totals.get(u,0):6.2f}  target {tgt[u]}")
    print(f"  public: {totals.get(None,0):6.2f}")
    print("=== unlabelled faces ===")
    for i,p in enumerate(polys):
        if i not in used and p.area>0.05:
            c=p.representative_point()
            print(f"  area={p.area:6.3f} bounds={[round(v,2) for v in p.bounds]} rep=({c.x:.2f},{c.y:.2f})")
    # coverage
    bufs=[LineString(p).buffer(th/2,cap_style=2,join_style=2) for p,th in W if th>0]
    facade_band = outline.difference(interior)
    cov = unary_union([interior]+bufs+cores+[facade_band])
    print("coverage %%: %.2f" % (100*cov.intersection(outline).area/outline.area))

if __name__=="__main__":
    report()
