import json, math
from shapely.geometry import Polygon, box
from shapely.ops import transform

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
O=(0.0,8.6); dx,dy=14.9,11.3; L=math.hypot(dx,dy)
u=(dx/L,dy/L); n=(u[1],-u[0])
def st(p):
    vx,vy=p[0]-O[0],p[1]-O[1]; return (vx*u[0]+vy*u[1],vx*n[0]+vy*n[1])
def to_st(g): return transform(lambda x,y,z=None: st((x,y)), g)
inner=to_st(outline.buffer(-0.2,join_style=2))
cores=[to_st(Polygon(c['polygon'])) for c in data['cores']]
def sl(a,b):
    g=inner.intersection(box(a,-5,b,20))
    for c in cores: g=g.difference(c)
    return g.area
# boundaries
h1=11.5; smid=18.3; h2=25.5
print('unit0 [0,8.55]', round(sl(0,8.55),2))
print('hall1 [8.55,11.5] minus stair', round(sl(8.55,11.5),2))
print('unit1 [11.5,smid]', round(sl(11.5,smid),2))
print('unit3 [smid,25.5]', round(sl(smid,25.5),2))
print('hall2 [25.5,28.51] minus stair', round(sl(25.5,28.51),2))
print('unit2 [28.51,37.1]', round(sl(28.51,37.1),2))
print('--- tune smid for unit1~74+wall, unit3~73+wall ---')
for smid in [17.6,17.9,18.2,18.5]:
    print(smid, 'u1',round(sl(11.5,smid),2),'u3',round(sl(smid,25.5),2))
