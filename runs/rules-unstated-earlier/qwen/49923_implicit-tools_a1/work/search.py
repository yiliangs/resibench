import build, json, itertools, random
from geom import DATA
tgt=[DATA['programme'][u]['net_area'] for u in range(6)]

def score(P):
    w,l,d=build.make(P)
    nets,pub,unl,comps,cl=build.simulate(w,l,d)
    err=sum((nets[u]-tgt[u])**2 for u in range(6))
    # keep corridor reasonable, penalize huge
    err+=0.15*max(0,pub-46)**2
    # penalize extra unlabeled beyond 2 stair voids
    extra=[a for a in unl if a[0]>0.5]
    err+=5*len(extra)
    return err,nets,pub

P=dict(build.DEFAULT)
P.update(SW=3.9,SE=5.2,B01=12.879,B12=24.8)
steps=dict(SW=0.15,SE=0.15,B01=0.15,B12=0.2)
bounds=dict(SW=(3.6,4.3),SE=(4.95,5.7),B01=(12.3,12.879),B12=(23.6,25.4))
best,_,_=score(P)
print('start',round(best,2))
for it in range(8):
    improved=False
    for k in steps:
        for sgn in (1,-1):
            Q=dict(P); Q[k]=round(P[k]+sgn*steps[k],3)
            lo,hi=bounds[k]
            if not(lo<=Q[k]<=hi): continue
            if Q['SE']-Q['SW']<1.2: continue
            s,nets,pub=score(Q)
            if s<best-1e-6:
                best=s; P=Q; improved=True
    print(f'iter {it} best {best:.2f} P {P}')
    if not improved:
        for k in steps: steps[k]*=0.5
        if max(steps.values())<0.03: break
w,l,d=build.make(P)
nets,pub,unl,comps,cl=build.simulate(w,l,d,dump=True)
print('FINAL',P,'nets',[round(x,1) for x in nets],'pub',round(pub,1))
json.dump(build.to_json(w,l,d),open('layout.json','w'),indent=1)
json.dump(P,open('params.json','w'))
print('wrote layout.json')
