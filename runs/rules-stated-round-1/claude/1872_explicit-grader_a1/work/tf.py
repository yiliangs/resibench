import json, math
D=json.load(open('inp.json'))
# local frame: origin (28.11,0), u along SE->NW long side direction to (0,31.64)
ox,oy=28.11,0.0
dx,dy=0-28.11,31.64-0
L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
# v perpendicular pointing into building (toward NE)
vx,vy=uy,-ux
# check sign: point (37.75,8.54)
def tl(p):
    x,y=p[0]-ox,p[1]-oy
    return (round(x*ux+y*uy,3), round(x*vx+y*vy,3))
def tg(p):
    u,v=p
    return (ox+u*ux+v*vx, oy+u*uy+v*vy)
if __name__=='__main__':
    print(ux,uy,vx,vy, math.degrees(math.atan2(uy,ux)))
    for p in D['outline']: print(p, tl(p))
    for c in D['cores']: print(c['type'], [tl(p) for p in c['polygon']])
