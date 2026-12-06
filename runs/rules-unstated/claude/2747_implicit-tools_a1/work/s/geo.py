import json, math
d=json.load(open('inp.json'))
th=math.radians(28.4); c,s=math.cos(th),math.sin(th)
OX,OY=13.73,-8.07
def L(p):
    x,y=p; return (round(x*c+y*s-OX,3), round(-x*s+y*c-OY,3))
def G(p):
    X,Y=p[0]+OX,p[1]+OY; return (X*c-Y*s, X*s+Y*c)
