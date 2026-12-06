import math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from frame import OF, CF, DATA
from engine import regions, wall_band
import layout_build as LB

def nearest_wall_dir(p, walls):
    best=None;bd=1e9
    for w in walls:
        path=w['path']
        for i in range(len(path)-1):
            a=path[i];b=path[i+1]
            dx,dy=b[0]-a[0],b[1]-a[1];L2=dx*dx+dy*dy
            if L2==0:continue
            t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L2
            t=max(0,min(1,t))
            px,py=a[0]+t*dx,a[1]+t*dy
            d=math.hypot(p[0]-px,p[1]-py)
            if d<bd:bd=d;best=(dx,dy,w['thickness'])
    return best,bd

def check():
    walls,labels,doors=LB.build(LB.P)
    regs=regions(OF,LB.FAC,walls,CF)
    interior=OF.buffer(-LB.FAC)
    facade_band=OF.difference(interior)
    # map label->region
    lab_reg=[]
    for L in labels:
        p=Point(L['at']);hit=None
        for i,r in enumerate(regs):
            if r.covers(p):hit=i;break
        lab_reg.append(hit)
    def reg_of_point(p):
        for i,r in enumerate(regs):
            if r.covers(p):return i
        return None
    # door adjacency
    adj={i:set() for i in range(len(regs))}
    door_info=[]
    for d in doors:
        p=d['at'];(dx,dy,t),dist=nearest_wall_dir(p,walls)
        L=math.hypot(dx,dy);nx,ny=-dy/L,dx/L
        off=t/2+0.06
        r1=reg_of_point(Point(p[0]+nx*off,p[1]+ny*off))
        r2=reg_of_point(Point(p[0]-nx*off,p[1]-ny*off))
        door_info.append((d,r1,r2,dist))
        if r1 is not None and r2 is not None:
            adj[r1].add(r2);adj[r2].add(r1)
    # region -> label
    reg_label={}
    for L,ri in zip(labels,lab_reg):
        if ri is not None:reg_label[ri]=L
    public_regs=[ri for ri,L in reg_label.items() if L['type']=='corridor' and 'unit' not in L]
    # connectivity per unit
    print("=== DOOR CHECK ===")
    for d,r1,r2,dist in door_info:
        n1=reg_label.get(r1,{});n2=reg_label.get(r2,{})
        flag='' if dist<0.2 else '  <-- door not on wall?'
        print(f"  {d['kind']:8s} w{d['width']} at {d['at']} -> {n1.get('type','?')}{n1.get('unit','')} | {n2.get('type','?')}{n2.get('unit','')}{flag}")
    print("=== UNIT CONNECTIVITY ===")
    for u in range(DATA['units']):
        urs=[ri for ri,L in reg_label.items() if L.get('unit')==u]
        # BFS within unit using room doors (adj), must all connect
        if not urs:continue
        seen={urs[0]};stack=[urs[0]]
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y in urs and y not in seen:seen.add(y);stack.append(y)
        ok=seen==set(urs)
        # entrance: any unit region adjacent to public reg via entrance door
        ent=False
        for d,r1,r2,dist in door_info:
            if d['kind']!='entrance':continue
            if (r1 in urs and r2 in public_regs) or (r2 in urs and r1 in public_regs):ent=True
        print(f"  unit{u}: rooms={len(urs)} connected={ok} entrance_to_corridor={ent}")
        if not ok:
            print("     disconnected:",[reg_label[r]['type'] for r in set(urs)-seen])
    # public corridor connectivity + stair access
    print("=== CORRIDOR / EGRESS ===")
    for pr in public_regs:
        # stair core adjacency: corridor region touches staircase core boundary
        touch=[]
        for i,c in enumerate(CF):
            if DATA['cores'][i]['type']=='staircase':
                inter=regs[pr].boundary.intersection(c.boundary)
                if inter.length>0.3:touch.append(i)
        print(f"  public corridor region area={regs[pr].area:.1f} touches staircases {touch}")
    # windows for habitable rooms
    print("=== FACADE ACCESS (habitable) ===")
    for ri,L in reg_label.items():
        if L['type'] in ('living','bedroom','kitchen'):
            ln=regs[ri].boundary.intersection(interior.boundary.buffer(0.05)).length
            print(f"  u{L.get('unit')} {L['type']:8s} facade_len={ln:.2f} {'OK' if ln>0.8 else 'NO WINDOW!'}")
    # programme
    print("=== PROGRAMME ===")
    for u in range(DATA['units']):
        types=[L['type'] for L in labels if L.get('unit')==u]
        liv=types.count('living');bed=types.count('bedroom');kit=types.count('kitchen')
        rooms=liv+bed+0.5*kit
        tgt=DATA['programme'][u]['rooms']
        print(f"  unit{u}: living={liv} bed={bed} kitchen={kit} -> {rooms} rooms (target {tgt}) {'OK' if abs(rooms-tgt)<0.01 else 'MISMATCH'}")

if __name__=='__main__':
    check()
