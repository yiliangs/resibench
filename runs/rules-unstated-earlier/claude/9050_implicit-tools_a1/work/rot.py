import json, math
d=json.load(open('input.json'))
th=math.radians(43.75)
c,s=math.cos(th),math.sin(th)
def fwd(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
def back(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
U0,V0=26.51,-24.25
def toL(p):
    x,y=p[0]*c-p[1]*s, p[0]*s+p[1]*c
    return (round(x+U0,2), round(y+V0,2))
def toG(p):
    x,y=p[0]-U0,p[1]-V0
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
