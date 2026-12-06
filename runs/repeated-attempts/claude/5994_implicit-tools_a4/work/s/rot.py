import sys; sys.path.insert(0,'s')
from data import D
import math
def R(p,a):
    c,s=math.cos(math.radians(-a)),math.sin(math.radians(-a))
    return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
for a in (26.5,21.4):
    print('frame',a)
    print([R(p,a) for p in D['outline']])
    for c in D['cores']:
        poly=c['polygon']; ext=poly['exterior'] if isinstance(poly,dict) else poly
        print(c['type'],[R(p,a) for p in ext])
