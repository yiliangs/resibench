from inp import d
import math
from shapely.geometry import Polygon
c,s=-0.822/((0.822**2+0.570**2)**.5), 0.570/((0.822**2+0.570**2)**.5)
# local: v axis along (c,s) short dir; u axis along long dir (s,-c)?? 
ang=math.atan2(0.570,-0.822)
# define u axis = long direction (0.570,0.822), v axis = (-0.822,0.570)
ux,uy=0.570,0.822; n=(ux*ux+uy*uy)**.5; ux/=n; uy/=n
vx,vy=-uy,ux
O=(12.34,0.0)
def tl(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*ux+y*uy,2), round(x*vx+y*vy,2))
print([tl(p) for p in d['outline']])
for co in d['cores']:
  P=co['polygon']; ext=P['exterior'] if isinstance(P,dict) else P
  print(co['type'],[tl(p) for p in ext])
