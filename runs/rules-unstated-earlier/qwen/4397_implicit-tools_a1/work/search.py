import build2 as B, copy, json
best=dict(south_split=9.1, cs_y=9.9, m1=20.625, m2=29.025, l2=34.225,
          n_split=7.675, u6_liv=49.0, u4_liv=49.125, u1_f=0.443, u2_y=6.5, u2_bath=5.5)
BOUNDS={'south_split':(8.9,9.5),'cs_y':(9.6,10.1),'m1':(20.0,21.6),'m2':(28.4,30.6),
        'l2':(33.9,35.2),'n_split':(7.2,8.4),'u6_liv':(47.4,50.4),'u4_liv':(47.0,50.2),'u1_f':(0.40,0.52),'u2_y':(6.0,7.0),'u2_bath':(5.0,6.0)}
def ok(t):
    for k,(lo,hi) in BOUNDS.items():
        if not lo<=t[k]<=hi: return False
    if not (t['m1']<t['m2']<t['l2']): return False
    if t['l2']-t['m2']<3.6: return False
    if t['m2']-t['m1']<6.5: return False
    return True
be=B.evaluate(best)[0]
print('start',round(be,3),flush=True)
steps={k:0.2 for k in BOUNDS}; steps['u1_f']=0.03
for it in range(80):
    improved=False
    for k in BOUNDS:
        for d in (steps[k],-steps[k]):
            t=copy.deepcopy(best); t[k]=best[k]+d
            if not ok(t): continue
            try: e,tot,dup,res,walls,doors=B.evaluate(t)
            except Exception: continue
            if dup or any(rp is None for s,rp,a in res): continue
            if e<be-1e-6: be=e; best=t; improved=True
    if not improved:
        steps={k:v*0.5 for k,v in steps.items()}
        if max(steps.values())<0.015: break
print('best',round(be,3),flush=True)
print({k:round(v,3) for k,v in best.items()},flush=True)
B.evaluate(best,verbose=True)
json.dump(best,open('best_params.json','w'))
