import json, math
from collections import defaultdict
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
import design as D
from design import ROOMS, WALLS, DOORS, wall_poly, build, core_u, poly_uv, FAC
from geom import to_uv

def polys_labels():
    polys, facade = build()
    lab = {}
    for unit, typ, u0, v0, u1, v1 in ROOMS:
        c = Point((u0+u1)/2, (v0+v1)/2)
        hits = [i for i,p in enumerate(polys) if p.contains(c)]
        if len(hits)==1 and hits[0] not in lab:
            lab[hits[0]] = (unit, typ)
    spaces = [(lab[i][0], lab[i][1], polys[i]) for i in lab]
    return spaces, polys, facade

def minrect(poly):
    # rotating calipers approx via convex hull edges
    hull = poly.convex_hull
    if hull.geom_type != 'Polygon':
        return (0,0,0)
    coords = list(hull.exterior.coords)
    best = None
    for i in range(len(coords)-1):
        x1,y1 = coords[i]; x2,y2 = coords[i+1]
        ang = math.atan2(y2-y1, x2-x1)
        from shapely import affinity
        r = affinity.rotate(hull, -math.degrees(ang), origin=(0,0))
        minx,miny,maxx,maxy = r.bounds
        w,h = maxx-minx, maxy-miny
        area = w*h
        if best is None or area < best[0]:
            best = (area, min(w,h), max(w,h))
    return best  # area, short, long

def main():
    spaces, polys, facade = polys_labels()
    byunit = defaultdict(list)
    for u,t,p in spaces: byunit[u].append((t,p))
    print('=== RULE 1 programme / net area ===')
    for u in (0,1):
        rooms = byunit[u]
        nbed = sum(1 for t,_ in rooms if t=='bedroom')
        nliv = sum(1 for t,_ in rooms if t=='living')
        nkit = sum(1 for t,_ in rooms if t=='kitchen')
        nbath = sum(1 for t,_ in rooms if t=='bathroom')
        net = sum(p.area for t,p in rooms if t!='balcony')
        rc = nbed + nliv + 0.5*nkit
        ok = abs(net-125)<=12.5 and rc==5.5 and nbath>=1 and nkit>=1 and nliv>=1
        print(f'unit{u}: rooms={rc} bed={nbed} liv={nliv} kit={nkit} bath={nbath} net={net:.1f} {"OK" if ok else "FAIL"}')
    print('=== RULE 12/14/19/20 room mins & shapes ===')
    for u,t,p in spaces:
        if t in ('bedroom','living'):
            a,sh,lo = minrect(p)
            ratio = sh/lo if lo else 0
            flag = '' if (p.area>=10 and ratio>=0.37) else '  <-- FAIL'
            print(f'  u{u} {t:8s} area={p.area:.2f} short={sh:.2f} long={lo:.2f} ratio={ratio:.2f}{flag}')
        if t=='kitchen':
            a,sh,lo = minrect(p)
            fill = p.area/a if a else 0
            print(f'  u{u} kitchen area={p.area:.2f} fill={fill:.2f} short={sh:.2f} long={lo:.2f}')
        if t=='bathroom':
            a,sh,lo = minrect(p)
            print(f'  u{u} bathroom area={p.area:.2f} short={sh:.2f}')
    print('=== RULE 18 corridor share ===')
    pub = sum(p.area for u,t,p in spaces if u is None and t=='corridor')
    print(f'  public corridor {pub:.2f} = {pub/poly_uv.area*100:.2f}% (max 8.7%)')
    print('=== RULE 24 storeroom ===')
    for u in (0,1):
        beds = [p.area for t,p in byunit[u] if t=='bedroom']
        stores = [p.area for t,p in byunit[u] if t=='storeroom']
        if stores and beds:
            print(f'  u{u} maxstore={max(stores):.2f} limit={0.72*min(beds):.2f} {"OK" if max(stores)<=0.72*min(beds) else "FAIL"}')
    print('=== RULE 30 bath count ===')
    for u in (0,1):
        nbed = sum(1 for t,_ in byunit[u] if t=='bedroom')
        nbath = sum(1 for t,_ in byunit[u] if t=='bathroom')
        print(f'  u{u} bed={nbed} bath={nbath} {"OK" if nbed<3 or nbath>=2 else "FAIL"}')
    print('=== coverage ===')
    claimed = unary_union([p for _,_,p in spaces])
    covered = unary_union([claimed, facade, core_u]+[wall_poly(p,t) for p,t in WALLS])
    print(f'  {covered.area/poly_uv.area*100:.2f}%  unused {poly_uv.area-covered.area:.2f}')

if __name__=='__main__':
    main()
