import json,math
d=json.load(open('input.json'))
A=math.radians(26.45)
c,s=math.cos(A),math.sin(A)
def r(p): return (round(p[0]*c+p[1]*s,2), round(-p[0]*s+p[1]*c,2))
for i,p in enumerate(d['outline']): print(i,p,r(p))
for co in d['cores']:
    p=co['polygon']; ext=p['exterior'] if isinstance(p,dict) else p
    print(co['type'],[r(q) for q in ext])
