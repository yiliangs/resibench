import json, math
import numpy as np
from shapely.geometry import Polygon, box, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
o = np.array([0.0, 31.64]); u = np.array([23.77, -26.72]); u=u/np.linalg.norm(u)
v = np.array([-u[1], u[0]])
if np.dot(np.array([9.64,40.23])-o, v)<0: v=-v
def tl(p):
    d=np.array(p)-o; return (float(d@u),float(d@v))
def tg(p):
    q=o+p[0]*u+p[1]*v; return [round(float(q[0]),2),round(float(q[1]),2)]
outline=Polygon([tl(p) for p in DATA['outline']])
cores=[]
for c in DATA['cores']:
    cores.append((c['type'],Polygon([tl(p) for p in c['polygon']])))
coreU=unary_union([g for _,g in cores])
FAC=0.3
interior=outline.buffer(-FAC)

def build(walls_local, labels_local, doors_local, facade=FAC):
    # walls_local: list of (path[(s,t)...], thickness)
    # returns global json + room analysis
    wall_geoms=[]
    for path,th in walls_local:
        ls=LineString(path)
        if th<=0:
            wall_geoms.append(ls.buffer(0.01, cap_style=1, join_style=1))
        else:
            wall_geoms.append(ls.buffer(th/2, cap_style=1, join_style=1))
    wallU=unary_union(wall_geoms) if wall_geoms else Polygon()
    facade_band=outline.difference(outline.buffer(-facade))
    occupied=unary_union([wallU,facade_band,coreU])
    free=outline.difference(occupied)
    # polygonize free space
    polys=[]
    if free.geom_type=='Polygon': polys=[free]
    elif free.geom_type in ('MultiPolygon','GeometryCollection'):
        for g in free.geoms:
            if g.geom_type=='Polygon': polys.append(g)
    # assign labels
    rooms=[]
    for lab in labels_local:
        pt=Point(lab['at'])
        found=None
        for p in polys:
            if p.covers(pt): found=p; break
        rooms.append({'label':lab,'poly':found,'area':found.area if found else 0})
    return rooms, polys, free

def minrect_width(poly):
    # rotating calipers approx via convex hull min width
    hull=poly.convex_hull
    if hull.geom_type!='Polygon': return 0
    coords=list(hull.exterior.coords)
    minw=1e9; 
    for i in range(len(coords)-1):
        x1,y1=coords[i]; x2,y2=coords[i+1]
        dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
        if L<1e-9: continue
        nx,ny=-dy/L,dx/L
        proj=[(x*nx+y*ny) for x,y in coords]
        w=max(proj)-min(proj)
        minw=min(minw,w)
    return minw

def minrect_dims(poly):
    hull=poly.convex_hull
    if hull.geom_type!='Polygon': return (0,0)
    coords=list(hull.exterior.coords)
    best=None
    for i in range(len(coords)-1):
        x1,y1=coords[i]; x2,y2=coords[i+1]
        dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy)
        if L<1e-9: continue
        ux,uy=dx/L,dy/L; nx,ny=-uy,ux
        pu=[(x*ux+y*uy) for x,y in coords]; pv=[(x*nx+y*ny) for x,y in coords]
        w=max(pu)-min(pu); h=max(pv)-min(pv)
        area=w*h
        if best is None or area<best[0]: best=(area,w,h)
    return (best[1],best[2])
