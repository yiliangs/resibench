import json, re
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
txt=open('/home/agent/work/prompt.md').read()
data=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
outline=Polygon(data['outline'])
L=json.load(open('/home/agent/work/layout.json'))
FAC=L['facade']
coreU=unary_union([Polygon(c['polygon']) for c in data['cores']])
inner=outline.buffer(-FAC,join_style=2)
free=inner.difference(coreU)
for w in L['walls']:
    if w['thickness']>0:
        free=free.difference(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
lines=[free.boundary]+[LineString(w['path']) for w in L['walls']]
faces=list(polygonize(unary_union(lines)))
comps=[f for f in faces if free.covers(f.representative_point()) and f.area>0.05]
lab={}
for l in L['labels']:
    pt=Point(l['at'])
    for i,c in enumerate(comps):
        if c.covers(pt): lab[i]=l; break
SC=16; OX=2; OY=2
def X(x): return OX+x*SC
def Y(y): return OY+(36-y)*SC
cols=['#f4a','#4af','#fa4','#4fa','#a4f','#f44','#4ff','#ff4','#aaf','#afa']
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">'%(X(48),Y(-1))]
svg.append('<rect width="100%%" height="100%%" fill="white"/>')
def ring(c): return ' '.join('%.1f,%.1f'%(X(x),Y(y)) for x,y in c.exterior.coords)
svg.append('<polygon points="%s" fill="none" stroke="black" stroke-width="1"/>'%ring(outline))
for c in (coreU.geoms if coreU.geom_type=='MultiPolygon' else [coreU]):
    svg.append('<polygon points="%s" fill="#888"/>'%ring(c))
for i,c in enumerate(comps):
    l=lab.get(i)
    col='red' if l is None else ('#cde' if l.get('unit') is None else cols[l['unit']%10])
    svg.append('<polygon points="%s" fill="%s" fill-opacity="0.55" stroke="none"/>'%(ring(c),col))
    svg.append('<text x="%.1f" y="%.1f" font-size="9" text-anchor="middle">%d</text>'%(X(c.centroid.x),Y(c.centroid.y),i))
for w in L['walls']:
    pts=' '.join('%.1f,%.1f'%(X(x),Y(y)) for x,y in w['path'])
    svg.append('<polyline points="%s" fill="none" stroke="black" stroke-width="%.1f"/>'%(pts,max(0.6,w['thickness']*SC)))
for d in L['doors']:
    svg.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="green"/>'%(X(d['at'][0]),Y(d['at'][1])))
svg.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(svg))
print('saved')
