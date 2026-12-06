import json,math
from shapely.geometry import Polygon
txt=open('prompt.md').read()
i=txt.index('{"floor_id"'); j=txt.index('\n',i)
d=json.loads(txt[i:j])
json.dump(d,open('tools/input.json','w'))
a=math.atan2(5.93,9.38)
print(math.degrees(a))
c,s=math.cos(-a),math.sin(-a)
def rot(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
o=[rot(p) for p in d['outline']]
for p in o: print(p)
print(Polygon(o).area)
for co in d['cores']:
    print(co['type'],[rot(p) for p in co['polygon']])
