import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

THETA = math.radians(116.0)   # v axis (long direction)
# u axis perpendicular: 26 deg
C, S = math.cos(THETA), math.sin(THETA)
# rotate by -THETA+90 so that v axis becomes y': use rotation by -(26deg)
PHI = math.radians(26.0)
c, s = math.cos(PHI), math.sin(PHI)

OFFU, OFFV = 13.13, -6.60
def to_frame(x, y):
    return (c*x + s*y - OFFU, -s*x + c*y - OFFV)

def from_frame(u, v):
    u = u + OFFU; v = v + OFFV
    return (c*u - s*v, s*u + c*v)

def poly_to_frame(p):
    return Polygon([to_frame(x, y) for x, y in p.exterior.coords])

OF = poly_to_frame(OUTLINE)
CF = [poly_to_frame(p) for p in CORES]
if __name__ == '__main__':
    print('outline frame bounds', OF.bounds)
    for i, p in enumerate(CF):
        print('core', i, DATA['cores'][i]['type'], 'bounds', tuple(round(v,2) for v in p.bounds), 'area', round(p.area,2))
    print('plate area', OUTLINE.area)

def svg(polys, fname, bounds=None, grid=1.0, extra_lines=(), extra_points=(), title=''):
    # polys: list of (polygon, fill, stroke)
    if bounds is None:
        xs = [p.bounds[0] for p,_,_ in polys]; ys = [p.bounds[1] for p,_,_ in polys]
        xe = [p.bounds[2] for p,_,_ in polys]; ye = [p.bounds[3] for p,_,_ in polys]
        bounds = (min(xs)-1, min(ys)-1, max(xe)+1, max(ye)+1)
    x0,y0,x1,y1 = bounds
    W = (x1-x0); H = (y1-y0)
    scale = 28
    wpx, hpx = int(W*scale)+80, int(H*scale)+80
    def tx(x): return 40 + (x-x0)*scale
    def ty(y): return hpx-40 - (y-y0)*scale
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wpx}" height="{hpx}" style="background:white">']
    if grid:
        gx = math.floor(x0/grid)*grid
        while gx <= x1:
            out.append(f'<line x1="{tx(gx)}" y1="{ty(y0)}" x2="{tx(gx)}" y2="{ty(y1)}" stroke="#ddd" stroke-width="0.5"/>')
            out.append(f'<text x="{tx(gx)}" y="{ty(y0)+14}" font-size="10" fill="#888">{gx:g}</text>')
            gx += grid
        gy = math.floor(y0/grid)*grid
        while gy <= y1:
            out.append(f'<line x1="{tx(x0)}" y1="{ty(gy)}" x2="{tx(x1)}" y2="{ty(gy)}" stroke="#ddd" stroke-width="0.5"/>')
            out.append(f'<text x="{tx(x0)-24}" y="{ty(gy)+3}" font-size="10" fill="#888">{gy:g}</text>')
            gy += grid
    for p, fill, stroke in polys:
        if p.is_empty: continue
        geoms = list(p.geoms) if p.geom_type=='MultiPolygon' else [p]
        for g in geoms:
            pts = ' '.join(f'{tx(x):.1f},{ty(y):.1f}' for x,y in g.exterior.coords)
            out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
    for (a,b,col,w) in extra_lines:
        out.append(f'<line x1="{tx(a[0])}" y1="{ty(a[1])}" x2="{tx(b[0])}" y2="{ty(b[1])}" stroke="{col}" stroke-width="{w}"/>')
    for (pt,col,r,txt) in extra_points:
        out.append(f'<circle cx="{tx(pt[0])}" cy="{ty(pt[1])}" r="{r}" fill="{col}"/>')
        if txt:
            out.append(f'<text x="{tx(pt[0])+4}" y="{ty(pt[1])-4}" font-size="11" fill="{col}">{txt}</text>')
    out.append('</svg>')
    open(fname,'w').write('\n'.join(out))

if __name__ == '__main__':
    polys = [(OF, '#f5f5dc', 'black')] + [(p, '#999', 'black') for p in CF]
    pts = []
    for i,p in enumerate(CF):
        pts.append((p.centroid.coords[0], 'red', 3, DATA['cores'][i]['type']))
    svg(polys, '/home/agent/work/frame.svg', grid=2.0, extra_points=pts)
    print('wrote frame.svg')
    # print outline vertices in frame
    for x,y in OF.exterior.coords:
        print(round(x,2), round(y,2))
