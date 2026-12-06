import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform
inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores=[]
for c in inp['cores']:
    p=c['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],poly))
th=math.radians(9.4); ct,st=math.cos(th),math.sin(th)
def rot(x,y,z=None): return (x*ct+y*st,-x*st+y*ct)
O=transform(rot,outline)
C=[(t,transform(rot,p)) for t,p in cores]
stair=[p for t,p in C if t=='staircase'][0]
inner=O.buffer(-0.3,join_style=2)
print('inner bounds', tuple(round(v,3) for v in inner.bounds))
# left edge of stair: for v samples, min u of stair
print('stair left/right profile (v: umin umax):')
for v in [x*0.5 for x in range(12,35)]:
    ln=LineString([(0,v),(25,v)])
    inter=stair.intersection(ln)
    if inter.is_empty: 
        continue
    us=[]
    for g in (inter.geoms if inter.geom_type=='MultiLineString' else [inter]):
        us+= [c[0] for c in g.coords]
    print(f'  v={v:.1f}: {min(us):.2f} .. {max(us):.2f}')
# interior left/right edge profile of outline
print('inner left/right (v: umin umax):')
for v in [0,2,4,6,8,10,12,14,16,18,20,22,24]:
    ln=LineString([(0,v),(25,v)])
    inter=inner.intersection(ln)
    if inter.is_empty: continue
    us=[]
    for g in (inter.geoms if inter.geom_type=='MultiLineString' else [inter]):
        us+=[c[0] for c in g.coords]
    print(f'  v={v}: {min(us):.2f} .. {max(us):.2f}')
