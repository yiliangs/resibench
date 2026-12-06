from data import *
from shapely.geometry import LineString

print("local bounds:", loc_outline.bounds)
for t, p in cores:
    lp = Polygon([to_local(q) for q in p.exterior.coords])
    print(t, "UV bounds", tuple(round(v, 2) for v in lp.bounds), "area", round(lp.area, 2),
          "verts", [(round(a,2),round(b,2)) for a,b in lp.exterior.coords])

print("\nprofile: V -> U intervals of outline")
for V in [2.5,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46]:
    line = LineString([(-5, V), (20, V)])
    inter = loc_outline.intersection(line)
    if inter.is_empty:
        print(V, "empty"); continue
    segs = []
    geoms = inter.geoms if hasattr(inter, "geoms") else [inter]
    for g in geoms:
        cs = list(g.coords)
        segs.append((round(min(c[0] for c in cs),2), round(max(c[0] for c in cs),2)))
    print(V, segs)
