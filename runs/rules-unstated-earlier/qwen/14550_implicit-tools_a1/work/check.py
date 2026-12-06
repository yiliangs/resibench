import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union
from shapely import affinity

OUTLINE = [[0.97,0.63],[0.91,2.01],[0.75,2.0],[0.63,4.72],[0.42,9.65],[0.41,9.65],[0.26,13.18],[0.27,13.18],[0.25,13.56],[0.15,15.89],[0.13,16.33],[0.0,19.23],[0.23,19.24],[4.29,19.42],[4.56,19.43],[5.74,19.48],[6.03,19.49],[6.02,19.8],[5.97,20.89],[5.81,20.88],[5.79,21.38],[5.78,21.49],[6.09,21.5],[6.1,21.34],[12.07,21.6],[12.06,21.65],[12.26,21.66],[12.26,21.61],[18.22,21.87],[18.23,21.87],[18.22,22.03],[18.53,22.04],[18.53,21.92],[18.55,21.44],[18.39,21.43],[18.42,20.71],[18.45,20.03],[19.94,20.1],[20.27,20.11],[20.44,20.12],[24.29,20.29],[24.29,20.28],[24.49,20.29],[24.53,20.29],[24.95,10.65],[25.26,3.35],[25.27,3.07],[25.18,3.07],[25.11,3.06],[25.17,1.67],[25.34,1.68],[25.36,1.07],[25.15,1.06],[25.05,1.06],[25.04,1.22],[17.57,0.9],[17.57,0.85],[17.37,0.84],[17.36,0.89],[7.32,0.45],[6.81,0.43],[6.81,0.4],[6.69,0.39],[6.61,0.39],[6.6,0.42],[4.85,0.34],[1.15,0.18],[1.15,0.01],[0.92,0.0],[0.83,0.0],[0.83,0.07],[0.81,0.62]]
STAIR = [[9.81,14.1],[12.35,14.21],[12.48,11.1],[12.65,11.11],[16.91,11.29],[16.97,9.86],[10.25,9.57],[9.61,9.54],[9.62,9.3],[8.58,9.25],[8.51,10.93],[9.94,10.99],[9.94,11.07]]
ELEV = [[14.32,11.45],[12.72,11.38],[12.65,13.02],[14.25,13.09]]
TARGETS = {0:45, 1:78, 2:72, 3:101, 4:46}
ROOMS = {0:2.5, 1:3.5, 2:3.5, 3:4.5, 4:2.5}

plate = Polygon(OUTLINE)
stair = Polygon(STAIR)
elev = Polygon(ELEV)

def wall_solid(w):
    t = w["thickness"]
    if t <= 0: return None
    return LineString(w["path"]).buffer(t/2.0, cap_style=2, join_style=2)

def analyze(layout, verbose=True):
    fac = layout["facade"]
    interior = plate.buffer(-fac, join_style=2)
    solids = [s for s in (wall_solid(w) for w in layout["walls"]) if s]
    free = interior.difference(unary_union(solids + [stair, elev]))
    zero_lines = [LineString(w["path"]) for w in layout["walls"] if w["thickness"] == 0]
    lines = unary_union([free.boundary] + zero_lines)
    faces = [p for p in polygonize(lines) if p.intersection(free).area > 0.5*p.area]
    # assign labels
    assigned = {}
    for lab in layout["labels"]:
        pt = Point(lab["at"])
        hit = [i for i,f in enumerate(faces) if f.covers(pt)]
        if len(hit) != 1:
            print("LABEL PROBLEM", lab, "hits:", len(hit))
            continue
        i = hit[0]
        if i in assigned: print("DUPLICATE LABEL in face", i)
        assigned[i] = lab
    nets = {u:0.0 for u in TARGETS}
    face_info = []
    for i,f in enumerate(faces):
        lab = assigned.get(i)
        rep = f.representative_point()
        if lab:
            if "unit" in lab and lab["unit"] is not None:
                nets[lab["unit"]] += f.area
            face_info.append((i, lab["type"], lab.get("unit"), round(f.area,2), (round(rep.x,2), round(rep.y,2))))
        else:
            face_info.append((i, "UNUSED", None, round(f.area,2), (round(rep.x,2), round(rep.y,2))))
    if verbose:
        print("plate", round(plate.area,2), "interior", round(interior.area,2))
        for fi in sorted(face_info, key=lambda x:(str(x[2]),x[1])):
            print(fi)
        print("NETS:", {u: round(nets[u],2) for u in nets})
        print("DEV:", {u: round(nets[u]-TARGETS[u],2) for u in nets})
        print("unused total:", round(sum(f.area for i,f in enumerate(faces) if i not in assigned),2))
    # door checks
    wl = []
    for w in layout["walls"]:
        if w["thickness"] > 0:
            wl.append((LineString(w["path"]), w["thickness"]))
    for d in layout["doors"]:
        pt = Point(d["at"])
        cands = [(ls,t) for ls,t in wl if ls.distance(pt) < 0.02]
        if not cands:
            print("DOOR not on wall:", d); continue
        ls,t = cands[0]
        # direction along wall near pt
        proj = ls.project(pt)
        a = ls.interpolate(max(0, proj-0.05)); b = ls.interpolate(min(ls.length, proj+0.05))
        dx, dy = b.x-a.x, b.y-a.y
        L = (dx*dx+dy*dy)**0.5
        if L == 0: print("DOOR dir fail", d); continue
        ux, uy = dx/L, dy/L
        nx, ny = -uy, ux
        off = t/2 + 0.06
        p1 = Point(pt.x+nx*off, pt.y+ny*off); p2 = Point(pt.x-nx*off, pt.y-ny*off)
        f1 = [i for i,f in enumerate(faces) if f.covers(p1)]
        f2 = [i for i,f in enumerate(faces) if f.covers(p2)]
        if not f1 or not f2:
            print("DOOR side missing", d, f1, f2); continue
        if f1[0] == f2[0]:
            print("DOOR same face both sides", d); continue
        # opening extent clear of other walls
        bad = False
        for s in (-d["width"]/2+0.03, d["width"]/2-0.03):
            for o in (-off, off):
                q = Point(pt.x+ux*s+nx*o, pt.y+uy*s+ny*o)
                if not free.covers(q): bad = True
        if bad: print("DOOR opening obstructed", d)
        l1 = assigned.get(f1[0]); l2 = assigned.get(f2[0])
        if verbose:
            print("door", d["kind"], d["at"], "->", (l1 or {}).get("type"), (l1 or {}).get("unit"), "|", (l2 or {}).get("type"), (l2 or {}).get("unit"))
    # connectivity per unit: entrance -> all rooms
    import collections
    adj = collections.defaultdict(set)
    for d in layout["doors"]:
        pt = Point(d["at"])
        cands = [(ls,t) for ls,t in wl if ls.distance(pt) < 0.02]
        if not cands: continue
        ls,t = cands[0]
        proj = ls.project(pt)
        a = ls.interpolate(max(0, proj-0.05)); b = ls.interpolate(min(ls.length, proj+0.05))
        dx, dy = b.x-a.x, b.y-a.y
        L = (dx*dx+dy*dy)**0.5
        if L==0: continue
        nx, ny = -dy/L, dx/L
        off = t/2+0.06
        p1 = Point(pt.x+nx*off, pt.y+ny*off); p2 = Point(pt.x-nx*off, pt.y-ny*off)
        f1 = [i for i,f in enumerate(faces) if f.covers(p1)]
        f2 = [i for i,f in enumerate(faces) if f.covers(p2)]
        if f1 and f2:
            adj[f1[0]].add(f2[0]); adj[f2[0]].add(f1[0])
    # zero-thickness walls also connect (open plan)
    for w in layout["walls"]:
        if w["thickness"] == 0:
            ls = LineString(w["path"])
            for k in range(20):
                p = ls.interpolate((k+0.5)/20, normalized=True)
                # find faces on either side using normal
                a = ls.interpolate(max(0,ls.project(p)-0.05)); b = ls.interpolate(min(ls.length,ls.project(p)+0.05))
                dx,dy = b.x-a.x,b.y-a.y; L=(dx*dx+dy*dy)**0.5
                if L==0: continue
                nx,ny=-dy/L,dx/L
                p1=Point(p.x+nx*0.05,p.y+ny*0.05); p2=Point(p.x-nx*0.05,p.y-ny*0.05)
                f1=[i for i,f in enumerate(faces) if f.covers(p1)]; f2=[i for i,f in enumerate(faces) if f.covers(p2)]
                if f1 and f2: adj[f1[0]].add(f2[0]); adj[f2[0]].add(f1[0])
    for u in TARGETS:
        ufaces = [i for i,l in assigned.items() if l.get("unit")==u]
        ent = [i for i in ufaces if any(d["kind"]=="entrance" for d in layout["doors"] if True)]
        # find entrance faces via doors
        entfaces = set()
        for d in layout["doors"]:
            if d["kind"]!="entrance": continue
            pt=Point(d["at"]); cands=[(ls,t) for ls,t in wl if ls.distance(pt)<0.02]
            if not cands: continue
            ls,t=cands[0]; proj=ls.project(pt)
            a=ls.interpolate(max(0,proj-0.05)); b=ls.interpolate(min(ls.length,proj+0.05))
            dx,dy=b.x-a.x,b.y-a.y; L=(dx*dx+dy*dy)**0.5
            if L==0: continue
            nx,ny=-dy/L,dx/L; off=t/2+0.06
            for s in (1,-1):
                q=Point(pt.x+nx*off*s,pt.y+ny*off*s)
                for i,f in enumerate(faces):
                    if f.covers(q) and i in ufaces: entfaces.add(i)
        seen=set(); stack=list(entfaces)
        while stack:
            x=stack.pop()
            if x in seen: continue
            seen.add(x)
            stack.extend(adj[x]-seen)
        missing=[assigned[i] for i in ufaces if i not in seen]
        if missing: print("UNIT",u,"UNREACHABLE:",missing)
        if not entfaces: print("UNIT",u,"NO ENTRANCE")
    # corridor connectivity to stair
    corr = [i for i,l in assigned.items() if l["type"]=="corridor" and l.get("unit") is None]
    for i in corr:
        touch = faces[i].distance(stair)
        print("public corridor face",i,"dist to stair:",round(touch,3))
    # window check: living/bedroom/kitchen touch facade inner boundary
    for i,l in assigned.items():
        if l["type"] in ("living","bedroom","kitchen"):
            b = faces[i].boundary
            shared = 0.0
            for seg in (b.geoms if b.geom_type=="MultiLineString" else [b]):
                coords = list(seg.coords)
                for a_,b_ in zip(coords[:-1],coords[1:]):
                    mid = Point((a_[0]+b_[0])/2,(a_[1]+b_[1])/2)
                    if interior.boundary.distance(mid) < 0.01:
                        shared += ((a_[0]-b_[0])**2+(a_[1]-b_[1])**2)**0.5
            if shared < 0.8:
                print("NO WINDOW:", l, "facade contact", round(shared,2))
    return nets, faces, assigned

if __name__ == "__main__":
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
    analyze(layout)
