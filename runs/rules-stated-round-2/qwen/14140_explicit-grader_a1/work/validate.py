import json, math
from shapely.geometry import Point, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from geom import to_local, ol_poly, core_polys, U, V

out=json.load(open('/home/agent/work/layout.json'))
FAC=out['facade']
facade=ol_poly.difference(ol_poly.buffer(-FAC))
cu=unary_union([p for t,p in core_polys])
wb=[LineString([to_local(p) for p in w['path']]).buffer(w['thickness']/2,cap_style=1,join_style=1) for w in out['walls'] if w['thickness']>0]
zw=[LineString([to_local(p) for p in w['path']]).buffer(0.003,cap_style=2) for w in out['walls'] if w['thickness']==0]
wu=unary_union(wb)
free=ol_poly.difference(unary_union([facade,wu,cu]+zw))
polys=[p for p in (free.geoms if hasattr(free,'geoms') else [free]) if p.area>1e-6]
def comp(pt):
    p=Point(pt)
    for i,poly in enumerate(polys):
        if poly.covers(p): return i,poly
    return None,None

def minrect(poly):
    # rotating calipers approx via convex hull edges
    hull=poly.convex_hull
    best=None
    coords=list(hull.exterior.coords)
    for i in range(len(coords)-1):
        dx,dy=coords[i+1][0]-coords[i][0],coords[i+1][1]-coords[i][1]
        ang=math.atan2(dy,dx)
        r=affinity.rotate(poly,-ang,origin=(0,0),use_radians=True)
        b=r.bounds; w=b[2]-b[0]; h=b[3]-b[1]
        area=w*h
        if best is None or area<best[0]:
            best=(area,min(w,h),max(w,h))
    return best[1],best[2]  # short,long

rooms={}
nets={}
for lab in out['labels']:
    i,poly=comp(to_local(lab['at']))
    u=lab.get('unit'); ty=lab['type']
    rooms.setdefault((u,ty),[]).append(poly)
    if u is not None and poly and ty!='balcony':
        nets[u]=nets.get(u,0)+poly.area

print("=== NETS ===")
for u,t in [(0,70),(1,88),(2,110),(3,107)]:
    n=nets.get(u,0); ok=0.9*t<=n<=1.1*t
    print(f"u{u}: {n:.2f} / {t}  {100*(n-t)/t:+.1f}%  {'OK' if ok else 'FAIL'}")

print("=== ROOM CHECKS ===")
for (u,ty),ps in sorted(rooms.items(), key=lambda x:(str(x[0][0]),x[0][1])):
    if u is None: 
        print(f"public {ty}: {sum(p.area for p in ps):.2f}")
        continue
    for p in ps:
        if p is None: 
            print(f"u{u} {ty}: MISSING"); continue
        a=p.area
        s,l=minrect(p)
        fill=a/(s*l) if s*l>0 else 0
        msg=f"u{u} {ty}: A={a:.2f} w={s:.2f} L={l:.2f} prop={s/l:.2f} fill={fill:.2f}"
        flags=[]
        if ty=='bedroom':
            if a<10: flags.append('SIZE<10')
            if s<2.36: flags.append('W<2.36')
            if s/l<0.48: flags.append('PROP<0.48')
            if fill<0.75: flags.append('FILL<0.75')
        if ty=='living':
            if a<10: flags.append('SIZE<10')
            if s<3.23: flags.append('W<3.23')
            if s/l<0.37: flags.append('PROP<0.37')
            if l/s>2.05: flags.append('L/W>2.05')
            if fill<0.75: flags.append('FILL<0.75')
        if ty=='bathroom':
            if s<1.2: flags.append('W<1.2')
        if ty=='kitchen':
            if fill<0.759: flags.append('FILL<0.759')
        if ty=='storeroom':
            if s<1.5 and a>=1: flags.append('W<1.5?')
        print(msg, ' '.join(flags))

# first bedroom & main bath per unit
print("=== PER-UNIT ===")
for u in range(4):
    beds=[p for p in rooms.get((u,'bedroom'),[]) if p]
    baths=[p for p in rooms.get((u,'bathroom'),[]) if p]
    livs=[p for p in rooms.get((u,'living'),[]) if p]
    if beds:
        first=max(beds,key=lambda p:p.area)
        s,l=minrect(first)
        print(f"u{u} first bedroom A={first.area:.2f} w={s:.2f} {'OK' if first.area>=14 and s>=3.0 else 'FAIL'}")
        print(f"u{u} min bedroom {min(p.area for p in beds):.2f}")
    if baths:
        main=max(baths,key=lambda p:p.area)
        s,l=minrect(main)
        print(f"u{u} main bath A={main.area:.2f} w={s:.2f} prop={s/l:.2f} {'OK' if main.area>=3.8 and s>=1.7 else 'FAIL'}")
    if livs and beds:
        ml=max(livs,key=lambda p:p.area); mb=max(beds,key=lambda p:p.area)
        print(f"u{u} living>=0.94*bed: {ml.area:.2f} vs {0.94*mb.area:.2f} {'OK' if ml.area>=0.94*mb.area else 'FAIL'}")
