import sys; sys.path.insert(0,'/home/agent/work/tools')
from frame import *
COL={'living':(250,210,120),'kitchen':(250,160,90),'dining':(240,200,150),'bedroom':(150,190,240),'bathroom':(120,220,220),
'corridor':(200,200,200),'storeroom':(190,160,220),'balcony':(180,230,150)}
def render(lay,fn,glob=False,res=0.05,vrange=None):
    R=build(lay,glob)
    minx,miny,maxx,maxy=R['outline'].bounds
    if vrange: miny,maxy=vrange
    W=int((maxx-minx)/res)+1; H=int((maxy-miny)/res)+1
    xs=minx+np.arange(W)*res; ys=maxy-np.arange(H)*res
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,W,3),255,np.uint8)
    def fill(g,col):
        m=shapely.contains_xy(g,X,Y); img[m]=col
    fill(R['outline'],(40,40,40))
    for i,c in enumerate(R['comps']): fill(c,(255,255,255))
    for lb,ci in R['rooms']:
        if ci is None: continue
        col=COL[lb['type']]
        if 'unit' not in lb: col=(255,120,120)
        else:
            k=lb['unit']; col=tuple(int(c*(0.75+0.05*k)) if c*(0.75+0.05*k)<255 else 255 for c in col)
        fill(R['comps'][ci],col)
    for t,c in R['cores']: fill(c,(120,120,120) if t=='staircase' else (60,60,160))
    for d in lay['doors']:
        fill(Point(d['at']).buffer(d['width']/2),(220,0,0))
    # grid lines every 1m
    for gx in range(int(minx),int(maxx)+1):
        j=int((gx-minx)/res)
        if 0<=j<W: img[::4,j]=(0,150,0)
    for gy in range(int(miny),int(maxy)+1):
        i=int((maxy-gy)/res)
        if 0<=i<H: img[i,::4]=(0,150,0)
    write_png(fn,img)
