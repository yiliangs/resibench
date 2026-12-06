import math, json
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union

OUTLINE = [[4.69, 6.87], [4.28, 10.41], [5.12, 10.51], [4.98, 11.75], [4.25, 11.67], [1.31, 11.33], [1.29, 11.47], [0.45, 11.37], [0.4, 11.8], [0.0, 15.22], [0.87, 15.32], [0.87, 15.33], [0.83, 15.68], [0.84, 15.68], [0.78, 16.28], [0.24, 21.01], [0.25, 21.01], [0.21, 21.31], [3.87, 21.74], [3.88, 21.64], [4.84, 21.75], [5.56, 21.84], [6.81, 21.98], [12.08, 22.6], [12.1, 22.43], [12.11, 22.43], [13.17, 13.31], [13.38, 11.54], [17.01, 11.96], [17.01, 11.94], [17.02, 11.95], [18.22, 1.66], [18.2, 1.66], [18.24, 1.39], [6.32, 0.0], [6.28, 0.35], [6.3, 0.35], [5.53, 6.97]]
CORES = [
 {"type":"staircase","polygon":[[8.05,10.91],[7.91,12.15],[7.77,13.41],[12.73,13.99],[13.02,11.5],[12.99,11.49]]},
 {"type":"shaft","polygon":[[5.95,21.62],[6.02,20.99],[5.84,20.97],[5.77,21.59]]},
 {"type":"shaft","polygon":[[12.3,2.62],[12.4,2.63],[12.58,1.09],[12.48,1.08]]},
]
TH=math.radians(6.65); O=(6.32,0.0); CU,SU=math.cos(TH),math.sin(TH)
def to_uv(p):
    dx,dy=p[0]-O[0],p[1]-O[1]; return (dx*CU+dy*SU,-dx*SU+dy*CU)
def to_xy(p):
    u,v=p; return [round(O[0]+u*CU-v*SU,2),round(O[1]+u*SU+v*CU,2)]
POLY=Polygon([to_uv(p) for p in OUTLINE])
CORE_UV=[Polygon([to_uv(p) for p in c["polygon"]]) for c in CORES]
CORE_UNION=unary_union(CORE_UV)

FACADE=0.3
LV=8.2   # landing south line (unit1 north boundary)
W=[]; L=[]; D=[]
def wall(pts,t): W.append((pts,t))
def lab(p,ty,u=None): L.append((p,ty,u))
def door(p,w,k): D.append((p,w,k))

# ---------- public landing + stair enclosure ----------
wall([[-0.65,LV],[7.99,LV]],0.15)
wall([[7.99,LV],[7.99,10.64]],0.15)
wall([[0.2,10.64],[2.98,10.64]],0.15)
wall([[2.98,10.64],[7.99,10.64]],0.15)
wall([[2.98,10.64],[2.98,13.15]],0.15)
wall([[7.99,10.64],[7.99,13.15]],0.15)
wall([[2.98,13.15],[7.99,13.15]],0.15)
lab([4.0,9.7],"corridor",None)
door([5.5,10.64],1.1,"room")        # landing->stair
door([6.35,LV],1.0,"entrance")     # landing->unit1 hall
door([3.5,13.15],1.0,"entrance")    # stair->unit0 hall

# ---------- UNIT 0 (wing) : spine u2.98..4.0, branch v18..19 ----------
# south-west strip v10.64..13.15 : WC (west) | store (east)
wall([[-0.5,10.64],[-0.5,13.15]],0.1)   # WC|store
wall([[-4.35,13.15],[2.98,13.15]],0.1)   # strip north (vs bed3/kitchen)
# spine
wall([[2.98,13.15],[2.98,18.0]],0.1)   # spine west lower
wall([[2.98,19.0],[2.98,21.6]],0.1)   # spine west upper (gap v18..19 = branch)
wall([[4.0,13.15],[4.0,21.6]],0.1)     # spine east
# branch hall v18..19 u-4.5..2.98
wall([[-3.45,18.0],[2.98,18.0]],0.1)
wall([[-3.45,19.0],[2.98,19.0]],0.1)
# west bedrooms / internal kitchen+bath
wall([[-0.5,13.15],[-0.5,18.0]],0.1)    # bed3 | kitchen/bath
wall([[-0.5,15.5],[2.98,15.5]],0.1)     # kitchen | bath (west internal)
wall([[-0.5,19.0],[-0.5,21.6]],0.1)    # bed1|bed2
# east rooms : bed4 (south) | living (north)
wall([[4.0,16.0],[8.2,16.0]],0.1)      # bed4|living
# labels
lab([3.5,15.5],"corridor",0)            # hall spine
lab([6.0,18.5],"living",0)
lab([6.0,14.5],"bedroom",0)             # bed4 (east facade)
lab([-2.5,20.2],"bedroom",0)            # bed1
lab([1.2,20.2],"bedroom",0)             # bed2
lab([-2.5,15.5],"bedroom",0)            # bed3
lab([1.2,14.3],"kitchen",0)             # kitchen (internal, shaft vent)
lab([1.2,16.8],"bathroom",0)            # bath (internal)
lab([-1.5,12.5],"bathroom",0)           # WC (en-suite bed3)
lab([1.2,12.3],"storeroom",0)           # store (off kitchen)
# doors unit0
door([2.98,14.3],0.85,"room")           # kitchen->spine
door([2.98,16.8],0.8,"room")            # bath->spine
door([2.98,20.2],0.85,"room")           # bed2->spine
door([-2.5,18.0],0.85,"room")           # bed3->branch
door([-2.5,19.0],0.85,"room")           # bed1->branch
door([4.0,14.5],0.85,"room")            # bed4->spine
door([4.0,18.5],0.85,"room")            # living->spine
door([-1.5,13.15],0.7,"room")           # WC->bed3
door([1.2,13.15],0.8,"room")            # store(strip)->kitchen

# ---------- UNIT 1 (lower mass) : spine u4.5..5.8 ----------
wall([[4.5,0.15],[4.5,LV]],0.1)       # spine west
wall([[5.8,0.15],[5.8,LV]],0.1)       # spine east
wall([[0.2,3.1],[4.5,3.1]],0.1)         # west living|bedA
wall([[5.8,3.1],[11.85,3.1]],0.1)        # east bedC|kitchen
wall([[5.8,6.0],[11.85,6.0]],0.1)        # east kitchen|bedB
wall([[9.0,3.1],[9.0,6.0]],0.1)         # kitchen|bath
wall([[7.99,LV],[11.85,LV]],0.1)       # bedB|store (north-east)
# labels
lab([5.15,6.0],"corridor",1)            # hall spine
lab([2.4,6.0],"living",1)
lab([2.4,1.6],"bedroom",1)              # bedA
lab([8.8,7.4],"bedroom",1)              # bedB
lab([8.8,1.6],"bedroom",1)              # bedC
lab([7.4,4.5],"kitchen",1)
lab([10.4,4.5],"bathroom",1)
lab([9.8,9.7],"storeroom",1)
# doors unit1
door([4.5,6.0],0.9,"room")              # living->spine
door([4.5,1.6],0.85,"room")             # bedA->spine
door([5.8,7.4],0.85,"room")             # bedB->spine
door([5.8,1.6],0.85,"room")             # bedC->spine
door([5.8,4.5],0.85,"room")             # kitchen->spine
door([9.0,4.5],0.8,"room")              # bath->kitchen
door([9.8,LV],0.8,"room")              # store->bedB

# ---------- shaft enclosures (keep cores clear, wall between room and core) ----------
wall([[1.90,20.83],[2.19,20.83],[2.19,21.57],[1.90,21.57],[1.90,20.83]],0.1)  # shaft1 in bed2
wall([[6.19,0.31],[6.39,0.31],[6.39,1.96],[6.19,1.96],[6.19,0.31]],0.1)        # shaft2 in bedC

# ================= verify =================
def components():
    inner=POLY.buffer(-FACADE,join_style=2)
    base=inner.difference(CORE_UNION)
    wp=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0]
    zl=[LineString(p) for p,t in W if t==0]
    wu=unary_union(wp) if wp else Polygon()
    sep=wu
    if zl: sep=unary_union([sep]+[l.buffer(0.004) for l in zl])
    free=base.difference(sep)
    cs=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    cs=[c for c in cs if c.area>0.05]
    return inner,base,wu,cs

def door_dir(p):
    bd=1e9; bdir=None; bt=None
    for pts,t in W:
        if t<=0: continue
        ls=LineString(pts); d=ls.distance(Point(p))
        if d<bd:
            bd=d; bt=t; pr=ls.project(Point(p)); coords=list(ls.coords); acc=0
            for i in range(len(coords)-1):
                seg=LineString([coords[i],coords[i+1]])
                if acc+seg.length>=pr-1e-9:
                    dx=coords[i+1][0]-coords[i][0]; dy=coords[i+1][1]-coords[i][1]
                    ln=math.hypot(dx,dy); bdir=(dx/ln,dy/ln); break
                acc+=seg.length
    return bd,bdir,bt

def report():
    inner,base,wu,cs=components()
    facaderegion=POLY.difference(inner)
    assign={}
    for p,ty,u in L:
        pt=Point(p); f=None
        for i,c in enumerate(cs):
            if c.contains(pt): f=i; break
        if f is None: print("LABEL MISSING",p,ty,u); continue
        if f in assign: print("DUP LABEL comp",f,assign[f],"vs",(ty,u))
        assign[f]=(ty,u,p)
    ua={0:0.,1:0.}; pub=0.; unused=0.
    for i,c in enumerate(cs):
        if i in assign:
            ty,u,p=assign[i]; touch=c.boundary.intersection(facaderegion).length
            if u is None: pub+=c.area
            else: ua[u]+=c.area
            print(f"c{i:2d} {ty:9s} u{u} A={c.area:6.2f} fac={touch:5.2f} {p}")
        else:
            unused+=c.area
            print(f"c{i:2d} UNUSED A={c.area:6.2f} ctr={tuple(round(x,2) for x in c.centroid.coords[0])}")
    print("UNIT0=%.2f/103 UNIT1=%.2f/92 public=%.2f unused=%.2f ncomp=%d"%(ua[0],ua[1],pub,unused,len(cs)))
    # reachability: door connects comps on two sides
    import collections
    adj=collections.defaultdict(set); core_links=[]
    for p,w,k in D:
        bd,bdir,bt=door_dir(p)
        if bd>0.2 or bdir is None: print("DOOR OFF WALL",p,bd); continue
        dx,dy=bdir; nx,ny=-dy,dx; off=bt/2+0.06
        a=Point(p[0]+nx*off,p[1]+ny*off); b=Point(p[0]-nx*off,p[1]-ny*off)
        ca=cb=None
        for i,c in enumerate(cs):
            if c.contains(a): ca=i
            if c.contains(b): cb=i
        if ca is None or cb is None:
            core_links.append(ca if cb is None else cb); continue
        if ca==cb: print("DOOR SAME SIDE",p,ca); continue
        adj[ca].add(cb); adj[cb].add(ca)
    # find public corridor comp and stair adjacency
    pubcomp=[i for i,(ty,u,p) in assign.items() if u is None]
    for c in core_links:
        if c is not None:
            for pc in pubcomp:
                adj[c].add(pc); adj[pc].add(c)
    # BFS from public corridor
    seen=set(pubcomp); stack=list(pubcomp)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); stack.append(y)
    for i,(ty,u,p) in assign.items():
        if i not in seen:
            print("UNREACHABLE",ty,u,p)
    return cs,assign

def export_json(path="layout.json"):
    obj={"facade":FACADE,
         "walls":[{"path":[to_xy(p) for p in pts],"thickness":t} for pts,t in W],
         "labels":[{"at":to_xy(p),"type":ty,**({"unit":u} if u is not None else {})} for p,ty,u in L],
         "doors":[{"at":to_xy(p),"width":w,"kind":k} for p,w,k in D]}
    with open(path,"w") as f: json.dump(obj,f)
    return obj

def export_svg(path="plan.svg"):
    inner,base,wu,cs=components()
    assign={}
    for p,ty,u in L:
        for i,c in enumerate(cs):
            if c.contains(Point(p)): assign[i]=(ty,u,p); break
    # gather XY bounds
    xs=[p[0] for p in OUTLINE]; ys=[p[1] for p in OUTLINE]
    minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
    S=40; pad=20
    Wpx=(maxx-minx)*S+2*pad; Hpx=(maxy-miny)*S+2*pad
    def X(x): return pad+(x-minx)*S
    def Y(y): return Hpx-pad-(y-miny)*S
    def poly_path(poly):
        rings=[poly.exterior]+list(poly.interiors)
        d=""
        for r in rings:
            pts=[to_xy(c) for c in r.coords]
            d+="M "+" L ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in pts)+" Z "
        return d
    col={("living",0):"#cfe8cf",("bedroom",0):"#dfe9f5",("kitchen",0):"#f5e6cf",
         ("bathroom",0):"#e6dfee",("storeroom",0):"#eee",("corridor",0):"#f7f7d0",
         ("living",1):"#cfe8cf",("bedroom",1):"#dfe9f5",("kitchen",1):"#f5e6cf",
         ("bathroom",1):"#e6dfee",("storeroom",1):"#eee",("corridor",1):"#f7f7d0",
         ("corridor",None):"#ffd9b3"}
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wpx:.0f}" height="{Hpx:.0f}" font-family="sans-serif">']
    out.append(f'<rect width="{Wpx:.0f}" height="{Hpx:.0f}" fill="white"/>')
    # facade band
    fr=POLY.difference(inner)
    for g in (fr.geoms if hasattr(fr,"geoms") else [fr]):
        out.append(f'<path d="{poly_path(g)}" fill="#bbbbbb"/>')
    # rooms
    for i,c in enumerate(cs):
        if i in assign:
            ty,u,p=assign[i]; fill=col.get((ty,u),"#fff")
        else: fill="#ffcccc"
        out.append(f'<path d="{poly_path(c)}" fill="{fill}" stroke="#999" stroke-width="0.5"/>')
    # cores
    for c in CORE_UV:
        out.append(f'<path d="{poly_path(c)}" fill="#888" stroke="#444"/>')
    # walls
    for pts,t in W:
        if t<=0: continue
        xy=[to_xy(p) for p in pts]
        d="M "+" L ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in xy)
        out.append(f'<path d="{d}" fill="none" stroke="#222" stroke-width="{t*S:.1f}" stroke-linecap="butt" stroke-linejoin="miter"/>')
    # outline
    oxy=[to_xy(p) for p in [to_uv(q) for q in OUTLINE]]
    d="M "+" L ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in OUTLINE)+" Z"
    out.append(f'<path d="{d}" fill="none" stroke="#000" stroke-width="2"/>')
    # doors
    for p,w,k in D:
        x,y=to_xy(p); out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{"red" if k=="entrance" else "blue"}"/>')
    # labels
    for i,c in enumerate(cs):
        if i in assign:
            ty,u,p=assign[i]; x,y=to_xy(p)
            out.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="9" text-anchor="middle">{ty}{"" if u is None else u}</text>')
            out.append(f'<text x="{X(x):.1f}" y="{Y(y)+10:.1f}" font-size="8" text-anchor="middle" fill="#555">{c.area:.1f}</text>')
    out.append('</svg>')
    open(path,"w").write("\n".join(out))

if __name__=="__main__":
    report()
    export_json()
    export_svg()
    print("wrote layout.json and plan.svg")
