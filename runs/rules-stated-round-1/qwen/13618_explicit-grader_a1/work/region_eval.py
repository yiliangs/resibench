import json, math
from shapely.geometry import box, LineString, Point
from shapely.ops import unary_union
import build2 as B
inp=B.inp
inner_b=B.inner.boundary

def reg_net(poly):
    # poly already clipped to free (inside facade, outside cores)
    area=poly.area
    b=poly.boundary
    fac=b.intersection(inner_b).length
    internal=b.length-fac
    return area-0.10*internal   # demising 0.2 -> half 0.1

def regions(CL,CR,v_bot,v2top,v3L,v3R):
    S2=B.S2; S3=B.S3; S1=B.S1
    R={}
    R['corr']=box(CL,v_bot,CR,S3[3]).union(box(0,v_bot,CL,S2[1])).union(box(0,S2[1],S2[0],S2[3])).union(box(S2[2],8.7,CL,10.0)).union(box(S3[2],25.3,CL,26.6))
    R[4]=box(0,0,13,v_bot)
    R[1]=box(0,S2[3],CL,S3[1])
    R[2]=box(CR,v_bot,13,v2top)
    R[3]=box(0,S3[3],CL,v3L)
    R[0]=box(0,v3L,CL,50).union(box(CR,v2top,13,50)).union(box(CL,S3[3],CR,50)).union(box(0,S1[3],13,50))
    return {k:B.clip(v) for k,v in R.items()}

def evalr(params):
    R=regions(*params)
    nets={k:reg_net(v) for k,v in R.items()}
    devs={u:100*(nets[u]-inp['programme'][u]['net_area'])/inp['programme'][u]['net_area'] for u in range(5)}
    return devs,nets

best=None
for CL in [5.4,5.7,6.0,6.3]:
  for CR in [CL+1.35,CL+1.5]:
    for v_bot in [6.6,7.0,7.4]:
      for v2top in [18,19,20,21,22]:
        for v3L in [32,33,34,35,36]:
          for v3R in [32,33,34,35,36]:
            p=(CL,CR,v_bot,v2top,v3L,v3R)
            devs,nets=evalr(p)
            score=max(abs(d) for d in devs.values())
            if nets['corr']>48: score+=100
            if best is None or score<best[0]:
                best=(score,p,devs,nets)
print('BEST score',round(best[0],2))
print('params',best[1])
print('devs',{k:round(v,1) for k,v in best[2].items()})
print('nets',{k:round(v,1) for k,v in best[3].items()})
