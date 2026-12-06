import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = DATA['outline']
cores = DATA['cores']
prog = DATA['programme']

# dominant edge angle from long edge (8.63,23.05)->(19.02,18.26)
ang = math.atan2(18.26-23.05, 19.02-8.63)  # ~ -24.75 deg
PHI = -ang  # rotate by +24.75 deg to make edges axis aligned
C, S = math.cos(PHI), math.sin(PHI)

def rot(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

def inv(p):
    u, v = p
    return (u*C + v*S, -u*S + v*C)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

if __name__ == '__main__':
    print('angle deg', math.degrees(ang))
    ro = [rot(p) for p in outline]
    print('rotated outline:')
    for p in ro:
        print([round(p[0],2), round(p[1],2)])
    us = [p[0] for p in ro]; vs = [p[1] for p in ro]
    print('bbox u', min(us), max(us), 'v', min(vs), max(vs))
    for c in cores:
        cp = core_poly(c)
        print(c['type'], 'area', round(cp.area,2))
        print([[round(a,2),round(b,2)] for a,b in [rot(p) for p in cp.exterior.coords]])
