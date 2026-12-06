import sys,numpy as np
sys.path.insert(0,'/home/agent/work/tools')
from png import *
import shapely
from shapely.geometry import Polygon
SC=30
def render(fn,polys,lines=[],texts=[],W=36,H=24,grid=True):
    # polys: list of (shapely geom, color)
    w,h=int(W*SC),int(H*SC)
    img=np.full((h,w,3),255,np.uint8)
    xs=(np.arange(w)+0.5)/SC; ys=H-(np.arange(h)+0.5)/SC
    X,Y=np.meshgrid(xs,ys)
    if grid:
        for gx in range(int(W)+1): img[:,min(w-1,gx*SC)]=(220,220,220)
        for gy in range(int(H)+1): img[min(h-1,h-gy*SC),:]=(220,220,220)
        for gx in range(0,int(W)+1,5): img[:,min(w-1,gx*SC)]=(170,170,170); text(img,gx*SC+2,h-12,str(gx),(120,120,120))
        for gy in range(0,int(H)+1,5): img[min(h-1,h-gy*SC),:]=(170,170,170); text(img,2,h-gy*SC-12,str(gy),(120,120,120))
    ex=[]
    for g,col in polys:
        for p in getattr(g,'geoms',[g]):
            if p.geom_type=='Polygon' and p.area>1e-4: ex.append((p,col))
            elif p.geom_type=='MultiPolygon': ex+= [(q,col) for q in p.geoms]
    for g,col in ex:
        if g.is_empty: continue
        shapely.prepare(g)
        x0,y0,x1,y1=g.bounds
        c0=max(0,int(x0*SC)-1);c1=min(w,int(x1*SC)+2);r0=max(0,int((H-y1)*SC)-1);r1=min(h,int((H-y0)*SC)+2)
        if c1<=c0 or r1<=r0: continue
        m=shapely.contains_xy(g,X[r0:r1,c0:c1],Y[r0:r1,c0:c1])
        sub=img[r0:r1,c0:c1]; sub[m]=col
    for (x,y,s,col) in texts:
        text(img,int(x*SC),int((H-y)*SC),s,col)
    write_png(fn,img)
