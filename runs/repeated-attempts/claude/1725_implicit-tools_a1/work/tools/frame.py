import math
A=math.radians(5.45); C=math.cos(A); S=math.sin(A)
OX,OY=0.0,0.0
def to_local(p):
    x,y=p; return (round(x*C - y*S,2), round(x*S + y*C,2))
def to_global(p):
    u,v=p; return (round(u*C + v*S,2), round(-u*S + v*C,2))
