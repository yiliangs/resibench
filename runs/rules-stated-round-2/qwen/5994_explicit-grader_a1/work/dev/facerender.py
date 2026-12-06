import sys, pickle
sys.path.insert(0,'/home/agent/work/dev')
from shapely.ops import transform as st
from geom import outline, cores
from raster import Canvas
from render import W,H,T,PX,UNIT_COLORS
faces,groups,terr=pickle.load(open('/home/agent/work/dev/faces.pkl','rb'))
cv=Canvas(W,H)
for gx in range(0,38,5):
    cv.line(T((gx,0)),T((gx,44)),(230,230,230));cv.text(T((gx,0))[0]+2,H-14,str(gx),(110,110,110))
for gy in range(0,44,5):
    cv.line(T((0,gy)),T((38,gy)),(230,230,230));cv.text(2,T((0,gy))[1]-8,str(gy),(110,110,110))
cv.shapely(PX(outline),(245,245,220))
cv.shapely(PX(__import__('shapely.ops',fromlist=['unary_union']).unary_union(cores)),(150,150,150))
colmap={'U0':0,'U1':1,'U2':2,'U3':3,'U4':4,'U5':5,'corridor':-1,'?':-2}
for (name,unit),fs in groups.items():
    for f in fs:
        ci=colmap.get(name,-2)
        if ci==-1: col=(255,255,140)
        elif ci==-2: col=(255,120,120)
        else: col=tuple(min(255,c+120) for c in UNIT_COLORS[ci])
        cv.shapely(PX(f),col)
        c=f.representative_point();px,py=T(c.coords[0])
        cv.text(px-18,py-6,f'{name}',(0,0,0))
        cv.text(px-18,py+4,f'{f.area:.1f}',(0,0,0))
cv.shapely(PX(outline.boundary.buffer(0.05)),(0,0,0))
cv.save('/home/agent/work/dev/faces.png')
print('ok')
