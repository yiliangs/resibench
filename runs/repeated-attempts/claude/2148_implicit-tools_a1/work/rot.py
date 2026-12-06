import math
from data import D
A=math.radians(40); c=math.cos(A); s=math.sin(A)
def fwd(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
O=[fwd(p) for p in D['outline']]
U0=min(p[0] for p in O); V0=min(p[1] for p in O)
def R(p):
    u,v=fwd(p); return (u-U0, v-V0)
def INV(q):
    u=q[0]+U0; v=q[1]+V0
    return (u*c - v*s, u*s + v*c)
