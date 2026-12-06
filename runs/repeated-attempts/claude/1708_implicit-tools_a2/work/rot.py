from inp import d
import math
a=math.atan2(1.44-0.0,15.49-3.31)
c,s=math.cos(a),math.sin(a)
O=(3.31,0.0)
def fwd(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(a))
print([fwd(p) for p in d['outline']])
for co in d['cores']:
    P=co['polygon']; ext=P['exterior'] if isinstance(P,dict) else P
    print(co['type'],[fwd(p) for p in ext])
    if isinstance(P,dict): print('hole',[fwd(p) for p in P['holes'][0]])
