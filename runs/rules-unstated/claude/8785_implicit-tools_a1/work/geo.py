import json,math
from shapely.geometry import Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=(0,16.42); ux,uy=39.34,-16.42; L=math.hypot(ux,uy); ux/=L; uy/=L; vx,vy=-uy,ux
def tl(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*ux+y*uy,2), round(x*vx+y*vy,2))
def tg(p): u,v=p; return (round(O[0]+u*ux+v*vx,2), round(O[1]+u*uy+v*vy,2))
