import json,math
d=json.loads(open('in.json').read())
th=math.atan2(13.84,28.18)
c,s=math.cos(th),math.sin(th)
def L(p): return (round(p[0]*c+p[1]*s,2), round(-p[0]*s+p[1]*c,2))
print(math.degrees(th))
for p in d['outline']: print(p, L(p))
for co in d['cores']: print(co['type'],[L(p) for p in co['polygon']])
