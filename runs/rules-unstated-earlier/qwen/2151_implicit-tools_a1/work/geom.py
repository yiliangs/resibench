import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
TH = -54.78
OFF = (-8.67, 12.29)   # local = rotate(world, TH) + OFF

def to_local(poly):
    p = affinity.rotate(poly, TH, origin=(0, 0))
    return affinity.translate(p, xoff=OFF[0], yoff=OFF[1])

def to_world(poly):
    p = affinity.translate(poly, xoff=-OFF[0], yoff=-OFF[1])
    return affinity.rotate(p, -TH, origin=(0, 0))

def pt_local(x, y):
    return to_local(Point(x, y)).coords[0]

def pt_world(x, y):
    return to_world(Point(x, y)).coords[0]

OUTLINE_L = to_local(Polygon(DATA['outline']))
CORES_L = [(c['type'], to_local(Polygon(c['polygon']))) for c in DATA['cores']]

def r2(v):
    return round(v + 0.0, 2)

def svg(polys, path='/home/agent/work/plan.svg', scale=28, extra=None, labels=None):
    # polys: list of (geom, fill, stroke)
    minx, miny, maxx, maxy = OUTLINE_L.bounds
    minx -= 1; miny -= 1; maxx += 1; maxy += 1
    W = (maxx - minx) * scale; H = (maxy - miny) * scale
    def T(x, y):
        return ((x - minx) * scale, H - (y - miny) * scale)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">',
           f'<rect width="{W:.0f}" height="{H:.0f}" fill="white"/>']
    def emit(g, fill, stroke, sw=1, op=1.0):
        if g.is_empty: return
        geoms = getattr(g, 'geoms', [g])
        for gg in geoms:
            if isinstance(gg, Polygon):
                rings = [gg.exterior] + list(gg.interiors)
                d = ''
                for r in rings:
                    pts = [T(x, y) for x, y in r.coords]
                    d += 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts) + ' Z '
                out.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
            elif isinstance(gg, LineString):
                pts = [T(x, y) for x, y in gg.coords]
                out.append('<polyline points="' + ' '.join(f'{a:.1f},{b:.1f}' for a, b in pts) + f'" fill="none" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
            elif isinstance(gg, Point):
                a, b = T(*gg.coords[0])
                out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{sw}" fill="{stroke}"/>')
    for g, fill, stroke, *rest in polys:
        sw = rest[0] if rest else 1
        op = rest[1] if len(rest) > 1 else 1.0
        emit(g, fill, stroke, sw, op)
    # grid
    for gx in range(int(minx), int(maxx) + 1):
        a, b = T(gx, miny); c, d = T(gx, maxy)
        out.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="{a+2:.1f}" y="{b-3:.1f}" font-size="11" fill="#999">{gx}</text>')
    for gy in range(int(miny), int(maxy) + 1):
        a, b = T(minx, gy); c, d = T(maxx, gy)
        out.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="#eee" stroke-width="1"/>')
        out.append(f'<text x="{a+2:.1f}" y="{b-2:.1f}" font-size="11" fill="#999">{gy}</text>')
    if labels:
        for (x, y, txt, col) in labels:
            a, b = T(x, y)
            out.append(f'<text x="{a:.1f}" y="{b:.1f}" font-size="12" fill="{col}" text-anchor="middle">{txt}</text>')
    out.append('</svg>')
    open(path, 'w').write('\n'.join(out))

if __name__ == '__main__':
    polys = [(OUTLINE_L, '#f7f7f7', 'black', 2)]
    labs = []
    for i, (t, p) in enumerate(CORES_L):
        polys.append((p, '#cccccc' if t == 'staircase' else '#888888', 'black', 1))
        c = p.centroid
        labs.append((c.x, c.y, f'{i}:{t[:5]}', 'red'))
    svg(polys, labels=labs)
    print('bounds', OUTLINE_L.bounds)
