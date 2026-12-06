import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely.prepared import prep

inp=json.load(open('/home/agent/work/input.json')); lay=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(inp['outline']); CORES=[Polygon(c['polygon']) for c in inp['cores']]
F=lay['facade']; INNER=OUT.buffer(-F,join_style=2)
bands=[];zero=[]
for w in lay['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
WALL=unary_union(bands); CORE=unary_union(CORES)
free=INNER.difference(unary_union(bands+CORES))
faces=[p for p in polygonize(unary_union([free.boundary]+zero)) if free.contains(p.representative_point())]
lab={}
for l in lay['labels']:
    for i,f in enumerate(faces):
        if f.contains(Point(l['at'])): lab[i]=(l['type'],l.get('unit'))
ch={'living':'L','kitchen':'K','dining':'D','bedroom':'B','bathroom':'b','corridor':'c','storeroom':'S'}
pf=[prep(f) for f in faces]; pw=prep(WALL); pc=prep(CORE); pi=prep(INNER)
p0=np.array([0.0,2.04]); p1=np.array([16.68,0.16])
U=(p1-p0)/np.linalg.norm(p1-p0); V=np.array([-U[1],U[0]])
step=0.2
rows=[]
for iv in range(int(16.6/step),-1,-1):
    v=iv*step
    row=''
    for iu in range(0,int(17.2/step)):
        u=iu*step
        q=p0+u*U+v*V; pt=Point(q[0],q[1])
        if not pi.contains(pt): row+=' ' if not OUT.contains(pt) else '.'
        elif pc.contains(pt): row+='#'
        elif pw.contains(pt): row+='+'
        else:
            c='?'
            for i,f in enumerate(pf):
                if f.contains(pt):
                    t,un=lab.get(i,('?',None))
                    c=ch.get(t,'?')
                    if t=='corridor' and un is None: c='P'
                    elif un is not None: c=c if un==0 else c.lower() if c in 'LKD' else c
                    if un==1 and c in 'BbS': c={'B':'2','b':'1','S':'s'}[c]
                    if un==1 and c in 'c': c='h'
                    break
            row+=c
    rows.append(f'{v:5.1f} '+row)
print('      '+''.join(str(int(i*step)%10) for i in range(int(17.2/step))))
print('\n'.join(rows))
print('legend: L/l living0/1  K/k kitchen  D/d dining  B bedroom0 2 bedroom1  b bath0 1 bath1  S/s store  c corridor0 h corridor1 P public  # core + wall . facade')
