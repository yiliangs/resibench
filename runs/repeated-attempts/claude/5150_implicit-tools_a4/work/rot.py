import json, math
D=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
A=math.radians(35.0)
c,s=math.cos(A),math.sin(A)
def fwd(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print('outline'); 
for i,p in enumerate(D['outline']): print(i,p,fwd(p))
for co in D['cores']:
    pg=co['polygon']
    print(co['type'])
    if isinstance(pg,dict):
        print(' ext',[fwd(p) for p in pg['exterior']])
        for h in pg['holes']: print(' hole',[fwd(p) for p in h])
    else: print(' ',[fwd(p) for p in pg])
