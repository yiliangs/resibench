import json, math
import numpy as np
from shapely.geometry import Polygon

THETA = 46.64765579058513
C, S = math.cos(math.radians(THETA)), math.sin(math.radians(THETA))

def rot(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def irot(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

data = json.loads(open('/home/agent/work/input.json').read())
out = Polygon([rot(p) for p in data['outline']])
print('rotated bounds', tuple(round(v,3) for v in out.bounds))
cores = []
for c in data['cores']:
    p = Polygon([rot(q) for q in c['polygon']])
    cores.append((c['type'], p))
    print(c['type'], 'bounds', tuple(round(v,3) for v in p.bounds), 'area', round(p.area,2))

# SVG render of rotated frame
def svg():
    minx, miny, maxx, maxy = out.bounds
    W, H = maxx-minx, maxy-miny
    sc = 22
    pad = 1.5
    def pt(p):
        return ((p[0]-minx+pad)*sc, (maxy-p[1]+pad)*sc)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{(W+2*pad)*sc:.0f}" height="{(H+2*pad)*sc:.0f}">']
    parts.append(f'<rect width="100%" height="100%" fill="white"/>')
    pts = ' '.join(f'{a:.1f},{b:.1f}' for a,b in map(pt, out.exterior.coords))
    parts.append(f'<polygon points="{pts}" fill="#eee" stroke="black" stroke-width="2"/>')
    colors = {'staircase':'#f99','elevator':'#99f','shaft':'#9f9'}
    for t,p in cores:
        pts = ' '.join(f'{a:.1f},{b:.1f}' for a,b in map(pt, p.exterior.coords))
        parts.append(f'<polygon points="{pts}" fill="{colors[t]}" stroke="black"/>')
        cx,cy = pt(p.centroid.coords[0])
        parts.append(f'<text x="{cx:.0f}" y="{cy:.0f}" font-size="10" text-anchor="middle">{t[:5]}</text>')
    # grid every 2m in rotated coords
    import math as m
    for gx in range(m.floor(minx), m.ceil(maxx)+1, 2):
        a,b = pt((gx,miny)); c2,d = pt((gx,maxy))
        parts.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c2:.1f}" y2="{d:.1f}" stroke="#ccc" stroke-width="0.5"/>')
        parts.append(f'<text x="{a:.1f}" y="{b+12:.1f}" font-size="9" fill="blue">{gx}</text>')
    for gy in range(m.floor(miny), m.ceil(maxy)+1, 2):
        a,b = pt((minx,gy)); c2,d = pt((maxx,gy))
        parts.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c2:.1f}" y2="{d:.1f}" stroke="#ccc" stroke-width="0.5"/>')
        parts.append(f'<text x="{a-14:.1f}" y="{b:.1f}" font-size="9" fill="blue">{gy}</text>')
    parts.append('</svg>')
    open('/home/agent/work/plate.svg','w').write('\n'.join(parts))
svg()
print('svg written')
