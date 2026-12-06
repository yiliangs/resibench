import json, math, sys, heapq
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union
from shapely.prepared import prep
import design as D
from design import R, w, U, OUTLINE, CORES, CORE_U, FACADE, PLATE
import build as B

def erode_parts(p, r):
    e = p.buffer(-r, join_style=2)
    gs = [g for g in (e.geoms if hasattr(e,'geoms') else [e]) if g.geom_type=='Polygon']
    return gs

def visgraph(poly, extra=()):
    pp = prep(poly)
    pts = []
    cs = list(poly.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        ln = LineString([a,b]); n = max(2,int(ln.length/0.7))
        for k in range(n):
            q = ln.interpolate(k/n, normalized=True)
            q = poly.representative_point() if False else q
            # pull slightly inside
            c = poly.centroid
            v = np.array([c.x-q.x, c.y-q.y]); L=np.linalg.norm(v)
            if L>0: q = Point(q.x+v[0]/L*0.25, q.y+v[1]/L*0.25)
            if pp.contains(q): pts.append(q)
    for q in extra:
        q = Point(q)
        if pp.contains(q): pts.append(q)
        else:
            q2 = poly.interpolate(poly.project(q)) if False else None
            # nearest interior point
            best=None
            for t in np.linspace(0,1,40):
                for s in np.linspace(0,1,40):
                    cand = Point(poly.bounds[0]+t*(poly.bounds[2]-poly.bounds[0]),
                                 poly.bounds[1]+s*(poly.bounds[3]-poly.bounds[1]))
                    if pp.contains(cand):
                        dd=cand.distance(q)
                        if best is None or dd<best[0]: best=(dd,cand)
            if best: pts.append(best[1])
    n=len(pts); adj=[[] for _ in range(n)]
    for i in range(n):
        for j in range(i+1,n):
            if pp.contains(LineString([pts[i],pts[j]])):
                dd=pts[i].distance(pts[j]); adj[i].append((j,dd)); adj[j].append((i,dd))
    return pts, adj

def dijkstra(pts, adj, src):
    n=len(pts); dist=[1e9]*n; dist[src]=0; pq=[(0,src)]
    while pq:
        d,i=heapq.heappop(pq)
        if d>dist[i]+1e-9: continue
        for j,wt in adj[i]:
            if d+wt<dist[j]: dist[j]=d+wt; heapq.heappush(pq,(dist[j],j))
    return dist

def main():
    cells, walls, rooms, labels, parts, drects = B.main()
    print('\n=========== EXTRA CHECKS ===========')
    probs=[]
    corr = [rooms[i] for i,l in enumerate(labels) if l.get('unit') is None][0]
    # rule 9: 1.2 m disc through corridor to each staircase
    ep = erode_parts(corr, 0.60)
    print('corridor eroded parts:', [round(g.area,2) for g in ep])
    stairs = [p for t,p in CORES if t=='staircase']
    big = max(ep,key=lambda g:g.area)
    for k,st in enumerate(stairs):
        print(f'  stair{k} distance from eroded corridor: {big.distance(st):.3f}')
        if big.distance(st) > 0.65: probs.append(f'stair{k} not reached by 1.2m disc')
    # entrances reachable
    for k,d in enumerate(B.DOORS):
        if d['kind']!='entrance': continue
        p = Point(d['at'])
        if big.distance(p) > 1.3: probs.append(f'entrance {k} far from disc region {big.distance(p):.2f}')
    # rule 29 living pinch
    for i,l in enumerate(labels):
        if l['type']!='living': continue
        gs = erode_parts(rooms[i], 0.75)
        bigs = [g.buffer(0.75).intersection(rooms[i]) for g in gs]
        bigs = [g for g in bigs if g.area>=4.0]
        if len(bigs)>1: probs.append(f'living u{l["unit"]} pinched: {[round(g.area,1) for g in bigs]}')
    # rule 5 demising: unit polygons must not touch
    up = {}
    for i,l in enumerate(labels):
        if l.get('unit') is None: continue
        up.setdefault(l['unit'],[]).append(rooms[i])
    us = {u:U(*v) for u,v in up.items()}
    for a in us:
        for b in us:
            if a<b and us[a].distance(us[b]) < 0.02:
                probs.append(f'units {a},{b} touch ({us[a].distance(us[b]):.3f})')
        if us[a].distance(corr) < 0.02: probs.append(f'unit {a} touches corridor')
        if us[a].distance(CORE_U) < 0.02: probs.append(f'unit {a} touches core')
    # rule 6
    ent = {}
    for k,d in enumerate(B.DOORS):
        if d['kind']!='entrance': continue
        touch=[i for i,r in enumerate(rooms) if r and r.distance(drects[k])<0.03]
        uu = set(labels[i].get('unit') for i in touch)
        if None not in uu: probs.append(f'entrance {k} not onto corridor: {uu}')
        for u in uu:
            if u is not None: ent[u]=ent.get(u,0)+1
    for u in range(6):
        if ent.get(u,0)!=1: probs.append(f'unit {u} has {ent.get(u,0)} entrances')
    # rule 31 bathroom door facing entrance
    for u in range(6):
        ek = [k for k,d in enumerate(B.DOORS) if d['kind']=='entrance' and
              any(labels[i].get('unit')==u for i,r in enumerate(rooms) if r and r.distance(drects[k])<0.03)]
        if not ek: continue
        k = ek[0]; d = B.DOORS[k]; dr = drects[k]
        cs = list(dr.exterior.coords)
        e1 = np.array(cs[0])-np.array(cs[1]); e2=np.array(cs[1])-np.array(cs[2])
        along = e1 if np.linalg.norm(e1)>np.linalg.norm(e2) else e2
        along = along/np.linalg.norm(along)
        perp = np.array([-along[1],along[0]])
        c = np.array(d['at'])
        # inward direction: towards unit
        ucentroid = np.array(us[u].centroid.coords[0])
        if np.dot(ucentroid-c, perp)<0: perp=-perp
        for k2,d2 in enumerate(B.DOORS):
            if d2['kind']!='room': continue
            ids=[i for i,r in enumerate(rooms) if r and r.distance(drects[k2])<0.03]
            if not any(labels[i].get('unit')==u and labels[i]['type']=='bathroom' for i in ids): continue
            c2 = np.array(d2['at']); v = c2-c
            fwd = np.dot(v,perp); lat = abs(np.dot(v,along))
            if fwd<0 or fwd>2.0: continue
            if lat > d['width']/2+0.3: continue
            cs2=list(drects[k2].exterior.coords)
            f1=np.array(cs2[0])-np.array(cs2[1]); f2=np.array(cs2[1])-np.array(cs2[2])
            a2 = f1 if np.linalg.norm(f1)>np.linalg.norm(f2) else f2
            a2=a2/np.linalg.norm(a2)
            ang = math.degrees(math.acos(min(1,abs(np.dot(a2,along)))))
            if ang<=20:
                unitpoly = prep(us[u])
                if unitpoly.contains(LineString([Point(c),Point(c2)])):
                    probs.append(f'u{u} bath door faces entrance (fwd {fwd:.2f} lat {lat:.2f} ang {ang:.1f})')
    # rule 10 escape length (approximate)
    pts, adj = visgraph(corr)
    stair_pts=[]
    for st in stairs:
        best=None
        for i,p in enumerate(pts):
            dd=p.distance(st)
            if best is None or dd<best[0]: best=(dd,i)
        stair_pts.append(best[1])
    # room graph
    n=len(rooms)
    radj=[[] for _ in range(n)]
    for k,dr in enumerate(drects):
        touch=[i for i,r in enumerate(rooms) if r and r.distance(dr)<0.03]
        for i in touch:
            for j in touch:
                if i!=j:
                    c=np.array(rooms[i].representative_point().coords[0])
                    c2=np.array(rooms[j].representative_point().coords[0])
                    p=np.array(B.DOORS[k]['at'])
                    radj[i].append((j, np.linalg.norm(c-p)+np.linalg.norm(p-c2)))
    ci = [i for i,l in enumerate(labels) if l.get('unit') is None][0]
    for u in range(6):
        ids=[i for i,l in enumerate(labels) if l.get('unit')==u]
        ek=[k for k,d in enumerate(B.DOORS) if d['kind']=='entrance' and
            any(labels[i].get('unit')==u for i,r in enumerate(rooms) if r and r.distance(drects[k])<0.03)]
        p=np.array(B.DOORS[ek[0]]['at'])
        # corridor distance entrance -> stair
        src=None
        for i,q in enumerate(pts):
            dd=np.linalg.norm(np.array(q.coords[0])-p)
            if src is None or dd<src[0]: src=(dd,i)
        dist=dijkstra(pts,adj,src[1])
        cd=min(dist[j] for j in stair_pts)+src[0]
        # within unit: from each room rep point to entrance door
        worst=0
        for i in ids:
            if labels[i]['type']=='balcony': continue
            c=np.array(rooms[i].representative_point().coords[0])
            dd=[1e9]*n; dd[i]=0; pq=[(0,i)]
            while pq:
                dd0,x=heapq.heappop(pq)
                if dd0>dd[x]+1e-9: continue
                for y,wt in radj[x]:
                    if dd0+wt<dd[y]: dd[y]=dd0+wt; heapq.heappush(pq,(dd[y],y))
            # distance to entrance = min over rooms touching entrance door
            et=[j for j,r in enumerate(rooms) if r and r.distance(drects[ek[0]])<0.03 and labels[j].get('unit')==u]
            v=min(dd[j]+np.linalg.norm(np.array(rooms[j].representative_point().coords[0])-p) for j in et)
            far=max(np.linalg.norm(np.array(q)-c) for q in rooms[i].exterior.coords)
            worst=max(worst, v+far)
        print(f'  unit {u}: in-unit {worst:.1f} + corridor {cd:.1f} = {worst+cd:.1f} m')
        if worst+cd > 35: probs.append(u'%d escape %.1f'%(u,worst+cd))
    print('\nPROBLEMS:')
    for p in probs: print('  -',p)
    if not probs: print('  none')

if __name__=='__main__':
    main()
