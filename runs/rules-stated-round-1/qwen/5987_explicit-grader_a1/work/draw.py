import json, sys
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))

def svg(paths, fname, extra=''):
    # paths: list of (poly, fill, stroke)
    minx, miny, maxx, maxy = Polygon(data['outline']).bounds
    W = 900; H = int(W*(maxy-miny)/(maxx-minx))
    def tr(p):
        return ( (p[0]-minx)/(maxx-minx)*W, H-(p[1]-miny)/(maxy-miny)*H )
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" style="background:white">']
    # grid every 2m
    x = 0
    while x <= maxx:
        a=tr((x,miny)); b=tr((x,maxy))
        s.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="0.5"/>')
        s.append(f'<text x="{a[0]+2}" y="{H-4}" font-size="10" fill="#888">{x}</text>')
        x += 2
    y = 0
    while y <= maxy:
        a=tr((minx,y)); b=tr((maxx,y))
        s.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="#ddd" stroke-width="0.5"/>')
        s.append(f'<text x="2" y="{a[1]-2}" font-size="10" fill="#888">{y}</text>')
        y += 2
    for poly, fill, stroke, sw in paths:
        pts = ' '.join(f'{tr(p)[0]:.1f},{tr(p)[1]:.1f}' for p in poly)
        s.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    s.append(extra)
    s.append('</svg>')
    open(fname,'w').write('\n'.join(s))

paths = [(data['outline'], 'none', 'black', 2)]
for c in data['cores']:
    paths.append((c['polygon'], '#f99' if c['type']=='staircase' else '#9f9', 'red', 1))
svg(paths, '/home/agent/work/outline.svg')
print('ok')
