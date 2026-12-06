import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from collections import defaultdict

D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
def poly(p):
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
O=poly(D['outline']); cores=[poly(c['polygon']) for c in D['cores']]
FAC=L['facade']; inner=O.buffer(-FAC,join_style=2)
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
barriers=unary_union(bands+[O.difference(inner)]+cores)
free=O.difference(barriers)
faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.02]
def face_at(pt):
    for i,f in enumerate(faces):
        if f.contains(pt): return i
    return None
rooms=[]  # (unit,type,face)
for l in L['labels']:
    fi=face_at(Point(l['at']))
    if fi is not None and 'unit' in l: rooms.append((l['unit'],l['type'],faces[fi],l['at']))
def rect_sides(f):
    r=f.minimum_rotated_rectangle
    cs=list(r.exterior.coords)
    a=math.hypot(cs[1][0]-cs[0][0],cs[1][1]-cs[0][1])
    b=math.hypot(cs[2][0]-cs[1][0],cs[2][1]-cs[1][1])
    return min(a,b),max(a,b),r.area
print("Rule14 proportion (bed/living short>=0.37 long):")
for u,t,f,at in rooms:
    if t in('bedroom','living'):
        s,l,_=rect_sides(f)
        if s/l<0.37: print("  FAIL",u,t,round(s/l,3))
print("Rule19 bath width (largest bath short>=1.26):")
byu=defaultdict(list)
for u,t,f,at in rooms:
    if t=='bathroom': byu[u].append(rect_sides(f)[0])
for u,ws in byu.items():
    if max(ws)<1.26: print("  FAIL",u,max(ws))
print("Rule20 kitchen shape (area/minrect>=0.759):")
for u,t,f,at in rooms:
    if t=='kitchen':
        s,l,ra=rect_sides(f)
        if f.area/ra<0.759: print("  FAIL",u,round(f.area/ra,3))
print("Rule28 kitchen proportion:")
liv={u:max(f.area for uu,t,f,at in rooms if uu==u and t=='living') for u in range(7)}
for u,t,f,at in rooms:
    if t=='kitchen':
        s,l,ra=rect_sides(f)
        # enclosed kitchen (wall to living) -> long<=2*short
        if l>2*s+0.01: print("  FAIL long/short",u,round(l/s,3))
print("Rule27 kitchen<=largest living:")
for u,t,f,at in rooms:
    if t=='kitchen' and f.area>liv[u]+0.01: print("  FAIL",u,f.area,liv[u])
print("Rule24 store<=0.72*smallest bed:")
for u in range(7):
    beds=[f.area for uu,t,f,at in rooms if uu==u and t=='bedroom']
    stores=[f.area for uu,t,f,at in rooms if uu==u and t=='storeroom']
    if beds and stores and max(stores)>0.72*min(beds)+0.01:
        print("  FAIL",u,max(stores),0.72*min(beds))
print("Rule30 >=3 beds -> >=2 baths:")
for u in range(7):
    nb=sum(1 for uu,t,f,at in rooms if uu==u and t=='bedroom')
    na=sum(1 for uu,t,f,at in rooms if uu==u and t=='bathroom')
    if nb>=3 and na<2: print("  FAIL",u,nb,na)
print("Rule12 bed/living>=10, Rule15 kit>=3.2, Rule16 bath>=1.2:")
for u,t,f,at in rooms:
    if t in('bedroom','living') and f.area<10: print("  FAIL12",u,t,f.area)
    if t=='kitchen' and f.area<3.2: print("  FAIL15",u,f.area)
    if t=='bathroom' and f.area<1.2: print("  FAIL16",u,f.area)
print("done")
