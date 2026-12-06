import json,math
from shapely.geometry import Polygon
d=json.load(open('in.json'))
P=Polygon(d['outline'])
# axis
a=(42.38-12.93, 7.77-55.23); L=math.hypot(*a); ux=(a[0]/L,a[1]/L); vx=(-ux[1],ux[0])
print(ux,vx,math.degrees(math.atan2(ux[1],ux[0])))
O=(12.93,55.23)
def tr(p): return (round((p[0]-O[0])*ux[0]+(p[1]-O[1])*ux[1],2), round((p[0]-O[0])*vx[0]+(p[1]-O[1])*vx[1],2))
print([tr(p) for p in d['outline']])
for c in d['cores']: print(c['type'],[tr(p) for p in c['polygon']])
