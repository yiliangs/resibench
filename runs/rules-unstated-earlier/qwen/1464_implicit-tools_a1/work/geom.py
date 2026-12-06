import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, polygonize, split
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
TH = math.radians(61.969061785015896)
c, s = math.cos(TH), math.sin(TH)
U0, V0 = -3.0083160182605897, 5.348938884978139

def L(p):
    x, y = p
    return (s*x - c*y - U0, c*x + s*y - V0)

def G(u, v):
    u = u + U0; v = v + V0
    return (s*u + c*v, -c*u + s*v)

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

CORES = [Polygon(co['polygon']) for co in D['cores']]
CORES_L = [Polygon([L(p) for p in co['polygon']]) for co in D['cores']]

# stair edge chains in local coords (west -> east)
STAIR = {
 'A': dict(idx=3, south=[0,6,5,4,3], north=[1,2]),
 'B': dict(idx=11, south=[2,1], north=[3,0]),
 'C': dict(idx=7, south=[4,3], north=[5,6,0,1,2]),
}
for k, d in STAIR.items():
    pts = [L(p) for p in D['cores'][d['idx']]['polygon']]
    d['schain'] = [pts[i] for i in d['south']]
    d['nchain'] = [pts[i] for i in d['north']]

def chain_v(chain, u):
    if u <= chain[0][0]:
        (x1,y1),(x2,y2) = chain[0], chain[1]
    elif u >= chain[-1][0]:
        (x1,y1),(x2,y2) = chain[-2], chain[-1]
    else:
        for i in range(len(chain)-1):
            if chain[i][0] <= u <= chain[i+1][0]:
                (x1,y1),(x2,y2) = chain[i], chain[i+1]
                break
    if abs(x2-x1) < 1e-9:
        return max(y1,y2)
    return y1 + (y2-y1)*(u-x1)/(x2-x1)

def sub_chain(chain, ua, ub):
    out = [(ua, chain_v(chain, ua))]
    for p in chain:
        if ua < p[0] < ub:
            out.append(p)
    out.append((ub, chain_v(chain, ub)))
    return out

OVER = 0.015
def stair_wall(key, side, ua, ub, t, thick=None):
    """side=-1 south wall (below core), +1 north wall. thick=(u0,u1,t)"""
    chain = STAIR[key]['schain'] if side < 0 else STAIR[key]['nchain']
    segs = []
    if thick:
        a, b, tt = thick
        segs = [(ua, a+0.06, t), (a-0.06, b+0.06, tt), (b-0.06, ub, t)]
    else:
        segs = [(ua, ub, t)]
    res = []
    for a, b, tt in segs:
        if b - a < 0.05:
            continue
        ch = sub_chain(chain, a, b)
        off = side*(tt/2 - OVER)
        path = [(u, v+off) for u, v in ch]
        res.append((path, tt))
    return res

def outer_face(key, side, u, t, thick=None):
    chain = STAIR[key]['schain'] if side < 0 else STAIR[key]['nchain']
    tt = t
    if thick and thick[0] <= u <= thick[1]:
        tt = thick[2]
    return chain_v(chain, u) + side*(tt - OVER)

def wall_centre(key, side, u, t, thick=None):
    chain = STAIR[key]['schain'] if side < 0 else STAIR[key]['nchain']
    tt = t
    if thick and thick[0] <= u <= thick[1]:
        tt = thick[2]
    return chain_v(chain, u) + side*(tt/2 - OVER)

def nominal_face(key, side, u, t):
    chain = STAIR[key]['schain'] if side < 0 else STAIR[key]['nchain']
    return chain_v(chain, u) + side*(t - OVER)
