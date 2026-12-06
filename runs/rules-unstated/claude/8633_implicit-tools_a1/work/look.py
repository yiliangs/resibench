from inp import D
import math
th=math.atan2(-10.67,58.49)
c,s=math.cos(th),math.sin(th)
def loc(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print(math.degrees(th))
print([loc(p) for p in D['outline']])
for co in D['cores']:
    P=co['polygon']; L=[loc(p) for p in P]
    print(co['type'], min(a for a,b in L),max(a for a,b in L),min(b for a,b in L),max(b for a,b in L))
