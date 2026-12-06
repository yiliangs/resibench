import json, math
from shapely.geometry import Point
from frame import OUTLINE, CORES, DATA
from engine import regions
from draw_plate import draw

obj=json.load(open('/home/agent/work/layout.json'))
walls=obj['walls'];labels=obj['labels'];doors=obj['doors'];FAC=obj['facade']

def nearest_wall_dir(p):
    best=None;bd=1e9
    for w in walls:
        path=w['path']
        for i in range(len(path)-1):
            a=path[i];b=path[i+1]
            dx,dy=b[0]-a[0],b[1]-a[1];L2=dx*dx+dy*dy
            if L2==0:continue
            t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L2))
            px,py=a[0]+t*dx,a[1]+t*dy
            d=math.hypot(p[0]-px,p[1]-py)
            if d<bd:bd=d;best=(dx,dy,w['thickness'])
    return best,bd

regs=regions(OUTLINE,FAC,walls,CORES)
interior=OUTLINE.buffer(-FAC)
lab_reg=[]
for L in labels:
    p=Point(L['at']);hit=None
    for i,r in enumerate(regs):
        if r.covers(p):hit=i;break
    lab_reg.append(hit)
reg_label={ri:L for L,ri in zip(labels,lab_reg) if ri is not None}
def reg_of_point(p):
    for i,r in enumerate(regs):
        if r.covers(p):return i
    return None
adj={i:set() for i in range(len(regs))};door_info=[]
for d in doors:
    p=d['at'];(dx,dy,t),dist=nearest_wall_dir(p)
    L=math.hypot(dx,dy);nx,ny=-dy/L,dx/L;off=t/2+0.06
    r1=reg_of_point(Point(p[0]+nx*off,p[1]+ny*off));r2=reg_of_point(Point(p[0]-nx*off,p[1]-ny*off))
    door_info.append((d,r1,r2,dist))
    if r1 is not None and r2 is not None:adj[r1].add(r2);adj[r2].add(r1)
public_regs=[ri for ri,L in reg_label.items() if L['type']=='corridor' and 'unit' not in L]
print("labels without region:",[L for L,ri in zip(labels,lab_reg) if ri is None])
print("doors off wall:",[(d['at'],round(dist,2)) for d,r1,r2,dist in door_info if dist>0.15])
print("doors not connecting two regions:",[d['at'] for d,r1,r2,dist in door_info if r1 is None or r2 is None or r1==r2])
allok=True
for u in range(DATA['units']):
    urs=[ri for ri,L in reg_label.items() if L.get('unit')==u]
    seen={urs[0]};stack=[urs[0]]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in urs and y not in seen:seen.add(y);stack.append(y)
    conn=seen==set(urs)
    ent=any((r1 in urs and r2 in public_regs) or (r2 in urs and r1 in public_regs) for d,r1,r2,dist in door_info if d['kind']=='entrance')
    print(f"unit{u}: rooms={len(urs)} connected={conn} entrance={ent}")
    allok&=conn and ent
for pr in public_regs:
    touch=[i for i,c in enumerate(CORES) if DATA['cores'][i]['type']=='staircase' and regs[pr].boundary.intersection(c.boundary).length>0.3]
    print("corridor touches staircases:",touch)
# windows
nowin=[]
for ri,L in reg_label.items():
    if L['type'] in ('living','bedroom'):
        ln=regs[ri].boundary.intersection(interior.boundary.buffer(0.05)).length
        if ln<0.8:nowin.append((L.get('unit'),L['type'],round(ln,2)))
print("habitable rooms lacking window:",nowin)
# programme + area
for u in range(DATA['units']):
    types=[L['type'] for L in labels if L.get('unit')==u]
    rooms=types.count('living')+types.count('bedroom')+0.5*types.count('kitchen')
    area=sum(regs[ri].area for ri,L in reg_label.items() if L.get('unit')==u)
    tgt=DATA['programme'][u]
    print(f"unit{u}: rooms={rooms}/{tgt['rooms']} area={area:.2f}/{tgt['net_area']}")
print("ALL CONNECTIVITY OK:",allok)
draw('/home/agent/work/final.png',walls=walls,labels=labels,doors=doors,frame=False,scale=26)
print("rendered final.png")
