import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
d = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); d /= np.linalg.norm(d)
n = np.array([-d[1], d[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@d), float(q@n))
inner = Polygon([to_uv(p) for p in data['outline']]).buffer(-0.3, join_style=2)
cores = unary_union([Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']])
base = inner.difference(cores)
# jog corridor: below st1 v4.50-5.88 u3.66-10.86 ; gap1 v6.54-7.96 u10.86-18.21 ;
# below st2 v4.50-5.89 u18.21-25.39 ; slots u10.86-12.16 & u16.91-18.21 v4.50-7.96
CORR = box(3.66,4.50,10.86,5.88).union(box(10.86,6.54,18.21,7.96)).union(
       box(18.21,4.50,25.39,5.89)).union(box(10.86,4.50,12.16,7.96)).union(box(16.91,4.50,18.21,7.96))

def envelopes(w,e,g,a,c,dd):
    # strip1->WU (w<=6.2), strip2->EU (e<=6.2)
    WL = box(-4,-1,3.66,w).union(box(3.66,-1,g,4.50))
    WU = box(-4,w,3.66,15).union(box(3.66,5.88,9.3,7.22)).union(box(3.66,9.53,a,15))
    ML = box(g,-1,10.86,4.50).union(box(10.86,-1,12.16,6.54)).union(box(12.16,-1,16.91,6.54)).union(
         box(16.91,-1,18.21,4.50)).union(box(18.21,-1,dd,4.50))
    MU = box(a,9.53,10.76,15).union(box(10.86,7.96,12.16,15)).union(box(12.16,7.96,16.91,15)).union(
         box(16.91,7.96,18.21,15)).union(box(18.31,9.54,c,15))
    EL = box(dd,-1,25.39,4.50).union(box(25.39,-1,34,e))
    EU = box(c,9.54,25.39,15).union(box(19.91,5.89,25.39,7.23)).union(box(25.39,e,34,15))
    return np.array([z.intersection(base).difference(CORR).area for z in (WL,WU,ML,MU,EL,EU)])

def nelder_mead(f, x0, step=0.4, iters=800):
    n=len(x0); pts=[np.array(x0,float)]
    for i in range(n):
        p=np.array(x0,float); p[i]+=step; pts.append(p)
    pts=np.array(pts); vals=np.array([f(p) for p in pts])
    for it in range(iters):
        idx=np.argsort(vals); pts=pts[idx]; vals=vals[idx]
        if vals[-1]-vals[0]<1e-8: break
        cen=pts[:-1].mean(axis=0); xr=cen+(cen-pts[-1]); fr=f(xr)
        if fr<vals[0]:
            xe=cen+2*(cen-pts[-1]); fe=f(xe)
            pts[-1],vals[-1]=(xe,fe) if fe<fr else (xr,fr)
        elif fr<vals[-2]: pts[-1],vals[-1]=xr,fr
        else:
            xc=cen+0.5*(pts[-1]-cen); fc=f(xc)
            if fc<vals[-1]: pts[-1],vals[-1]=xc,fc
            else: pts=pts[0]+0.5*(pts-pts[0]); vals=np.array([f(p) for p in pts])
    idx=np.argsort(vals); return pts[idx[0]],vals[idx[0]]

DED=5.0
best=None
for tg in ([53,70,63,70,53,63],[53,70,70,63,53,63],[53,63,63,70,53,70],[53,70,63,63,53,70]):
    tg=np.array(tg,float)
    def f(x):
        w,e,g,a,c,dd=x; pen=0.0
        for v,lo,hi in ((w,4.8,5.8),(e,4.8,6.2),(g,3.8,10.6),(a,3.8,10.76),(c,18.31,25.39),(dd,18.5,25.39)):
            if v<lo: pen+=100*(lo-v)**2
            if v>hi: pen+=100*(v-hi)**2
        if 21.9<dd<23.6: pen+=100*min(abs(dd-21.85),abs(dd-23.7))**2
        return float(np.sum((envelopes(*x)-DED-tg)**2))+pen
    for dd0 in (21.85,23.7,25.39):
        x,v=nelder_mead(f,np.array([6.0,6.0,6.0,7.5,21.0,dd0]))
        if best is None or v<best[0]: best=(v,tuple(tg),x.copy())
        print([int(t) for t in tg],dd0,'err %.1f'%v,'nets',np.round(envelopes(*x)-DED,1),'x',np.round(x,2))
print('BEST',best[0],best[1],np.round(best[2],3))
print('nets',np.round(envelopes(*best[2])-DED,2))
json.dump({'tg':list(best[1]),'x':list(best[2])},open('/home/agent/work/solution2.json','w'))
