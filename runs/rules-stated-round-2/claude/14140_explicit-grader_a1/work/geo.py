import json, math, re
txt=open('prompt.md').read()
m=re.search(r'\{"floor_id".*\}\]\}', txt)
D=json.loads(m.group(0))
ang=math.atan2(6.31,4.15)
# local: v along long axis, u perpendicular
c,s=math.cos(ang),math.sin(ang)
def tolocal(p):
    x,y=p
    v= x*c+y*s
    u= x*s - y*c   # perpendicular
    return (round(u,3),round(v,3))
def toglobal(q):
    u,v=q
    x= v*c+u*s
    y= v*s-u*c
    return (x,y)
OU,OV=3.665,-5.546
def L(p):
    u,v=tolocal(p); return (round(u+OU,3), round(v+OV,3))
def G(q):
    U,V=q; x,y=toglobal((U-OU,V-OV)); return [round(x,2),round(y,2)]
