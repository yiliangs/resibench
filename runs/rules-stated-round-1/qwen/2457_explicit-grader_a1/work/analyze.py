import json, math
from shapely.geometry import Polygon, shape
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area)

# dominant directions weighted by edge length, mod 90
from collections import defaultdict
pts = data['outline']
dirs = []
for i in range(len(pts)):
    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%len(pts)]
    L = math.hypot(x2-x1,y2-y1)
    a = math.degrees(math.atan2(y2-y1,x2-x1)) % 90
    dirs.append((a,L))
total = sum(L for a,L in dirs)
# cluster
clusters=[]
for a,L in sorted(dirs):
    placed=False
    for c in clusters:
        if abs(a-c['mean'])<5:
            c['len']+=L; c['sum']+=a*L; c['mean']=c['sum']/c['len']; placed=True; break
    if not placed:
        clusters.append({'mean':a,'len':L,'sum':a*L})
for c in clusters:
    print('dir %.2f deg, len %.1f (%.1f%%)'%(c['mean'],c['len'],100*c['len']/total))

theta = 24.5
th = math.radians(theta)
def to_local(p):
    x,y=p
    return (x*math.cos(th)+y*math.sin(th), -x*math.sin(th)+y*math.cos(th))
def to_global(p):
    u,v=p
    return (u*math.cos(th)-v*math.sin(th), u*math.sin(th)+v*math.cos(th))

loc = [to_local(p) for p in pts]
print('local outline:')
for p in loc: print('  %.2f %.2f'%p)
lp = Polygon(loc)
print('local bounds', lp.bounds)

cores=[]
for c in data['cores']:
    pg = c['polygon']
    if isinstance(pg, dict):
        poly = Polygon(pg['exterior'], pg['holes'])
    else:
        poly = Polygon(pg)
    cores.append((c['type'], poly))
    lpol = Polygon([to_local(p) for p in poly.exterior.coords])
    print(c['type'], 'area %.2f'%poly.area, 'local bounds', tuple(round(v,2) for v in lpol.bounds))
print('total core area', sum(p.area for t,p in cores))
