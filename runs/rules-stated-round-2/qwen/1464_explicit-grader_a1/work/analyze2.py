import json, math
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union
import numpy as np

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
p1 = np.array([0.0, 6.37]); p2 = np.array([29.23, 61.33])
d = p2 - p1; d /= np.linalg.norm(d)
u = d; v = np.array([d[1], -d[0]])
R = np.array([u, v])
def rot(p):
    q = R @ np.array(p); return (q[0], q[1])
def inv(p):
    q = R.T @ np.array(p); return [q[0], q[1]]

inter = out.buffer(-0.3, join_style=2)
cores = unary_union([Polygon(c['polygon']) for c in D['cores']])
usable = inter.difference(cores)

# rotate usable into (u,v) by transforming coords
from shapely.ops import transform
def to_uv(geom):
    return transform(lambda x, y, z=None: (R[0,0]*x+R[0,1]*y, R[1,0]*x+R[1,1]*y), geom)
usable_uv = to_uv(usable)
inter_uv = to_uv(inter)

segs = [(5.0,14.64),(17.16,35.52),(38.02,56.38),(58.87,68.5)]
for i,(a,b) in enumerate(segs):
    clip = usable_uv.intersection(box(a,-5,b,12))
    print('seg',i,'u',a,b,'area %.2f'%clip.area,'bounds',tuple(round(z,2) for z in clip.bounds))

# test recess points
for (uu,vv) in [(16,9),(16,-2.2),(36.8,9),(36.8,-2.2),(57.5,9),(57.5,-2.2)]:
    xy = inv((uu,vv))
    print('point uv',(uu,vv),'xy',[round(z,2) for z in xy],'inside outline',out.contains(Point(xy)))

# long edge v positions: sample interior bounds away from stairs
for uu in [10, 22, 30, 43, 52, 63]:
    line = inter_uv.intersection(box(uu-0.01,-5,uu+0.01,12))
    print('u',uu,'interior v bounds', tuple(round(z,2) for z in line.bounds))
