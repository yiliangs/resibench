from validate import *
import json

def export(path='/home/agent/work/layout.json'):
    b = full()
    walls=[]
    for p,t in b.walls:
        gp = to_global_geom(LineString(p))
        pts=[[round(x,2),round(y,2)] for x,y in gp.coords]
        walls.append({'path':pts,'thickness':round(t,2)})
    labels=[]
    for (x,y),typ,unit in b.labels:
        gp = to_global_geom(Point(x,y))
        d={'at':[round(gp.x,2),round(gp.y,2)],'type':typ}
        if unit is not None: d['unit']=unit
        labels.append(d)
    doors=[]
    for (x,y),w,kind,dr in b.doors:
        gp = to_global_geom(Point(x,y))
        doors.append({'at':[round(gp.x,2),round(gp.y,2)],'width':round(w,2),'kind':kind})
    obj={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
    json.dump(obj, open(path,'w'))
    return obj

def recheck(obj):
    # rebuild builder in local frame from rounded global geometry
    b=Builder()
    for w in obj['walls']:
        lp = to_local_geom(LineString(w['path']))
        b.walls.append((list(lp.coords), w['thickness']))
    for l in obj['labels']:
        lp = to_local_geom(Point(l['at']))
        b.labels.append(((lp.x,lp.y), l['type'], l.get('unit')))
    for d in obj['doors']:
        lp = to_local_geom(Point(d['at']))
        b.doors.append(((lp.x,lp.y), d['width'], d['kind'], (1,0)))
    # fix door directions from nearest wall
    for i,((x,y),w,kind,_) in enumerate(b.doors):
        best=None;bd=1e9
        for path,t in b.walls:
            if t<=0: continue
            ls=LineString(path); dd=ls.distance(Point(x,y))
            if dd<bd: bd=dd;best=path
        if best and len(best)>=2:
            # direction of closest segment
            p=Point(x,y); seg=None;sd=1e9
            for a,c in zip(best[:-1],best[1:]):
                s=LineString([a,c]); ds=s.distance(p)
                if ds<sd: sd=ds;seg=(a,c)
            dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]; L=(dx*dx+dy*dy)**0.5
            b.doors[i]=((x,y),w,kind,(dx/L,dy/L))
    probs,asg,faces=validate(b,verbose=True)
    net=defaultdict(float)
    for f,lab in asg:
        if lab and lab[1] is not None and lab[0]!='balcony': net[lab[1]]+=f.area
    for u in range(6):
        print(f'unit {u}: {net[u]:.2f} / {DATA["programme"][u]["net_area"]}')
    return probs

if __name__=='__main__':
    obj=export()
    print('walls',len(obj['walls']),'labels',len(obj['labels']),'doors',len(obj['doors']))
    recheck(obj)
