import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data=json.load(open('input.json'))
th=-9.75
c=math.cos(math.radians(th)); s=math.sin(math.radians(th))
def uv(p): return (c*p[0]+s*p[1], -s*p[0]+c*p[1])
def xy(u,v): return (c*u - s*v, s*u + c*v)
out=Polygon(data['outline'])
R=out.buffer(-0.3)
print("interior area", R.area)
# sample vertical slices in uv
for u in [-1.5,-1,0,2,4,6,7.5,9,11,12,14,18,22,25.9,27,29,30.1,32,36,40,44,46,48.2,50,51,53,55,57,57.5]:
    a=xy(u,-5); b=xy(u,30)
    line=LineString([a,b])
    inter=R.intersection(line)
    segs=[]
    if inter.is_empty: pass
    elif inter.geom_type=='LineString':
        pts=[uv(p) for p in inter.coords]; segs=[(min(p[1] for p in pts),max(p[1] for p in pts))]
    else:
        for g in inter.geoms:
            pts=[uv(p) for p in g.coords]; segs.append((round(min(p[1] for p in pts),2),round(max(p[1] for p in pts),2)))
    print(f"u={u:6.2f}", [(round(a,2),round(b,2)) for a,b in segs])
