import json, math
from shapely.geometry import Polygon
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=D['outline']
# angle from long edge
a=math.atan2(24.04-16.94,26.9-16.72)
print('angle deg',math.degrees(a))
c,s=math.cos(-a),math.sin(-a)
def rot(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
print('outline local:')
for p in O: print(p, rot(p))
for core in D['cores']:
    poly=core['polygon']
    ext=poly['exterior'] if isinstance(poly,dict) else poly
    print(core['type'], [rot(p) for p in ext])
    if isinstance(poly,dict):
        for h in poly['holes']: print(' hole',[rot(p) for p in h])
