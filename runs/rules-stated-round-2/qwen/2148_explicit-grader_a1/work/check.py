import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
data=json.load(open('input.json'))
lay=json.load(open('layout.json'))
outline=Polygon(data['outline'])
cores=[]
for c in data['cores']:
    p=c['polygon']; cores.append(Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p))
facade=lay['facade']
inner=outline.buffer(-facade)
bands=[]
for w in lay['walls']:
    if w['thickness']>0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
solid=unary_union(bands+cores+[outline.difference(inner)])
rooms_region=outline.difference(solid)
polys=list(rooms_region.geoms) if rooms_region.geom_type=='MultiPolygon' else [rooms_region]
labels=lay['labels']
def lab_in(f):
    return [(l['type'],l.get('unit')) for l in labels if f.contains(Point(l['at']))]
from collections import defaultdict
net=defaultdict(float); cnt=defaultdict(int)
print("regions:",len(polys))
for f in sorted(polys,key=lambda x:-x.area):
    if f.area<0.3: continue
    ls=lab_in(f)
    c=f.representative_point()
    print(round(f.area,2),(round(c.x,1),round(c.y,1)),ls)
    for (t,u) in ls:
        if u is not None and t!='balcony':
            net[u]+=f.area/len(ls); cnt[u]+=1
print("net:",{u:round(v,1) for u,v in sorted(net.items())})
print("room counts:",dict(cnt))
