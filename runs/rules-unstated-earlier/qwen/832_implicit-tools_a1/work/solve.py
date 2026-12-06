src = open('/home/agent/work/model.py').read().split('best=None')[0]
src = src.replace('FAC = 0.2','FAC = 0.35')
src = src.replace('allow=[4.0,4.0,3.0,2.8,4.0,4.0]','allow=[3.0,3.0,2.4,2.2,3.0,3.0]')
# thicker demising: replace buffer 0.1 -> 0.125 in dem_band only
src = src.replace("dem_band=unary_union([l.buffer(0.1,cap_style=2) for l in dem])",
                  "dem_band=unary_union([l.buffer(0.125,cap_style=2) for l in dem])")
exec(src)
import numpy as np
best=None
for CB in [25.0,25.5,26.0]:
 for LC in [-2.5,-2.9,-3.3]:
  for RC in [9.0,9.4,9.8]:
   for TS in [22.2,22.7,23.2]:
    for U3L,U3R in [(-2.5,8.0),(-2.9,8.4)]:
     for A1 in np.arange(-2.0,0.51,0.2):
      for A2 in np.arange(5.0,8.51,0.2):
       cells,nets,obs,corr=build(TS,LC,RC,A1,A2,U3L,U3R,CB)
       est=[n-a for n,a in zip(nets,allow)]
       devs=[(e-t)/t for e,t in zip(est,targets)]
       score=max(abs(x) for x in devs)
       if best is None or score<best[0]:
         best=(score,(TS,LC,RC,A1,A2,U3L,U3R,CB),est,devs,corr.difference(obs).area)
score,p,est,devs,ca=best
print('maxdev %.3f params %s corr %.2f'%(score,p,ca))
for i,(e,t,dv) in enumerate(zip(est,targets,devs)):
    print(f'U{i} tgt {t} est {e:.2f} dev {100*dv:+.1f}%')
