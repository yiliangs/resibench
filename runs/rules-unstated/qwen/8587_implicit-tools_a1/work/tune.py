import json, numpy as np
from build import evaluate, DATA
targets={p['unit_index']:p['net_area'] for p in DATA['programme']}
params={f'g{u}':2.0 for u in range(6)}
# coordinate descent on each g
for sweep in range(3):
    for u in range(6):
        key=f'g{u}'
        best=None
        for g in np.arange(0.8,5.61,0.1):
            params[key]=float(g)
            ua,_,_,_,_=evaluate(params)
            err=abs(ua.get(u,0)-targets[u])
            if best is None or err<best[0]: best=(err,float(g),ua.get(u,0))
        params[key]=best[1]
        print(f'unit {u}: g={best[1]:.1f} net={best[2]:.2f} target={targets[u]} err={best[0]:.2f}')
json.dump(params,open('/home/agent/work/params.json','w'))
print('params',params)
ua,cov,unl,di,_=evaluate(params,verbose=True)
