import json, math
d=json.load(open('inp.json'))
import numpy as np
# angle of long axis: edge (16.98,0)->(14.49,4.59)
a=math.atan2(4.59,-2.49)  # long axis direction
print(math.degrees(a))
th=math.radians(28.4)
def to_local(p):
    x,y=p; c,s=math.cos(th),math.sin(th)
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
L=[to_local(p) for p in d['outline']]
for p,q in zip(d['outline'],L): print(p,q)
