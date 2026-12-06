import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import INPUT, to_grid, to_xy, outline, cores, C, S

# ---------------- parameters (grid coords) ----------------
P = dict(
    facade=0.40,
    t_dem=0.25,      # demising / unit-corridor walls
    t_part=0.15,     # internal partitions
    u_w=14.54,       # unit0 east demising centreline (east face ~14.665 = shaft3 face)
    v_ls=5.00,       # lobby south wall centreline (unit3 north)
    u_gw=21.684,     # gallery west wall centreline (west face 21.584 = elevator face)
    u_ge=23.084,     # gallery east wall centreline
    v_split=1.50,    # east block split (unit2 north / unit1 south)
    v_lob_n=7.645,   # lobby north wall centreline (faces stair/elevator at 7.77)
)

def gline(pts, t):
    return {"path": [list(to_xy(p)) for p in pts], "thickness": t}

def build(P):
    f = P["facade"]; td = P["t_dem"]; tp = P["t_part"]
    uw = P["u_w"]; vls = P["v_ls"]; ugw = P["u_gw"]; uge = P["u_ge"]
    vs = P["v_split"]; vln = P["v_lob_n"]
    walls = []
    # unit0 east demising: from south facade to north facade (touches shaft3 face)
    walls.append(gline([(uw, -6.6), (uw, 11.2)], td))
    # lobby south wall (unit3 north): u_w -> gallery west wall
    walls.append(gline([(uw, vls), (ugw, vls)], td))
    # lobby north wall (faces stair + elevator + shaft3): u_w -> elevator east face
    walls.append(gline([(uw, vln), (21.684, vln)], td))
    # gallery west wall: lobby south wall -> SE facade
    walls.append(gline([(ugw, vls), (ugw, -5.6)], td))
    # gallery east wall: north facade -> SE facade (unit1/2 west boundary)
    walls.append(gline([(uge, 11.2), (uge, -5.6)], td))
    # east split wall unit2/unit1
    walls.append(gline([(uge, vs), (29.3, vs)], td))
    return walls

if __name__ == "__main__":
    f = P["facade"]
    inner = outline.buffer(-f, join_style=2)
    gi = affinity.rotate(inner, -36.0, origin=(0,0))
    print("inner bbox grid", gi.bounds)
    # sample inner boundary extents along key lines
    import numpy as np
    for u in [9.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 24.0, 26.0, 28.0]:
        seg = LineString([(u, -8), (u, 12)])
        inter = gi.intersection(seg)
        print(f"u={u}: v range {inter.bounds[1]:.3f} .. {inter.bounds[3]:.3f}")
    for v in [-5.0, -3.0, 0.0, 2.0, 4.0, 6.0, 8.0, 10.0]:
        seg = LineString([(6, v), (31, v)])
        inter = gi.intersection(seg)
        print(f"v={v}: u range {inter.bounds[0]:.3f} .. {inter.bounds[2]:.3f}")
