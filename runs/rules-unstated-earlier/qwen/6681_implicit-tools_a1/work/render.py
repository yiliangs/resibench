import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

inp=json.load(open('/home/agent/work/input.json')); lay=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(inp['outline']); CORES=[Polygon(c['polygon']) for c in inp['cores']]
F=lay['facade']; INNER=OUT.buffer(-F,join_style=2); BAND=OUT.difference(INNER)
bands=[];zero=[]
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
free=INNER.difference(unary_union(bands+CORES))
faces=[p for p in polygonize(unary_union([free.boundary]+zero)) if free.contains(p.representative_point())]
lab={}
for l in lay['labels']:
    for i,f in enumerate(faces):
        if f.contains(Point(l['at'])): lab[i]=(l['type'],l.get('unit'))
col={'living':'#f6d5a7','kitchen':'#f9e79f','dining':'#fbe3c0','bedroom':'#cfe3f7','bathroom':'#cdeae4','corridor':'#ececec','storeroom':'#ddd3e8'}
S=45.0; W=19*S; H=19*S
def tr(c): return (c[0]*S, H-c[1]*S)
def path(p):
    out=[]
    rings=[p.exterior]+list(p.interiors)
    for r in rings:
        pts=[tr(c) for c in r.coords]
        out.append('M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+' Z')
    return ' '.join(out)
def emit(p,fill,op=1.0):
    if p.geom_type=='MultiPolygon':
        for g in p.geoms: emit(g,fill,op)
    elif p.geom_type=='Polygon' and not p.is_empty:
        s.append(f'<path d="{path(p)}" fill="{fill}" fill-opacity="{op}" fill-rule="evenodd"/>')
s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>']
for k in range(0,19):
    s.append(f'<line x1="{k*S}" y1="0" x2="{k*S}" y2="{H}" stroke="#eee"/><line x1="0" y1="{H-k*S}" x2="{W}" y2="{H-k*S}" stroke="#eee"/>')
emit(BAND,'#444')
for c in CORES: emit(c,'#222')
for b in bands: emit(b,'#888')
for i,f in enumerate(faces):
    t,u=lab.get(i,('unused',None))
    emit(f,col.get(t,'#ffcccc'))
    c=f.representative_point(); x,y=tr((c.x,c.y))
    s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="11" text-anchor="middle" font-family="sans-serif">{t}{"" if u is None else " u"+str(u)}</text>')
    s.append(f'<text x="{x:.1f}" y="{y+13:.1f}" font-size="11" text-anchor="middle" font-family="sans-serif">{f.area:.1f}</text>')
for ls in zero:
    pts=[tr(c) for c in ls.coords]
    s.append('<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="#aaa" stroke-dasharray="4,3"/>')
for d in lay['doors']:
    x,y=tr(d['at'])
    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="red"/>')
s.append('<path d="'+path(OUT)+'" fill="none" stroke="black" stroke-width="1.5"/>')
s.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(s))
print('ok')
