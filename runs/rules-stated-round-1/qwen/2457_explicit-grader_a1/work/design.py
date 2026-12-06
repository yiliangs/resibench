import json, math
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from geom import to_local, to_global, loutline, cores, outline

FAC = 0.18
DEM = 0.15   # demising: unit/unit, unit/corridor, unit/core, unit/balcony, unit/void
ROOM = 0.10  # room-room within unit
AX = 18.92
CW = 14.76   # west corridor west edge (corridor u[CW,16.16])
CE = 23.08   # east corridor east edge (corridor u[21.68,CE])
CT = 8.73    # corridor top

def mirpoly(poly):
    return Polygon([(2*AX-x,y) for x,y in poly.exterior.coords])

def R(x0,y0,x1,y1):
    return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])

def Lpoly(pts):
    return Polygon(pts)

# NW bedroom claims the full strip above the core top
nw_bed = R(14.76,8.73,18.92,14.66)

# spaces: (polygon, unit, type, label_point)
NW = [
 (R(9.58,9.98,14.76,14.66),0,'living',(12.0,12.3)),
 (nw_bed,0,'bedroom',(16.9,12.5)),
 (R(13.5,6.0,14.76,9.98),0,'corridor',(14.1,8.0)),
 (R(9.58,7.8,13.5,9.98),0,'kitchen',(11.5,8.9)),
 (R(11.6,6.0,13.5,7.8),0,'bathroom',(12.5,6.9)),
 (R(9.58,6.0,11.6,7.8),0,'storeroom',(10.5,6.9)),
]
SW = [
 (R(9.58,1.19,14.76,6.0),1,'living',(12.0,3.6)),
 (R(9.58,-2.85,12.9,1.19),1,'bedroom',(11.2,-0.8)),
 (R(12.9,-2.85,14.76,1.19),1,'corridor',(13.8,-0.8)),
 (R(14.76,-1.1,18.92,1.19),1,'kitchen',(16.8,0.0)),
 (R(14.76,-2.85,17.0,-1.1),1,'bathroom',(15.9,-2.0)),
 (R(17.0,-2.85,18.92,-1.1),1,'storeroom',(18.0,-2.0)),
]
spaces=[]
for poly,u,t,lp in NW:
    spaces.append((poly,u,t,lp))
    spaces.append((mirpoly(poly),2,t,(2*AX-lp[0],lp[1])))
for poly,u,t,lp in SW:
    spaces.append((poly,u,t,lp))
    spaces.append((mirpoly(poly),3,t,(2*AX-lp[0],lp[1])))

balconies = [
 (R(6.55,8.69,9.58,14.4),0,'balcony',(8.0,11.5)),
 (R(28.22,8.65,31.24,14.4),2,'balcony',(29.7,11.5)),
 (R(12.92,-5.87,18.92,-2.85),1,'balcony',(15.9,-4.4)),
 (R(18.92,-5.87,24.92,-2.85),3,'balcony',(21.9,-4.4)),
]
corridors = [
 (R(CW,1.19,16.16,CT),None,'corridor',(15.4,8.0)),
 (R(21.68,1.19,CE,CT),None,'corridor',(22.4,8.0)),
]
spaces = spaces + balconies + corridors
sp_polys=[(p,u,t) for p,u,t,lp in spaces]
core_polys=[(c['local'],c['type']) for c in cores]

def classify(pt):
    for poly,u,t in sp_polys:
        if poly.contains(pt): return ('space',u,t)
    for poly,ct in core_polys:
        if poly.contains(pt): return ('core',ct)
    if loutline.contains(pt): return ('void',)
    return ('out',)

def outward(p1,p2,cen):
    mx,my=(p1[0]+p2[0])/2,(p1[1]+p2[1])/2
    dx,dy=p2[0]-p1[0],p2[1]-p1[1]; L=math.hypot(dx,dy)
    nx,ny=-dy/L,dx/L
    if (mx+nx-cen[0])**2+(my+ny-cen[1])**2 < (mx-nx-cen[0])**2+(my-ny-cen[1])**2:
        nx,ny=-nx,-ny
    return (mx,my),(nx,ny),L

def edge_th(p1,p2,cen,me):
    (mx,my),(nx,ny),L=outward(p1,p2,cen)
    if L<1e-9: return None
    nb=classify(Point(mx+nx*0.03,my+ny*0.03))
    mu,mt=me
    if nb[0]=='out': return None
    if nb[0]=='core':
        if mu is None and nb[1]=='staircase': return None
        return DEM
    if nb[0]=='void': return DEM
    nu,nt=nb[1],nb[2]
    if mu is None and nu is None: return None
    if mu is None or nu is None: return DEM
    if mu!=nu: return DEM
    if mt=='balcony' or nt=='balcony': return DEM
    return ROOM

walls={}
for poly,u,t in sp_polys:
    cen=poly.centroid.coords[0]
    cs=list(poly.exterior.coords)
    for i in range(len(cs)-1):
        th=edge_th(cs[i],cs[i+1],cen,(u,t))
        if th is None: continue
        key=tuple(sorted([(round(cs[i][0],3),round(cs[i][1],3)),(round(cs[i+1][0],3),round(cs[i+1][1],3))]))
        walls[key]=max(walls.get(key,0),th)

NW_doors = [
 ((14.76,8.0),0.95,'entrance'),
 ((14.2,9.98),0.8,'room'),
 ((13.5,9.0),0.8,'room'),
 ((13.5,6.8),0.8,'room'),
 ((10.5,7.8),0.8,'room'),
 ((14.76,12.0),0.8,'room'),
 ((9.58,11.5),0.8,'room'),
]
SW_doors = [
 ((14.76,3.5),0.95,'entrance'),
 ((13.9,1.19),0.8,'room'),
 ((12.9,-0.5),0.8,'room'),
 ((14.76,0.4),0.8,'room'),
 ((14.76,-1.5),0.8,'room'),
 ((17.0,-1.5),0.8,'room'),
 ((13.9,-2.85),0.8,'room'),
]
doors=NW_doors+SW_doors
for (p,w,k) in NW_doors: doors.append(((2*AX-p[0],p[1]),w,k))
for (p,w,k) in SW_doors: doors.append(((2*AX-p[0],p[1]),w,k))

labels=[(lp,t,u) for p,u,t,lp in spaces]

def estimate_net():
    nets={}
    for poly,u,t in sp_polys:
        if u is None or t=='balcony': continue
        area=poly.area; cs=list(poly.exterior.coords); cen=poly.centroid.coords[0]; loss=0
        for i in range(len(cs)-1):
            (mx,my),(nx,ny),L=outward(cs[i],cs[i+1],cen)
            if L<1e-9: continue
            nb=classify(Point(mx+nx*0.03,my+ny*0.03))
            if nb[0]=='out': loss+=FAC*L
            elif nb[0] in ('core','void'): loss+=DEM/2*L
            else:
                nu,nt=nb[1],nb[2]
                if nu is None or nu!=u or nt=='balcony' or t=='balcony': loss+=DEM/2*L
                else: loss+=ROOM/2*L
        nets[u]=nets.get(u,0)+area-loss
    return nets

allsp=unary_union([p for p,u,t in sp_polys])
coreU=unary_union([p for p,ct in core_polys])
gap=loutline.difference(allsp.union(coreU))
corr=unary_union([p for p,u,t in sp_polys if u is None])
print('nets:',{k:round(v,2) for k,v in estimate_net().items()})
print('corridor rect area %.2f (share %.3f)'%(corr.area,corr.area/loutline.area))
print('gap %.2f (%.1f%%), tiling approx %.1f%%'%(gap.area,100*gap.area/loutline.area,100*(1-gap.area/loutline.area)))

out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for (p1,p2),th in walls.items():
    out['walls'].append({'path':[to_global(p1),to_global(p2)],'thickness':th})
for at,t,u in labels:
    d={'at':to_global(at),'type':t}
    if u is not None: d['unit']=u
    out['labels'].append(d)
for p,w,k in doors:
    out['doors'].append({'at':to_global(p),'width':w,'kind':k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))

import draw
loc={'facade':FAC,
     'walls':[{'path':[p1,p2],'thickness':th} for (p1,p2),th in walls.items()],
     'labels':[{'at':at,'type':t} for at,t,u in labels],
     'doors':[{'at':p,'width':w,'kind':k} for p,w,k in doors]}
draw.draw(loc,'/home/agent/work/plan.png')
print('rendered')
