import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

def rot(pt, ang, origin=(0,0)):
    return affinity.rotate(Point(pt), ang, origin=origin).coords[0]

def render(walls=None, labels=None, doors=None, fname='/home/agent/work/view.svg', ang=0.0, extra=None):
    # ang: rotate whole scene by ang degrees about origin for viewing
    W = 1000
    pts = list(OUT.exterior.coords)
    if ang:
        pts = [rot(p, ang) for p in pts]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    sc = W / max(maxx-minx, maxy-miny)
    H = int((maxy-miny)*sc)+40
    def T(p):
        if ang: p = rot(p, ang)
        return ((p[0]-minx)*sc+20, H-((p[1]-miny)*sc+20))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W+40}" height="{H}">',
         f'<rect width="{W+40}" height="{H}" fill="white"/>']
    op = ' '.join(f'{T(p)[0]:.1f},{T(p)[1]:.1f}' for p in OUT.exterior.coords)
    s.append(f'<polygon points="{op}" fill="#eee" stroke="black" stroke-width="2"/>')
    for c in CORES:
        cp = ' '.join(f'{T(p)[0]:.1f},{T(p)[1]:.1f}' for p in c.exterior.coords)
        s.append(f'<polygon points="{cp}" fill="#999" stroke="#555"/>')
    if walls:
        for w in walls:
            pp = [T(p) for p in w['path']]
            d = ' '.join(f'{x:.1f},{y:.1f}' for x,y in pp)
            th = max(w['thickness']*sc, 1)
            col = 'red' if w['thickness']==0 else '#333'
            s.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="{th:.1f}"/>')
    if doors:
        for dr in doors:
            x,y = T(dr['at'])
            s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="lime" stroke="green"/>')
    if labels:
        for l in labels:
            x,y = T(l['at'])
            t = l['type'][:4] + (str(l['unit']) if 'unit' in l else '')
            s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="13" fill="blue" text-anchor="middle">{t}</text>')
    if extra:
        s.append(extra(T, sc))
    # grid in rotated frame every 1m
    s.append('</svg>')
    open(fname,'w').write('\n'.join(s))

if __name__ == '__main__':
    print('area', OUT.area)
    for i,c in enumerate(CORES):
        print(i, DATA['cores'][i]['type'], round(c.area,2), c.bounds)
    # long edges
    cs = list(OUT.exterior.coords)
    edges = []
    for a,b in zip(cs, cs[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1])
        if L > 2:
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
            edges.append((round(L,2), round(ang,2), a, b))
    for e in sorted(edges, reverse=True): print(e)
    render()
