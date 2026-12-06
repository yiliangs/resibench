import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(D['outline'])
cores=[Polygon(c['polygon']) for c in D['cores']]
core_union=unary_union(cores)
FAC=L['facade']
def band(w):
    t=w['thickness']
    if t<=0: return LineString(w['path']).buffer(0.0005,cap_style=3)
    return LineString(w['path']).buffer(t/2.0,cap_style=2,join_style=2)
facade_band=outline.difference(outline.buffer(-FAC))
wu=unary_union([band(w) for w in L['walls']])
free=outline.difference(facade_band).difference(core_union).difference(wu)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
colors={'living':'#ffe8a3','kitchen':'#ffd0a0','bedroom':'#cfe3ff','bathroom':'#c9f0e0',
        'corridor':'#e8e8e8','storeroom':'#e0d0f0','dining':'#fff0c0','balcony':'#d8f0d0'}
def lab(c):
    for lb in L['labels']:
        if c.buffer(0.03).contains(Point(lb['at'])): return lb
    return None
# bounds
minx,miny,maxx,maxy=outline.bounds
S=22
W=int((maxx-minx)*S)+40; H=int((maxy-miny)*S)+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)
def pts(coords): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in coords)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:#fff">']
svg.append(f'<polygon points="{pts(outline.exterior.coords)}" fill="#f5f5f5" stroke="#333" stroke-width="2"/>')
# facade band
for g in (facade_band.geoms if facade_band.geom_type=='MultiPolygon' else [facade_band]):
    svg.append(f'<polygon points="{pts(g.exterior.coords)}" fill="#bbbbbb" fill-rule="evenodd"/>')
# rooms
for c in comps:
    lb=lab(c)
    col=colors.get(lb['type'],'#ffffff') if lb else '#ffcccc'
    svg.append(f'<polygon points="{pts(c.exterior.coords)}" fill="{col}" stroke="#999" stroke-width="0.5"/>')
    cx,cy=c.centroid.coords[0]
    txt=(lb['type'][:4]+(' u'+str(lb['unit']) if lb and lb.get('unit') is not None else ' pub')) if lb else '??'
    svg.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="9" text-anchor="middle" fill="#222">{txt}</text>')
# cores
for c in cores:
    svg.append(f'<polygon points="{pts(c.exterior.coords)}" fill="#555" stroke="#000"/>')
# walls
for w in L['walls']:
    b=band(w)
    for g in (b.geoms if b.geom_type=='MultiPolygon' else [b]):
        svg.append(f'<polygon points="{pts(g.exterior.coords)}" fill="#222"/>')
# doors
for dr in L['doors']:
    x,y=dr['at']; col='#00aa00' if dr['kind']=='entrance' else '#0066ff'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.5" fill="{col}"/>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('wrote layout.svg', W, H)
