import json,math
TH=math.radians(16.25)
c,s=math.cos(TH),math.sin(TH)
def fwd(p): x,y=p; return (c*x-s*y, s*x+c*y)
def inv(p): x,y=p; return (c*x+s*y, -s*x+c*y)
