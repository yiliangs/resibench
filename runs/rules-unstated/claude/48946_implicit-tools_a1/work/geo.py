import json, math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
import numpy as np
dx,dy=14.97-10.09,4.59-6.84
th=math.atan2(dy,dx)
c,s=math.cos(th),math.sin(th)
def to_local(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def to_glob(p): u,v=p; return (u*c-v*s, u*s+v*c)
if __name__=='__main__':
  print(math.degrees(th))
  for p in O: print(p, to_local(p))
  for cr in d['cores']: print(cr['type'],[to_local(p) for p in cr['polygon']])
