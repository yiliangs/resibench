import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import *
from check import wall_poly, build_free

lay = json.load(open('/home/agent/work/layout.json'))
rooms, assigned, tot, probs, unlab = build_free(lay)[0], None, None, None, None
rooms = build_free(lay)[0]
lab = {}
for lb in lay['labels']:
    pt = Point(lb['at'])
    for i, r in enumerate(rooms):
        if r.contains(pt):
            lab[i] = lb

S = 26.0
Wd = int(63.2*S)+40
Ht = int(13.6*S)+40
def T(p):
    u, v = L(p)
    return (20+v*S, 20+(13.4-u)*S)

COL = {'living':'#ffe9a8','bedroom':'#cfe4ff','kitchen':'#ffd6c2','bathroom':'#c9f0e4',
       'corridor':'#e8e8e8','storeroom':'#ddd0f0','balcony':'#d8f0c0','dining':'#fff0d0'}
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Ht}" viewBox="0 0 {Wd} {Ht}">',
       f'<rect width="{Wd}" height="{Ht}" fill="white"/>']
def poly(g, fill, stroke='none', sw=0.5, op=1.0):
    pts = ' '.join('%.1f,%.1f' % T(p) for p in g.exterior.coords)
    out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" fill-opacity="{op}"/>')
    for h in g.interiors:
        pts = ' '.join('%.1f,%.1f' % T(p) for p in h.coords)
        out.append(f'<polygon points="{pts}" fill="white" stroke="{stroke}" stroke-width="{sw}"/>')

poly(OUT, '#f7f7f7', '#333', 1.0)
band = OUT.difference(OUT.buffer(-lay['facade'], join_style=2))
for g in (band.geoms if hasattr(band,'geoms') else [band]):
    poly(g, '#444')
for i, r in enumerate(rooms):
    lb = lab.get(i)
    poly(r, COL.get(lb['type'], '#ffbbbb') if lb else '#ff9999', '#999', 0.4)
for co in CORES:
    poly(co, '#8a8a8a', '#333', 0.6)
for w in lay['walls']:
    if w['thickness'] <= 0:
        pts = ' '.join('%.1f,%.1f' % T(p) for p in w['path'])
        out.append(f'<polyline points="{pts}" fill="none" stroke="#bbb" stroke-width="1" stroke-dasharray="4,3"/>')
    else:
        p = wall_poly(w['path'], w['thickness'])
        for g in (p.geoms if hasattr(p,'geoms') else [p]):
            poly(g, '#222')
for d in lay['doors']:
    pt = Point(d['at'])
    on = None
    for w in lay['walls']:
        ln = LineString(w['path'])
        if ln.distance(pt) < 0.03:
            on = w; break
    if on is None: continue
    ln = LineString(on['path']); pr = ln.project(pt)
    p0 = ln.interpolate(max(0,pr-0.02)); p1 = ln.interpolate(min(ln.length,pr+0.02))
    dx,dy = p1.x-p0.x, p1.y-p0.y
    n = math.hypot(dx,dy); dx,dy = dx/n, dy/n
    t = on['thickness']+0.02; hw=d['width']/2
    cx,cy = d['at']
    rect = Polygon([(cx-dx*hw-dy*t/2, cy-dy*hw+dx*t/2),(cx+dx*hw-dy*t/2, cy+dy*hw+dx*t/2),
                    (cx+dx*hw+dy*t/2, cy+dy*hw-dx*t/2),(cx-dx*hw+dy*t/2, cy-dy*hw-dx*t/2)])
    poly(rect, '#ffffff', '#c00', 0.6)
for i, r in enumerate(rooms):
    lb = lab.get(i)
    if not lb: continue
    c = r.representative_point()
    x,y = T(c.coords[0])
    txt = lb['type'][:4] + (' ' + str(lb['unit']) if 'unit' in lb else '')
    out.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="11" font-family="sans-serif" text-anchor="middle" fill="#222">{txt}</text>')
    out.append(f'<text x="{x:.0f}" y="{y+11:.0f}" font-size="9" font-family="sans-serif" text-anchor="middle" fill="#666">{r.area:.1f}</text>')
out.append('</svg>')
open('/home/agent/work/plan.svg','w').write('\n'.join(out))
print('svg written', Wd, Ht)
