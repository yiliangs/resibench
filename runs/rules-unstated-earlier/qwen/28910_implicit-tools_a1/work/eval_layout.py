import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

OUTLINE = [[1.42,4.0],[1.41,4.45],[1.42,4.45],[1.38,7.42],[1.35,9.01],[1.3,12.45],[0.13,12.43],[0.07,16.11],[0.0,16.11],[0.0,16.38],[2.01,16.41],[2.01,16.44],[15.42,16.65],[15.42,16.34],[15.58,6.21],[15.67,0.58],[15.69,0.58],[15.69,0.24],[2.24,0.03],[0.21,0.0],[0.21,0.34],[0.29,0.34],[0.23,3.98]]
CORES = [
 [[8.19,7.74],[7.63,7.73],[7.59,10.48],[9.65,10.52],[9.7,7.81],[8.24,7.79],[8.24,7.77],[8.19,7.77]],
 [[8.36,7.62],[9.7,7.64],[9.72,6.21],[8.38,6.18]],
]

def evaluate(layout, verbose=True):
    O = Polygon(OUTLINE)
    f = layout["facade"]
    inner = O.buffer(-f, join_style=2)
    facade_band = O.difference(inner)
    core_polys = [Polygon(c) for c in CORES]
    bands = []
    zero_lines = []
    for w in layout["walls"]:
        pts = w["path"]; t = w["thickness"]
        if t == 0:
            zero_lines.append(LineString(pts))
            continue
        if pts[0] == pts[-1]:
            ring = LineString(pts)
            bands.append(ring.buffer(t/2, join_style=2))
        else:
            bands.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
    solid = unary_union([facade_band] + bands + core_polys)
    free = O.difference(solid)
    if zero_lines:
        zl = unary_union([l.buffer(1e-6, cap_style=2) for l in zero_lines])
        free = free.difference(zl)
    comps = list(free.geoms) if free.geom_type == "MultiPolygon" else [free]
    res = []
    labeled = set()
    for lab in layout["labels"]:
        p = Point(lab["at"])
        found = None
        for i, c in enumerate(comps):
            if c.contains(p):
                found = i; break
        if found is None:
            res.append((lab, None, 0.0))
        else:
            labeled.add(found)
            res.append((lab, found, comps[found].area))
    unit_areas = {}
    for lab, i, a in res:
        u = lab.get("unit", "public")
        unit_areas[u] = unit_areas.get(u, 0) + a
    unlabeled = [(i, c.area, c.representative_point()) for i, c in enumerate(comps) if i not in labeled and c.area > 0.01]
    if verbose:
        for lab, i, a in res:
            print(f"  {lab['type']:10s} unit={lab.get('unit','-')} comp={i} area={a:.2f}")
        print("UNIT TOTALS:", {k: round(v,2) for k,v in unit_areas.items()})
        print("UNLABELED:", [(i, round(a,2), (round(p.x,2), round(p.y,2))) for i,a,p in unlabeled])
        print("facade band area", round(facade_band.area,2), "cores", round(sum(c.area for c in core_polys),2))
    return unit_areas, unlabeled, comps, solid

if __name__ == "__main__":
    layout = json.load(open(sys.argv[1]))
    evaluate(layout)
