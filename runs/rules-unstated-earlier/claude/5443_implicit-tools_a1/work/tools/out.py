import json
exec(open('/home/agent/work/tools/sim.py').read())
exec(open('/home/agent/work/tools/lay.py').read())
r=lambda p:[round(v,2) for v in tog(p)]
out={'facade':FAC,'walls':[{'path':[r(p) for p in w['p']],'thickness':w['t']} for w in walls],
 'labels':[dict({'at':r(l['at']),'type':l['type']},**({'unit':l['unit']} if l['unit'] is not None else {})) for l in labels],
 'doors':[{'at':r(d['at']),'width':d['w'],'kind':d['k']} for d in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
# verify in global
gw=[{'p':w['path'],'t':w['thickness']} for w in out['walls']]
gl=[{'at':l['at'],'type':l['type'],'unit':l.get('unit')} for l in out['labels']]
gd=[{'at':d['at'],'w':d['width'],'k':d['kind']} for d in out['doors']]
polys,sp,ua=analyze(gw,gl,gd,glob=True,verbose=False)
tgt={0:32,1:66,2:55,3:51,4:51,5:55,6:32,7:49,8:66}
for u in sorted(ua): print(u, round(ua[u],1), tgt[u], f'{100*(ua[u]-tgt[u])/tgt[u]:+.1f}%')
P_,C,inner,ws,_=build(gw,gl,gd,glob=True)
import io,contextlib
f=io.StringIO()
with contextlib.redirect_stdout(f): ok=check_doors(gw,gl,gd,polys,sp,C)
print('\n'.join(l for l in f.getvalue().splitlines() if not l.startswith('door ')), ok)
from shapely.ops import unary_union
print('wall-core overlap', round(unary_union(ws).intersection(unary_union(C)).area,4))
print('total walls',len(gw),'labels',len(gl),'doors',len(gd))
