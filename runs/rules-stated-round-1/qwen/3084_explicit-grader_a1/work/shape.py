import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
inp=json.load(open('/home/agent/work/input.json')); lay=json.load(open('/home/agent/work/layout.json'))
TH=math.radians(22.56951721065301);C,S=math.cos(TH),math.sin(TH)
def uv(p):x,y=p;return(x*C+y*S,-x*S+y*C)
out=Polygon([uv(p) for p in inp['outline']])
core_u=unary_union([Polygon([uv(p) for p in c['polygon']]) for c in inp['cores']])
inner=out.buffer(-lay['facade'])
walls_u=unary_union([LineString([uv(p) for p in w['path']]).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in lay['walls'] if w['thickness']>0])
free=inner.difference(core_u).difference(walls_u)
lines=unary_union([inner.boundary,core_u.boundary,walls_u.boundary])
cells=[c for c in polygonize(lines) if c.area>1e-6 and c.intersection(free).area>0.99*c.area]
lab={}
for L in lay['labels']:
    p=Point(uv(L['at']))
    cc=[c for c in cells if c.contains(p)]
    lab[(L['type'],L.get('unit'))]=cc[0]

def mrr_dims(poly):
    r=poly.minimum_rotated_rectangle
    cs=list(r.exterior.coords)
    a=math.dist(cs[0],cs[1]); b=math.dist(cs[1],cs[2])
    return min(a,b),max(a,b),r.area

print('== kitchen shape (rule20 >=0.759) & proportion (rule28 long<=2*short) ==')
for un in range(6):
    k=lab[('kitchen',un)]
    s,l,ra=mrr_dims(k)
    print('kitchen',un,'area %.2f fill %.3f short %.2f long %.2f ratio %.2f'%(k.area,k.area/ra,s,l,l/s))
print('== bathroom width (rule19 >=1.26) ==')
for un in range(6):
    b=lab[('bathroom',un)]
    s,l,ra=mrr_dims(b)
    print('bath',un,'area %.2f short %.2f'%(b.area,s))
print('== living/bedroom proportion (rule14 short>=0.37*long) & min area 10 ==')
for un in range(6):
    for ty in ('living','bedroom'):
        if (ty,un) in lab:
            r=lab[(ty,un)]
            s,l,ra=mrr_dims(r)
            print(ty,un,'area %.2f short %.2f long %.2f short/long %.3f'%(r.area,s,l,s/l))
print('== glazing: facade length of living/bedroom (rule21 len*1.4>=area/10) ==')
inner_b=inner.boundary.buffer(0.02)
for un in range(6):
    for ty in ('living','bedroom'):
        if (ty,un) in lab:
            r=lab[(ty,un)]
            shared=r.boundary.intersection(inner_b)
            print(ty,un,'facade len %.2f  glazing %.2f need>=%.2f'%(shared.length, shared.length*1.4, r.area/10.0))
