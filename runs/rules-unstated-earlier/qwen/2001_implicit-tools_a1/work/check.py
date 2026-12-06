import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box, GeometryCollection
from shapely.ops import unary_union, polygonize, split
from geom import OUT, CORES, cores, to_st, to_xy, interior, programme

def build(walls_st, facade=0.2):
    # walls_st: list of (path_st, thickness)
    I = interior(facade)
    regions = []
    zero_lines = []
    for path, th in walls_st:
        xy = [to_xy(s,t) for s,t in path]
        if th <= 0:
            zero_lines.append(LineString(xy))
        else:
            ls = LineString(xy)
            regions.append(ls.buffer(th/2.0, cap_style=2, join_style=2))
    wallreg = unary_union(regions) if regions else Polygon()
    free = I.difference(wallreg)
    for c in CORES:
        free = free.difference(c)
    # split by zero lines using iterative polygon split
    def polys(g):
        if g.is_empty: return []
        if g.geom_type == 'Polygon': return [g]
        if g.geom_type in ('MultiPolygon','GeometryCollection'):
            out=[]
            for gg in g.geoms:
                out.extend(polys(gg))
            return out
        return []
    parts = polys(free)
    for zl in zero_lines:
        nxt=[]
        for g in parts:
            try:
                r = split(g, zl)
                nxt.extend(polys(r))
            except Exception:
                nxt.append(g)
        parts = nxt
    cells = [c for c in parts if c.area > 0.02]
    return cells, free, I

def report(walls_st, facade=0.2):
    cells, free, I = build(walls_st, facade)
    print("n cells", len(cells), "free area", round(free.area,2))
    rows=[]
    for c in cells:
        cen = c.representative_point()
        s,t = to_st(cen.x, cen.y)
        rows.append((round(t,2), round(s,2), round(c.area,2)))
    rows.sort()
    for t,s,a in rows:
        print(f"t={t:6.2f} s={s:6.2f} area={a:6.2f}")
    return cells
