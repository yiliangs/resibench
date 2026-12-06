# converter: world-coord layout -> rooms, areas, checks
import json,sys,math
sys.path.insert(0,'/home/agent/work/s')
from inp import D
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,polygonize,split
def cpoly(cp):
    if isinstance(cp,dict): return Polygon(cp['exterior'],cp.get('holes',[]))
    return Polygon(cp)
def convert(L,verbose=True):
    O=Polygon(D['outline'])
    fac=L['facade']
    I=O.buffer(-fac,join_style=2)
    C=unary_union([cpoly(c['polygon']) for c in D['cores']])
    wl=[];zl=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wl.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: zl.append(ls)
    WU=unary_union(wl) if wl else Polygon()
    free=I.difference(C).difference(WU)
    # split by zero lines
    if zl:
        Z=unary_union(zl)
        bnd=unary_union([free.boundary,Z])
        polys=[p for p in polygonize(bnd) if free.buffer(1e-6).contains(p.representative_point()) and p.area>1e-4]
    else:
        polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    rooms=[]
    used=set()
    for lb in L['labels']:
        pt=Point(lb['at'])
        hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',lb); continue
        if hit[0] in used: print('DUP LABEL',lb)
        used.add(hit[0])
        rooms.append(dict(lb,poly=polys[hit[0]],area=polys[hit[0]].area))
    unl=[p.area for i,p in enumerate(polys) if i not in used]
    cov=(sum(r['area'] for r in rooms)+C.intersection(O).area+O.difference(I).area+WU.intersection(I).union(O.difference(I)).area - O.difference(I).area)/O.area
    if verbose:
        print('unlabelled areas >0.05:',[round(a,2) for a in unl if a>0.05], 'sum',round(sum(unl),2))
        print('coverage approx',round(cov,4))
    return rooms,polys,WU,C,O,I
if __name__=='__main__':
    L=json.load(open(sys.argv[1]))
    rooms,*_=convert(L)
    by={}
    for r in rooms:
        u=r.get('unit','pub'); by.setdefault(u,[]).append(r)
    for u,rs in sorted(by.items(),key=lambda x:str(x[0])):
        tot=sum(r['area'] for r in rs if r['type']!='balcony')
        tgt=D['programme'][u]['net_area'] if u!='pub' else 0
        print(u,'total',round(tot,1),'target',tgt, ' '.join(f"{r['type']}:{r['area']:.1f}" for r in rs))
