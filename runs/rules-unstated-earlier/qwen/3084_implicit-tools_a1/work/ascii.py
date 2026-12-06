import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
th = 22.90
ox,oy = 4.79,0.0
def rot(g):
    g = affinity.translate(g, -ox, -oy)
    return affinity.rotate(g, -th, origin=(0,0))

out = rot(Polygon(data['outline']))
cores = []
for c in data['cores']:
    p=c['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'], rot(poly)))
cu = unary_union([p for _,p in cores])
inner = out.buffer(-0.30)
free = inner.difference(cu)
print('inner area', round(inner.area,2), 'free after facade', round(free.area,2))

step=0.4
amin,amax = -1.0, 27.5
bmin,bmax = -6.5, 16.5
rows=[]
b=bmax
hdr='     '+''.join(str(int(a)//10%10) if abs(a-round(a))<1e-9 and abs(a)%1<0.2 else ' ' for a in [amin+i*step for i in range(int((amax-amin)/step)+1)])
print('     '+''.join(('%d'%(int(round(a))%10)) if abs(a-round(a))<0.2 else ' ' for a in [amin+i*step for i in range(int((amax-amin)/step)+1)]))
while b>=bmin:
    line=''
    for i in range(int((amax-amin)/step)+1):
        a=amin+i*step
        p=Point(a,b)
        if cu.contains(p): ch='#'
        elif free.contains(p): ch='.'
        elif out.contains(p): ch='f'
        else: ch=' '
        line+=ch
    print(f'{b:5.1f}'+line)
    b-=step
