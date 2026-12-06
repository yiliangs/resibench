import sys,random,copy; sys.path.insert(0,'/home/agent/work/tools')
from evalr import *
import io,contextlib
out=json.load(open('/home/agent/work/layout.json'))
base=fromglobal(out)
def nspaces(sp):
    inner,Wl,core,geoms,wp=build(sp)
    return sum(1 for g in geoms if g.area>0.05)
n0=nspaces(base); print('base spaces',n0)
for k in range(150):
    sp=copy.deepcopy(base)
    for w in sp['walls']:
        w['p']=[[x+random.uniform(-.012,.012),y+random.uniform(-.012,.012)] for x,y in w['p']]
    n=nspaces(sp)
    if n!=n0:
        f=io.StringIO()
        with contextlib.redirect_stdout(f): report(sp,verbose=False)
        print('jitter',k,n,[l for l in f.getvalue().splitlines() if 'PROB' in l and 'door' not in l])
