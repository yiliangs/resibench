import json,math
d=json.load(open('inp.json'))
th=math.atan2(-31.64,28.11)
c,s=math.cos(th),math.sin(th)
O=(0.0,31.64)
def L(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*c+y*s,2), round(-x*s+y*c,2))
print([L(p) for p in d['outline']])
for k in d['cores']:
    print(k['type'],[L(p) for p in k['polygon']])
