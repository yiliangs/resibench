from inp import d
import math
from shapely.geometry import Polygon, box
from shapely import affinity
import math; th=math.radians(34.96); ux,uy=math.sin(th),math.cos(th); n=1
vx,vy=-uy,ux
O=(12.34,0.0)
def tl(p): x,y=p[0]-O[0],p[1]-O[1]; return (x*ux+y*uy, x*vx+y*vy)
def tg(p): u,v=p; return (round(O[0]+u*ux+v*vx,2), round(O[1]+u*uy+v*vy,2))
OUT=Polygon([tl(p) for p in d['outline']])
INNER=OUT.buffer(-0.3,join_style=2)
def cores_local():
  out=[]
  for co in d['cores']:
    P=co['polygon']; ext=P['exterior'] if isinstance(P,dict) else P
    out.append((co['type'],[tuple(round(c,3) for c in tl(p)) for p in ext]))
  return out
