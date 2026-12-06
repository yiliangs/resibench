import sys; sys.path.insert(0,'/home/agent/work/s')
from inp import D
import math
th=math.radians(24.45)
c,s=math.cos(th),math.sin(th)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print([toL(p) for p in D['outline']])
for co in D['cores']:
    P=co['polygon']; 
    if isinstance(P,dict): print('holes',[[toL(p) for p in h] for h in P['holes']]); P=P['exterior']
    L=[toL(p) for p in P]
    print(co['type'], L)
