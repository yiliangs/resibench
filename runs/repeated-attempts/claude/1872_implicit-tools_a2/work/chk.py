import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from frame import toL, toW
d=json.load(open('inp.json'))
def run(lay, verbose=True):
    O=Polygon(d['outline'])
    f=lay['facade']
    inner=O.buffer(-f, join_style=2)
    cores=[Polygon(c['polygon']) for c in d['cores']]
    bands=[]; zero=[]
    for w in lay['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        else: zero.append(ls.buffer(0.002, cap_style=2))
    W=unary_union(bands+zero)
    free=inner.difference(W).difference(unary_union(cores))
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    spaces=[]
    for g in geoms:
        labs=[l for l in lay['labels'] if g.contains(Point(l['at']))]
        spaces.append((g,labs))
    res={}
    unl=0
    for g,labs in spaces:
        if len(labs)==0:
            unl+=g.area
            if g.area>0.05: print('UNLABELED', round(g.area,2), 'L', [toL(c) for c in g.exterior.coords][:12])
            continue
        if len(labs)>1: print('MULTI', labs)
        l=labs[0]
        res.setdefault(l.get('unit'),[]).append((l['type'],round(g.area,2)))
        # compactness
        mrr=g.minimum_rotated_rectangle
        xs=[math.dist(mrr.exterior.coords[i],mrr.exterior.coords[i+1]) for i in range(2)]
        l['_g']=g; l['_dims']=(round(min(xs),2),round(max(xs),2))
    for l in lay['labels']:
        if '_g' not in l: print('LABEL IN NO SPACE', l)
    tot=0
    for u in sorted(res, key=lambda x:(x is None, x)):
        a=sum(x[1] for x in res[u]); tot+=a
        tgt=[p['net_area'] for p in d['programme'] if p['unit_index']==u]
        print(u, round(a,2), tgt, res[u])
    print('unlabeled', round(unl,2))
    for l in lay['labels']:
        if '_g' in l and verbose: print(' ', l.get('unit'), l['type'], round(l['_g'].area,2), l['_dims'])
    # doors
    wallsls=[(LineString(w['path']),w['thickness']) for w in lay['walls']]
    for dr in lay['doors']:
        p=Point(dr['at'])
        best=min(wallsls, key=lambda x:x[0].distance(p))
        ls,t=best
        if ls.distance(p)>0.02: print('DOOR off wall', dr)
        s=ls.project(p); 
        # direction
        a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
        dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
        hw=dr['width']/2; ht=t/2+0.05
        q=ls.interpolate(s)
        rect=Polygon([(q.x-dx*hw-dy*ht,q.y-dy*hw+dx*ht),(q.x+dx*hw-dy*ht,q.y+dy*hw+dx*ht),(q.x+dx*hw+dy*ht,q.y+dy*hw-dx*ht),(q.x-dx*hw+dy*ht,q.y-dy*hw-dx*ht)])
        touch=[]
        for g,labs in spaces:
            if g.intersection(rect).area>0.01:
                touch.append((labs[0]['type'],labs[0].get('unit')) if labs else ('NONE',round(g.area,2)))
        for i,c in enumerate(cores):
            if c.intersection(rect).area>0.01: touch.append((d['cores'][i]['type'],))
        flag='' if len(touch)==2 else '  <<<<'
        print('door',dr['kind'],toL(dr['at']),touch,flag)
    return res
if __name__=='__main__':
    run(json.load(open(sys.argv[1])))
