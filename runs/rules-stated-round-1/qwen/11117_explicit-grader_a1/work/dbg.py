import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from local import to_local

data = json.load(open('/home/agent/work/input.json'))
lay = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
F = lay['facade']
facade = outline.difference(outline.buffer(-F, join_style=2))
cores = [Polygon(c['polygon']) for c in data['cores']]

def band(w):
    if w['thickness']==0: return None
    return LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2)
wu = unary_union([b for b in (band(w) for w in lay['walls']) if b])

# cut only the two core doors
for idx in [38,39]:
    d = lay['doors'][idx]
    p = np.array(d['at'])
    best=None; bd=1e9
    for w in lay['walls']:
        ls=LineString(w['path']); dist=ls.distance(Point(p))
        if dist<bd: bd=dist; best=w
    ls=LineString(best['path']); proj=ls.project(Point(p))
    p0=ls.interpolate(max(0,proj-0.05)); p1=ls.interpolate(min(ls.length,proj+0.05))
    ang=math.degrees(math.atan2(p1.y-p0.y,p1.x-p0.x))
    t=max(best['thickness'],0.05)
    r=box(-d['width']/2,-(t/2+0.06),d['width']/2,t/2+0.06)
    r=affinity.rotate(r,ang,origin=(0,0)); r=affinity.translate(r,p[0],p[1])
    wu=wu.difference(r)
    print('door',idx,'at local',[round(x,2) for x in to_local(p)],'nearest wall thickness',best['thickness'],'dist',round(bd,3))

solids=unary_union([facade,wu]+cores)
faces=outline.difference(solids)
polys=list(faces.geoms) if hasattr(faces,'geoms') else [faces]
# find faces near the stair B door local (16,9.64)
target=Point(*__import__('local').to_world(16,9.64))
for poly in polys:
    if poly.distance(target)<0.6:
        c=to_local(poly.centroid.coords[0])
        print('face area %.2f centroid local %.2f %.2f dist %.3f'%(poly.area,c[0],c[1],poly.distance(target)))
