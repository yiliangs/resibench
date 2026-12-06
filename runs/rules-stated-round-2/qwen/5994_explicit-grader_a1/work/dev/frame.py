import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform as sh_transform
from shapely import affinity
from geom import outline, cores, DATA

def rot_frame(deg):
    # rotate by -deg so that direction deg becomes horizontal
    def f(x, y, z=None):
        a = math.radians(-deg)
        return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
    return f

for deg in [26.4, 21.3, 24.0]:
    f = rot_frame(deg)
    o = sh_transform(f, outline)
    print(f'--- rotate -{deg} ---')
    print('outline bounds', tuple(round(v,2) for v in o.bounds), 'area', round(o.area,1))
    for c, t in zip(cores, [c['type'] for c in DATA['cores']]):
        cc = sh_transform(f, c)
        print(' ', t, tuple(round(v,2) for v in cc.bounds))
