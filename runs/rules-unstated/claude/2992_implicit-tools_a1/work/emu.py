import json,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
from inp import D
def load(L):
    O=Polygon(D['outline'])
    f=L['facade']
    inner=O.buffer(-f,join_style=2)
    cores=[Polygon(c['polygon']) for c in D['cores']]
    walls=[]
    for w in L['walls']:
        t=w['thickness']
        ls=LineString(w['path'])
        walls.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
    WU=unary_union(walls+cores)
    free=inner.difference(WU)
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res=[]
    for p in polys:
        labs=[l for l in L['labels'] if p.contains(Point(l['at']))]
        res.append((p,labs))
    return O,inner,cores,walls,res
if __name__=='__main__':
    L=json.load(open(sys.argv[1]))
    O,inner,cores,walls,res=load(L)
    tot={}
    for p,labs in res:
        if p.area<0.05: continue
        if len(labs)!=1: print('LAB',len(labs),round(p.area,2),p.representative_point(),[l['type'] for l in labs])
        if labs:
            l=labs[0];print(l.get('unit','-'),l['type'],round(p.area,2), 'minw~%.2f'%(2*p.area/p.length))
            if l['type']!='balcony': tot[l.get('unit','pub')]=tot.get(l.get('unit','pub'),0)+p.area
    print({k:round(v,1) for k,v in tot.items()})
    lab=sum(p.area for p,l in res if l)
    cov=(O.area-sum(p.area for p,l in res if not l))/O.area
    print('coverage',round(cov,3))
    # core contact
    for i,c in enumerate(cores):
        for p,labs in res:
            if labs and p.distance(c)<0.005: print('CORE TOUCH',i,D['cores'][i]['type'],labs[0]['type'],labs[0].get('unit'))
    # doors
    for d in L['doors']:
        pt=Point(d['at'])
        ins=[w for w in L['walls'] if LineString(w['path']).distance(pt)<0.02]
        nb=[ (l[0]['type'],l[0].get('unit')) for p,l in res if l and p.distance(pt)<max([w['thickness'] for w in ins]+[0.3])/2+0.05]
        print('door',d['kind'],d['at'],'walls',len(ins),nb)
