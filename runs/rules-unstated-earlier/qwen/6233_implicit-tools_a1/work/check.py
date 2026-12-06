import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union
from geom import outline, cores, core_union, st_to_xy, xy_to_st, rect_st, CORES
from plan import P, build, labels_and_doors, rooms, corridor_rects, INTERIOR, FAC

TARGETS = {0:80, 1:51, 2:116, 3:114, 4:92, 5:118}
ROOMCOUNT = {0:3.5, 1:2.5, 2:4.5, 3:4.5, 4:3.5, 5:4.5}

def wall_line(w):
    return LineString(w['path'])

def analyze(p, verbose=True):
    walls, R, corr = build(p)
    pos = [w for w in walls if w['thickness']>0]
    zero = [w for w in walls if w['thickness']==0]
    wu = unary_union([wall_line(w).buffer(w['thickness']/2, cap_style=2, join_style=2) for w in pos])
    facade_band = outline.difference(INTERIOR)
    free = INTERIOR.difference(core_union).difference(wu)
    labels, doors = labels_and_doors(p, R, free)
    lines = unary_union([free.boundary] + [wall_line(w) for w in zero])
    polys = [g for g in polygonize(lines) if free.contains(g.representative_point())]
    # assign labels
    lab_map = {}
    for key, lab in labels:
        pt = Point(lab['at'])
        found = None
        for i,g in enumerate(polys):
            if g.contains(pt):
                found = i; break
        lab_map[key] = found
        if found is None and verbose:
            print("LABEL NOT IN ANY SPACE:", key, lab)
    space_label = {}
    for key, i in lab_map.items():
        if i is not None:
            space_label.setdefault(i, []).append(key)
    areas = {u:0.0 for u in TARGETS}
    room_areas = {}
    unlabeled = []
    for i,g in enumerate(polys):
        keys = space_label.get(i, [])
        if not keys:
            if g.area > 0.25:
                unlabeled.append((round(g.area,2), [round(v,2) for v in xy_to_st(*g.representative_point().coords[0])]))
            continue
        key = keys[0]
        if key=='corr': continue
        r = next(r for r in R if r['key']==key)
        areas[r['unit']] += g.area
        room_areas[key] = round(g.area,2)
    if verbose:
        print("unlabeled spaces:", unlabeled)
        tot=0
        for u in sorted(TARGETS):
            dev = areas[u]-TARGETS[u]
            tot+=abs(dev)/TARGETS[u]
            print(f"unit {u}: net {areas[u]:.1f} target {TARGETS[u]} dev {dev:+.1f} ({dev/TARGETS[u]*100:+.1f}%)")
        print("total rel dev:", round(tot/6*100,2),"%")
        print("room areas:", room_areas)
    # ---- doors ----
    def space_at(pt):
        for i,g in enumerate(polys):
            if g.contains(pt): return i
        return None
    door_edges = []
    problems = []
    for dd in doors:
        pt = Point(dd['at'])
        best=None; bestd=1e9
        for w in pos:
            L = wall_line(w)
            d = L.distance(pt)
            if d < bestd:
                bestd=d; best=w
        if best is None or bestd > 0.03:
            problems.append(("door not on wall", dd)); continue
        L = wall_line(best)
        # direction at nearest point
        frac = L.project(pt)
        eps=0.05
        p1 = L.interpolate(max(0,frac-eps)); p2 = L.interpolate(min(L.length,frac+eps))
        dx,dy = p2.x-p1.x, p2.y-p1.y
        n = math.hypot(dx,dy)
        if n==0: problems.append(("door degenerate",dd)); continue
        nx,ny = -dy/n, dx/n
        off = best['thickness']/2 + 0.08
        sA = space_at(Point(pt.x+nx*off, pt.y+ny*off))
        sB = space_at(Point(pt.x-nx*off, pt.y-ny*off))
        if sA is None or sB is None:
            problems.append(("door side missing", dd, sA, sB)); continue
        door_edges.append((sA,sB,dd['kind']))
        # entrance check
        kA = space_label.get(sA,[]); kB = space_label.get(sB,[])
        if dd['kind']=='entrance':
            ok = (('corr' in kA) != ('corr' in kB)) and any(k!='corr' for k in kA+kB)
            if not ok: problems.append(("entrance sides", dd, kA, kB))
    if verbose:
        for pr in problems: print("DOOR PROBLEM:", pr)
    # ---- connectivity ----
    adj = {i:set() for i in range(len(polys))}
    for a,b,k in door_edges:
        adj[a].add(b); adj[b].add(a)
    # open (zero-thickness) adjacency between same-unit spaces
    for i in range(len(polys)):
        for j in range(i+1,len(polys)):
            ki = space_label.get(i,[]); kj = space_label.get(j,[])
            if not ki or not kj: continue
            if ki[0]=='corr' or kj[0]=='corr': continue
            ri = next(r for r in R if r['key']==ki[0]); rj = next(r for r in R if r['key']==kj[0])
            if ri['unit']!=rj['unit']: continue
            shared = polys[i].boundary.intersection(polys[j].boundary)
            if shared.is_empty: continue
            uncovered = shared.difference(wu)
            if uncovered.length > 0.25:
                adj[i].add(j); adj[j].add(i)
    # unit connectivity
    for u in TARGETS:
        idxs = [i for i,ks in space_label.items() if ks and ks[0]!='corr' and next(r for r in R if r['key']==ks[0])['unit']==u]
        if not idxs: continue
        seen={idxs[0]}; stack=[idxs[0]]
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        missing = [space_label[i] for i in idxs if i not in seen]
        if missing and verbose: print(f"UNIT {u} DISCONNECTED:", missing)
    # corridor connectivity to stairs
    corr_idxs = [i for i,ks in space_label.items() if 'corr' in ks]
    if len(corr_idxs)!=1 and verbose: print("CORRIDOR split into", len(corr_idxs), "spaces")
    if corr_idxs:
        cg = polys[corr_idxs[0]]
        for c,cp in zip(CORES,cores):
            if c['type']!='staircase': continue
            shared = cg.boundary.intersection(cp.boundary)
            unc = shared.difference(wu)
            if verbose: print("stair access length:", round(unc.length,2))
    # demising
    dem_problems=[]
    for i in range(len(polys)):
        ki = space_label.get(i,[])
        if not ki or ki[0]=='corr': continue
        ri = next(r for r in R if r['key']==ki[0])
        for j in range(i+1,len(polys)):
            kj = space_label.get(j,[])
            if not kj or kj[0]=='corr': continue
            rj = next(r for r in R if r['key']==kj[0])
            if ri['unit']==rj['unit']: continue
            shared = polys[i].boundary.intersection(polys[j].boundary)
            if shared.is_empty: continue
            unc = shared.difference(wu)
            if unc.length>0.1: dem_problems.append((ki,kj,round(unc.length,2)))
        for cp in cores:
            shared = polys[i].boundary.intersection(cp.boundary)
            if shared.is_empty: continue
            unc = shared.difference(wu)
            if unc.length>0.1: dem_problems.append((ki,'core',round(unc.length,2)))
    if verbose:
        for d in dem_problems: print("DEMISING PROBLEM:", d)
    return dict(areas=areas, problems=problems, demising=dem_problems,
                unlabeled=unlabeled, room_areas=room_areas, walls=walls,
                labels=[l for _,l in labels], doors=doors)

if __name__=='__main__':
    analyze(P)
