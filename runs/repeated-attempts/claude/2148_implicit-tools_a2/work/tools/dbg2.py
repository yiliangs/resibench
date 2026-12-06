exec(open('check.py').read().split('# render')[0].replace("print(","(lambda *a,**k:None)("))
import math
A=math.atan2(8.9,10.61); C,S=math.cos(A),math.sin(A)
from shapely import affinity
for j,p in enumerate(polys):
    if j in lab and lay['labels'][lab[j]].get('unit') is None:
        q=affinity.rotate(p,-A,origin=(0,0),use_radians=True)
        print(round(p.area,2),[ (round(x,2),round(y,2)) for x,y in q.exterior.coords])
