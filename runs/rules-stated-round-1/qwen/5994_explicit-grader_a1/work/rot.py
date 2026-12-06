import json, math
from shapely.geometry import Polygon
from shapely.affinity import rotate

data = json.load(open('/home/agent/work/input.json'))
TH = 26.44
c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
def rot(p):
    return (round(p[0]*c + p[1]*s, 2), round(-p[0]*s + p[1]*c, 2))

outline = [rot(p) for p in data['outline']]
print('rotated outline:')
for p in outline: print(p)
cores = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        ext = [rot(q) for q in p['exterior']]
        holes = [[rot(q) for q in h] for h in p.get('holes', [])]
        cores.append((core['type'], ext, holes))
    else:
        cores.append((core['type'], [rot(q) for q in p], []))
    print(core['type'], cores[-1][1])
    if cores[-1][2]: print('  holes', cores[-1][2])

# SVG in original coords
def svg():
    W, H = 800, 950
    sc = 20
    def T(p): return (p[0]*sc+20, H - p[1]*sc-20)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">' % (W, H)]
    pts = ' '.join('%.1f,%.1f' % T(p) for p in data['outline'])
    parts.append('<polygon points="%s" fill="#eee" stroke="black" stroke-width="2"/>' % pts)
    for core in data['cores']:
        p = core['polygon']
        ext = p['exterior'] if isinstance(p, dict) else p
        pts = ' '.join('%.1f,%.1f' % T(q) for q in ext)
        col = 'red' if core['type'] == 'staircase' else 'blue'
        parts.append('<polygon points="%s" fill="%s" opacity="0.6"/>' % (pts, col))
        if isinstance(p, dict):
            for h in p.get('holes', []):
                pts = ' '.join('%.1f,%.1f' % T(q) for q in h)
                parts.append('<polygon points="%s" fill="#eee"/>' % pts)
    # grid every 5m
    for gx in range(0, 40, 5):
        a, b = T((gx, 0)), T((gx, 45))
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc"/>' % (a+b))
        parts.append('<text x="%.1f" y="%.1f" font-size="12">%d</text>' % (a[0], H-5, gx))
    for gy in range(0, 45, 5):
        a, b = T((0, gy)), T((40, gy))
        parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#ccc"/>' % (a+b))
        parts.append('<text x="2" y="%.1f" font-size="12">%d</text>' % (a[1], gy))
    for i, p in enumerate(data['outline']):
        x, y = T(p)
        parts.append('<text x="%.1f" y="%.1f" font-size="9" fill="green">%d</text>' % (x, y, i))
    parts.append('</svg>')
    open('/home/agent/work/outline.svg', 'w').write('\n'.join(parts))
svg()
