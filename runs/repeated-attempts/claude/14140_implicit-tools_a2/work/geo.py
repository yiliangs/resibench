import json,math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ux,uy=1.29,1.96
L=math.hypot(ux,uy); ux/=L; uy/=L   # long axis u
vx,vy=uy,-ux  # perpendicular
# local: a = along u, b = along v... choose local X = -v? 
def toL(p): return (p[0]*vx+p[1]*vy, p[0]*ux+p[1]*uy)
def toG(q): return (q[0]*vx+q[1]*ux, q[0]*vy+q[1]*uy)
OX,OY=3.67,-5.55
def L(p):
    a,b=toL(p); return (a+OX,b+OY)
def G(q):
    return toG((q[0]-OX,q[1]-OY))
