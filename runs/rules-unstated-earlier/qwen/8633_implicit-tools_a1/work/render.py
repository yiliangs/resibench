import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D=json.load(open('/home/agent/work/input.json')); L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(D['outline']); CORES=[Polygon(c['polygon']) for c in D['cores']]
p0=np.array([0.,10.67]);p1=np.array([58.49,0.]);ANG=math.atan2(*(p1-p0)[::-1])
c,s=math.cos(-ANG),math.sin(-ANG);R=np.array([[c,-s],[s,c]])
rot=lambda p:tuple(R@np.array(p))
def rp(p): return rot(p)
fac=L['facade']; interior=OUT.buffer(-fac,join_style=2)
def wp(w): return LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
WU=unary_union([wp(w) for w in L['walls']])
free=interior.difference(WU).difference(unary_union(CORES))
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>1e-6]
lab_of={}
for l in L['labels']:
    p=Point(l['at'])
    for i,r in enumerate(regs):
        if r.contains(p): lab_of[i]=l;break
COL={'living':'#fde9c8','bedroom':'#dce9f7','kitchen':'#e7f3d8','bathroom':'#d8eef2','corridor':'#efe6f5','storeroom':'#ececec','balcony':'#dff0e0'}
# transform all to rotated for drawing
def T(g):
    from shapely.ops import transform
    return transform(lambda x,y,z=None: rot((x,y)), g)
S=14; OX=40; OY=40
def px(p):
    u,v=rot(p); return (OX+u*S, OY+(24.0-v)*S)
W=int(OX*2+60*S); H=int(OY*2+26*S)
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="white"/>']
def poly(g,fill,stroke='#333',sw=1,op=1.0):
    pts=' '.join('%.1f,%.1f'%px(p) for p in g.exterior.coords)
    svg.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
poly(T(OUT),'#ffffff','#000',2)
poly(T(interior),'#fafafa','#999',1)
for i,r in enumerate(regs):
    l=lab_of.get(i); fill=COL.get(l['type'],'#ffdddd') if l else '#ffcccc'
    poly(T(r),fill,'#444',0.8)
for co in CORES: poly(T(co),'#b8b8b8','#555',1)
for w in L['walls']:
    ls=LineString(w['path']); b=ls.buffer(w['thickness']/2,cap_style=2,join_style=2)
    poly(T(b),'#404040','#404040',0.5)
for d in L['doors']:
    u,v=rot(d['at']); x,y=px(d['at'])
    col='#c0392b' if d['kind']=='entrance' else '#2980b9'
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{col}"/>')
for i,l in lab_of.items():
    x,y=px(l['at']); un=l.get('unit','')
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="9" text-anchor="middle" font-family="sans-serif">{l["type"][:4]}{un}</text>')
svg.append('</svg>')
open('/home/agent/work/floor.svg','w').write('\n'.join(svg))
print('wrote floor.svg', W, H)
