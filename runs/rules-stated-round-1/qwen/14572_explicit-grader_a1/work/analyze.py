import json, math
from shapely.geometry import Polygon, LineString
from shapely.affinity import rotate

D = json.load(open('/home/agent/work/input.json'))
out = Polygon(D['outline'])
print('area', out.area, 'bounds', out.bounds, 'len', out.length)

# dominant directions weighted by length, modulo 90
edges = []
c = list(out.exterior.coords)
for a, b in zip(c, c[1:]):
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
edges.sort(reverse=True)
for L, ang, a, b in edges[:12]:
    print(round(L,2), round(ang,2), a, b)

# try rotating by -4.4 deg about origin
for theta in (4.0, 4.4, 4.45, 4.5):
    r = rotate(out, -theta, origin=(0,0))
    print(theta, [round(v,2) for v in r.bounds], round(r.area,2))

theta = 4.4
r = rotate(out, -theta, origin=(0,0))
print('rotated outline coords:')
print([[round(x,2), round(y,2)] for x,y in r.exterior.coords])
for core in D['cores']:
    rc = rotate(Polygon(core['polygon']), -theta, origin=(0,0))
    print(core['type'], round(rc.area,2), [[round(x,2), round(y,2)] for x,y in rc.exterior.coords])
