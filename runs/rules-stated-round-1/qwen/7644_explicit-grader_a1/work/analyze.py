import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from collections import defaultdict

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, 'bounds', outline.bounds)
cores = [Polygon(c['polygon']) for c in data['cores']]
for i,c in enumerate(cores):
    print('core', i, round(c.area,2), c.bounds, c.centroid)

edges = list(zip(data['outline'], data['outline'][1:]+data['outline'][:1]))
tot = sum(math.dist(a,b) for a,b in edges)
print('perimeter', round(tot,2))
dirs = defaultdict(float)
for a,b in edges:
    L = math.dist(a,b)
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    dirs[round(ang,1)] += L
for ang,L in sorted(dirs.items(), key=lambda kv:-kv[1])[:12]:
    print(f'ang {ang:7.1f} len {L:7.2f} share {L/tot:.3f}')

# SVG render
S = 22  # px per metre
W = int(52*S); H = int(44*S)
def tx(p): return (p[0]*S, H - p[1]*S)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="white"/>']
for gx in range(0,52,2):
    parts.append(f'<line x1="{gx*S}" y1="0" x2="{gx*S}" y2="{H}" stroke="#ddd" stroke-width="0.5"/>')
    parts.append(f'<text x="{gx*S+2}" y="10" font-size="9">{gx}</text>')
for gy in range(0,44,2):
    parts.append(f'<line x1="0" y1="{H-gy*S}" x2="{W}" y2="{H-gy*S}" stroke="#ddd" stroke-width="0.5"/>')
    parts.append(f'<text x="2" y="{H-gy*S-2}" font-size="9">{gy}</text>')
pts = ' '.join(f'{x*S:.1f},{H-y*S:.1f}' for x,y in data['outline'])
parts.append(f'<polygon points="{pts}" fill="#f5f5dc" stroke="black" stroke-width="1.5"/>')
for c in cores:
    pts = ' '.join(f'{x*S:.1f},{H-y*S:.1f}' for x,y in c.exterior.coords)
    parts.append(f'<polygon points="{pts}" fill="#888" stroke="black"/>')
parts.append('</svg>')
open('floor.svg','w').write('\n'.join(parts))
