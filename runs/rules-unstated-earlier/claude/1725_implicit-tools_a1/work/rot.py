import json,math
A=math.radians(5.48)
c,s=math.cos(A),math.sin(A)
def r(p): x,y=p; return (round(x*c-y*s,2), round(x*s+y*c,2))
def ir(p): u,v=p; return (round(u*c+v*s,2), round(-u*s+v*c,2))
