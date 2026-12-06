import json, numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from scipy import ndimage
from geom import OUT, CORES, to_frame
RES=0.03
lay=json.load(open('/home/agent/work/layout_raw.json')); F=lay['facade']
minx,miny,maxx,maxy=OUT.bounds
nx=int(np.ceil((maxx-minx)/RES))+1; ny=int(np.ceil((maxy-miny)/RES))+1
xs=minx+(np.arange(nx)+0.5)*RES; ys=miny+(np.arange(ny)+0.5)*RES
XX,YY=np.meshgrid(xs,ys); pts=np.column_stack([XX.ravel(),YY.ravel()])
in_outline=shapely.contains_xy(OUT,pts[:,0],pts[:,1]).reshape(ny,nx)
solid=OUT.difference(OUT.buffer(-F,join_style=2))
for w in lay['walls']:
    if w['thickness']>0: solid=solid.union(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
for cp in CORES: solid=solid.union(cp)
solid=solid.intersection(OUT)
in_solid=shapely.contains_xy(solid,pts[:,0],pts[:,1]).reshape(ny,nx)
zm=np.zeros((ny,nx),bool)
for w in lay['walls']:
    if w['thickness']<=0:
        zm|=shapely.contains_xy(LineString(w['path']).buffer(RES*0.6,cap_style=2,join_style=2),pts[:,0],pts[:,1]).reshape(ny,nx)
free=in_outline&~(in_solid|zm)
# open doors
free2=free.copy()
door_meta=[]
for d in lay['doors']:
    p=np.array(d['at']); w=d['width']; best=None;bd=1e9
    for wl in lay['walls']:
        path=wl['path']
        for k in range(len(path)-1):
            a=np.array(path[k]);b=np.array(path[k+1]);ab=b-a;ln=np.linalg.norm(ab)
            if ln<1e-9:continue
            t=np.clip((p-a)@ab/ln**2,0,1);proj=a+t*ab;dist=np.linalg.norm(p-proj)
            if dist<bd:bd=dist;best=(a,b,ln,wl['thickness'])
    a,b,ln,th=best;dirv=(b-a)/ln;normal=np.array([-dirv[1],dirv[0]])
    corners=[p+dirv*(w/2)+normal*0.4,p+dirv*(w/2)-normal*0.4,p-dirv*(w/2)-normal*0.4,p-dirv*(w/2)+normal*0.4]
    poly=Polygon(corners)
    mask=shapely.contains_xy(poly,pts[:,0],pts[:,1]).reshape(ny,nx)
    free2|=(mask&in_outline)
    door_meta.append((d,bd,th,p,dirv,normal))
lab2,n2=ndimage.label(free2)
def comp(p):
    i=int((p[1]-miny)/RES);j=int((p[0]-minx)/RES);return lab2[i,j]
print('door audit (dist to wall centreline, thickness, sides):')
bad=0
for d,bd,th,p,dirv,normal in door_meta:
    s1=comp(p+normal*0.5); s2=comp(p-normal*0.5)
    onwall = bd<=th/2+0.02
    connects = (s1!=s2) and s1>0 and s2>0
    # entrance: one side should be stair core (solid) -> comp 0
    flag=''
    if not onwall: flag+=' NOT_ON_WALL'; bad+=1
    if d['kind']=='room' and (s1==0 or s2==0): flag+=' BLOCKED'; bad+=1
    if d['kind']=='entrance':
        # one side core(0) other side unit free
        if not ((s1==0)^(s2==0)): flag+=' ENTRANCE_SIDES=%s,%s'%(s1,s2)
    print(' %-9s w=%.2f dist=%.3f t=%.2f sides=(%s,%s)%s'%(d['kind'],d['width'],bd,th,s1,s2,flag))
print('problems:',bad)
# every room label has a door nearby? check each non-corridor room reachable (already 1 comp). count doors per unit
from collections import Counter
print('entrance count:',sum(1 for d in lay['doors'] if d['kind']=='entrance'))
