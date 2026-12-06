import json
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
p0 = np.array([9.11,43.15]); p1 = np.array([45.94,9.61])
d = (p1-p0)/np.linalg.norm(p1-p0)
n = np.array([-d[1], d[0]])

def to_uv(p):
    v = np.array(p) - p0
    return np.array([v @ d, v @ n])

def from_uv(u, v):
    return p0 + u*d + v*n

S = 22  # px per metre
def px(u, v):
    return ((u+5)*S, (2.5-v)*S)

def poly_pts(pts):
    return ' '.join(f'{px(*to_uv(p))[0]:.1f},{px(*to_uv(p))[1]:.1f}' for p in pts)

parts = []
W = int(60*S); H = int(18*S)
parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="{W}" height="{H}" fill="white"/>')
parts.append(f'<polygon points="{poly_pts(data["outline"])}" fill="#eee" stroke="black" stroke-width="2"/>')
for c in data['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']; holes = poly['holes']
    else:
        ext = poly; holes = []
    col = '#c66' if c['type']=='staircase' else '#69c'
    parts.append(f'<polygon points="{poly_pts(ext)}" fill="{col}" stroke="black"/>')
    for h in holes:
        parts.append(f'<polygon points="{poly_pts(h)}" fill="white" stroke="black"/>')
# grid every 5 m in u, every 2 m in v
for u in range(-5, 56, 5):
    x1,y1 = px(u, 2); x2,y2 = px(u, -15)
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#bbb" stroke-width="0.5"/>')
    parts.append(f'<text x="{x1+2}" y="{y1+12}" font-size="11">{u}</text>')
for v in range(0, -15, -2):
    x1,y1 = px(-5, v); x2,y2 = px(55, v)
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#bbb" stroke-width="0.5"/>')
    parts.append(f'<text x="{x1+2}" y="{y1-2}" font-size="11">{v}</text>')
parts.append('</svg>')
open('/home/agent/work/plate.svg','w').write('\n'.join(parts))
print('written')
