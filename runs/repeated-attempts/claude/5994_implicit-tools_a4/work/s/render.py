import sys,math; sys.path.insert(0,'s')
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely import affinity
from png import write_png
from data import D
def corepolys():
    out=[]
    for c in D['cores']:
        p=c['polygon']
        if isinstance(p,dict): out.append((c['type'],Polygon(p['exterior'],p['holes'])))
        else: out.append((c['type'],Polygon(p)))
    return out
def render(fn, layers, ang=0, scale=25, grid=1.0):
    # layers: list of (geom, color)
    tl=[(affinity.rotate(g,-ang,origin=(0,0)),c) for g,c in layers]
    allb=shapely.unary_union([g for g,c in tl]).bounds
    x0,y0,x1,y1=math.floor(allb[0])-1,math.floor(allb[1])-1,math.ceil(allb[2])+1,math.ceil(allb[3])+1
    W=int((x1-x0)*scale); H=int((y1-y0)*scale)
    img=np.full((H,W,3),255,np.uint8)
    xs=x0+(np.arange(W)+0.5)/scale; ys=y1-(np.arange(H)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    for g,c in tl:
        m=shapely.contains_xy(g,X,Y)
        img[m]=c
    # grid
    for gx in range(x0,x1+1):
        px=int((gx-x0)*scale)
        if 0<=px<W:
            col=(255,0,0) if gx%5==0 else (200,200,255)
            img[:,px]=(img[:,px]*0.5+np.array(col)*0.5).astype(np.uint8)
    for gy in range(y0,y1+1):
        py=int((y1-gy)*scale)
        if 0<=py<H:
            col=(255,0,0) if gy%5==0 else (200,200,255)
            img[py,:]=(img[py,:]*0.5+np.array(col)*0.5).astype(np.uint8)
    write_png(fn,img)
    print(fn,'origin',x0,y0,'to',x1,y1)
if __name__=='__main__':
    ol=Polygon(D['outline'])
    L=[(ol,(230,230,230))]+[(p,(80,80,80) if t=='staircase' else (150,50,50)) for t,p in corepolys()]
    render('a.png',L,26.5)
    render('b.png',L,21.4)
