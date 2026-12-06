import math
from inp import D
TH=math.radians(43.4)
c,s=math.cos(TH),math.sin(TH)
def fwd(p):  # global->local
    x,y=p; return (c*x-s*y, s*x+c*y)
def inv(p):
    x,y=p; return (c*x+s*y, -s*x+c*y)
