import json, math
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

data = json.load(open('input.json'))
TH = 3.45
OX, OY = 0.73, 0.0

def to_uv(p):
    x, y = p[0]-OX, p[1]-OY
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    return (round(x*c + y*s, 3), round(-x*s + y*c, 3))

def to_xy(p):
    u, v = p
    c, s = math.cos(math.radians(TH)), math.sin(math.radians(TH))
    return (round(OX + u*c - v*s, 4), round(OY + u*s + v*c, 4))

if __name__ == '__main__':
    print('OUTLINE uv:')
    for p in data['outline']:
        print(to_uv(p))
    print('CORES uv:')
    for c in data['cores']:
        print(c['type'], [to_uv(p) for p in c['polygon']])
    print('odd edges:')
    L = data['outline']
    for i in range(len(L)):
        a, b = L[i], L[(i+1) % len(L)]
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
        d = min(abs(ang-3.45), 90-abs(ang-3.45))
        if d > 2:
            print(a, b, round(math.hypot(b[0]-a[0], b[1]-a[1]), 3), round(ang, 2))
