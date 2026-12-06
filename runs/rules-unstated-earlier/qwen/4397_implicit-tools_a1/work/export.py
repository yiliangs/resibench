import json, math
from shapely.geometry import Point, Polygon, MultiPolygon
from shapely.ops import unary_union
import build2 as B
from geo import ROUT, RCORES, inv, INPUT

def load():
    P=json.load(open('best_params.json'))
    B.build(P)
    walls=B.merge_walls(B.gen_walls())
    doors=B.make_doors(P)
    res,polys,solid_d,dup=B.simulate(walls,doors)
    return P,walls,doors,res,polys,solid_d,dup

def side_space(pt):
    Q=Point(pt)
    for s in B.spaces:
        if s['poly'].covers(Q): return ('unit' if s['unit'] is not None else 'public',s['unit'],s['type'])
    for t,p in RCORES:
        if Polygon(p.exterior).covers(Q): return ('core',t,None)
    if ROUT.covers(Q): return ('facade',None,None)
    return ('outside',None,None)

def check_doors(doors):
    problems=[]
    for x,y,w,k,o in doors:
        if o=='H': a=(x,y-0.2); b=(x,y+0.2)
        else: a=(x-0.2,y); b=(x+0.2,y)
        sa=side_space(a); sb=side_space(b)
        if sa[0]=='outside' or sb[0]=='outside':
            problems.append(('door outside',x,y,sa,sb)); continue
        if sa==sb:
            problems.append(('door same side',x,y,sa,sb))
        if k=='entrance':
            us=[s for s in (sa,sb) if s[0]=='unit']
            other=[s for s in (sa,sb) if s[0]!='unit']
            if not us or not other:
                problems.append(('entrance not unit<->public/core',x,y,sa,sb))
            elif other[0][0]=='core' and other[0][1]!='staircase':
                problems.append(('entrance to non-stair core',x,y,sa,sb))
    return problems

def connectivity(res,polys,solid_d,doors):
    # components with doors open
    inner=ROUT.buffer(-B.FAC)
    stairu=unary_union([Polygon(p.exterior) for t,p in RCORES if t=='staircase'])
    free=inner.difference(solid_d).union(stairu)
    comps=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    def comp_of(poly):
        best=None;ba=0
        for i,c in enumerate(comps):
            a=poly.intersection(c).area
            if a>ba:ba=a;best=i
        return best
    unit_comps={}
    pub_comps=set()
    for s,rp,a in res:
        if rp is None: continue
        c=comp_of(s['poly'])
        if s['unit'] is None: pub_comps.add(c)
        else: unit_comps.setdefault(s['unit'],set()).add(c)
    issues=[]
    for u,cs in unit_comps.items():
        if len(cs)>1: issues.append(f'unit {u} disconnected rooms {cs}')
        if not (cs & pub_comps): issues.append(f'unit {u} not connected to public')
    # public network connected?
    stairu=unary_union([Polygon(p.exterior) for t,p in RCORES if t=='staircase'])
    for c in pub_comps:
        if comps[c].intersection(stairu).area<1.0: issues.append(f'public comp {c} not linked to stair')
    return issues

def window_report(res):
    fb=ROUT.difference(ROUT.buffer(-B.FAC))
    out=[]
    for s,rp,a in res:
        if rp is None: continue
        if s['type'] in ('living','bedroom'):
            ok=rp.buffer(0.3).intersection(fb).area>=0.4
            if not ok: out.append((s['unit'],s['type'],round(a,2)))
    return out

def r2(v): return round(v,2)
def export():
    P,walls,doors,res,polys,solid_d,dup=load()
    assert not dup, dup
    dp=check_doors(doors)
    ci=connectivity(res,polys,solid_d,doors)
    wr=window_report(res)
    print('door problems:',dp)
    print('connectivity:',ci)
    print('windowless habitable:',wr)
    tot={}
    for s,rp,a in res:
        u=s['unit']; key=u if u is not None else 'pub'
        tot[key]=tot.get(key,0)+a
    for u in range(7): print(f'unit {u}: {tot.get(u,0):.2f} / {B.TARGET[u]}')
    # build output
    out_walls=[]
    for a,b,t in walls:
        path=[[r2(v) for v in inv(a)],[r2(v) for v in inv(b)]]
        out_walls.append({'path':path,'thickness':r2(t)})
    labels=[]
    for s,rp,a in res:
        if rp is None: continue
        pt=rp.representative_point()
        xy=[r2(v) for v in inv((pt.x,pt.y))]
        lab={'at':xy,'type':s['type']}
        if s['unit'] is not None: lab['unit']=s['unit']
        labels.append(lab)
    out_doors=[]
    for x,y,w,k,o in doors:
        out_doors.append({'at':[r2(v) for v in inv((x,y))],'width':r2(w),'kind':k})
    obj={'facade':B.FAC,'walls':out_walls,'labels':labels,'doors':out_doors}
    json.dump(obj,open('layout.json','w'))
    print('wrote layout.json:',len(out_walls),'walls',len(labels),'labels',len(out_doors),'doors')
    return obj

if __name__=='__main__':
    export()
