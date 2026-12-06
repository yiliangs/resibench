import sys; sys.path.insert(0,'/home/agent/work/tools')
import importlib, json
from frame import *
from render import render
ns={}
exec(open('/home/agent/work/tools/lay.py').read(),ns)
lay={'facade':ns['F'],'walls':ns['walls'],'labels':ns['labels'],'doors':ns['doors']}
R=build(lay)
tot={}
used={}
for lb,ci in R['rooms']:
    if ci is None: print('LABEL MISS',lb); continue
    if ci in used: print('DUP LABEL',lb,used[ci])
    used[ci]=lb
    a=R['comps'][ci].area
    u=lb.get('unit','pub'); tot[u]=tot.get(u,0)+a
    print(f"{str(u):4} {lb['type']:10} {a:6.2f}  at {lb['at']}")
for i,c in enumerate(R['comps']):
    if i not in used and c.area>0.05: print('UNLABELED comp',round(c.area,2),c.representative_point())
print({k:round(v,1) for k,v in tot.items()})
vr=None
if len(sys.argv)>2: vr=(float(sys.argv[1]),float(sys.argv[2]))
render(lay,'/home/agent/work/tools/out.png',vrange=vr,res=0.03)
