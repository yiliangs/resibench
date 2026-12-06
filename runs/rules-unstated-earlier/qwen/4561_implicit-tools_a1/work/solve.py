import json, math, itertools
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
CORR = box(3.66, 4.50, 25.39, 5.885)

def envelopes(w,e,g,a,c,dd, strip2_to_EU=True):
    WLo = box(-4,-1,3.66,w).union(box(3.66,-1,g,4.50))
    WU = box(-4,w,3.66,15).union(box(3.66,5.885,9.3,7.22)).union(box(3.66,9.53,a,15))
    ML = box(g,-1,10.76,4.50).union(box(10.76,-1,18.31,4.50)).union(box(18.31,-1,dd,4.50))
    MU = box(a,9.53,10.76,15).union(box(10.86,5.885,18.21,15)).union(box(18.31,9.54,c,15))
    EL = box(dd,-1,25.39,4.50).union(box(25.39,-1,34,e))
    EU = box(c,9.54,25.39,15).union(box(25.39,e,34,15))
    if strip2_to_EU:
        EU = EU.union(box(19.91,5.885,25.39,7.23))
    else:
        EL = EL.union(box(19.91,5.885,25.39,7.23))
    out=[]
    for z in (WLo,WU,ML,MU,EL,EU):
        out.append(z.intersection(base).difference(CORR).area)
    return np.array(out)

def nelder_mead(f, x0, step=0.4, iters=600):
    n=len(x0)
    pts=[np.array(x0,float)]
    for i in range(n):
        p=np.array(x0,float); p[i]+=step; pts.append(p)
    pts=np.array(pts); vals=np.array([f(p) for p in pts])
    for it in range(iters):
        idx=np.argsort(vals); pts=pts[idx]; vals=vals[idx]
        if vals[-1]-vals[0]<1e-7: break
        cen=pts[:-1].mean(axis=0)
        xr=cen+1.0*(cen-pts[-1]); fr=f(xr)
        if fr<vals[0]:
            xe=cen+2.0*(cen-pts[-1]); fe=f(xe)
            if fe<fr: pts[-1]=xe; vals[-1]=fe
            else: pts[-1]=xr; vals[-1]=fr
        elif fr<vals[-2]:
            pts[-1]=xr; vals[-1]=fr
        else:
            xc=cen+0.5*(pts[-1]-cen); fc=f(xc)
            if fc<vals[-1]: pts[-1]=xc; vals[-1]=fc
            else:
                pts=pts[0]+0.5*(pts-pts[0]); vals=np.array([f(p) for p in pts])
    idx=np.argsort(vals)
    return pts[idx[0]], vals[idx[0]]

targets = {'A':[53,70,63,70,53,63], 'B':[53,70,70,63,53,63],
           'C':[53,63,63,70,53,70], 'D':[53,70,63,63,53,70],
           'E':[63,70,53,70,53,63], 'F':[53,63,70,70,53,63]}
DED = 4.0  # approx deduction envelope->net
best=None
for name,tg in targets.items():
    for s2eu in (True,False):
        for dd0 in (21.85, 23.7, 25.39):
            tg=np.array(tg,float)
            def f(x):
                w,e,g,a,c,dd = x
                pen = 0.0
                for v,lo,hi in ((w,4.6,6.2),(e,4.6,6.2 if s2eu else 12),
                                (g,3.8,10.6),(a,3.8,10.76),(c,18.31,25.39),(dd,18.5,25.39)):
                    if v<lo: pen += 100*(lo-v)**2
                    if v>hi: pen += 100*(v-hi)**2
                if not s2eu and e<7.3: pen += 100*(7.3-e)**2
                if s2eu and w>7.0: pen += 100*(w-7.0)**2
                # shaft: dd must avoid 21.75..23.8 unless at edges
                if 21.9<dd<23.6: pen += 100*min(abs(dd-21.85),abs(dd-23.7))**2
                ar = envelopes(w,e,g,a,c,dd,s2eu)
                return float(np.sum((ar-DED-tg)**2))+pen
            x0=np.array([6.3,6.5,6.0,7.5,21.0,dd0])
            x,v = nelder_mead(f,x0)
            if best is None or v<best[0]:
                best=(v,name,s2eu,x.copy())
            print(name, s2eu, dd0, 'err %.2f'%v, 'nets', np.round(envelopes(*x,s2eu)-DED,1), 'x', np.round(x,2))
print('BEST', best[0], best[1], best[2], np.round(best[3],3))
v,name,s2eu,x = best
print('nets', np.round(envelopes(*x,s2eu)-DED,2), 'targets', targets[name])
json.dump({'config':name,'strip2_EU':s2eu,'x':list(x)}, open('/home/agent/work/solution.json','w'))
