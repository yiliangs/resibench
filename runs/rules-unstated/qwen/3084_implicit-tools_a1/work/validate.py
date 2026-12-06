import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, mapping
from shapely.ops import unary_union
from collections import defaultdict

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline'])
cores=[Polygon(c['polygon']) for c in data['cores']]
FAC=lay['facade']
assert FAC<=0.45
for w in lay['walls']: assert w['thickness']<=0.45
def band(p,t):
    ls=LineString(p)
    return ls.buffer(0.0001) if t==0 else ls.buffer(t/2,cap_style=2,join_style=2)
facband=outline.difference(outline.buffer(-FAC))
wallband=unary_union([band(w['path'],w['thickness']) for w in lay['walls']])
solid=unary_union([facband,wallband,unary_union(cores)])
free=outline.difference(solid)
cells=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
ua=defaultdict(float);unused=0;rc=defaultdict(list)
for c in cells:
    lab=None
    for l in lay['labels']:
        if c.contains(Point(l['at'])): lab=(l['type'],l.get('unit'));break
    if lab is None: unused+=c.area
    else:
        rc[lab[1]].append((lab[0],round(c.area,2)))
        if lab[1] is not None: ua[lab[1]]+=c.area
print('WORLD CHECK cells',len(cells))
print('net',{k:round(ua[k],2) for k in range(6)})
print('coverage %.4f'%(1-unused/outline.area),'unused %.2f'%unused)
# door on wall check
for d in lay['doors']:
    p=Point(d['at'])
    dw=min(LineString(w['path']).distance(p) for w in lay['walls'] if w['thickness']>0)
    assert dw<0.02, (d,dw)
print('all doors on walls OK; doors',len(lay['doors']),'walls',len(lay['walls']),'labels',len(lay['labels']))
# coordinate decimals
import re
s=open('/home/agent/work/layout.json').read()
bad=[m for m in re.findall(r'-?\d+\.\d+',s) if len(m.split('.')[1])>2]
print('coords with >2 decimals:',len(bad))
# SVG render
def svg_poly(g,fill,stroke='none',sw=0):
    pts=' '.join('%.3f,%.3f'%(x,y) for x,y in g.exterior.coords)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 33 25" width="1300">']
parts.append('<rect x="-1" y="-1" width="33" height="25" fill="white"/>')
parts.append(svg_poly(outline,'#eeeeee'))
col={'living':'#cfe8cf','kitchen':'#ffe9b3','bedroom':'#cfe0f5','bathroom':'#e6d3f0','corridor':'#f5f5dc','storeroom':'#e0e0e0',None:'#dddddd'}
for c in cells:
    lab=None
    for l in lay['labels']:
        if c.contains(Point(l['at'])): lab=(l['type'],l.get('unit'));break
    f=col.get(lab[0] if lab else None,'#ffcccc')
    parts.append(svg_poly(c,f,'#999',0.02))
for core in cores: parts.append(svg_poly(core,'#888888'))
for w in lay['walls']:
    if w['thickness']>0:
        parts.append(svg_poly(band(w['path'],w['thickness']),'#333333'))
parts.append(svg_poly(facband,'#444444'))
for d in lay['doors']:
    parts.append(f'<circle cx="{d["at"][0]}" cy="{d["at"][1]}" r="0.12" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
for l in lay['labels']:
    parts.append(f'<text x="{l["at"][0]}" y="{l["at"][1]}" font-size="0.35" text-anchor="middle">{l["type"][:4]}{l.get("unit","")}</text>')
parts.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(parts))
print('svg written')
