import json
from shapely.geometry import Polygon, LineString, Point
inp=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
O=Polygon(inp['outline'])
bad=[]
for w in lay['walls']:
    for p in w['path']:
        if not O.buffer(0.02).contains(Point(p)): bad.append(('wall outside',p))
for d in lay['doors']:
    p=Point(d['at']); bd=min(LineString(w['path']).distance(p) for w in lay['walls'])
    if bd>0.08: bad.append(('door off wall',d['at'],round(bd,3)))
# core overlap by walls is fine; ensure cores not crossed by zero lines etc (skip)
print('problems',bad)
print('walls',len(lay['walls']),'labels',len(lay['labels']),'doors',len(lay['doors']))
# coordinate decimals
import re
s=open('/home/agent/work/layout.json').read()
print('max decimals ok', all(len(m.split('.')[1])<=2 for m in re.findall(r'\d+\.\d+',s)))
