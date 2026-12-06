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
rooms=[]
for l in L['labels']:
    fi=face_at(Point(l['at']))
    if fi is not None and 'unit' in l: rooms.append((l['unit'],l['type'],faces[fi]))

# Rule 17 angle regularity
oc=list(O.exterior.coords)
edges=[]
for i in range(len(oc)-1):
    dx=oc[i+1][0]-oc[i][0]; dy=oc[i+1][1]-oc[i][1]; Ln=math.hypot(dx,dy)
    if Ln>0.01: edges.append((math.degrees(math.atan2(dy,dx))%90, Ln))
total=sum(l for _,l in edges)
# find main direction: cluster mod90 within 5 deg covering >=10%
best=None
for ang,_ in edges:
    s=sum(l for a,l in edges if min(abs(a-ang),90-abs(a-ang))<=5)
    if best is None or s>best[1]: best=(ang,s)
main=best[0]
print("main dir mod90",round(main,2),"coverage",round(best[1]/total,3))
def angdiff(a,b):
    d=abs(a-b)%90; return min(d,90-d)
aligned=0; tot=0
for u,t,f in rooms:
    cs=list(f.exterior.coords)
    for i in range(len(cs)-1):
        dx=cs[i+1][0]-cs[i][0]; dy=cs[i+1][1]-cs[i][1]; Ln=math.hypot(dx,dy)
        if Ln>0.5:
            tot+=Ln
            a=math.degrees(math.atan2(dy,dx))%90
            if angdiff(a,main)<=2: aligned+=Ln
print("Rule17 aligned fraction",round(aligned/tot,3),"(need>=0.732)")

# Rule 21 glazing
ob=O.boundary
print("Rule21 glazing (1.4*facade>=area/10):")
for u,t,f in rooms:
    if t in('bedroom','living'):
        fac=f.boundary.intersection(ob.buffer(0.31)).length
        if 1.4*fac < f.area/10 - 0.01: print("  FAIL",u,t,round(fac,2),round(f.area,2))

# Rule 31 bath door faces entrance
def wall_dir(pt):
    for w in L['walls']:
        ls=LineString(w['path'])
        if ls.distance(pt)<0.06:
            cs=w['path']; dx=cs[-1][0]-cs[0][0]; dy=cs[-1][1]-cs[0][1]
            return math.degrees(math.atan2(dy,dx))%180
    return None
ent={}; baths=defaultdict(list)
for d in L['doors']:
    pt=Point(d['at']); fi=face_at(pt)
    # find unit of door via adjacent face
    u=None
    for off in [(0.2,0),(-0.2,0),(0,0.2),(0,-0.2)]:
        f2=face_at(Point(d['at'][0]+off[0],d['at'][1]+off[1]))
        if f2 is not None:
            for uu,t,f in rooms:
                if f is faces[f2]: u=uu
            if u is not None: break
    if d['kind']=='entrance' and u is not None: ent[u]=d
    if d['kind']=='room' and u is not None:
        # bath door if adjacent face is bathroom
        for off in [(0.2,0),(-0.2,0),(0,0.2),(0,-0.2)]:
            f2=face_at(Point(d['at'][0]+off[0],d['at'][1]+off[1]))
            if f2 is not None:
                for uu,t,f in rooms:
                    if uu==u and t=='bathroom' and f is faces[f2]: baths[u].append(d)
print("Rule31 bath door facing entrance:")
for u,d in ent.items():
    edir=wall_dir(Point(d['at']))
    if edir is None: continue
    # entrance normal into unit: pick normal pointing to unit face
    nx,ny=-math.sin(math.radians(edir)),math.cos(math.radians(edir))
    # determine inward sign
    p1=Point(d['at'][0]+nx*0.3,d['at'][1]+ny*0.3)
    f1=face_at(p1)
    inward = 1 if (f1 is not None and any(f is faces[f1] and uu==u for uu,t,f in rooms)) else -1
    nx*=inward; ny*=inward
    for bd in baths.get(u,[]):
        vx=bd['at'][0]-d['at'][0]; vy=bd['at'][1]-d['at'][1]
        proj=vx*nx+vy*ny
        perp=abs(-vx*ny+vy*nx)
        if 0<proj<2 and perp<(bd['width']/2+0.3):
            bdir=wall_dir(Point(bd['at']))
            if bdir is not None:
                dd=abs(edir-bdir)%180; dd=min(dd,180-dd)
                if dd<=20: print("  FAIL",u,"proj",round(proj,2),"perp",round(perp,2),"ang",round(dd,1))
print("done")
