import json, sys, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from data import D
from render import Canvas
def build(L):
    F=L['facade']; o=Polygon(D['outline'])
    inner=o.buffer(-F,join_style=2)
    cores=[]
    for c in D['cores']:
        p=c['polygon']; cores.append(Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p))
    wb=[];zl=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: zl.append(ls)
    walls=unary_union(wb)
    free=inner.difference(walls).difference(unary_union([Polygon(c.exterior) for c in cores]))
    if zl: free=free.difference(unary_union(zl).buffer(0.001,cap_style=2))
    polys=list(free.geoms) if hasattr(free,'geoms') else [free]
    return o,inner,walls,cores,polys
def main(fn,png=None):
    L=json.load(open(fn))
    o,inner,walls,cores,polys=build(L)
    spaces={}
    probs=[]
    for i,lb in enumerate(L['labels']):
        pt=Point(lb['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
        if not hit: probs.append(('label not in space',lb)); continue
        j=hit[0]
        if j in spaces: probs.append(('two labels in one space',lb,spaces[j][0]))
        spaces[j]=(lb,polys[j])
    unl=[p for j,p in enumerate(polys) if j not in spaces and p.area>0.05]
    for p in unl: probs.append(('unlabelled',round(p.area,2),[round(c,2) for c in p.representative_point().coords[0]]))
    units={}
    for j,(lb,p) in spaces.items():
        u=lb.get('unit')
        if lb['type']!='balcony': units.setdefault(u,0); units[u]+=p.area
    # doors
    for d in L['doors']:
        pt=Point(d['at'])
        if not walls.contains(pt) and not inner.exterior.distance(pt)<0.01 and inner.contains(pt):
            probs.append(('door not in wall',d))
        # find spaces near
        near=[spaces[j][0] for j in spaces if spaces[j][1].distance(pt)<0.35]
        d['_near']=[(n['type'],n.get('unit')) for n in near]
    for d in L['doors']:
        print('door',d['at'],d['kind'],d['_near'])
    for j,(lb,p) in sorted(spaces.items(),key=lambda kv:(str(kv[1][0].get('unit')),kv[1][0]['type'])):
        mrr=p.minimum_rotated_rectangle; 
        cs=list(mrr.exterior.coords); a=math.dist(cs[0],cs[1]); b=math.dist(cs[1],cs[2])
        fac=p.buffer(0.05).intersects(inner.exterior)
        print(lb.get('unit'),lb['type'],round(p.area,2),'dims %.2fx%.2f'%(min(a,b),max(a,b)),'facade' if fac else '')
    prog={p['unit_index']:p['net_area'] for p in D['programme']}
    for u in sorted(units,key=str):
        print('UNIT',u,round(units[u],1),'target',prog.get(u))
    for p in probs: print('PROBLEM',p)
    if png:
        c=Canvas(38,44,22,margin=0.5); c.grid()
        c.fill(o,(60,60,60))
        cols={'living':(250,220,120),'kitchen':(250,170,90),'dining':(240,200,150),'bedroom':(150,200,250),'bathroom':(130,230,230),'corridor':(220,220,220),'storeroom':(190,170,140),'balcony':(180,240,160)}
        ucol=[(255,0,0),(0,160,0),(0,0,255),(200,0,200),(0,180,180),(200,120,0)]
        for j,p in enumerate(polys):
            if j in spaces:
                lb=spaces[j][0]; col=cols[lb['type']]
                if lb.get('unit') is None and lb['type']=='corridor': col=(255,255,255)
                c.fill(p,col)
            else: c.fill(p,(255,0,255))
        for cr in cores: c.fill(cr,(120,40,40))
        for j,(lb,p) in spaces.items():
            u=lb.get('unit'); x,y=lb['at']; c.dot(x,y,ucol[u] if u is not None else (0,0,0),4)
        for d in L['doors']:
            c.dot(d['at'][0],d['at'][1],(255,0,0) if d['kind']=='entrance' else (0,120,0),3)
        c.save(png)
if __name__=='__main__': main(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else None)
