import math,sys
sys.path.insert(0,'/home/agent/work/s')
from inp import D
TH=math.radians(-5.47)
c,s=math.cos(TH),math.sin(TH)
def toL(p): x,y=p; return (x*c+y*s, -x*s+y*c)
def toW(p): u,v=p; return (u*c-v*s, u*s+v*c)
def core_ext(cp): return cp['exterior'] if isinstance(cp,dict) else cp
