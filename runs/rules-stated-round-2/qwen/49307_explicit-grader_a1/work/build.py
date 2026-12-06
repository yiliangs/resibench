import json, math
from shapely.geometry import Polygon, box, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
fr = json.load(open('/home/agent/work/frame.json'))
th = math.radians(fr['theta']); c, s = math.cos(th), math.sin(th)
ox, oy = fr['ox'], fr['oy']
def W(u, v):
    x, y = u + ox, v + oy
    return (x*c - y*s, x*s + y*c)
def L(x, y):
    return (x*c + y*s - ox, -x*s + y*c - oy)
outline = Polygon([L(*p) for p in inp['outline']])
cores = []
for cc in inp['cores']:
    e = [L(*p) for p in cc['polygon']['exterior']]
    h = [[L(*p) for p in ring] for ring in cc['polygon'].get('holes', [])]
    cores.append(Polygon(e, h))
FAC = 0.3

rooms = []  # (name, unit, type, poly)
def add(name, unit, typ, poly):
    rooms.append([name, unit, typ, poly])
def B(u0,v0,u1,v1): return box(u0,v0,u1,v1)

# ---- Unit 0 (bottom, 4.5) ----
add('u0_hall',0,'corridor',B(5.5,4.4,6.8,11.04))
add('u0_bedA',0,'bedroom',B(0.0,0.4,6.8,4.4))
u0_bedB = B(0.0,4.4,5.5,8.0).difference(B(0.0,6.2,2.5,8.0))
add('u0_bedB',0,'bedroom',u0_bedB)
add('u0_store',0,'storeroom',B(0.0,6.2,2.5,8.0))
add('u0_living',0,'living',B(6.8,0.4,13.4,5.2))
add('u0_kitchen',0,'kitchen',B(6.8,5.2,10.0,7.2))
add('u0_bath1',0,'bathroom',B(6.8,7.2,10.0,9.0))
add('u0_bath2',0,'bathroom',B(6.8,9.0,10.0,11.04))
add('u0_bedC',0,'bedroom',B(10.0,5.2,13.4,11.04))
# ---- Unit 2 (left middle, 3.5) ----
add('u2_hall',2,'corridor',B(4.45,8.0,5.5,20.0))
add('u2_bedA',2,'bedroom',B(0.0,8.0,4.45,12.5))
add('u2_bedB',2,'bedroom',B(0.0,12.5,4.45,16.0))
add('u2_store',2,'storeroom',B(0.0,16.0,2.0,18.0))
add('u2_bath1',2,'bathroom',B(2.0,16.0,4.45,18.0))
add('u2_bath2',2,'bathroom',B(0.0,18.0,4.45,20.0))
add('u2_kitchen',2,'kitchen',B(3.0,24.0,5.5,26.0))
add('u2_balcony',2,'balcony',B(0.0,26.0,5.5,33.0))
u2_live = B(0.0,20.0,5.5,26.0).difference(B(3.0,24.0,5.5,26.0))
add('u2_living',2,'living',u2_live)
# ---- Unit 3 (right middle, 3.5) ----
add('u3_hall',3,'corridor',B(5.5,13.64,6.8,22.0))
add('u3_bedA',3,'bedroom',B(6.8,13.64,13.4,17.2))
add('u3_bedB',3,'bedroom',B(6.8,17.2,13.4,20.0))
add('u3_bath1',3,'bathroom',B(6.8,20.0,8.8,22.0))
add('u3_store',3,'storeroom',B(8.8,20.0,13.4,22.0))
add('u3_kitchen',3,'kitchen',B(10.5,24.5,13.4,26.5))
add('u3_balcony',3,'balcony',unary_union([B(5.5,26.5,7.8,33.0),B(7.8,26.5,13.4,28.14)]))
u3_live = B(5.5,22.0,13.4,26.5).difference(B(10.5,24.5,13.4,26.5))
add('u3_living',3,'living',u3_live)
# ---- Unit 1 (top, 4.5) ----
add('u1_hall',1,'corridor',B(6.0,33.0,7.8,38.5))
add('u1_bedA',1,'bedroom',B(0.0,37.4,6.0,41.4))
u1_bedB = unary_union([B(2.5,34.4,6.0,37.4),B(0.0,35.5,2.5,37.4)])
add('u1_bedB',1,'bedroom',u1_bedB)
add('u1_store',1,'storeroom',B(0.0,33.0,2.5,35.5))
add('u1_bath1',1,'bathroom',B(2.5,33.0,6.0,34.4))
add('u1_living',1,'living',B(7.8,30.73,13.4,36.3))
add('u1_kitchen',1,'kitchen',B(7.8,36.3,9.68,38.5))
add('u1_bath2',1,'bathroom',B(6.0,38.5,9.68,41.4))
add('u1_bedC',1,'bedroom',unary_union([B(9.68,36.3,13.4,37.12),B(9.68,37.12,13.4,41.4)]))
# ---- public corridor ----
add('cor_beside',None,'corridor',B(5.5,11.04,7.79,13.64))

open_pairs = {frozenset(p) for p in [
    ('u0_kitchen','u0_living'),('u0_kitchen','u0_hall'),
    ('u2_kitchen','u2_living'),('u2_hall','u2_living'),
    ('u3_kitchen','u3_living'),
    ('u1_kitchen','u1_living'),('u1_kitchen','u1_hall'),
]}
allsp = [{'name':n,'unit':u,'type':t,'poly':p} for n,u,t,p in rooms]
allsp += [{'name':'core%d'%i,'unit':'core','type':'core','poly':p} for i,p in enumerate(cores)]

def classify(a,b):
    ua,ub=a['unit'],b['unit']
    if ua=='core' or ub=='core':
        other=b if ua=='core' else a
        return 0.0 if other['unit'] is None else 0.2
    if ua is None and ub is None: return 0.0
    if ua is None or ub is None: return 0.2
    if ua!=ub: return 0.2
    if frozenset((a['name'],b['name'])) in open_pairs: return 0.0
    return 0.12

def ek(p,q):
    p=(round(p[0],3),round(p[1],3));q=(round(q[0],3),round(q[1],3))
    return tuple(sorted([p,q]))
def rings(poly):
    if poly.geom_type=='Polygon':
        yield list(poly.exterior.coords)
        for h in poly.interiors: yield list(h.coords)
    else:
        for g in poly.geoms:
            yield from rings(g)
# collect all vertices to split edges where neighbours change
verts=set()
for a in allsp:
    for co in rings(a['poly']):
        for p in co: verts.add((round(p[0],4),round(p[1],4)))
verts=list(verts)
def split_pts(p,q):
    dx,dy=q[0]-p[0],q[1]-p[1];L2=dx*dx+dy*dy
    if L2<1e-12:return [p,q]
    ts=[0.0,1.0]
    for v in verts:
        t=((v[0]-p[0])*dx+(v[1]-p[1])*dy)/L2
        if 1e-6<t<1-1e-6:
            px,py=p[0]+t*dx,p[1]+t*dy
            if abs(v[0]-px)<1e-4 and abs(v[1]-py)<1e-4: ts.append(t)
    ts=sorted(set(round(t,6) for t in ts))
    return [(p[0]+t*dx,p[1]+t*dy) for t in ts]
def room_at(pt, exclude):
    for j,b in enumerate(allsp):
        if j!=exclude and b['poly'].covers(pt): return j,b
    return None,None
seen={};rep={}
for i,a in enumerate(allsp):
    for co in rings(a['poly']):
        for k in range(len(co)-1):
            p,q=co[k],co[k+1]
            pts=split_pts(p,q)
            for m in range(len(pts)-1):
                pp,qq=pts[m],pts[m+1]
                mx,my=(pp[0]+qq[0])/2,(pp[1]+qq[1])/2
                dx,dy=qq[0]-pp[0],qq[1]-pp[1];ln=math.hypot(dx,dy)
                if ln<1e-4:continue
                nx,ny=dy/ln,-dx/ln
                j1,b1=room_at(Point(mx+nx*0.02,my+ny*0.02),i)
                j2,b2=room_at(Point(mx-nx*0.02,my-ny*0.02),i)
                cands=[x for x in (b1,b2) if x is not None]
                if not cands:continue
                # the two sides: one is room a (or same), other is neighbour
                nb=None
                for b in cands:
                    if b['name']!=a['name']:nb=b;break
                if nb is None:continue
                t=classify(a,nb);key=ek(pp,qq)
                if key in seen:
                    seen[key]=0.0 if (t==0 or seen[key]==0) else max(seen[key],t)
                else:
                    seen[key]=t;rep[key]=(pp,qq)
final_walls=[([list(rep[k][0]),list(rep[k][1])],t) for k,t in seen.items()]

inner=outline.buffer(-FAC,join_style=2)
labels=[]
for n,u,t,p in rooms:
    pp=p.intersection(inner)
    pt=pp.representative_point()
    labels.append({'at':[pt.x,pt.y],'type':t,'unit':u,'_name':n,'_area':pp.area})

doors_d=[
    (6.15,11.04,1.0,'entrance'),(5.5,12.3,1.0,'entrance'),(6.5,13.64,1.0,'entrance'),(8.45,30.80,1.0,'entrance'),
    # unit0
    (6.8,4.8,0.9,'room'),(6.0,4.4,0.9,'room'),(5.5,5.5,0.9,'room'),(6.8,8.0,0.9,'room'),
    (6.8,10.0,0.9,'room'),(11.5,5.2,0.9,'room'),(2.5,7.0,0.9,'room'),
    # unit2
    (4.45,10.2,0.9,'room'),(4.45,14.2,0.9,'room'),
    (4.45,17.0,0.9,'room'),(4.45,19.0,0.9,'room'),(2.0,17.0,0.9,'room'),(1.5,26.0,0.9,'room'),
    # unit3
    (6.8,15.5,0.9,'room'),(6.8,18.5,0.9,'room'),(6.8,21.0,0.9,'room'),(11.0,22.0,0.9,'room'),
    (6.5,22.0,0.9,'room'),(6.5,26.5,0.9,'room'),
    # unit1
    (7.8,34.5,0.9,'room'),(6.0,38.0,0.9,'room'),(6.0,36.0,0.9,'room'),(6.0,33.7,0.9,'room'),
    (7.0,38.5,0.9,'room'),(11.5,36.3,0.9,'room'),(1.2,35.5,0.9,'room'),
]
print('=== areas ===')
byunit={}
for lb in sorted(labels,key=lambda x:(str(x['unit']),x['_name'])):
    u=lb['unit']
    if u is not None and lb['type']!='balcony':byunit[u]=byunit.get(u,0)+lb['_area']
    print(f"{lb['_name']:13s} u{u} {lb['type']:9s} {lb['_area']:6.2f}")
print('net:',{k:round(v,1) for k,v in sorted(byunit.items())})
print('corridor',round(sum(l['_area'] for l in labels if l['unit'] is None),1),'limit',round(0.087*outline.area,1))
def rnd(p):return [round(p[0],2),round(p[1],2)]
ow=[]
for path,t in final_walls:
    wp=[]
    for p in path:
        r=rnd(W(*p))
        if not wp or wp[-1]!=r: wp.append(r)
    if len(wp)>=2: ow.append({'path':wp,'thickness':round(t,2)})
ol=[]
for lb in labels:
    d={'at':rnd(W(*lb['at'])),'type':lb['type']}
    if lb['unit'] is not None:d['unit']=lb['unit']
    ol.append(d)
od=[{'at':rnd(W(u,v)),'width':w,'kind':k} for (u,v,w,k) in doors_d]
json.dump({'facade':FAC,'walls':ow,'labels':ol,'doors':od},open('/home/agent/work/layout.json','w'),indent=1)
print('walls',len(ow),'labels',len(ol),'doors',len(od))
