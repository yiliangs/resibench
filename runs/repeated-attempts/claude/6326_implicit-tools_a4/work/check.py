import sys, json
exec(open('build.py').read())
r2=lambda p:[round(p[0],2),round(p[1],2)]
out={"facade":F,
 "walls":[{"path":[r2(tg(p)) for p in path],"thickness":t} for path,t in W],
 "labels":[dict({"at":r2(tg(at)),"type":ty},**({"unit":u} if u is not None else {})) for at,ty,u in L],
 "doors":[{"at":r2(tg(at)),"width":wd,"kind":k} for at,wd,k in D]}
json.dump(out,open('layout.json','w'))
# emulate in global
outline=Polygon(d['outline'])
inner=outline.buffer(-F,join_style=2)
cores=[]
for co in d['cores']:
    pg=co['polygon']; cores.append(Polygon(pg['exterior'],pg.get('holes',[])) if isinstance(pg,dict) else Polygon(pg))
bands=[]; lines=[]
for wl in out['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: bands.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    lines.append(ls)
free=inner.difference(unary_union(bands+cores))
# split by zero-thickness lines
zero=[LineString(wl['path']) for wl in out['walls'] if wl['thickness']==0]
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
if zero:
    allp=[]
    for pc in pieces:
        cur=[pc]
        for z in zero:
            nxt=[]
            for q in cur: nxt+=list(shapely.ops.split(q,z).geoms)
            cur=nxt
        allp+=cur
    pieces=allp
pieces=[p for p in pieces if p.area>0.01]
areas={}; used=set(); rooms=[]
for lb in out['labels']:
    pt=Point(lb['at']); hit=[i for i,p in enumerate(pieces) if p.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',lb,hit); continue
    i=hit[0]
    if i in used: print('DUP LABEL',lb)
    used.add(i); rooms.append((pieces[i],lb))
    u=lb.get('unit','pub'); areas.setdefault(u,[]).append((lb['type'],round(pieces[i].area,1)))
for u in sorted(areas,key=str):
    tot=sum(a for _,a in areas[u])
    tgt=[p['net_area'] for p in d['programme'] if p['unit_index']==u]
    print(u,round(tot,1),tgt,areas[u])
for i,p in enumerate(pieces):
    if i not in used: 
        c=p.representative_point(); print('unlabelled',round(p.area,2),[round(a,2) for a in tl((c.x,c.y))])
# doors: check in some wall
for dr in out['doors']:
    pt=Point(dr['at'])
    if not any(b.buffer(0.01).contains(pt) for b in bands): print('DOOR not in wall',dr)
# render local
S=20
us=np.arange(-0.5,48.5,1/S); vs=np.arange(-0.5,14.5,1/S)
UU,VV=np.meshgrid(us,vs[::-1])
GX=O[0]+UU*c-VV*s; GY=O[1]+UU*s+VV*c
img=np.full(UU.shape+(3,),255,np.uint8)
cols={'living':(255,220,150),'kitchen':(255,180,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'dining':(255,240,180)}
for p,lb in rooms:
    m=shapely.contains_xy(p,GX,GY); col=cols[lb['type']]
    if 'unit' not in lb: col=(120,200,120)
    img[m]=col
for cp in cores: img[shapely.contains_xy(cp,GX,GY)]=(90,90,90)
img[shapely.contains_xy(unary_union(bands),GX,GY)]=(0,0,0)
img[shapely.contains_xy(outline.difference(inner),GX,GY)]=(60,0,0)
for dr in out['doors']:
    pt=Point(dr['at']).buffer(dr['width']/2)
    img[shapely.contains_xy(pt,GX,GY)&shapely.contains_xy(unary_union(bands),GX,GY)]=(255,0,0)
for lb in out['labels']:
    u,v=tl(lb['at']); i=int((14.5-v)*S); j=int((u+0.5)*S); img[i-2:i+3,j-2:j+3]=(255,0,255)
from png import write_png
write_png('plan.png',img)
