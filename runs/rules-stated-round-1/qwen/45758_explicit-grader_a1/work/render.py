import numpy as np, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import contains_xy, get_parts
from frame import OUT, CORES
from check import P, INNER, CORES_U, FAC, wall_poly
import finalize as F
import check
INNER=check.INNER
class LY:
    W=F.walls; L=F.labels; D=F.doors

def render(fname='/home/agent/work/plan.png', res=0.05):
    xs=[p[0] for p in OUT]; ys=[p[1] for p in OUT]
    x0,x1=min(xs)-0.5,max(xs)+0.5; y0,y1=min(ys)-0.5,max(ys)+0.5
    nx=int((x1-x0)/res); ny=int((y1-y0)/res)
    gx=x0+(np.arange(nx)+0.5)*res
    gy=y1-(np.arange(ny)+0.5)*res
    X,Y=np.meshgrid(gx,gy)
    img=np.full((ny,nx,3),255,np.uint8)
    inside=contains_xy(P,X,Y)
    img[inside]=[245,245,245]
    inner=contains_xy(INNER,X,Y)
    img[inside & ~inner]=[120,120,120]   # facade
    wu=unary_union([wall_poly(w) for w in LY.W if w['thickness']>0])
    wm=contains_xy(wu,X,Y)
    img[wm]=[40,40,40]
    for t,c in CORES:
        cm=contains_xy(Polygon(c),X,Y)
        img[cm]={'staircase':[150,220,150],'elevator':[150,150,230],'shaft':[230,160,160]}[t]
    # free components colored
    free=INNER.difference(CORES_U).difference(wu)
    comps=list(get_parts(free)) if free.geom_type=='MultiPolygon' else [free]
    palette={'living':[255,230,150],'bedroom':[180,220,255],'kitchen':[255,180,120],
             'bathroom':[160,230,230],'corridor':[220,220,220],'storeroom':[210,190,230],'dining':[240,240,170]}
    unitcol={0:[255,245,200],1:[210,235,255],2:[220,255,220]}
    for comp in comps:
        if comp.area<1e-6: continue
        lab=None
        for l in LY.L:
            if comp.contains(Point(l['at'])): lab=l; break
        cm=contains_xy(comp,X,Y)
        if lab:
            col=palette.get(lab['type'],[255,255,255])
            img[cm]=col
        else:
            img[cm]=[255,0,255]   # unlabeled = magenta
    # doors
    for d in LY.D:
        px=int((d['at'][0]-x0)/res); py=int((y1-d['at'][1])/res)
        img[max(0,py-2):py+3,max(0,px-2):px+3]=[255,0,0]
    # write PNG
    import zlib,struct
    def chunk(typ,data):
        c=struct.pack('>I',len(data))+typ+data
        return c+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(ny))
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',nx,ny,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
    open(fname,'wb').write(png)
    print('wrote',fname,nx,ny)

if __name__=='__main__':
    render()
