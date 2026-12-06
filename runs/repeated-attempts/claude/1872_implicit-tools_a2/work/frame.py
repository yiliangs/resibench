import json, math
d=json.load(open('inp.json'))
ox,oy=0.0,31.64
ang=math.atan2(-31.64,28.11)
c,s=math.cos(ang),math.sin(ang)
def toL(p):
    x,y=p[0]-ox,p[1]-oy
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toW(p):
    u,v=p
    return (round(ox+u*c-v*s,2), round(oy+u*s+v*c,2))
