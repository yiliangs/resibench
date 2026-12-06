import json, math
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate, translate

data = json.load(open('/home/agent/work/input.json'))
ANG = 21.85
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]

def R(g):
    return rotate(g, ANG, origin=(0,0))

o = R(outline)
print('bounds', [round(v,2) for v in o.bounds])
cs = [R(c) for c in cores]
for c,t in zip(cs, data['cores']):
    print(t['type'], [round(v,2) for v in c.bounds], round(c.area,2))
    print('  ', [[round(x,2),round(y,2)] for x,y in c.exterior.coords])

# ascii map of rotated frame
minx,miny,maxx,maxy = o.bounds
step=0.4
import sys
rows=[]
ys = [maxy - i*step for i in range(int((maxy-miny)/step)+1)]
xs = [minx + j*step for j in range(int((maxx-minx)/step)+1)]
for y in ys:
    line=''
    for x in xs:
        p=Point(x,y)
        ch=' '
        if o.contains(p): ch='.'
        for c,t in zip(cs,data['cores']):
            if c.contains(p): ch={'staircase':'S','elevator':'E','shaft':'h'}[t['type']]
        line+=ch
    rows.append(f'{y:6.2f} '+line)
print('       '+''.join([str(int((x//1)%10)) for x in xs]))
print('\n'.join(rows))
print('x range', minx, maxx)
json.dump({'ang':ANG}, open('/home/agent/work/rot.json','w'))
