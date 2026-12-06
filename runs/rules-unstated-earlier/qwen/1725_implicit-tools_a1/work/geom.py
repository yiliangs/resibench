import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
ALPHA = math.atan(0.0955)  # rotate plate's dominant direction to horizontal
C, S = math.cos(ALPHA), math.sin(ALPHA)

def rot(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def unrot(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def rpoly(poly):
    return Polygon([rot(p) for p in poly.exterior.coords])

ROUT = rpoly(OUT)
CORES = []
for c in D['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        g = Polygon(p['exterior'], p.get('holes', []))
    else:
        g = Polygon(p)
    CORES.append((c['type'], rpoly(g)))

if __name__ == '__main__':
    print('rotated outline bounds', [round(v,2) for v in ROUT.bounds])
    print('outline rotated:')
    print([[round(x,2), round(y,2)] for x,y in ROUT.exterior.coords])
    for t, g in CORES:
        print(t, [[round(x,2), round(y,2)] for x,y in g.exterior.coords])
    # SVG in rotated frame
    minx, miny, maxx, maxy = ROUT.bounds
    sc = 22
    W = int((maxx-minx+2)*sc); H = int((maxy-miny+2)*sc)
    def tx(p):
        x, y = p
        return ((x-minx+1)*sc, H-(y-miny+1)*sc)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
    # grid
    for gx in range(int(minx), int(maxx)+2):
        a = tx((gx, miny-1)); b = tx((gx, maxy+1))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="1"/>')
        parts.append(f'<text x="{a[0]+2}" y="{H-4}" font-size="10" fill="#888">{gx}</text>')
    for gy in range(int(miny), int(maxy)+2):
        a = tx((minx-1, gy)); b = tx((maxx+1, gy))
        parts.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="1"/>')
        parts.append(f'<text x="2" y="{a[1]-2}" font-size="10" fill="#888">{gy}</text>')
    pts = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in ROUT.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#f7f7f7" stroke="black" stroke-width="2"/>')
    for t, g in CORES:
        pts = ' '.join(f'{tx(p)[0]:.1f},{tx(p)[1]:.1f}' for p in g.exterior.coords)
        col = {'staircase':'#cfe2ff','elevator':'#ffe0b3','shaft':'#e0e0e0'}[t]
        parts.append(f'<polygon points="{pts}" fill="{col}" stroke="black" stroke-width="1"/>')
        cx, cy = tx(g.centroid.coords[0])
        parts.append(f'<text x="{cx}" y="{cy}" font-size="9" text-anchor="middle" fill="#333">{t[:5]}</text>')
    parts.append('</svg>')
    open('/home/agent/work/plate.svg','w').write('\n'.join(parts))
    print('svg written')
