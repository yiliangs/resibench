import json
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from geom import to_local, ol_poly, core_polys
from check import load, bands, components

out=load()
polys,facade,walls_u,cores_u=components(out)
# svg in local coords
minx,miny,maxx,maxy=ol_poly.bounds
SC=22
W=int((maxx-minx)*SC)+40; H=int((maxy-miny)*SC)+40
def X(x): return (x-minx)*SC+20
def Y(y): return H-((y-miny)*SC+20)
def pts(poly):
    return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in poly.exterior.coords)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
svg.append(f'<polygon points="{pts(ol_poly)}" fill="#eee" stroke="#333"/>')
import random
random.seed(1)
for i,p in enumerate(polys):
    col=f'hsl({random.randint(0,360)},60%,80%)'
    svg.append(f'<polygon points="{pts(p)}" fill="{col}" stroke="#999" stroke-width="0.5"/>')
    c=p.centroid
    svg.append(f'<text x="{X(c.x):.1f}" y="{Y(c.y):.1f}" font-size="9">{i}:{p.area:.1f}</text>')
for t,p in core_polys:
    svg.append(f'<polygon points="{pts(p)}" fill="#444"/>')
# walls
for w in out['walls']:
    pp=[to_local(q) for q in w['path']]
    d=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in pp)
    th=w['thickness']
    svg.append(f'<polyline points="{d}" fill="none" stroke="{"red" if th==0 else "black"}" stroke-width="{max(th*SC,1):.1f}"/>')
for lab in out['labels']:
    x,y=to_local(lab['at'])
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2" fill="blue"/>')
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(svg))
print('wrote plan.svg', W,H)
