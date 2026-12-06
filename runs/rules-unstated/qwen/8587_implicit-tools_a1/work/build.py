import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split, unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
O = (0.0, 14.21)
dx, dy = 46.08, -14.21
n = math.hypot(dx, dy)
eu = (dx/n, dy/n); ev = (-eu[1], eu[0])
def W(p): return (O[0]+p[0]*eu[0]+p[1]*ev[0], O[1]+p[0]*eu[1]+p[1]*ev[1])
def L(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*eu[0]+y*eu[1], x*ev[0]+y*ev[1])

FAC = 0.3; TD = 0.2; TP = 0.12; TL = 0.15
CORES = []
for c in DATA['cores']:
    loc = [L(p) for p in c['polygon']]
    us = [p[0] for p in loc]; vs = [p[1] for p in loc]
    CORES.append(dict(type=c['type'], u0=min(us), u1=max(us), v0=min(vs), v1=max(vs), poly=Polygon(c['polygon'])))
ST = sorted([c for c in CORES if c['type']=='staircase'], key=lambda c:c['u0'])
EL = sorted([c for c in CORES if c['type']=='elevator'], key=lambda c:c['u0'])
pairs = [(s, min(EL, key=lambda e: abs((e['u0']+e['u1'])/2-(s['u0']+s['u1'])/2))) for s in ST]

def polys(g):
    o=[]
    if g.geom_type=='Polygon': o.append(g)
    elif g.geom_type in ('MultiPolygon','GeometryCollection'):
        for gg in g.geoms: o.extend(polys(gg))
    return o

def generate(params):
    walls=[]; labels=[]; doors=[]
    def wall(pts,t): walls.append((pts,t))
    def label(p,t,u=None): labels.append((p,t,u))
    def door(p,w,k): doors.append((p,w,k))
    def ring(c,t=TD):
        o=t/2; u0,u1,v0,v1=c['u0']-o,c['u1']+o,c['v0']-o,c['v1']+o
        wall([(u0,v0),(u1,v0),(u1,v1),(u0,v1),(u0,v0)],t)
    NW=1.5; NB=6.0; NT=8.7
    zones=[]
    for s,e in pairs:
        Lc,Rc=s['u0'],s['u1']; sb,stp=s['v0'],s['v1']
        ring(s)
        wall([(e['u0'],e['v0']),(e['u1'],e['v0'])],TD)
        wall([(Lc-TD/2,-0.1),(Lc-TD/2,sb-TD/2)],TD)
        wall([(Rc+TD/2,-0.1),(Rc+TD/2,NB)],TD)
        wall([(Rc+TD/2,NB),(Rc+NW,NB)],TD)
        wall([(Rc+NW,NB),(Rc+NW,NT)],TD)
        wall([(Rc+TD/2,NT),(Rc+NW,NT)],TD)
        door((Rc+TD/2,8.1),0.9,'room')
        door(((e['u0']+e['u1'])/2,e['v0']),0.9,'room')
        label(((Lc+Rc)/2,2.6),'corridor')
        zones.append(dict(L=Lc,R=Rc))
    L2,R2=zones[0]['L'],zones[0]['R']; L1,R1=zones[1]['L'],zones[1]['R']; L3,R3=zones[2]['L'],zones[2]['R']
    B2=(R2+L1)/2; B3=(R1+L3)/2
    wall([(B2,-0.1),(B2,13.1)],TD); wall([(B3,-0.1),(B3,13.1)],TD)

    def apt_notch(unit,uA,uB,g,d,wcol=2.9,ld=5.6):
        a,b=uA+TD/2,uB-TD/2; c=FAC+g+TL/2; x1=a+wcol; lv=d-ld
        wall([(x1,FAC+g),(b+0.1,FAC+g)],TL)
        wall([(x1,-0.1),(x1,d+0.4)],TP)
        label(((x1+b)/2,FAC+g/2),'balcony',unit); door(((x1+b)/2,FAC+g),0.8,'room')
        wall([(a-0.1,2.9),(x1,2.9)],TP)
        wall([(a-0.1,4.4),(a+1.7,4.4)],TP)
        wall([(a+1.7,2.9),(a+1.7,4.4)],TP)
        wall([(a-0.1,NT),(x1,NT)],TP)
        wall([(x1,lv),(b+0.1,lv)],0.0)
        label((a+wcol/2,1.6),'bathroom',unit)
        label((a+0.85,3.65),'storeroom',unit)
        label((a+wcol/2,5.2),'corridor',unit)
        label((a+wcol/2,(NT+d)/2),'bedroom',unit)
        label(((x1+b)/2,(lv+d)/2),'living',unit)
        label(((x1+b)/2,(c+lv)/2),'kitchen',unit)
        door((a+2.3,2.9),0.8,'room'); door((a+1.7,3.65),0.7,'room')
        door((x1,5.2),0.85,'room'); door((x1,(NT+d)/2+0.3),0.85,'room')
        door((uA,5.2),1.0,'entrance')

    def apt_full(unit,uA,uB,g,d,wcol=2.9,custom=False,compact=False):
        a,b=uA+TD/2,uB-TD/2; c=FAC+g+TL/2; x1=b-wcol; lv=d-5.6
        wall([(a-0.1,FAC+g),(x1,FAC+g)],TL)
        wall([(x1,-0.1),(x1,d+0.4)],TP)
        label(((a+x1)/2,FAC+g/2),'balcony',unit); door(((a+x1)/2,FAC+g),0.8,'room')
        if custom:
            wall([(x1,2.6),(b+0.1,2.6)],TP)
            wall([(b-1.7,2.6),(b-1.7,3.8)],TP)
            wall([(b-1.7,3.8),(b+0.1,3.8)],TP)
            wall([(x1,d-4.3),(b+0.1,d-4.3)],TP)
            wall([(a-0.1,d-5.0),(x1,d-5.0)],0.0)
            label((b-wcol/2,1.45),'bathroom',unit); label((b-0.85,3.2),'storeroom',unit)
            label((b-wcol/2,(3.8+d-4.3)/2),'corridor',unit)
            label((b-wcol/2,(d-4.3+d)/2),'bedroom',unit)
            label(((a+x1)/2,(d-5.0+d)/2),'living',unit); label(((a+x1)/2,(c+d-5.0)/2),'kitchen',unit)
            door((b-2.3,2.6),0.8,'room'); door((b-1.7,3.2),0.7,'room')
            door((x1,4.9),0.85,'room'); door((b-1.0,d-4.3),0.85,'room')
        elif compact:
            wall([(x1,2.9),(b+0.1,2.9)],TP)
            wall([(b-1.7,2.9),(b-1.7,4.4)],TP)
            wall([(b-1.7,4.4),(b+0.1,4.4)],TP)
            wall([(x1,lv),(b+0.1,lv)],TP)
            wall([(a-0.1,lv),(x1,lv)],0.0)
            label((b-wcol/2,1.6),'bathroom',unit); label((b-0.85,3.65),'storeroom',unit)
            label((b-wcol/2,(4.4+lv)/2),'corridor',unit)
            label((b-wcol/2,(lv+d)/2),'bedroom',unit)
            label(((a+x1)/2,(lv+d)/2),'living',unit); label(((a+x1)/2,(c+lv)/2),'kitchen',unit)
            door((b-2.3,2.9),0.8,'room'); door((b-1.7,3.65),0.7,'room')
            door((x1,5.2),0.85,'room'); door((x1,d-2.0),0.85,'room')
        else:
            wall([(x1,2.9),(b+0.1,2.9)],TP)
            wall([(b-1.7,2.9),(b-1.7,4.4)],TP)
            wall([(b-1.7,4.4),(b+0.1,4.4)],TP)
            wall([(x1,lv),(b+0.1,lv)],TP)
            wall([(x1,d-4.3),(b+0.1,d-4.3)],TP)
            wall([(a-0.1,lv),(x1,lv)],0.0)
            label((b-wcol/2,1.6),'bathroom',unit); label((b-0.85,3.65),'storeroom',unit)
            label((b-wcol/2,(4.4+lv)/2),'corridor',unit)
            label((b-wcol/2,(lv+d-4.3)/2),'storeroom',unit)
            label((b-wcol/2,(d-4.3+d)/2),'bedroom',unit)
            label(((a+x1)/2,(lv+d)/2),'living',unit); label(((a+x1)/2,(c+lv)/2),'kitchen',unit)
            door((b-2.3,2.9),0.8,'room'); door((b-1.7,3.65),0.7,'room')
            door((x1,5.2),0.85,'room'); door((b-1.0,lv),0.7,'room'); door((x1,d-2.0),0.85,'room')
        door((uB,4.9 if custom else 5.2),1.0,'entrance')

    def apt_small(unit,uA,uB,g,d,wcol=2.9,ld=5.6):
        # full-width loggia; entrance RIGHT; bath/hall/bedroom right column above loggia
        a,b=uA+TD/2,uB-TD/2; c=FAC+g+TL/2; x1=b-wcol; lv=d-ld
        wall([(a-0.1,FAC+g),(b+0.1,FAC+g)],TL)
        wall([(x1,FAC+g),(x1,d+0.4)],TP)
        label(((a+b)/2,FAC+g/2),'balcony',unit); door(((a+x1)/2,FAC+g),0.8,'room')
        wall([(x1,c+2.2),(b+0.1,c+2.2)],TP)
        wall([(x1,d-4.3),(b+0.1,d-4.3)],TP)
        wall([(a-0.1,lv),(x1,lv)],0.0)
        label((b-wcol/2,(c+c+2.2)/2),'bathroom',unit)
        label((b-wcol/2,(c+2.2+d-4.3)/2),'corridor',unit)
        label((b-wcol/2,(d-4.3+d)/2),'bedroom',unit)
        label(((a+x1)/2,(lv+d)/2),'living',unit)
        label(((a+x1)/2,(c+lv)/2),'kitchen',unit)
        door((b-1.0,c+2.2),0.8,'room')
        door((b-1.0,d-4.3),0.85,'room')
        door((x1,(c+2.2+lv)/2),0.85,'room')
        door((uB,(c+2.2+d-4.3)/2),1.0,'entrance')

    apt_full(1,-0.4,L2-TD/2,params['g1'],10.36,custom=True)
    apt_notch(0,R2+TD/2,B2,params['g0'],12.49)
    apt_full(2,B2,L1-TD/2,params['g2'],12.49)
    apt_notch(3,R1+TD/2,B3,params['g3'],12.49,ld=4.0)
    apt_small(4,B3,L3-TD/2,params['g4'],12.49)
    apt_notch(5,R3+TD/2,48.22,params['g5'],12.43)
    return walls,labels,doors

def evaluate(params, verbose=False):
    walls,labels,doors = generate(params)
    interior = OUT.buffer(-FAC)
    wb=[]; zero=[]
    for pts,t in walls:
        wp=[W(p) for p in pts]
        if t>0: wb.append(LineString(wp).buffer(t/2,cap_style=2))
        else: zero.append(LineString(wp))
    wall_band=unary_union(wb)
    core_solid=unary_union([c['poly'] for c in CORES])
    free=interior.difference(wall_band).difference(core_solid)
    for zl in zero:
        nxt=[]
        for poly in polys(free):
            try: nxt.extend(polys(split(poly,zl)))
            except Exception: nxt.append(poly)
        free=unary_union(nxt)
    cells=polys(free)
    unit_area={}; unlabeled=[]; celllabel={}
    for i,cell in enumerate(cells):
        hit=None
        for p,t,u in labels:
            if cell.contains(Point(W(p))): hit=(t,u); break
        if hit is None:
            if cell.area>0.05: unlabeled.append((round(cell.area,2),[round(x,2) for x in L(cell.centroid.coords[0])]))
            continue
        celllabel[i]=hit
        t,u=hit
        if u is not None and t!='balcony': unit_area[u]=unit_area.get(u,0)+cell.area
    targets={p['unit_index']:p['net_area'] for p in DATA['programme']}
    covered=OUT.area-sum(c.area for i,c in enumerate(cells) if i not in celllabel)
    cov=100*covered/OUT.area
    # door connectivity
    door_issues=[]
    for p,w,k in doors:
        wp=W(p); best=None
        for pts,t in walls:
            ls=LineString([W(q) for q in pts])
            if ls.distance(Point(wp))<0.06:
                dd=ls.project(Point(wp)); p1=ls.interpolate(max(0,dd-0.05)); p2=ls.interpolate(min(ls.length,dd+0.05))
                vx,vy=p2.x-p1.x,p2.y-p1.y; nn=math.hypot(vx,vy); nx,ny=-vy/nn,vx/nn
                best=(t,nx,ny,t/2+0.04); break
        if best is None: door_issues.append(('NOWALL',[round(x,2) for x in p])); continue
        t,nx,ny,off=best; sides=[]
        for s in (1,-1):
            q=Point(wp[0]+s*nx*off,wp[1]+s*ny*off); found='out'
            for c in CORES:
                if c['poly'].contains(q): found=c['type']; break
            else:
                for i,cell in enumerate(cells):
                    if cell.contains(q):
                        found=(f'{celllabel[i][0]}{celllabel[i][1]}' if i in celllabel else 'UNLAB'); break
            sides.append(found)
        if k=='entrance':
            pub=[s for s in sides if s=='corridorNone']
            priv=[s for s in sides if s.startswith('corridor') and s!='corridorNone']
            if not (pub and priv): door_issues.append(('ENTRANCE',sides,[round(x,2) for x in p]))
        else:
            if 'UNLAB' in sides or 'out' in sides: door_issues.append(('ROOM',sides,[round(x,2) for x in p]))
    if verbose:
        print('cells',len(cells),'coverage %.2f'%cov)
        print('unlabeled',unlabeled)
        for u in sorted(targets):
            got=unit_area.get(u,0); print(f'unit {u}: {got:6.2f} target {targets[u]} err {100*(got-targets[u])/targets[u]:+5.1f}%')
        print('door issues',door_issues)
    return unit_area,cov,unlabeled,door_issues,(walls,labels,doors)

def write_layout(walls,labels,doors):
    def rnd(p): return [round(p[0],2),round(p[1],2)]
    out=dict(facade=FAC,walls=[],labels=[],doors=[])
    for pts,t in walls: out['walls'].append(dict(path=[rnd(W(p)) for p in pts],thickness=t))
    for p,t,u in labels:
        d=dict(at=rnd(W(p)),type=t)
        if u is not None: d['unit']=u
        out['labels'].append(d)
    for p,w,k in doors: out['doors'].append(dict(at=rnd(W(p)),width=w,kind=k))
    json.dump(out,open('/home/agent/work/layout.json','w'))

if __name__=='__main__':
    params=json.load(open('/home/agent/work/params.json'))
    ua,cov,unl,di,geom=evaluate(params,verbose=True)
    write_layout(*geom)
