import json,math
d=json.load(open('tools/input.json'))
TH=math.radians(46.54015436295207-90)
c,s=math.cos(TH),math.sin(TH)
def to_l(p): return (p[0]*c+p[1]*s, -p[0]*s+p[1]*c)
pts=[to_l(p) for p in d['outline']]
u0=min(p[0] for p in pts); v0=min(p[1] for p in pts)
def L(p):
    a=to_l(p); return (round(a[0]-u0,2),round(a[1]-v0,2))
def G(q):
    u=q[0]+u0; v=q[1]+v0
    return (u*c - v*s, u*s+v*c)
if __name__=='__main__':
    print('u0 v0',u0,v0)
    for p in d['outline']: print(L(p))
    for co in d['cores']:
        pg=co['polygon']
        ext=pg['exterior'] if isinstance(pg,dict) else pg
        print(co['type'],[L(p) for p in ext])
