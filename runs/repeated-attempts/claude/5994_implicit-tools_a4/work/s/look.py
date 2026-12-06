import sys; sys.path.insert(0,'s')
from data import D
import math
def ang(a,b): return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%180
O=D['outline']
for i,p in enumerate(O):
    q=O[(i+1)%len(O)]
    L=math.dist(p,q)
    print(i,p,q,round(L,2),round(ang(p,q),1))
for c in D['cores']:
    poly=c['polygon']; ext=poly['exterior'] if isinstance(poly,dict) else poly
    print(c['type'])
    for i,p in enumerate(ext):
        q=ext[(i+1)%len(ext)]
        print('  ',p,q,round(math.dist(p,q),2),round(ang(p,q),1))
