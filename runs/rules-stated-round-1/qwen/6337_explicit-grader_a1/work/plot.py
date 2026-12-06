import json, math
from shapely.geometry import Polygon

data = json.loads(open('input.json').read())
ALPHA = 34.66
OX, OY = 14.176, -14.285
def rot(pts):
    a = math.radians(ALPHA); c, s = math.cos(a), math.sin(a)
    return [[round(c*x - s*y + OX, 3), round(s*x + c*y + OY, 3)] for x, y in pts]

def svg_poly(pts, fill, stroke='#333', sw=0.04, opacity=1.0):
    p = ' '.join('%.3f,%.3f' % (x, y) for x, y in pts)
    return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" opacity="%s"/>' % (p, fill, stroke, sw, opacity)

W, H = 36, 24
parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 %d %d" width="1400">' % (W+2, H+2)]
parts.append('<rect x="-1" y="-1" width="%d" height="%d" fill="white"/>' % (W+2, H+2))
# grid
for gx in range(0, W+1):
    parts.append('<line x1="%d" y1="0" x2="%d" y2="%d" stroke="#ddd" stroke-width="0.02"/>' % (gx, gx, H))
    parts.append('<text x="%d" y="-0.2" font-size="0.5" fill="#888">%d</text>' % (gx, gx))
for gy in range(0, H+1):
    parts.append('<line x1="0" y1="%d" x2="%d" y2="%d" stroke="#ddd" stroke-width="0.02"/>' % (gy, W, gy))
    parts.append('<text x="-0.9" y="%d" font-size="0.5" fill="#888">%d</text>' % (gy, gy))
R = rot(data['outline'])
parts.append(svg_poly(R, '#f5f5dc'))
cols = {'staircase':'#c0392b','elevator':'#2980b9','shaft':'#8e44ad'}
for core in data['cores']:
    poly = core['polygon']
    ext = poly['exterior'] if isinstance(poly, dict) else poly
    parts.append(svg_poly(rot(ext), cols[core['type']], opacity=0.7))
parts.append('</svg>')
open('frame.svg','w').write('\n'.join(parts))
print('wrote frame.svg')
print('outline shifted-rotated:')
for p in R: print(p)
