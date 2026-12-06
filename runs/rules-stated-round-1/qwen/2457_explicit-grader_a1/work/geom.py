import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
THETA = math.radians(24.51)
C, S = math.cos(THETA), math.sin(THETA)

def to_local(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_global(p):
    u, v = p
    return (round(u*C - v*S, 2), round(u*S + v*C, 2))

outline = Polygon(data['outline'])
loutline = Polygon([to_local(p) for p in data['outline']])

cores = []
for c in data['cores']:
    pg = c['polygon']
    if isinstance(pg, dict):
        poly = Polygon(pg['exterior'], pg['holes'])
    else:
        poly = Polygon(pg)
    lpol = Polygon([to_local(p) for p in poly.exterior.coords],
                   [[to_local(p) for p in h.coords] for h in poly.interiors])
    cores.append({'type': c['type'], 'poly': poly, 'local': lpol})

if __name__ == '__main__':
    for c in cores:
        if c['type'] == 'staircase':
            print('staircase exterior local:')
            for p in c['local'].exterior.coords:
                print('  %.2f %.2f' % p)
            for h in c['local'].interiors:
                print('hole:')
                for p in h.coords:
                    print('  %.2f %.2f' % p)
