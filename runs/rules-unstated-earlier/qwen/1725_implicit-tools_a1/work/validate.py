import build as b, rooms as r, emit as e
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
import math

regs = b.regions(b.P); walls = r.all_walls(regs)
inner = b.ROUT.buffer(-b.P['F'])
cuts = [LineString(c).buffer(t/2, cap_style=2, join_style=2) for c, t, tag in walls if t > 0]
cores = unary_union([g for t, g in b.CORES])
free = inner.difference(unary_union(cuts)).difference(cores)
parts = [p for p in (free.geoms if hasattr(free, 'geoms') else [free]) if p.area > 0.2]

def face_at(pt):
    for f in parts:
        if f.contains(pt):
            return f
    return None

# door validation
print('DOOR CHECK:')
bad = 0
for x, y, w, k, u in e.DOORS:
    pt = Point(x, y)
    # find nearest wall segment direction
    best = None
    for c, t, tag in walls:
        ls = LineString(c)
        d = ls.distance(pt)
        if d < 0.06 and (best is None or d < best[0]):
            best = (d, ls, t)
    if best is None:
        print(f'  ({x},{y}) u{u} {k}: NO WALL'); bad += 1; continue
    d, ls, t = best
    # tangent
    coords = list(ls.coords)
    # find segment containing projection
    proj = ls.interpolate(ls.project(pt))
    seg = None
    for i in range(len(coords)-1):
        a = Point(coords[i]); bb = Point(coords[i+1])
        if LineString([coords[i], coords[i+1]]).distance(proj) < 1e-6:
            seg = (coords[i], coords[i+1]); break
    if seg is None:
        seg = (coords[0], coords[1])
    dx = seg[1][0]-seg[0][0]; dy = seg[1][1]-seg[0][1]
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy/L, dx/L
    off = t/2 + 0.06
    f1 = face_at(Point(x+nx*off, y+ny*off))
    f2 = face_at(Point(x-nx*off, y-ny*off))
    a1 = round(f1.area,1) if f1 else None
    a2 = round(f2.area,1) if f2 else None
    ok = f1 is not None and f2 is not None and f1 is not f2
    if not ok:
        print(f'  ({x},{y}) u{u} {k}: faces {a1}/{a2} {"SAME" if f1 is f2 else "MISSING"}'); bad += 1
print('bad doors:', bad)

# label check: each room label inside a face, clear of walls
print('LABEL CHECK:')
lbad = 0
for u in r.ROOMS:
    for typ, poly in r.room_polys(u, regs):
        if poly.is_empty or poly.area < 0.3: continue
        pt = poly.representative_point()
        f = face_at(pt)
        if f is None:
            print(f'  u{u} {typ}: label in wall/none'); lbad += 1
print('bad labels:', lbad)

# SVG preview (rotated frame)
minx, miny, maxx, maxy = b.ROUT.bounds
sc = 26
W = int((maxx-minx+2)*sc); H = int((maxy-miny+2)*sc)
def tx(p):
    return ((p[0]-minx+1)*sc, H-(p[1]-miny+1)*sc)
parts_svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
pts = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in b.ROUT.exterior.coords)
parts_svg.append(f'<polygon points="{pts}" fill="#fafafa" stroke="black" stroke-width="2"/>')
for t, g in b.CORES:
    pp = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in g.exterior.coords)
    col = {'staircase':'#cfe2ff','elevator':'#ffe0b3','shaft':'#dddddd'}[t]
    parts_svg.append(f'<polygon points="{pp}" fill="{col}" stroke="#555" stroke-width="1"/>')
ucol = {0:'#e8f5e9',1:'#e3f2fd',2:'#fff3e0',3:'#fce4ec',4:'#f3e5f5'}
for u in r.ROOMS:
    for typ, poly in r.room_polys(u, regs):
        if poly.is_empty or poly.area<0.3: continue
        gg = poly.geoms if hasattr(poly,'geoms') else [poly]
        for g in gg:
            pp = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in g.exterior.coords)
            parts_svg.append(f'<polygon points="{pp}" fill="{ucol[u]}" stroke="none" opacity="0.6"/>')
for c, t, tag in walls:
    if t <= 0: continue
    pp = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in c)
    parts_svg.append(f'<polyline points="{pp}" fill="none" stroke="black" stroke-width="{max(1,t*sc):.1f}"/>')
for u in r.ROOMS:
    for typ, poly in r.room_polys(u, regs):
        if poly.is_empty or poly.area<0.3: continue
        cx, cy = tx(poly.representative_point().coords[0])
        parts_svg.append(f'<text x="{cx:.0f}" y="{cy:.0f}" font-size="9" text-anchor="middle" fill="#222">{typ[:4]}{u}</text>')
for x, y, w, k, u in e.DOORS:
    cx, cy = tx((x, y))
    col = 'red' if k=='entrance' else 'green'
    parts_svg.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="{col}"/>')
parts_svg.append('</svg>')
open('/home/agent/work/layout_preview.svg','w').write('\n'.join(parts_svg))
print('svg written')
