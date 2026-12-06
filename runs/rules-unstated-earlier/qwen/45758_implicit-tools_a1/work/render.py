import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
from local import data

F = 0.30
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
lay = json.load(open('/home/agent/work/layout.json'))
facade_band = outline.difference(outline.buffer(-F))
bands = [facade_band, unary_union(cores)]
zero = []
for w in lay['walls']:
    if w['thickness'] > 0:
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2))
    else:
        zero.append((LineString(w['path']), w['path']))
solid = unary_union(bands)
free = outline.difference(solid)
parts = list(free.geoms) if free.geom_type == 'MultiPolygon' else [free]
for ln, _ in zero:
    nxt = []
    for p in parts:
        if p.intersects(ln):
            try: nxt.extend([g for g in split(p, ln).geoms if g.area > 1e-6])
            except Exception: nxt.append(p)
        else: nxt.append(p)
    parts = nxt
rooms = [p for p in parts if p.area >= 0.05]

def room_at(pt):
    for i, r in enumerate(rooms):
        if r.contains(Point(pt)): return i
    return None

# debug dining
for l in lay['labels']:
    if l['type'] == 'dining' and l.get('unit') == 1:
        i = room_at(l['at']); r = rooms[i]
        print('unit1 dining bounds', np.round(r.bounds, 3), 'facade', round(r.boundary.intersection(facade_band).length, 3))

colors = {0: '#cfe8cf', 1: '#cfe0f5', 2: '#f5e0cf', None: '#eeeeee'}
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 28 28" width="800" height="800">']
svg.append('<g transform="scale(1,-1) translate(0,-27)">')
def poly_pts(p):
    return ' '.join(f'{x:.3f},{y:.3f}' for x, y in p.exterior.coords)
svg.append(f'<polygon points="{poly_pts(outline)}" fill="#fff" stroke="#333" stroke-width="0.06"/>')
for i, r in enumerate(rooms):
    lab = None
    for l in lay['labels']:
        if r.contains(Point(l['at'])): lab = l; break
    u = lab.get('unit') if lab else None
    fill = colors.get(u, '#fff')
    if lab and lab['type'] == 'balcony': fill = '#e8f0d8'
    svg.append(f'<polygon points="{poly_pts(r)}" fill="{fill}" stroke="#999" stroke-width="0.02"/>')
for c in cores:
    svg.append(f'<polygon points="{poly_pts(c)}" fill="#bbb" stroke="#555" stroke-width="0.04"/>')
for w in lay['walls']:
    if w['thickness'] > 0:
        pts = ' '.join(f'{x:.3f},{y:.3f}' for x, y in w['path'])
        svg.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{w["thickness"]}"/>')
for d in lay['doors']:
    svg.append(f'<circle cx="{d["at"][0]}" cy="{d["at"][1]}" r="0.12" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
for l in lay['labels']:
    t = l['type'][:3] + (str(l['unit']) if 'unit' in l else '')
    svg.append(f'<text x="{l["at"][0]}" y="{l["at"][1]}" font-size="0.45" text-anchor="middle" transform="scale(1,-1) translate(0,{-2*l["at"][1]})">{t}</text>')
svg.append('</g></svg>')
open('/home/agent/work/plan.svg', 'w').write('\n'.join(svg))
print('wrote plan.svg')
