import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import polygonize, unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
L = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(data['outline'])
def cp(p):
    return Polygon(p['exterior'], p['holes']) if isinstance(p, dict) else Polygon(p)
cores = [cp(c['polygon']) for c in data['cores']]
fac = L['facade']

# coordinate precision check
def chk(o):
    if isinstance(o, dict):
        for v in o.values(): chk(v)
    elif isinstance(o, list):
        for v in o: chk(v)
    elif isinstance(o, float):
        assert abs(o*100 - round(o*100)) < 1e-6, o
chk(L)

bands, lines = [], []
for w in L['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0:
        bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    else:
        lines.append(ls)
inner = outline.buffer(-fac, join_style=2)
solid = unary_union(bands + cores)

def faces(open_doors):
    bs = bands
    ls = lines
    if open_doors:
        ls = []
        dps = []
        for d in L['doors']:
            ax, ay = d['at']
            # direction: nearest wall segment
            best, bd = None, 1e9
            for w in L['walls']:
                if w['thickness'] <= 0: continue
                p = w['path']
                for a, b2 in zip(p[:-1], p[1:]):
                    seg = LineString([a, b2])
                    dd = seg.distance(Point(ax, ay))
                    if dd < bd:
                        bd = dd
                        dx, dy = b2[0]-a[0], b2[1]-a[1]
                        n = math.hypot(dx, dy)
                        best = (dx/n, dy/n)
            dx, dy = best
            nx, ny = -dy, dx
            w2, dep = d['width']/2, 0.3
            dps.append(Polygon([(ax-dx*w2-nx*dep, ay-dy*w2-ny*dep),
                                (ax+dx*w2-nx*dep, ay+dy*w2-ny*dep),
                                (ax+dx*w2+nx*dep, ay+dy*w2+ny*dep),
                                (ax-dx*w2+nx*dep, ay-dy*w2+ny*dep)]))
        bs = [b.difference(unary_union(dps)) for b in bands]
    edges = [inner.boundary] + [b.boundary for b in bs if not b.is_empty] + [c.boundary for c in cores] + ls
    fs = list(polygonize(unary_union(edges)))
    stair_ext = Polygon(data['cores'][2]['polygon']['exterior'])
    out = []
    for f in fs:
        if f.area < 0.05: continue
        rp = f.representative_point()
        if not inner.contains(rp) or solid.contains(rp) or stair_ext.contains(rp): continue
        out.append(f)
    return out

closed, opened = faces(False), faces(True)
def find(fs, at):
    hit = [f for f in fs if f.contains(Point(at))]
    return max(hit, key=lambda f: f.area) if hit else None

errs = []
seen = {}
nets = {}
for lab in L['labels']:
    f = find(closed, lab['at'])
    if f is None:
        errs.append(('label not in space', lab)); continue
    if id(f) in seen: errs.append(('duplicate label', lab, seen[id(f)]))
    seen[id(f)] = lab
    u = lab.get('unit')
    if u is not None and lab['type'] != 'balcony':
        nets[u] = nets.get(u, 0) + f.area
for f in closed:
    if id(f) not in seen and f.area > 0.5:
        errs.append(('unlabelled face', round(f.area, 2)))
# doors on walls + connectivity
for d in L['doors']:
    ok = any(w['thickness'] > 0 and LineString(w['path']).distance(Point(d['at'])) <= w['thickness']/2 + 0.03 for w in L['walls'])
    if not ok: errs.append(('door not on wall', d))
pub = find(opened, next(l['at'] for l in L['labels'] if l['type'] == 'corridor' and 'unit' not in l))
for lab in L['labels']:
    f = find(opened, lab['at'])
    if f is None or not f.equals(pub):
        errs.append(('not connected to public corridor', lab))
# entrance doors: one side public corridor, other side unit
for d in L['doors']:
    if d['kind'] != 'entrance': continue
    ax, ay = d['at']
    best, bd = None, 1e9
    for w in L['walls']:
        if w['thickness'] <= 0: continue
        for a, b2 in zip(w['path'][:-1], w['path'][1:]):
            dd = LineString([a, b2]).distance(Point(ax, ay))
            if dd < bd:
                bd = dd; dx, dy = b2[0]-a[0], b2[1]-a[1]; n = math.hypot(dx, dy); best = (-dy/n, dx/n)
    sides = []
    for s in (-1, 1):
        q = Point(ax + best[0]*s*0.3, ay + best[1]*s*0.3)
        hit = [f for f in closed if f.contains(q)]
        if hit:
            f = max(hit, key=lambda f: f.area)
            sides.append(next((l for l in L['labels'] if f.contains(Point(l['at']))), None))
    if len(sides) != 2 or any(s is None for s in sides):
        errs.append(('entrance sides wrong', d, sides)); continue
    units = [s.get('unit') for s in sides]
    if sorted(u is None for u in units) != [False, True]:
        errs.append(('entrance sides wrong', d, sides))
# room convention counts
for u, prog in [(p['unit_index'], p) for p in data['programme']]:
    rooms = sum(1 for l in L['labels'] if l.get('unit') == u and l['type'] in ('living', 'bedroom'))
    kits = sum(1 for l in L['labels'] if l.get('unit') == u and l['type'] == 'kitchen')
    expect = prog['rooms']
    got = rooms + 0.5*kits
    if abs(got - expect) > 1e-9: errs.append(('room count', u, got, expect))
    tgt = prog['net_area']
    if abs(nets.get(u, 0) - tgt)/tgt > 0.05: errs.append(('net area >5%', u, nets.get(u), tgt))

print('nets:', {k: round(v, 2) for k, v in sorted(nets.items())})
print('targets:', {p['unit_index']: p['net_area'] for p in data['programme']})
print('errors:', errs if errs else 'NONE')
print('unused floor:', round(sum(f.area for f in closed if id(f) not in seen), 2))

# SVG render
import html
cols = {0: '#f4a261', 1: '#2a9d8f', 2: '#e9c46a'}
sc = 22
def X(p): return (p[0]*sc, 700 - p[1]*sc)
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="800" height="700" viewBox="0 0 800 700"><rect width="800" height="700" fill="white"/>']
pts = ' '.join(f'{x*sc:.1f},{700-y*sc:.1f}' for x, y in data['outline'])
svg.append(f'<polygon points="{pts}" fill="#ddd" stroke="black"/>')
for f in closed:
    lab = seen.get(id(f))
    fill = '#fff'
    if lab:
        fill = '#bbb' if lab['type'] == 'corridor' and 'unit' not in lab else cols.get(lab.get('unit'), '#ccf')
        if lab['type'] == 'balcony': fill = '#9cf'
    pp = ' '.join(f'{x*sc:.1f},{700-y*sc:.1f}' for x, y in f.exterior.coords)
    svg.append(f'<polygon points="{pp}" fill="{fill}" stroke="#666" stroke-width="0.5"/>')
for c in cores:
    pp = ' '.join(f'{x*sc:.1f},{700-y*sc:.1f}' for x, y in c.exterior.coords)
    svg.append(f'<polygon points="{pp}" fill="#555"/>')
for w in L['walls']:
    if w['thickness'] <= 0: continue
    pp = ' '.join(f'{x*sc:.1f},{700-y*sc:.1f}' for x, y in w['path'])
    svg.append(f'<polyline points="{pp}" fill="none" stroke="black" stroke-width="{w["thickness"]*sc}"/>')
for d in L['doors']:
    x, y = X(d['at'])
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
for lab in L['labels']:
    x, y = X(lab['at'])
    t = lab['type'][:4] + (str(lab['unit']) if 'unit' in lab else '')
    svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="11" text-anchor="middle">{t}</text>')
svg.append('</svg>')
open('/home/agent/work/render.svg', 'w').write(''.join(svg))
print('rendered render.svg')
