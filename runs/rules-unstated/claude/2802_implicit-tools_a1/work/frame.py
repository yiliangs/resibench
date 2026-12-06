import json,math
d=json.load(open('in.json'))
th=math.radians(9.39)
c,s=math.cos(th),math.sin(th)
O=(0.94,2.14)
def fw(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (x*c-y*s, x*s+y*c)
def bw(q):
    u,v=q
    return (round(u*c+v*s+O[0],2), round(-u*s+v*c+O[1],2))
