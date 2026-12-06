from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union, transform
from tr import toL, toG, d
T=0.25
groups={'A':(2,[7,9]),'B':(5,[3,4,6]),'C':(8,[0,1])}
def ring(k):
    st,sh=groups[k]
    stair=Polygon(d['cores'][st]['polygon'])
    sl=Polygon([toL(p) for p in d['cores'][st]['polygon']])
    pts=[toL(p) for i in sh for p in d['cores'][i]['polygon']]
    us=[p[0] for p in pts]+[sl.bounds[0],sl.bounds[2]]; vs=[p[1] for p in pts]
    r=box(min(us),min(vs),max(us),sl.bounds[1]+0.15)
    rg=Polygon([toG(p) for p in r.exterior.coords])
    u=unary_union([stair,rg])
    if u.geom_type!='Polygon': print('multi',k)
    b=u.buffer(T/2,join_style=2)
    return b
def localring(k):
    b=ring(k); return Polygon([toL(p) for p in b.exterior.coords])
if __name__=='__main__':
    for k in 'ABC':
        lr=localring(k); print(k, list(lr.exterior.coords))
