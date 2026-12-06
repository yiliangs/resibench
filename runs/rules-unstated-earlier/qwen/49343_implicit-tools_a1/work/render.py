import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
src = open('/home/agent/work/build.py').read().split('# ---- measure ----')[0]
ns = {}; exec(src, ns)
outline=ns['outline']; inner=ns['inner']; core_union=ns['core_union']; cores=ns['cores']
out=json.load(open('/home/agent/work/layout.json'))
def band(p,t): return LineString(p).buffer(t/2,cap_style=2,join_style=2,mitre_limit=10)
wu=unary_union([band(w['path'],w['thickness']) for w in out['walls'] if w['thickness']>0])
free=inner.difference(wu).difference(core_union)
parts=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for w in out['walls']:
    if w['thickness']==0:
        zl=LineString(w['path']); np=[]
        for g in parts:
            if g.intersects(zl):
                try: np.extend([x for x in split(g,zl).geoms if x.geom_type=='Polygon'])
                except: np.append(g)
            else: np.append(g)
        parts=np
def sof(pt):
    for i,sp in enumerate(parts):
        if sp.contains(Point(pt)): return i
    return None
sp_label={}
for L in out['labels']:
    i=sof(L['at'])
    if i is not None: sp_label[i]=L
colors={0:'#cfe8ff',1:'#d8f5d0',2:'#ffe9c7',3:'#f3d9ff',None:'#eeeeee'}
S=22
minx,miny,maxx,maxy=outline.bounds
W=(maxx-minx)*S+40; H=(maxy-miny)*S+40
def X(x): return (x-minx)*S+20
def Y(y): return H-((y-miny)*S+20)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}">']
svg.append(f'<rect width="{W}" height="{H}" fill="white"/>')
# spaces
for i,sp in enumerate(parts):
    L=sp_label.get(i)
    u=L.get('unit') if L else None
    fill=colors.get(u,'#fdd') if L else '#fdd'
    if L and L['type']=='balcony': fill='#fff7b0'
    for poly in (sp.geoms if sp.geom_type=='MultiPolygon' else [sp]):
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in poly.exterior.coords)
        svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="#999" stroke-width="0.5"/>')
# cores
for c in cores:
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in c.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="#888" stroke="#333"/>')
# walls
for w in out['walls']:
    if w['thickness']>0:
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in w['path'])
        svg.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{w["thickness"]*S:.1f}"/>')
    else:
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in w['path'])
        svg.append(f'<polyline points="{pts}" fill="none" stroke="#0a0" stroke-width="1.5" stroke-dasharray="4,3"/>')
# facade
pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in outline.exterior.coords)
svg.append(f'<polygon points="{pts}" fill="none" stroke="#000" stroke-width="{0.3*S:.1f}"/>')
# doors
for D in out['doors']:
    x,y=D['at']; col='#d00' if D['kind']=='entrance' else '#06c'
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.5" fill="{col}"/>')
# labels
for i,sp in enumerate(parts):
    L=sp_label.get(i)
    if L:
        c=sp.centroid; t=L['type'][:3]+(str(L.get('unit')) if L.get('unit') is not None else 'P')
        svg.append(f'<text x="{X(c.x):.1f}" y="{Y(c.y):.1f}" font-size="11" text-anchor="middle" fill="#000">{t}</text>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('svg written')
