import math
from inp import *
A=math.radians(36)
c,s=math.cos(A),math.sin(A)
def fw(p): return (round(p[0]*c+p[1]*s,2), round(-p[0]*s+p[1]*c,2))
def bw(p): return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
