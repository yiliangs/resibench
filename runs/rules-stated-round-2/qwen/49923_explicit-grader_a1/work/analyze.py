import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md')) if False else None
# input JSON embedded in prompt.md; extract it
txt = open('/home/agent/work/prompt.md').read()
start = txt.find('{"floor_id"')
end = txt.find('\n```', start)
js = txt[start:end].strip()
inp = json.loads(js)
json.dump(inp, open('/home/agent/work/input.json','w'))

theta = math.radians(55.0)
u = (math.cos(theta), math.sin(theta))
v = (math.sin(theta), -math.cos(theta))
P0 = (0.0, 10.28)

def to_st(p):
    dx, dy = p[0]-P0[0], p[1]-P0[1]
    return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])

def to_xy(s, t):
    return (P0[0]+s*u[0]+t*v[0], P0[1]+s*u[1]+t*v[1])

out = Polygon(inp['outline'])
print('plate area', out.area)
ost = [to_st(p) for p in inp['outline']]
ss = [p[0] for p in ost]; ts = [p[1] for p in ost]
print('s range', min(ss), max(ss), 't range', min(ts), max(ts))

for c in inp['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        ext = [to_st(p) for p in poly['exterior']]
        print(c['type'], 'ext s', min(p[0] for p in ext), max(p[0] for p in ext),
              't', min(p[1] for p in ext), max(p[1] for p in ext))
        for h in poly['holes']:
            hh = [to_st(p) for p in h]
            print('  hole s', min(p[0] for p in hh), max(p[0] for p in hh),
                  't', min(p[1] for p in hh), max(p[1] for p in hh))
        p = Polygon(poly['exterior'], poly['holes'])
    else:
        ext = [to_st(p) for p in poly]
        print(c['type'], 's', min(p[0] for p in ext), max(p[0] for p in ext),
              't', min(p[1] for p in ext), max(p[1] for p in ext))
        p = Polygon(poly)
    print('  area', p.area)
    print('  ext st', [(round(a,3),round(b,3)) for a,b in ext])

# long-edge direction check
import collections
edges = []
pts = inp['outline']
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180
    edges.append((L, ang))
edges.sort(reverse=True)
print('longest edges:', [(round(L,2), round(a,2)) for L,a in edges[:12]])
