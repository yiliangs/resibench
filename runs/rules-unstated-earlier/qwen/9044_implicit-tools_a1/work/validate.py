from layout_south import *
from shapely.geometry import Point, LineString
from collections import defaultdict

def full():
    b = Builder(); build_south(b)
    n = mirror(b)
    b.walls += n.walls; b.labels += n.labels; b.doors += n.doors
    return b

def validate(b, verbose=True):
    faces, wall_u = build_faces(b)
    asg = assign(b, faces)
    problems = []
    # label bijection
    used = defaultdict(int)
    for f,lab in asg:
        if lab is None: problems.append(f'unlabeled face area {f.area:.2f} at {f.centroid}')
    for (p,typ,unit) in b.labels:
        hits = [i for i,f in enumerate(faces) if f.contains(Point(p))]
        if len(hits)!=1: problems.append(f'label {typ}{unit} at {p} hits {len(hits)} faces')
        else: used[hits[0]]+=1
    for i,c in used.items():
        if c>1: problems.append(f'face {i} has {c} labels')
    # door graph
    def face_at(pt):
        for i,f in enumerate(faces):
            if f.contains(Point(pt)): return ('f',i)
        for k,c in enumerate(CORES):
            if c.contains(Point(pt)): return ('c',k)
        return None
    adj = defaultdict(set)
    for (p,w,kind,d) in b.doors:
        nvec = (-d[1], d[0])
        # find wall thickness at door
        t = 0.2
        for path,th in b.walls:
            ls = LineString(path)
            if ls.distance(Point(p)) < th/2+0.02:
                t = max(t, th)
        off = t/2+0.06
        a = face_at((p[0]+nvec[0]*off, p[1]+nvec[1]*off))
        c = face_at((p[0]-nvec[0]*off, p[1]-nvec[1]*off))
        if a is None or c is None:
            problems.append(f'door {p} side missing {a} {c}')
            continue
        adj[a].add(c); adj[c].add(a)
        # entrance must connect unit<->corridor/core
        if kind=='entrance':
            ua = asg[a[1]][1] if a[0]=='f' else None
            uc = asg[c[1]][1] if c[0]=='f' else None
            if ua is not None and uc is not None and ua[1]!=uc[1] and ua[1] is not None and uc[1] is not None:
                problems.append(f'entrance door {p} joins two units {ua} {uc}')
    # connectivity per unit
    def comp(start):
        seen={start}; st=[start]
        while st:
            x=st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        return seen
    for u in range(6):
        uf = [i for i,(f,lab) in enumerate(asg) if lab and lab[1]==u]
        if not uf: continue
        # entrance face: unit side of an entrance door
        ent = None
        for (p,w,kind,d) in b.doors:
            if kind!='entrance': continue
            nvec=(-d[1],d[0]); off=0.2
            for s in (1,-1):
                q=(p[0]+nvec[0]*off*s, p[1]+nvec[1]*off*s)
                for i in uf:
                    if faces[i].contains(Point(q)): ent=('f',i)
        if ent is None:
            problems.append(f'unit {u} no entrance'); continue
        cc = comp(ent)
        missing = [i for i in uf if ('f',i) not in cc]
        if missing: problems.append(f'unit {u} rooms not connected: {[round(faces[i].area,1) for i in missing]}')
        if not any(x[0]=='c' for x in cc): problems.append(f'unit {u} cannot reach a core')
    # public corridors reach core
    for i,(f,lab) in enumerate(asg):
        if lab and lab[0]=='corridor' and lab[1] is None:
            cc = comp(('f',i))
            if not any(x[0]=='c' for x in cc): problems.append(f'public corridor {i} no core access')
    # demising: different unit faces share boundary
    for i in range(len(faces)):
        li = asg[i][1]
        if not li or li[1] is None: continue
        for j in range(i+1,len(faces)):
            lj = asg[j][1]
            if not lj or lj[1] is None or lj[1]==li[1]: continue
            sh = faces[i].boundary.intersection(faces[j].boundary)
            if sh.length>0.05: problems.append(f'demising units {li[1]}/{lj[1]} share {sh.length:.2f}m')
    # unit faces touch core without wall
    for i,(f,lab) in enumerate(asg):
        if not lab or lab[1] is None: continue
        for k,c in enumerate(CORES):
            sh = f.boundary.intersection(c.boundary)
            if sh.length>0.05:
                if not wall_u.buffer(0.01).contains(sh):
                    problems.append(f'unit {lab[1]} face {i} touches core {k} without wall ({sh.length:.2f}m)')
    if verbose:
        print('PROBLEMS:' if problems else 'ALL CHECKS PASSED')
        for p in problems: print('  -',p)
    return problems, asg, faces

if __name__=='__main__':
    b = full()
    probs, asg, faces = validate(b)
    net=defaultdict(float)
    for f,lab in asg:
        if lab and lab[1] is not None and lab[0]!='balcony': net[lab[1]]+=f.area
    for u in range(6):
        print(f'unit {u}: {net[u]:.2f} / {DATA["programme"][u]["net_area"]}')
