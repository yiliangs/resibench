import json, math, numpy as np
d=json.load(open('in.json'))
def rot(pts,deg):
    t=math.radians(-deg); c,s=math.cos(t),math.sin(t)
    return [(round(x*c-y*s,2),round(x*s+y*c,2)) for x,y in pts]
for deg in (39.05,45.0):
    print('ANGLE',deg)
    for i,p in enumerate(rot(d['outline'],deg)): print(i,d['outline'][i],p)
    for c in d['cores']: print(c['type'],rot(c['polygon'],deg))
