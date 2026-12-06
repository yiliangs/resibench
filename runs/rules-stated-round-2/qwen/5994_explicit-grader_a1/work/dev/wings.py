import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform as sh_transform, split
from geom import outline, cores, DATA

# bend line through (7.82,18.29) and (28,27.36)
P1=(7.82,18.29); P2=(28.0,27.36)
dx,dy=P2[0]-P1[0],P2[1]-P1[1]
L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
# extend far
A=(P1[0]-ux*60,P1[1]-uy*60); B=(P1[0]+ux*60,P1[1]+uy*60)
line=LineString([A,B])
# normal pointing "upper" (rotate u by +90): n=(-uy,ux)
nx,ny=-uy,ux
def halfplane(sign):
    # big polygon on one side of line
    far=200
    p1=(A[0]+nx*far*sign,A[1]+ny*far*sign)
    p2=(B[0]+nx*far*sign,B[1]+ny*far*sign)
    return Polygon([A,B,p2,p1])
upper_hp=halfplane(+1)
lower_hp=halfplane(-1)
lower_wing=outline.intersection(lower_hp)
upper_wing=outline.intersection(upper_hp)
print('lower wing area',round(lower_wing.area,1),'upper wing area',round(upper_wing.area,1))

def frame(deg):
    a=math.radians(-deg)
    def f(x,y,z=None): return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
    return f
def invframe(deg):
    a=math.radians(deg)
    def f(x,y,z=None): return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
    return f
fL=frame(26.4); fU=frame(21.3)
for name,w,f in [('lower',lower_wing,fL),('upper',upper_wing,fU)]:
    ww=sh_transform(f,w)
    print(name,'wing local bounds',tuple(round(v,2) for v in ww.bounds))
    for c,t in zip(cores,[c['type'] for c in DATA['cores']]):
        if w.intersects(c):
            cc=sh_transform(f,c.intersection(w))
            print('   ',t,tuple(round(v,2) for v in cc.bounds))
