import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
OUT = Polygon(D['outline']); CORES = [Polygon(c['polygon']) for c in D['cores']]
inner = OUT.buffer(-L['facade'], join_style=2)
wb = unary_union([LineString(w['path']).buffer(max(w['thickness'],0.001)/2, cap_style=2, join_style=2) for w in L['walls']])
free = inner.difference(wb).difference(unary_union(CORES))
polys = sorted([p for p in (free.geoms if hasattr(free,'geoms') else [free]) if p.area>0.02], key=lambda p:-p.area)
S = 26.0
def T(p): return (p[0]*S+20, 640-p[1]*S)
def path(g):
    out=[]
    for ring in [g.exterior]+list(g.interiors):
        pts=[T(c) for c in ring.coords]
        out.append('M '+' L '.join('%.1f,%.1f'%q for q in pts)+' Z')
    return ' '.join(out)
COL={'living':'#ffe9b0','bedroom':'#cfe4ff','kitchen':'#ffd6d6','bathroom':'#d6f0e8','corridor':'#eeeeee','storeroom':'#e6dcf0','balcony':'#e8f5d0'}
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="660"><rect width="1000" height="660" fill="white"/>']
s.append('<path d="%s" fill="#f7f7f7" stroke="#333" stroke-width="1"/>'%path(OUT))
s.append('<path d="%s" fill="#9a9a9a"/>'%path(OUT.difference(inner)))
for p in polys:
    lab=[l for l in L['labels'] if p.contains(Point(l['at']))]
    t=lab[0]['type'] if lab else 'living'
    s.append('<path d="%s" fill="%s" stroke="#666" stroke-width="0.6"/>'%(path(p),COL.get(t,'#fff')))
s.append('<path d="%s" fill="#444"/>'%path(wb))
for c in CORES:
    s.append('<path d="%s" fill="#b03a2e"/>'%path(c))
for dr in L['doors']:
    x,y=T(dr['at']); s.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#1f7a1f"/>'%(x,y))
for i,p in enumerate(polys):
    lab=[l for l in L['labels'] if p.contains(Point(l['at']))]
    c=T(p.representative_point().coords[0])
    txt=(lab[0]['type'][:4]+(' u%d'%lab[0]['unit'] if 'unit' in lab[0] else ' pub')) if lab else '??'
    s.append('<text x="%.1f" y="%.1f" font-size="11" font-family="sans-serif" text-anchor="middle">%s</text>'%(c[0],c[1],txt))
    s.append('<text x="%.1f" y="%.1f" font-size="10" font-family="sans-serif" text-anchor="middle" fill="#555">%.1f</text>'%(c[0],c[1]+11,p.area))
s.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(s))
print('ok')
