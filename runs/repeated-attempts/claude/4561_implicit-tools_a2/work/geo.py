import json,math
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
ang=math.atan2(0.02-8.33,35.29-3.61)
c,s=math.cos(-ang),math.sin(-ang)
O=(3.61,8.32)
def toL(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c-y*s,2),round(x*s+y*c,2))
print(math.degrees(ang))
print([toL(p) for p in d['outline']])
for k in d['cores']: print(k['type'],[toL(p) for p in k['polygon']])
