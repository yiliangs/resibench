import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import transform as shtransform

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = Polygon(DATA['outline'])
print('plate area', outline.area, DATA['plate_area'])

# frame: long axis along west edge
import numpy as np
P0 = np.array([11.32, 1.7])
e1 = np.array([-11.07, 25.24]); e1 /= np.linalg.norm(e1)
e2 = np.array([e1[1], -e1[0]])
print('e1', e1, 'e2', e2)

def to_sw(p):
    d = np.array(p) - P0
    return (float(d @ e1), float(d @ e2))

def to_xy(s, w):
    p = P0 + s*e1 + w*e2
    return (float(p[0]), float(p[1]))

print('--- outline vertices in (s,w) ---')
for v in DATA['outline']:
    s, w = to_sw(v)
    print(f'{v} -> s={s:7.3f} w={w:7.3f}')
print('--- cores ---')
for c in DATA['cores']:
    print(c['type'])
    for v in c['polygon']:
        s, w = to_sw(v)
        print(f'  {v} -> s={s:7.3f} w={w:7.3f}')
