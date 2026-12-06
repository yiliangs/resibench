import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import D, OUT, CORES

O = (16.55, 0.0)
u = (-0.42, 0.9075)
n = math.hypot(*u); u = (u[0]/n, u[1]/n)
v = (u[1], -u[0])

def to_st(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])

def to_xy(p):
    return (O[0]+p[0]*u[0]+p[1]*v[0], O[1]+p[0]*u[1]+p[1]*v[1])

if __name__ == '__main__':
    print('u,v', u, v)
    print('outline in s,t:')
    for p in D['outline']:
        s,t = to_st(p)
        print(f'  ({p[0]:6.2f},{p[1]:6.2f}) -> s={s:7.2f} t={t:7.2f}')
    for c,core in zip(D['cores'], CORES):
        pts = c['polygon']['exterior'] if isinstance(c['polygon'],dict) else c['polygon']
        print(c['type'], [tuple(round(q,2) for q in to_st(p)) for p in pts])
