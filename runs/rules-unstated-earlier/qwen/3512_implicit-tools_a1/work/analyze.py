import json, math
from shapely.geometry import Polygon
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
print('area', outline.area)

# find rotation angle from elevator edges
el = inp['cores'][0]['polygon']
for i in range(len(el)):
    x1,y1 = el[i]; x2,y2 = el[(i+1)%len(el)]
    print('elevator edge angle', math.degrees(math.atan2(y2-y1,x2-x1)))

for ang in [29.0, 29.5, 30.0]:
    r = affinity.rotate(outline, -ang, origin=(0,0))
    print(ang, 'bbox', [round(v,3) for v in r.bounds])
    elr = affinity.rotate(Polygon(el), -ang, origin=(0,0))
    print('  elevator', [round(v,3) for v in elr.bounds], 'area', round(elr.area,3))
    st = affinity.rotate(Polygon(inp['cores'][1]['polygon']), -ang, origin=(0,0))
    print('  stair', [round(v,3) for v in st.bounds], 'area', round(st.area,3))
    print('  stair coords', [(round(x,2),round(y,2)) for x,y in st.exterior.coords])
