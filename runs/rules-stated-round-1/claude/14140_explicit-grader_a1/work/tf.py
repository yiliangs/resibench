import json,math
T=math.radians(56.7); C=math.cos(T); S=math.sin(T)
def fwd(p): x,y=p; return (x*C+y*S, -x*S+y*C)
def inv(p): u,v=p; return (u*C-v*S, u*S+v*C)
