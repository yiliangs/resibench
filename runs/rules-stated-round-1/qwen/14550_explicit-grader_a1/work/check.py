import pickle, math
from shapely.geometry import Polygon
d=pickle.load(open('/home/agent/work/design.pkl','rb'))
rooms=d['rooms']
def min_angle(poly):
    worst=180
    def ring(coords):
        nonlocal worst
        cs=list(coords)
        if cs[0]==cs[-1]: cs=cs[:-1]
        n=len(cs)
        for i in range(n):
            a=cs[i-1]; b=cs[i]; c=cs[(i+1)%n]
            v1=(a[0]-b[0],a[1]-b[1]); v2=(c[0]-b[0],c[1]-b[1])
            cross=v1[0]*v2[1]-v1[1]*v2[0]
            dot=v1[0]*v2[0]+v1[1]*v2[1]
            turn=math.degrees(math.atan2(cross,dot))
            ia=180-abs(turn)
            worst=min(worst, ia)
    if poly.geom_type=='Polygon':
        ring(poly.exterior.coords)
    else:
        for g in poly.geoms: ring(g.exterior.coords)
    return worst
print('min turn angles (bedroom/living/kitchen):')
for name,unit,typ,p in rooms:
    if typ in ('bedroom','living','kitchen'):
        print('  %-12s u%d %-8s %.1f deg  area %.2f'%(name,unit,typ,min_angle(p),p.area))
# bath width unit2
for name,unit,typ,p in rooms:
    if typ=='bathroom':
        r=p.minimum_rotated_rectangle
        cs=list(r.exterior.coords)
        import math as m
        e1=m.hypot(cs[1][0]-cs[0][0],cs[1][1]-cs[0][1])
        e2=m.hypot(cs[2][0]-cs[1][0],cs[2][1]-cs[1][1])
        print('  bath %-12s u%d short %.2f'%(name,unit,min(e1,e2)))
