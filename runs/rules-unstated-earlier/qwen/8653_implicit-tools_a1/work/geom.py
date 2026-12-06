import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

INP = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(INP['outline'])

# local frame: u along bottom edge, v perpendicular (up-ish)
o = np.array([0.0, 10.19])
d = np.array([58.26 - 0.35, 0.05 - 10.35]); d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]])
R = np.array([d, n])  # rows

def to_local(p):
    p = np.asarray(p, dtype=float)
    return (p - o) @ R.T

def to_global(q):
    q = np.asarray(q, dtype=float)
    return q @ R + o

def poly_local(geom):
    if isinstance(geom, dict):
        ext = [to_local(p).tolist() for p in geom['exterior']]
        holes = [[to_local(p).tolist() for p in h] for h in geom.get('holes', [])]
        return Polygon(ext, holes)
    return Polygon([to_local(p).tolist() for p in geom])

if __name__ == '__main__':
    print('plate area', OUT.area)
    ol = np.array([to_local(p) for p in INP['outline']])
    print('outline local (u,v):')
    for p in ol:
        print('  %7.2f %7.2f' % (p[0], p[1]))
    print('cores local bbox:')
    for i, c in enumerate(INP['cores']):
        pl = poly_local(c['polygon'])
        b = pl.bounds
        print('  %2d %-10s u[%6.2f,%6.2f] v[%6.2f,%6.2f] area %5.2f' % (i, c['type'], b[0], b[2], b[1], b[3], pl.area))
    outl = poly_local(INP['outline'])
    print('core local vertices:')
    for i, c in enumerate(INP['cores']):
        pl = poly_local(c['polygon'])
        print('  %2d %-10s' % (i, c['type']), [(round(x,2),round(y,2)) for x,y in pl.exterior.coords])
    inner = outl.buffer(-0.3, join_style=2)
    print('inner area', round(inner.area,2), 'bounds', tuple(round(b,2) for b in inner.bounds))
    print('inner top edge samples:')
    for u in [1,3,5,5.4,7,9,12,20,30,40,48,51,53,54,56,58]:
        line = LineString([(u, -5), (u, 30)])
        inter = inner.intersection(line)
        ys=[]
        if inter.geom_type=='LineString': ys=[c[1] for c in inter.coords]
        elif hasattr(inter,'geoms'):
            for g in inter.geoms:
                if g.geom_type=='LineString': ys+=[c[1] for c in g.coords]
        if ys: print('  u=%5.1f v[%6.2f,%6.2f]'%(u,min(ys),max(ys)))
