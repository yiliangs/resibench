import sys; sys.path.insert(0,'s')
from lib import *
from render import render
COL={0:(255,180,180),1:(180,255,180),2:(180,180,255),3:(255,255,150),4:(255,180,255),5:(150,255,255),None:(210,210,210)}
def report(o, img=True, verbose=True):
    res,unl,ws,cores,inner=emulate(o)
    tot={}
    for lb,p in res:
        u=lb.get('unit')
        a=p.area if p is not None else 0
        if p is None: print('LABEL MISS',lb)
        if lb['type']!='balcony': tot[u]=tot.get(u,0)+a
        if verbose: print(f"  u{u} {lb['type']:10s} {a:7.2f}  at {lb['at']}")
    prog={p['unit_index']:p['net_area'] for p in D['programme']}
    for u in sorted(tot,key=lambda k:(k is None, k if k is not None else 0)):
        print('unit',u,'net %.1f'%tot[u],'target',prog.get(u))
    for p in unl: print('UNLABELED %.2f'%p.area, [round(c,2) for c in p.representative_point().coords[0]])
    if img:
        L=[(Polygon(D['outline']),(60,60,60))]
        L.append((inner,(255,255,255)))
        for lb,p in res:
            if p is not None:
                c=COL[lb.get('unit')]
                if lb['type']=='balcony': c=(120,200,120)
                if lb['type'] in('bathroom','storeroom'): c=tuple(int(v*0.8) for v in c)
                L.append((p,c))
        for w in ws: L.append((w,(0,0,0)))
        for t,p in corepolys(): L.append((p,(90,90,90)))
        for d in o['doors']:
            L.append((Point(d['at']).buffer(d['width']/2),(255,0,0) if d['kind']=='room' else (0,160,0)))
        for lb in o['labels']:
            L.append((Point(lb['at']).buffer(0.15),(0,0,200)))
        render('a.png',L,26.5,scale=30)
        render('b.png',L,21.4,scale=30)
if __name__=='__main__':
    o=json.load(open(sys.argv[1])); report(o)
