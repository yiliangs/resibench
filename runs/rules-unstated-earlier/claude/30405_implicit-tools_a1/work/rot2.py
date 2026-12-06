import json,math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
th=math.radians(37.3);c=math.cos(th);s=math.sin(th)
def R(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
O=[R(p) for p in d['outline']]
for i,p in enumerate(O): print(i,p)
for co in d['cores']: print(co['type'],[R(p) for p in co['polygon']])
