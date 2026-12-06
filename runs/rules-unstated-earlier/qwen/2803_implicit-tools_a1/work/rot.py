import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union, transform
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores=[]
for c in inp['cores']:
    p=c['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],poly))

th = math.radians(9.4)
ct, st = math.cos(th), math.sin(th)
def rot(x,y,z=None):
    return (x*ct+y*st, -x*st+y*ct)
def inv(u,v,z=None):
    return (u*ct-v*st, u*st+v*ct)

O = transform(rot, outline)
print('rotated outline bounds', tuple(round(v,2) for v in O.bounds), 'area', round(O.area,2))
C=[(t,transform(rot,p)) for t,p in cores]
for t,p in C:
    print(t, tuple(round(v,2) for v in p.bounds))

# ASCII in rotated frame
xmin,ymin,xmax,ymax = O.bounds
res=0.35
cols=int((xmax-xmin)/res)+1
rows=int((ymax-ymin)/res)+1
for r in range(rows-1,-1,-1):
    v=ymin+(r+0.5)*res
    line=''
    for c in range(cols):
        u=xmin+(c+0.5)*res
        pt=Point(u,v)
        if not O.contains(pt): ch='.'
        elif not O.buffer(-0.3,join_style=2).contains(pt): ch='#'
        else:
            ch=' '
            for t,p in C:
                if p.contains(pt):
                    ch='S' if t=='staircase' else 's'; break
        line+=ch
    print(f'{v:5.1f} '+line)
print('u from',round(xmin,2),'to',round(xmax,2),'res',res)
