import json,math
d=json.load(open('inp.json'))
a=math.atan2(-1.13,6.27); print(math.degrees(a))
c,s=math.cos(a),math.sin(a)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print([toL(p) for p in d['outline']])
for k in d['cores']: print(k['type'],[toL(p) for p in k['polygon']])
