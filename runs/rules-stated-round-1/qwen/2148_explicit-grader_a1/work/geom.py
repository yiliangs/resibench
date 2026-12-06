import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
TH = math.radians(50.0)
C, S = math.cos(TH), math.sin(TH)

def rot(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def unrot(p):
    x, y = p
    return (round(x*C + y*S, 2), round(-x*S + y*C, 2))

OUTLINE = Polygon([rot(p) for p in DATA['outline']])
CORES = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        g = Polygon([rot(p) for p in poly['exterior']], [[rot(p) for p in h] for h in poly.get('holes',[])])
    else:
        g = Polygon([rot(p) for p in poly])
    CORES.append((c['type'], g))
CORE_UNION = unary_union([g for _, g in CORES])
PROG = {p['unit_index']: p for p in DATA['programme']}

def wall_region(walls):
    regs = []
    for w in walls:
        t = w['thickness']
        path = w['path']
        if t <= 0:
            continue
        ls = LineString(path)
        regs.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    return unary_union(regs) if regs else Polygon()

def compute_rooms(facade, walls, labels):
    interior = OUTLINE.buffer(-facade, join_style=2)
    interior = interior.difference(CORE_UNION)
    wr = wall_region(walls)
    free = interior.difference(wr)
    polys = list(free.geoms) if isinstance(free, (MultiPolygon,)) else [free]
    polys = [p for p in polys if p.area > 0.05]
    rooms = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = None
        for p in polys:
            if p.covers(pt):
                hit = p; break
        rooms.append({'label': lab, 'poly': hit, 'area': hit.area if hit else 0})
    return rooms, free, wr, interior

def unit_net(rooms):
    net = {}
    for r in rooms:
        u = r['label'].get('unit')
        if u is None: continue
        if r['label']['type'] == 'balcony': continue
        net[u] = net.get(u, 0) + r['area']
    return net

def render_svg(rooms, walls, doors, fname, facade):
    # design frame; flip y for svg
    minx, miny, maxx, maxy = OUTLINE.bounds
    pad = 1.0
    W = (maxx-minx+2*pad); H = (maxy-miny+2*pad)
    sc = 22
    def X(x): return (x-minx+pad)*sc
    def Y(y): return (maxy-y+pad)*sc
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*sc:.0f}" height="{H*sc:.0f}">']
    parts.append(f'<rect width="100%" height="100%" fill="white"/>')
    # outline
    op = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in OUTLINE.exterior.coords)
    parts.append(f'<polygon points="{op}" fill="#f4f4f4" stroke="black" stroke-width="2"/>')
    # cores
    for t,g in CORES:
        col = {'staircase':'#c9d6ff','elevator':'#ffe0b2','shaft':'#d0d0d0'}[t]
        gp = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in g.exterior.coords)
        parts.append(f'<polygon points="{gp}" fill="{col}" stroke="#555" stroke-width="1"/>')
    # rooms
    cols = {'living':'#fff3b0','kitchen':'#ffd6a5','bedroom':'#caffbf','bathroom':'#a0e7e5','corridor':'#e0e0e0','storeroom':'#d4a5a5','dining':'#fdffb6','balcony':'#bde0fe'}
    for r in rooms:
        if r['poly'] is None: continue
        u = r['label'].get('unit')
        col = cols.get(r['label']['type'],'#eee')
        gp = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in r['poly'].exterior.coords)
        parts.append(f'<polygon points="{gp}" fill="{col}" fill-opacity="0.7" stroke="#333" stroke-width="0.8"/>')
        cx, cy = r['poly'].centroid.x, r['poly'].centroid.y
        parts.append(f'<text x="{X(cx):.1f}" y="{Y(cy):.1f}" font-size="9" text-anchor="middle">{r["label"]["type"][:4]}{u if u is not None else ""}</text>')
        parts.append(f'<text x="{X(cx):.1f}" y="{Y(cy)+10:.1f}" font-size="8" text-anchor="middle" fill="#333">{r["area"]:.1f}</text>')
    # walls
    for w in walls:
        if w['thickness']<=0: continue
        wp = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in w['path'])
        parts.append(f'<polyline points="{wp}" fill="none" stroke="black" stroke-width="{max(w["thickness"]*sc,1.5):.1f}"/>')
    # doors
    for d in doors:
        x,y = d['at']
        col = 'red' if d['kind']=='entrance' else 'blue'
        parts.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{col}"/>')
    parts.append('</svg>')
    open(fname,'w').write('\n'.join(parts))
