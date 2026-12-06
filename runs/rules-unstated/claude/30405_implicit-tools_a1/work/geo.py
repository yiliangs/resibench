import json, math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
O=d['outline']
ang=math.atan2(4.63,6.09)
print(math.degrees(ang))
c,s=math.cos(-ang),math.sin(-ang)
def rot(p): return (round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2))
for p in O: print(p, rot(p))
for co in d['cores']: print(co['type'],[rot(p) for p in co['polygon']])
