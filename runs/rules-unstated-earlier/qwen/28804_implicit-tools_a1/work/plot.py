import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import polygonize, unary_union
data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline']); core=Polygon(data['cores'][0]['polygon'])
FAC=lay['facade']; inner=outline.buffer(-FAC,join_style=2)
wl=[LineString(w['path']) for w in lay['walls']]
faces=list(polygonize(unary_union([inner.boundary,core.boundary]+wl)))
def face_of(p):
    for f in faces:
        if f.covers(Point(p)): return f
S=40; W=24*S; H=17*S
def X(x): return x*S+10
def Y(y): return H-(y*S+10)
def pts(ring): return ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in ring)
cols={'living':'#ffe8a3','kitchen':'#ffd0d0','bedroom':'#d0e8ff','bathroom':'#d8f0d8',
      'corridor':'#eeeeee','dining':'#ffe0b0','storeroom':'#e0d0f0','balcony':'#c8f0f0'}
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">']
s.append(f'<polygon points="{pts(outline.exterior.coords)}" fill="white" stroke="black" stroke-width="3"/>')
for lab in lay['labels']:
    f=face_of(lab['at'])
    if f is None: continue
    c=cols.get(lab['type'],'white')
    if lab.get('unit') is None: c='#bbbbbb'
    s.append(f'<polygon points="{pts(f.exterior.coords)}" fill="{c}" stroke="none"/>')
s.append(f'<polygon points="{pts(core.exterior.coords)}" fill="#999" stroke="black"/>')
for w in lay['walls']:
    pp=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in w['path'])
    s.append(f'<polyline points="{pp}" fill="none" stroke="black" stroke-width="{max(1,w["thickness"]*S):.1f}"/>')
for lab in lay['labels']:
    x,y=lab['at']
    s.append(f'<text x="{X(x):.1f}" y="{Y(y):.1f}" font-size="11" text-anchor="middle">{lab["type"]} u{lab.get("unit","-")}</text>')
for d in lay['doors']:
    x,y=d['at']; s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4" fill="red"/>')
s.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(s))
print('saved')
