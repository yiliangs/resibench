import json,re,math
from shapely.geometry import Polygon
from shapely import affinity
txt=open('prompt.md').read()
d=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
A=math.radians(46.6)
c,s=math.cos(A),math.sin(A)
def tol(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
if __name__=='__main__':
    L=[tol(p) for p in d['outline']]
    us=[p[0] for p in L]; vs=[p[1] for p in L]
    print(min(us),max(us),min(vs),max(vs))
    for p in L: print(p)
    for co in d['cores']:
        print(co['type'],[tol(p) for p in co['polygon']])
