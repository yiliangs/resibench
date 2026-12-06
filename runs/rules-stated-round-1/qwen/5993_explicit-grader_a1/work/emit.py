import json, math
from shapely.geometry import Point, LineString, MultiLineString
from shapely.ops import unary_union
import build as b
import gen

def midline(g):
    # representative midpoint of a (multi)line: take longest component midpoint
    lines = list(g.geoms) if g.geom_type in ('MultiLineString','GeometryCollection') else [g]
    lines = [l for l in lines if l.geom_type=='LineString' and l.length>0.05]
    if not lines: return None
    l = max(lines, key=lambda x:x.length)
    return l.interpolate(0.5, normalized=True)

def emit(fname='/home/agent/work/layout.json'):
    rooms, meta = gen.make()
    rr, corr_u, walls, faces, bands = b.build(rooms, gen.CORR)
    # walls -> original frame, dedupe by rounded bounds+thickness
    out_walls=[]
    seen=set()
    for g,t in walls:
        gg = b.B(g)
        coords = list(gg.coords) if gg.geom_type=='LineString' else None
        if coords is None:
            # multiline: split
            for l in gg.geoms:
                if l.geom_type!='LineString' or l.length<0.05: continue
                cc=[[round(x,2),round(y,2)] for x,y in l.coords]
                key=(tuple(map(tuple,cc)),round(t,3))
                if key in seen: continue
                seen.add(key)
                out_walls.append({'path':cc,'thickness':round(t,2)})
        else:
            if gg.length<0.05: continue
            cc=[[round(x,2),round(y,2)] for x,y in coords]
            key=(tuple(map(tuple,cc)),round(t,3))
            if key in seen: continue
            seen.add(key)
            out_walls.append({'path':cc,'thickness':round(t,2)})
    # labels (use matched face point so label lies clear of walls)
    labels=[]
    for r in rr:
        c=r['poly'].representative_point()
        m=[f for f in faces if f.contains(c)]
        pt = m[0].representative_point() if m else c
        p = b.B(pt)
        lab={'at':[round(p.x,2),round(p.y,2)],'type':r['type']}
        if r['unit'] is not None: lab['unit']=r['unit']
        labels.append(lab)
    # corridor labels: one per corridor face
    ncl=0
    for f in faces:
        if corr_u.contains(f.representative_point()):
            cp=b.B(f.representative_point())
            labels.append({'at':[round(cp.x,2),round(cp.y,2)],'type':'corridor'})
            ncl+=1
    if ncl==0:
        cp=b.B(corr_u.representative_point())
        labels.append({'at':[round(cp.x,2),round(cp.y,2)],'type':'corridor'})
    # doors
    doors=[]
    # entrance: each unit hall <-> corridor
    for u in range(6):
        hall=[r for r in rr if r['unit']==u and r['type']=='corridor']
        if not hall: continue
        h=hall[0]['poly']
        sh=h.boundary.intersection(corr_u.boundary)
        m=midline(sh)
        if m is None:
            # fallback: nearest point
            m=h.boundary.interpolate(h.boundary.project(corr_u.representative_point()))
        p=b.B(m)
        doors.append({'at':[round(p.x,2),round(p.y,2)],'width':1.0,'kind':'entrance'})
    # doors from corridor into each staircase (escape route)
    for c in b.CORESR:
        sh = corr_u.boundary.intersection(c.boundary)
        m = midline(sh)
        if m is None: continue
        p=b.B(m)
        doors.append({'at':[round(p.x,2),round(p.y,2)],'width':1.2,'kind':'room'})
    # room doors: private room <-> public (hall/living) same unit
    pub={'corridor','living','dining'}
    priv={'bedroom','kitchen','bathroom','storeroom'}
    for i in range(len(rr)):
        for j in range(i+1,len(rr)):
            a,bb=rr[i],rr[j]
            if a['unit'] is None or a['unit']!=bb['unit']: continue
            ta,tb=a['type'],bb['type']
            if ta=='balcony' or tb=='balcony':
                other = tb if ta=='balcony' else ta
                ok = other in ('living','bedroom','dining','corridor')
            else:
                ok = (ta in pub or tb in pub) and not (ta in priv and tb in priv)
            if not ok: continue
            sh=a['poly'].boundary.intersection(bb['poly'].boundary)
            m=midline(sh)
            if m is None: continue
            p=b.B(m)
            doors.append({'at':[round(p.x,2),round(p.y,2)],'width':0.7,'kind':'room'})
    out={'facade':0.3,'walls':out_walls,'labels':labels,'doors':doors}
    json.dump(out, open(fname,'w'))
    print('wrote', fname, 'walls',len(out_walls),'labels',len(labels),'doors',len(doors))

if __name__=='__main__':
    emit()
