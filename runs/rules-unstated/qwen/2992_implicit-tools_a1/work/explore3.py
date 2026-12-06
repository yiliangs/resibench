import json
from shapely.geometry import Polygon, LineString, box
from shapely.ops import split, unary_union
import shapely.affinity as aff
data=json.load(open('/home/agent/work/input.json'))
outline=Polygon(data['outline']); DEG=25.0
def tf(g): return aff.rotate(g,-DEG,origin=(0,0))
o=tf(outline); inner=o.buffer(-0.3)
cores=[tf(Polygon(c['polygon'])) for c in data['cores']]
stair=cores[3]
left=inner.intersection(box(-10,-10,16.06,20))
right=inner.intersection(box(18.60,-10,60,20))
for name,reg in [('left',left),('right',right)]:
    a=reg.area
    for c in cores:
        a-=reg.intersection(c).area
    print(name,'net-possible (inner minus cores):',round(a,2))
print('stair bounds',[round(v,2) for v in stair.bounds])
# interior wall budget: left gross 118.22 ; facade area on left
leftoutline=o.intersection(box(-10,-10,16.06,20))
print('left outline gross',round(leftoutline.area,2),'left inner',round(left.area,2),'facade left',round(leftoutline.area-left.area,2))
rightoutline=o.intersection(box(18.60,-10,60,20))
print('right outline gross',round(rightoutline.area,2),'right inner',round(right.area,2),'facade right',round(rightoutline.area-right.area,2))
