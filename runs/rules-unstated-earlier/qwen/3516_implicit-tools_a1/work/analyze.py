import json, re, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
data = json.loads(m.group(1))
outline = Polygon(data['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)

# idealized corners
A = np.array([6.97, 0.07])   # bottom-left
B = np.array([0.16, 14.94])  # top-left
C = np.array([37.02, 35.04]) # top-right
D = np.array([46.38, 15.00]) # bottom-right
Lb = np.linalg.norm(D-A); Lt = np.linalg.norm(C-B)
print('Lb,Lt', Lb, Lt)

def fwd(s, t):
    p0 = A + (D-A)*(s/Lb)
    p1 = B + (C-B)*(s/Lt)
    return (1-t)*p0 + t*p1

def inv(p):
    p = np.asarray(p, float)
    s, t = 20.0, 0.5
    for _ in range(60):
        f = fwd(s,t) - p
        e = 1e-6
        js = (fwd(s+e,t)-fwd(s-e,t))/(2*e)
        jt = (fwd(s,t+e)-fwd(s,t-e))/(2*e)
        J = np.column_stack([js,jt])
        d = np.linalg.solve(J, -f)
        s += d[0]; t += d[1]
        if np.linalg.norm(d) < 1e-12: break
    return s, t

# check corners of outline map inside
for name, core in enumerate(data['cores']):
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    st = [inv(v) for v in ext]
    ss = [x[0] for x in st]; ts = [x[1] for x in st]
    print(core['type'], name, 's range %.2f..%.2f  t range %.3f..%.3f' % (min(ss), max(ss), min(ts), max(ts)))
    print('   pts:', [(round(a,2), round(b,3)) for a,b in st])
    print('   area', Polygon(ext).area)

# width across at various s
for s in [0,5,10,15,20,25,30,35,40,42]:
    w = np.linalg.norm(fwd(s,1)-fwd(s,0))
    print('s=%d width=%.2f' % (s,w))

# usable area inside facade
inner = outline.buffer(-0.3, join_style=2)
print('inner area', inner.area)
cores = unary_union([Polygon(c['polygon'] if not isinstance(c['polygon'],dict) else c['polygon']['exterior']) for c in data['cores']])
print('cores area', cores.area)
print('free area', inner.difference(cores).area)
