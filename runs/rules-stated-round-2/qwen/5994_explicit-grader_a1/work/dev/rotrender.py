import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, transform as sh_transform
from geom import outline, cores, DATA
from raster import Canvas

deg = float(sys.argv[1]) if len(sys.argv)>1 else 26.4
a = math.radians(-deg)
def f(x,y,z=None): return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
o = sh_transform(f, outline)
cs = [sh_transform(f,c) for c in cores]
minx,miny,maxx,maxy = o.bounds
SCALE=20
W=int((maxx-minx)*SCALE)+40; H=int((maxy-miny)*SCALE)+40
def T(p): return (int(round((p[0]-minx)*SCALE+20)), int(round(H-((p[1]-miny)*SCALE+20))))
def PX(g): return sh_transform(lambda x,y,z=None:((x-minx)*SCALE+20, H-((y-miny)*SCALE+20)), g)
cv=Canvas(W,H)
for gx in range(int(minx)//5*5, int(maxx)+1, 5):
    cv.line(T((gx,miny)),T((gx,maxy)),(225,225,225)); cv.text(T((gx,miny))[0]+2,H-14,str(gx),(110,110,110))
for gy in range(int(miny)//5*5, int(maxy)+1, 5):
    cv.line(T((minx,gy)),T((maxx,gy)),(225,225,225)); cv.text(2,T((minx,gy))[1]-8,str(gy),(110,110,110))
cv.shapely(PX(o),(245,245,220))
cv.shapely(PX(unary_union(cs)),(150,150,150))
cv.shapely(PX(o.boundary.buffer(0.05)),(0,0,0))
cv.save(f'/home/agent/work/dev/rot{deg}.png')
print('bounds', tuple(round(v,2) for v in o.bounds))
