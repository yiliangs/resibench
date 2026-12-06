import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point

INP = json.load(open('/home/agent/work/input.json'))
pts = INP['outline']
outline = Polygon(pts)

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
cores = [(c['type'], poly(c['polygon'])) for c in INP['cores']]

for ang in (39.55, 45.3):
    a = math.radians(ang)
    u = np.array([math.cos(a), math.sin(a)])
    v = np.array([-math.sin(a), math.cos(a)])
    print('=== frame angle', ang)
    st = [(float(np.dot(p,u)), float(np.dot(p,v))) for p in pts]
    ss = [s for s,t in st]; tt=[t for s,t in st]
    print(' s range', min(ss), max(ss), ' t range', min(tt), max(tt))
    for i,(p,(s,t)) in enumerate(zip(pts,st)):
        print(f'  {i:3d} {p} -> s={s:8.3f} t={t:8.3f}')
    for ty,c in cores:
        cs = [(float(np.dot(p,u)), float(np.dot(p,v))) for p in c.exterior.coords]
        print(' core', ty, [(round(s,2),round(t,2)) for s,t in cs])
