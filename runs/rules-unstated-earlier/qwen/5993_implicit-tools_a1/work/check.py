import json, math
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
from geom import D, OUT, CORES
from frame import to_st
from build import regions, INNER

def check(lay, verbose=True):
    polys, free = regions(lay)
    issues = []
    # label -> region
    labreg = {}
    reglab = {}
    for i,l in enumerate(lay['labels']):
        p = Point(l['at'])
        hit = [j for j,g in enumerate(polys) if g.contains(p)]
        if not hit:
            issues.append(f"label {i} {l['type']} u={l.get('unit')} not in any region"); continue
        if len(hit)>1: issues.append(f"label {i} in multiple regions")
        j = hit[0]
        if j in reglab: issues.append(f"region {j} has two labels: {reglab[j]} and {i}")
        reglab[j]=i; labreg[i]=j
    for j,g in enumerate(polys):
        if j not in reglab and g.area>0.05:
            c=g.representative_point(); st=to_st((c.x,c.y))
            issues.append(f"unlabelled region area={g.area:.2f} st=({st[0]:.2f},{st[1]:.2f})")
    # walls vs cores
    for w in lay['walls']:
        if w['thickness']<=0: continue
        b = LineString(w['path']).buffer(w['thickness']/2, cap_style=2)
        for k,c in enumerate(CORES):
            inter = b.intersection(c).area
            if inter > 0.02:
                issues.append(f"wall overlaps core {k} by {inter:.3f} m2")
    # doors
    wallgeoms = [(LineString(w['path']), w) for w in lay['walls']]
    for i,d in enumerate(lay['doors']):
        p = Point(d['at'])
        cand = [(ls.distance(p), ls, w) for ls,w in wallgeoms if w['thickness']>0]
        cand.sort(key=lambda x:x[0])
        dist, ls, w = cand[0]
        if dist > w['thickness']/2 + 0.02:
            issues.append(f"door {i} {d['kind']} at {d['at']} not on a wall (dist {dist:.3f})")
            continue
        # direction of wall at door
        pr = ls.project(p); q = ls.interpolate(pr)
        eps=0.05
        q0 = ls.interpolate(max(0,pr-eps)); q1 = ls.interpolate(min(ls.length,pr+eps))
        tx,ty = q1.x-q0.x, q1.y-q0.y
        L=math.hypot(tx,ty); tx,ty=tx/L,ty/L
        nx,ny = -ty,tx
        off = w['thickness']/2 + 0.06
        pa = Point(q.x+nx*off, q.y+ny*off); pb = Point(q.x-nx*off, q.y-ny*off)
        def regof(pt):
            for j,g in enumerate(polys):
                if g.contains(pt): return j
            return None
        ra, rb = regof(pa), regof(pb)
        la = lay['labels'][reglab[ra]] if ra in reglab else None
        lb = lay['labels'][reglab[rb]] if rb in reglab else None
        # door extent within wall
        half = d['width']/2
        if pr-half < -0.01 or pr+half > ls.length+0.01:
            issues.append(f"door {i} extends past wall end (pos {pr:.2f} len {ls.length:.2f} w {d['width']})")
        if d['kind']=='entrance':
            ok = (la is not None and lb is not None and
                  ((la.get('unit') is not None and lb.get('unit') is None) or
                   (lb.get('unit') is not None and la.get('unit') is None)))
            if not ok:
                issues.append(f"entrance door {i} does not connect unit<->public: {la} | {lb}")
        else:
            if ra is None and rb is None:
                issues.append(f"room door {i} connects nothing")
        d['_sides']=(reglab.get(ra),reglab.get(rb))
    # connectivity per unit: rooms reachable from entrance
    adj = {}
    for d in lay['doors']:
        a,b = d.get('_sides',(None,None))
        if a is None or b is None: continue
        adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    # open plan (zero thickness walls) also connect
    for w in lay['walls']:
        if w['thickness']!=0: continue
        ls=LineString(w['path'])
        for f in (0.25,0.5,0.75):
            q=ls.interpolate(f,normalized=True)
            q0=ls.interpolate(max(0,f*ls.length-0.05)); q1=ls.interpolate(min(ls.length,f*ls.length+0.05))
            tx,ty=q1.x-q0.x,q1.y-q0.y; L=math.hypot(tx,ty); nx,ny=-ty/L,tx/L
            pa=Point(q.x+nx*0.05,q.y+ny*0.05); pb=Point(q.x-nx*0.05,q.y-ny*0.05)
            ra=rb=None
            for j,g in enumerate(polys):
                if g.contains(pa): ra=j
                if g.contains(pb): rb=j
            if ra in reglab and rb in reglab:
                a,b=reglab[ra],reglab[rb]
                adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    for u in range(D['units']):
        rooms=[i for i,l in enumerate(lay['labels']) if l.get('unit')==u]
        ent=[i for i,l in enumerate(lay['labels']) if l.get('unit')==u and l['type']=='corridor']
        # find entrance door side in unit
        start=set()
        for d in lay['doors']:
            if d['kind']!='entrance': continue
            a,b=d.get('_sides',(None,None))
            for x in (a,b):
                if x is not None and lay['labels'][x].get('unit')==u: start.add(x)
        seen=set(start); stack=list(start)
        while stack:
            x=stack.pop()
            for y in adj.get(x,()):
                if y not in seen: seen.add(y); stack.append(y)
        missing=[i for i in rooms if i not in seen]
        for i in missing:
            issues.append(f"unit {u}: room {lay['labels'][i]['type']} at {lay['labels'][i]['at']} not reachable from entrance")
    # room count
    for pr in D['programme']:
        u=pr['unit_index']
        ls=[l for l in lay['labels'] if l.get('unit')==u]
        n=sum(1 for l in ls if l['type'] in ('living','bedroom'))+0.5*sum(1 for l in ls if l['type']=='kitchen')
        if abs(n-pr['rooms'])>1e-6:
            issues.append(f"unit {u}: room count {n} != {pr['rooms']}")
    if verbose:
        print('ISSUES:' if issues else 'NO ISSUES')
        for x in issues: print(' -',x)
    return issues

if __name__=='__main__':
    lay=json.load(open('/home/agent/work/layout.json'))
    check(lay)
