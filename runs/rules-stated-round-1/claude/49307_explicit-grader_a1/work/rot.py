import json,math
A=math.radians(47.5)
c,s=math.cos(A),math.sin(A)
def to_uv(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def to_xy(q): u,v=q; return (round(u*c-v*s,2), round(u*s+v*c,2))
