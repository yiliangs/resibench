import math
TH=math.atan2(0.87,14.13)  # building rotated by -TH
c,s=math.cos(TH),math.sin(TH)
def to_local(p):
    x,y=p; return (x*c - y*s, x*s + y*c)   # rotate by +TH
def to_world(p):
    u,v=p; return (round(u*c + v*s,2), round(-u*s + v*c,2))
