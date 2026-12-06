import json
from common import to_xy, to_ab, simulate, OUTLINE, CORES
import gen, doors

walls_ab = [([a, b], t) for a, b, t in gen.WALLS]
_, comps0, _ = simulate(walls_ab, [], doors.doors)
LABELS = gen.build_labels(comps0)
res, comps, bar = simulate(walls_ab, LABELS, doors.doors)

# map component -> unit via labels
from shapely.geometry import Point
comp_unit = {}
for (at, typ, u), (t2, u2, area, c) in zip(LABELS, res):
    if c is not None:
        comp_unit[id(c)] = u

colors = {0:'#f4a',1:'#4af',2:'#fa4',3:'#a4f',4:'#4fa',5:'#ff4',6:'#f84',7:'#8f4',8:'#4ff',None:'#ccc'}
S = 14
def tx(p): return (p[0]*S, 420 - p[1]*S)

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="620">']
svg.append('<rect width="820" height="620" fill="white"/>')
# outline
ox = [tx(p) for p in OUTLINE.exterior.coords]
svg.append('<polygon points="%s" fill="none" stroke="black" stroke-width="2"/>' % ' '.join(f'{x:.1f},{y:.1f}' for x,y in ox))
# rooms
for c in comps:
    u = comp_unit.get(id(c), None)
    col = colors.get(u, '#eee')
    pts = [tx(p) for p in c.exterior.coords]
    svg.append('<polygon points="%s" fill="%s" fill-opacity="0.5" stroke="none"/>' % (' '.join(f'{x:.1f},{y:.1f}' for x,y in pts), col))
# walls
for a,b,t in gen.WALLS:
    if t<=0: continue
    x1,y1 = tx(to_xy(a)); x2,y2 = tx(to_xy(b))
    svg.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="black" stroke-width="%.1f"/>' % (x1,y1,x2,y2,max(1,t*S)))
# cores
for c in CORES:
    pts=[tx(p) for p in c.exterior.coords]
    svg.append('<polygon points="%s" fill="#999" stroke="black"/>' % ' '.join(f'{x:.1f},{y:.1f}' for x,y in pts))
# doors
for at,w,k in doors.doors:
    x,y = tx(to_xy(at))
    svg.append('<circle cx="%.1f" cy="%.1f" r="2.5" fill="%s"/>' % (x,y,'red' if k=='entrance' else 'blue'))
# labels
for (at,typ,u) in LABELS:
    x,y = tx(to_xy(at))
    svg.append('<text x="%.1f" y="%.1f" font-size="7" text-anchor="middle">%s</text>' % (x,y, (str(u) if u is not None else 'P')+typ[:2]))
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write('\n'.join(svg))
print('svg written')
