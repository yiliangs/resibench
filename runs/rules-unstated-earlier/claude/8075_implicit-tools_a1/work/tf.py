import math,json
th=math.atan2(3.73,16.19)
c,s=math.cos(th),math.sin(th)
O=(3.47,0.0)
def toL(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toG(p): u,v=p; return (round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2))
