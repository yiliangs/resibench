import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import get_parts

INPUT = json.load(open('/home/agent/work/input.json'))
outline = Polygon(INPUT['outline'])
cores = [Polygon(c['polygon']) for c in INPUT['cores']]
FACADE = 0.3

walls, labels, doors = [], [], []
def wall(path, t=0.12): walls.append({"path": path, "thickness": t})
def label(x, y, typ, unit=None):
    d = {"at": [round(x,2), round(y,2)], "type": typ}
    if unit is not None: d["unit"] = unit
    labels.append(d)
def door(x, y, w=0.8, kind="room"): doors.append({"at": [round(x,2), round(y,2)], "width": w, "kind": kind})

# ---- SOUTH: stair C x10.76-14.89 y7.51-10.03, landing S x9.2-10.66 y7.41-10.13
wall([[2.9,7.41],[15.1,7.41]], 0.2)
wall([[9.2,10.13],[15.1,10.13]], 0.2)
wall([[9.2,7.41],[9.2,10.13]], 0.2)
wall([[10.66,7.41],[10.66,10.13]], 0.2)
door(10.66,8.77,1.0,"room"); label(9.9,8.8,"corridor")
# unit0
wall([[3.5,4.3],[15.0,4.3]])
wall([[6.6,0.2],[6.6,4.3]])
wall([[10.2,0.2],[10.2,4.3]])
wall([[5.6,4.3],[5.6,7.41]])
wall([[11.4,4.3],[11.4,7.41]])
wall([[11.4,6.0],[15.0,6.0]])
label(4.8,2.0,"bedroom",0); label(8.4,2.0,"living",0); label(12.5,2.0,"bedroom",0)
label(4.3,5.9,"kitchen",0); label(8.5,5.9,"corridor",0); label(13.1,5.1,"bathroom",0); label(13.1,6.8,"storeroom",0)
door(10.0,7.41,0.95,"entrance"); door(6.1,4.3); door(8.4,4.3,0.9); door(10.8,4.3); door(5.6,5.9); door(11.4,5.1); door(11.4,6.8)
# unit1
wall([[6.3,7.41],[6.3,17.46]])
wall([[2.8,11.0],[6.3,11.0]])
wall([[3.4,14.7],[6.3,14.7]])
wall([[7.5,10.13],[7.5,17.46]])
wall([[7.5,10.13],[9.2,10.13]])
wall([[7.5,14.5],[15.0,14.5]])
wall([[9.9,10.13],[9.9,14.5]])
wall([[11.0,10.13],[11.0,14.5]], 0.2)
label(4.5,9.2,"bedroom",1); label(4.5,12.8,"bedroom",1); label(4.5,16.0,"kitchen",1)
label(11.0,16.0,"living",1); label(8.7,12.3,"bathroom",1); label(10.45,12.3,"storeroom",1)
label(6.9,13.0,"corridor",1); label(13.0,12.3,"balcony",1)
door(9.2,8.8,0.95,"entrance"); door(6.3,9.2); door(6.3,12.8); door(6.3,16.0); door(7.5,15.2,0.9); door(7.5,11.3); door(10.45,14.5); door(13.0,14.5,0.9)

# ---- MIDDLE SOUTH unit2 ; landing M x4.0-8.2 y27.36-30.27
wall([[2.7,17.46],[13.8,17.46]], 0.2)
wall([[0.8,27.36],[14.2,27.36]], 0.2)
wall([[5.0,27.36],[5.0,30.27]], 0.2)
wall([[8.2,27.36],[8.2,30.27]], 0.2)
wall([[0.9,30.27],[12.7,30.27]], 0.2)
door(8.2,28.8,1.0,"room"); label(6.0,28.8,"corridor")
wall([[6.2,17.46],[6.2,27.36]])
wall([[2.7,21.0],[6.2,21.0]])
wall([[2.2,24.2],[6.2,24.2]])
wall([[7.4,17.46],[7.4,27.36]])
wall([[7.4,20.6],[13.7,20.6]])
wall([[10.0,20.6],[10.0,27.36]])
wall([[7.4,23.4],[10.0,23.4]])
wall([[7.4,25.4],[10.0,25.4]])
wall([[10.0,24.6],[13.7,24.6]], 0.2)
label(4.5,19.2,"bedroom",2); label(4.5,22.6,"bedroom",2); label(4.5,25.8,"kitchen",2)
label(10.5,19.0,"living",2); label(8.7,22.0,"bathroom",2); label(8.7,24.4,"storeroom",2); label(8.7,26.4,"storeroom",2)
label(11.8,22.6,"bedroom",2); label(11.8,26.0,"balcony",2); label(6.8,24.0,"corridor",2)
door(6.8,27.36,0.95,"entrance"); door(6.2,19.2); door(6.2,22.6); door(6.2,25.8); door(7.4,19.0,0.9); door(7.4,22.0); door(7.4,24.4); door(7.4,26.4); door(11.8,20.6); door(11.8,24.6)

# ---- MIDDLE NORTH unit3
wall([[1.4,36.9],[12.6,36.9]], 0.2)
wall([[1.6,30.27],[1.6,31.5]])
wall([[1.6,31.5],[5.2,31.5]])
wall([[5.2,31.5],[5.2,36.9]])
wall([[8.3,30.27],[8.3,33.8]])
wall([[5.2,33.8],[12.5,33.8]])
wall([[8.3,33.8],[8.3,36.9]])
wall([[5.2,35.4],[8.3,35.4]])
label(2.5,28.8,"kitchen",3); label(6.5,32.0,"corridor",3); label(3.4,34.0,"bedroom",3)
label(10.3,32.0,"living",3); label(10.3,35.2,"bedroom",3); label(6.7,34.6,"bathroom",3); label(6.7,36.0,"storeroom",3)
door(7.4,30.27,0.95,"entrance"); door(2.5,30.27); door(5.2,32.5); door(8.3,32.5,0.9); door(10.3,33.8); door(6.5,33.8); door(5.2,36.0)

# ---- unit4 ; landing A x6.0-7.38 y44.49-47.2
wall([[6.0,44.49],[11.9,44.49]], 0.2)
wall([[6.0,44.49],[6.0,47.2]], 0.2)
wall([[0.2,47.1],[6.0,47.1]], 0.2)
wall([[6.0,47.2],[12.9,47.2]], 0.2)
wall([[7.38,44.49],[7.38,47.2]], 0.2)
door(7.38,45.85,1.0,"room"); label(6.7,45.8,"corridor")
wall([[4.4,36.9],[4.4,47.1]])
wall([[0.7,40.3],[4.4,40.3]])
wall([[0.2,44.1],[4.4,44.1]])
wall([[5.6,36.9],[5.6,44.49]])
wall([[5.6,44.49],[6.0,44.49]])
wall([[5.6,40.0],[8.0,40.0]])
wall([[8.0,40.5],[11.7,40.5]])
wall([[8.0,40.0],[8.0,44.49]], 0.2)
wall([[5.6,42.0],[8.0,42.0]])
label(2.5,38.6,"bedroom",4); label(2.5,42.2,"bedroom",4); label(2.5,45.6,"kitchen",4)
label(5.0,45.8,"corridor",4); label(8.5,38.4,"living",4); label(6.8,41.0,"bathroom",4); label(6.8,43.3,"storeroom",4); label(9.8,42.5,"balcony",4)
door(6.0,45.8,0.95,"entrance"); door(4.4,38.6); door(4.4,42.2); door(4.4,45.6); door(5.6,38.4,0.9); door(5.6,41.0); door(5.6,43.3); door(9.8,40.5,0.9)

# ---- unit5
wall([[4.6,47.2],[4.6,57.3]])
wall([[5.8,48.6],[5.8,57.3]])
wall([[5.8,48.6],[7.48,48.6]])
wall([[7.48,47.2],[7.48,50.8]])
wall([[9.0,47.2],[9.0,50.8]])
wall([[1.2,50.8],[4.6,50.8]])
wall([[7.48,50.8],[12.8,50.8]])
wall([[1.8,54.6],[4.6,54.6]])
wall([[9.0,54.5],[9.0,57.3]], 0.2)
wall([[9.0,54.5],[12.8,54.5]])
label(2.8,48.9,"bedroom",5); label(10.8,48.9,"bedroom",5); label(2.8,52.7,"bedroom",5); label(2.8,56.0,"kitchen",5)
label(5.2,52.0,"corridor",5); label(8.2,48.9,"bathroom",5); label(7.0,54.5,"living",5); label(10.8,55.9,"balcony",5)
door(6.7,47.2,0.95,"entrance"); door(4.6,49.5); door(10.8,50.8); door(4.6,52.7); door(4.6,56.0); door(5.8,54.5,0.9); door(7.48,48.0); door(9.0,55.9,0.9); door(6.6,48.6,0.9)

# ---- sliver fillers
wall([[11.61,44.6],[11.61,47.1]], 0.06)
wall([[12.57,27.46],[12.57,28.86]], 0.34)
wall([[12.42,28.86],[12.42,30.17]], 0.04)

def build():
    interior = outline.buffer(-FACADE, join_style=2)
    bands = [LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2) for w in walls if w["thickness"]>0]
    free = interior.difference(unary_union(cores + bands))
    for w in walls:
        if w["thickness"]==0: free = free.difference(LineString(w["path"]))
    return interior, [g for g in get_parts(free) if g.geom_type=='Polygon' and g.area>0.05]

def report():
    interior, faces = build()
    facade_band = outline.difference(interior)
    print("interior %.2f faces %d" % (interior.area, len(faces)))
    assigned = {}
    for lab in labels:
        f = next((f for f in faces if f.covers(Point(lab["at"]))), None)
        if f is None: print("LABEL IN WALL/VOID:", lab); continue
        if id(f) in assigned: print("DUP LABEL FACE:", lab, assigned[id(f)][0])
        assigned[id(f)] = (lab, f)
    for f in faces:
        if id(f) not in assigned:
            c = f.representative_point(); print("UNLABELED %.2f at (%.2f,%.2f)" % (f.area,c.x,c.y))
    units = {}
    for lab,f in assigned.values(): units.setdefault(lab.get("unit"), []).append((lab["type"], round(f.area,2)))
    prog = {p["unit_index"]: p["net_area"] for p in INPUT["programme"]}
    for u in sorted(units, key=lambda x:(x is None,x)):
        rooms = units[u]; net = sum(a for t,a in rooms if t!="balcony")
        tgt = prog.get(u)
        err = "" if tgt is None else " target %d err %+.1f%%" % (tgt, 100*(net-tgt)/tgt)
        print("unit",u,"net %.2f"%net, err, rooms)
    for lab,f in assigned.values():
        if lab["type"] in ("living","bedroom","kitchen") and not f.buffer(0.02).intersects(facade_band):
            print("NO DAYLIGHT:", lab)
    def fid(p):
        for f in faces:
            if f.covers(Point(p)): return id(f)
        for i,c in enumerate(cores):
            if c.covers(Point(p)): return "core%d"%i
        return None
    graph = {}
    for d in doors:
        p = d["at"]; pt = Point(p); best=None
        for w in walls:
            ls = LineString(w["path"])
            if ls.distance(pt) < w["thickness"]/2 + 0.02:
                proj = ls.project(pt); a = ls.interpolate(max(0,proj-0.01)); b = ls.interpolate(min(ls.length,proj+0.01))
                dx,dy = b.x-a.x, b.y-a.y; L = math.hypot(dx,dy) or 1; nx,ny = -dy/L, dx/L
                off = w["thickness"]/2 + 0.06
                best = (fid((p[0]+nx*off,p[1]+ny*off)), fid((p[0]-nx*off,p[1]-ny*off))); break
        if best is None: print("DOOR NOT ON WALL:", d)
        else:
            s1,s2 = best
            if s1 is None or s2 is None: print("DOOR SIDE VOID:", d, best)
            # check opening ends stay between same two faces
            ls = LineString(w["path"]); proj = ls.project(pt)
            a = ls.interpolate(max(0,proj-0.01)); b = ls.interpolate(min(ls.length,proj+0.01))
            dx,dy = b.x-a.x, b.y-a.y; L = math.hypot(dx,dy) or 1; tx,ty = dx/L, dy/L
            for sgn in (-1,1):
                ex,ey = p[0]+sgn*tx*d["width"]/2, p[1]+sgn*ty*d["width"]/2
                e1 = fid((ex+nx*off,ey+ny*off)); e2 = fid((ex-nx*off,ey-ny*off))
                if {e1,e2} != {s1,s2}: print("DOOR END CROSSES:", d, sgn, (e1,e2), best)
            graph.setdefault(s1,set()).add(s2); graph.setdefault(s2,set()).add(s1)
    face_label = {id(f):lab for lab,f in assigned.values()}
    pub = [id(f) for lab,f in assigned.values() if lab["type"]=="corridor" and "unit" not in lab]
    for u in sorted(set(l["unit"] for l in labels if "unit" in l)):
        uf = [id(f) for lab,f in assigned.values() if lab.get("unit")==u]
        seen=set(uf); stack=list(uf); ok=False
        while stack:
            n=stack.pop()
            for m in graph.get(n,()):
                if m in pub or (isinstance(m,str) and m.startswith("core")): ok=True
                if m not in seen and m in uf: seen.add(m); stack.append(m)
        missing=[face_label[i]["type"] for i in uf if i not in seen]
        print("unit",u,"reachable:",not missing,"missing:",missing,"public:",ok)
    # core encroachment check
    for w in walls:
        if w["thickness"]>0:
            b = LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2)
            for i,c in enumerate(cores):
                ov = b.intersection(c).area
                if ov > 0.005: print("WALL ENCROACHES CORE",i,round(ov,3),w)
            out = b.difference(outline).area
            if out > 0.01: print("WALL OUTSIDE OUTLINE", round(out,3), w)
    return faces

if __name__=="__main__":
    report()
    def r2(v): return round(v,2)
    out = {"facade": FACADE,
           "walls": [{"path": [[r2(x),r2(y)] for x,y in w["path"]], "thickness": w["thickness"]} for w in walls],
           "labels": labels, "doors": doors}
    json.dump(out, open('/home/agent/work/layout.json','w'))
    print("wrote layout.json", len(walls), "walls", len(labels), "labels", len(doors), "doors")
