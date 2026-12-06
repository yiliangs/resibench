import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import OUTLINE, CORES, CORE_U, spaces, wall_band_real, DATA

def side_pts(d, layout):
    p = Point(d["at"])
    best=None; bd=1e9
    for wl in layout["walls"]:
        ls = LineString(wl["path"]); dd = ls.distance(p)
        if dd < bd: bd=dd; best=wl
    ls = LineString(best["path"]); s = ls.project(p)
    a = ls.interpolate(max(0,s-0.01)); b = ls.interpolate(min(ls.length,s+0.01))
    dx,dy = b.x-a.x, b.y-a.y; L=math.hypot(dx,dy); dx,dy=dx/L,dy/L
    nx,ny = -dy,dx
    c = ls.interpolate(s)
    t = max(best["thickness"],0.02)
    off = t/2 + 0.08
    return [(c.x+nx*off, c.y+ny*off), (c.x-nx*off, c.y-ny*off)], bd

def node_at(pt, polys, labs):
    for i,g in enumerate(polys):
        if g.contains(Point(pt)):
            for lab,gg in labs:
                if gg is not None and gg.equals(g):
                    return (lab["type"], lab.get("unit"))
            return ("unlabeled", None)
    for c in CORES:
        if c.contains(Point(pt)):
            return ("core", None)
    return ("outside", None)

def verify(layout, verbose=True):
    polys = spaces(layout)
    labs=[]
    for lab in layout["labels"]:
        hit=None
        for g in polys:
            if g.contains(Point(lab["at"])): hit=g; break
        labs.append((lab,hit))
    tot={}
    for lab,g in labs:
        u=lab.get("unit")
        if g is None:
            print("LABEL MISS", lab); continue
        if u is not None: tot[u]=tot.get(u,0)+g.area
    print("unit net totals:", {k:round(v,2) for k,v in sorted(tot.items())},
          "targets:", {p["unit_index"]:p["net_area"] for p in DATA["programme"]})
    # door adjacency
    adj=[]
    for d in layout["doors"]:
        pts,bd = side_pts(d, layout)
        n1=node_at(pts[0],polys,labs); n2=node_at(pts[1],polys,labs)
        adj.append((d,n1,n2))
        if verbose: print("door", d["kind"], d["at"], "->", n1, "|", n2, f"(walldist {bd:.2f})")
    # core contact check for unit spaces
    for lab,g in labs:
        if g is None or lab.get("unit") is None: continue
        for c in CORES:
            if g.distance(c) < 0.02:
                print("CORE CONTACT!", lab["type"], lab.get("unit"), round(g.distance(c),3))
    # wall encroachment into cores
    for w in layout["walls"]:
        b = wall_band_real(w)
        for c in CORES:
            a = b.intersection(c).area
            if a > 0.01:
                print("wall into core", round(a,2), w["path"][0], w["path"][-1])
    return labs, polys, adj

if __name__ == "__main__":
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
    verify(layout)
