from inp import D
import math
class F:
    def __init__(s,deg,O):
        a=math.radians(deg); s.c,s.s=math.cos(a),math.sin(a); s.O=O
    def l(s,p):
        x,y=p[0]-s.O[0],p[1]-s.O[1]; return (round(x*s.c+y*s.s,2), round(-x*s.s+y*s.c,2))
    def g(s,p):
        u,v=p; return (round(s.O[0]+u*s.c-v*s.s,3), round(s.O[1]+u*s.s+v*s.c,3))
W=F(math.degrees(math.atan2(4.12,7.54)),(6.41,1.0))
E=F(math.degrees(math.atan2(7.52,16.11)),(18.46,7.36))
if __name__=='__main__':
  for n,f in (('W',W),('E',E)):
    print(n,[f.l(p) for p in D['outline']])
    for co in D['cores']: print(co['type'],[f.l(p) for p in co['polygon']])
