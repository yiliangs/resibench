import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
A=math.radians(35.2)
c,s=math.cos(A),math.sin(A)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print('outline'); 
for p in d['outline']: print(toL(p))
for co in d['cores']:
    pg=co['polygon']
    if isinstance(pg,dict):
        print(co['type'],'ext',[toL(p) for p in pg['exterior']]); 
        for h in pg['holes']: print(' hole',[toL(p) for p in h])
    else: print(co['type'],[toL(p) for p in pg])
