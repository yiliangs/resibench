import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(37.15)
cu, su = math.cos(TH), math.sin(TH)
# u = width dir (37.15deg), v = long dir (127.15deg)
def to_uv(p):
    x, y = p
    return (x*cu + y*su, -x*su + y*cu)
def to_xy(p):
    u, v = p
    return (u*cu - v*su, u*su + v*cu)

if __name__ == '__main__':
    out = [to_uv(p) for p in data['outline']]
    us = [p[0] for p in out]; vs = [p[1] for p in out]
    print('u range', round(min(us),2), round(max(us),2))
    print('v range', round(min(vs),2), round(max(vs),2))
    print('outline in uv (sorted by v):')
    for u,v in sorted(out, key=lambda p:p[1]):
        print(round(u,2), round(v,2))
    print('cores uv:')
    for c in data['cores']:
        pts = [to_uv(p) for p in c['polygon']]
        us2=[p[0] for p in pts]; vs2=[p[1] for p in pts]
        print(c['type'], 'u', round(min(us2),2), round(max(us2),2), 'v', round(min(vs2),2), round(max(vs2),2))
