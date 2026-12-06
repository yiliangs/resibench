import math
from shapely.geometry import Point
from geom import OUT, CORES, ab2xy, xy2ab
from build import analyse, FACADE, D

walls_xy, bands, fb, faces, assigned, tot, problems = analyse(False)

# daylight + proportion checks
print('--- habitable rooms: facade contact / min width ---')
for i, f in enumerate(faces):
    if i not in assigned:
        continue
    ty, un = assigned[i]
    if ty not in ('living', 'bedroom', 'kitchen'):
        continue
    contact = f.boundary.intersection(fb.buffer(0.001)).length
    # min width via rotated bounding box in (a,b)
    ab = [xy2ab(x, y) for x, y in f.exterior.coords]
    print(f'u{un} {ty:<8} area {f.area:6.2f}  facade contact {contact:5.2f} m')

print('--- corridor clear widths (sampled) ---')
for i, f in enumerate(faces):
    if i not in assigned:
        continue
    ty, un = assigned[i]
    if ty != 'corridor':
        continue
    print(f'corridor unit={un} area={f.area:.2f}')

COL = {'living': '#ffe9c7', 'kitchen': '#ffd9d9', 'bedroom': '#d9e8ff',
       'bathroom': '#d6f0ee', 'corridor': '#e8e8e8', 'storeroom': '#e6dcc8',
       'balcony': '#dff0d0'}

S = 34
minx, miny, maxx, maxy = OUT.bounds
Wpx = (maxx - minx) * S + 40
Hpx = (maxy - miny) * S + 40


def tp(x, y):
    return ((x - minx) * S + 20, Hpx - ((y - miny) * S + 20))


def poly(g, fill, stroke='#333', sw=0.6, op=1.0):
    pts = ' '.join('%.1f,%.1f' % tp(x, y) for x, y in g.exterior.coords)
    return f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'


out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wpx:.0f}" height="{Hpx:.0f}">',
       f'<rect width="100%" height="100%" fill="white"/>']
out.append(poly(OUT, '#f7f7f7'))
out.append(poly(fb, '#8a8a8a', 'none'))
for i, f in enumerate(faces):
    if i in assigned:
        ty, un = assigned[i]
        c = COL[ty] if un is not None else '#c9c9c9'
        out.append(poly(f, c))
    else:
        out.append(poly(f, '#ffffff'))
for b in bands:
    geoms = b.geoms if hasattr(b, 'geoms') else [b]
    for g in geoms:
        out.append(poly(g, '#333', 'none'))
for c in CORES:
    out.append(poly(c, '#555', '#000'))
# doors
for (ab, w, kind) in D:
    cx, cy = ab2xy(*ab)
    best = None
    for (xy, t) in walls_xy:
        if t <= 0:
            continue
        from shapely.geometry import LineString
        ls = LineString(xy)
        d = ls.distance(Point(cx, cy))
        if d < 0.02 and (best is None or d < best[0]):
            best = (d, xy, t)
    if not best:
        continue
    _, xy, t = best
    from shapely.geometry import LineString
    ls = LineString(xy)
    s = ls.project(Point(cx, cy))
    p0 = ls.interpolate(max(0, s - 0.01)); p1 = ls.interpolate(min(ls.length, s + 0.01))
    tx, ty2 = p1.x - p0.x, p1.y - p0.y
    n = math.hypot(tx, ty2); tx, ty2 = tx / n, ty2 / n
    nx, ny = -ty2, tx
    q = []
    for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q.append((cx + tx * sa * w / 2 + nx * sb * (t / 2 + 0.01),
                  cy + ty2 * sa * w / 2 + ny * sb * (t / 2 + 0.01)))
    pts = ' '.join('%.1f,%.1f' % tp(x, y) for x, y in q)
    col = '#c62828' if kind == 'entrance' else '#ffffff'
    out.append(f'<polygon points="{pts}" fill="{col}" stroke="#c62828" stroke-width="0.8"/>')
# labels
for i, f in enumerate(faces):
    if i not in assigned:
        continue
    ty, un = assigned[i]
    p = f.representative_point()
    X, Y = tp(p.x, p.y)
    lbl = ty if un is None else f'{ty} u{un}'
    out.append(f'<text x="{X:.0f}" y="{Y:.0f}" font-size="11" font-family="sans-serif" '
               f'text-anchor="middle" fill="#111">{lbl}</text>')
    out.append(f'<text x="{X:.0f}" y="{Y+12:.0f}" font-size="10" font-family="sans-serif" '
               f'text-anchor="middle" fill="#555">{f.area:.1f} m2</text>')
out.append('</svg>')
open('/home/agent/work/plan.svg', 'w').write('\n'.join(out))
print('svg written')
