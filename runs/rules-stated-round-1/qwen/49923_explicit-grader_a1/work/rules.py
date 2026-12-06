import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
import check
from check import OUT, CORES, STAIRS, D

def minrect(p):
    best = None
    hull = p.convex_hull
    coords = list(hull.exterior.coords)
    for i in range(len(coords)-1):
        a, b = coords[i], coords[i+1]
        ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
        q = affinity.rotate(p, -ang, origin=(0,0))
        x0,y0,x1,y1 = q.bounds
        w,h = x1-x0, y1-y0
        ar = w*h
        if best is None or ar < best[0]:
            best = (ar, min(w,h), max(w,h), ang)
    return best

def facade_len(poly, unit_spaces, fac=0.30):
    """length of room edges on the outline (within wall thickness) or along own balcony"""
    ring = OUT.exterior
    bal = unary_union([s['poly'] for s in unit_spaces if s['type']=='balcony']) if any(s['type']=='balcony' for s in unit_spaces) else None
    tot = 0.0
    cs = list(poly.exterior.coords)
    for i in range(len(cs)-1):
        a,b = cs[i], cs[i+1]
        seg = LineString([a,b])
        L = seg.length
        if L < 0.05: continue
        mid = seg.interpolate(0.5, normalized=True)
        if ring.distance(mid) <= fac+0.02:
            tot += L
        elif bal is not None and bal.distance(mid) <= 0.25:
            tot += L
    return tot

def run():
    J, spaces, adj, doorinfo, unl = check.analyse(verbose=False)
    prog = {p['unit_index']: p for p in D['programme']}
    print('=== extra checks ===')
    for u in sorted(prog):
        rs = [s for s in spaces if s['unit']==u]
        beds = [s for s in rs if s['type']=='bedroom']
        livs = [s for s in rs if s['type']=='living']
        kits = [s for s in rs if s['type']=='kitchen']
        baths= [s for s in rs if s['type']=='bathroom']
        stos = [s for s in rs if s['type']=='storeroom']
        msgs=[]
        for s in beds+livs:
            ar, sh, lo, ang = minrect(s['poly'])
            if sh < 0.37*lo: msgs.append(f"PROP {s['type']} {sh:.2f}/{lo:.2f}={sh/lo:.2f}")
            if s['area'] < 10: msgs.append(f"MIN {s['type']} {s['area']:.2f}")
            fl = facade_len(s['poly'], rs)
            if fl < 1.0: msgs.append(f"WIN {s['type']} facade {fl:.2f}")
            if fl*1.4 < s['area']/10: msgs.append(f"GLAZE {s['type']} {fl:.2f} vs {s['area']:.2f}")
        for s in kits:
            ar, sh, lo, ang = minrect(s['poly'])
            if s['area'] < 3.2: msgs.append(f"KITMIN {s['area']:.2f}")
            if s['area']/ar < 0.759: msgs.append(f"KITSHAPE {s['area']/ar:.3f}")
            if lo > 2*sh:
                # check open to living along long side
                ok=False
                for lv in livs:
                    shared = s['poly'].boundary.intersection(lv['poly'].boundary)
                    if shared.length >= 0.9*lo and sh>=1.5: ok=True
                if not ok: msgs.append(f"KITPROP {lo:.2f}/{sh:.2f}")
            if livs and s['area'] > max(l['area'] for l in livs): msgs.append('KITBIG')
        if baths:
            b = max(baths, key=lambda s:s['area'])
            ar, sh, lo, ang = minrect(b['poly'])
            if sh < 1.26: msgs.append(f"BATHW {sh:.2f}")
            for s in baths:
                if s['area']<1.2: msgs.append('BATHMIN')
        if stos and beds:
            if max(s['area'] for s in stos) > 0.72*min(b['area'] for b in beds):
                msgs.append(f"STO {max(s['area'] for s in stos):.2f} vs {min(b['area'] for b in beds):.2f}")
        if len(beds)>=3 and len(baths)<2: msgs.append('BATHCOUNT')
        print(f"unit {u}: {'OK' if not msgs else '; '.join(msgs)}")
    # demising: units must not touch
    print('--- separation ---')
    for i in range(len(spaces)):
        for j in range(i+1,len(spaces)):
            a,b = spaces[i], spaces[j]
            if a['unit'] is None or b['unit'] is None or a['unit']==b['unit']: continue
            d = a['poly'].distance(b['poly'])
            if d < 0.05: print('UNITS TOUCH', a['unit'],a['type'],b['unit'],b['type'],round(d,3))
    for s in spaces:
        if s['unit'] is None: continue
        for c in CORES:
            if s['poly'].distance(c) < 0.05:
                print('UNIT TOUCHES CORE', s['unit'], s['type'])
    # connectivity through doors
    print('--- connectivity ---')
    idx = {id(s):i for i,s in enumerate(spaces)}
    for u in sorted(prog):
        ids = [i for i,s in enumerate(spaces) if s['unit']==u]
        seen={ids[0]}
        st=[ids[0]]
        while st:
            x=st.pop()
            for y in adj[x]:
                if y in ids and y not in seen: seen.add(y); st.append(y)
        if len(seen)!=len(ids): print('UNIT DISCONNECTED', u, len(seen), len(ids))
    # public/private reachability (rule 25/26)
    print('--- circulation ---')
    PUB={'living','dining','corridor'}
    for u in sorted(prog):
        ids=[i for i,s in enumerate(spaces) if s['unit']==u]
        ent=[(d,t) for d,t in doorinfo if d and d['kind']=='entrance' and any(i in ids for i in t)]
        if len(ent)!=1: print('ENT COUNT',u,len(ent)); continue
        t=[i for i in ent[0][1] if i in ids]
        if not t: print('ENT no unit side',u); continue
        root=t[0]
        if spaces[root]['type'] not in PUB: print('ENT not public',u,spaces[root]['type'])
        seen={root}; st=[root]
        while st:
            x=st.pop()
            for y in adj[x]:
                if y in ids and y not in seen and spaces[y]['type'] in PUB:
                    seen.add(y); st.append(y)
        for i in ids:
            ty=spaces[i]['type']
            if ty in ('balcony','storeroom') or i in seen: continue
            if ty=='bathroom':
                if i in seen or any(j in seen for j in adj[i]): continue
                # via bedroom allowed if another bath public
                others=[k for k in ids if spaces[k]['type']=='bathroom' and k!=i and any(j in seen for j in adj[k])]
                if others and any(spaces[j]['type']=='bedroom' and j in seen for j in adj[i]): continue
                print('BATH reach',u); continue
            if not any(j in seen for j in adj[i]):
                print('REACH',u,ty)
        for i in ids:
            if spaces[i]['type']!='bedroom': continue
            for j in adj[i]:
                tj=spaces[j]['type']
                if tj in PUB or tj=='balcony': continue
                if tj in ('bathroom','storeroom'):
                    # must be reached only through this bedroom
                    others=[k for k in adj[j] if k!=i and spaces[k]['unit']==u]
                    if not others: continue
                    print('BEDENTRY?',u,tj)
                else:
                    print('BEDENTRY',u,tj)
    print('--- hallway ends (approx) ---')
    for u in sorted(prog):
        for s in spaces:
            if s['unit']!=u or s['type']!='corridor': continue
            ar,sh,lo,ang = minrect(s['poly'])
            # doors on this corridor
            i = idx[id(s)]
            ds=[]
            for d,t in doorinfo:
                if d and i in t:
                    q = affinity.rotate(Point(d['at']), -ang, origin=(0,0))
                    ds.append(q.x)
            ds.sort()
            q = affinity.rotate(s['poly'], -ang, origin=(0,0))
            x0,y0,x1,y1=q.bounds
            if len(ds)>=2:
                west = ds[1]-x0; east = x1-ds[-2]
                if west>4.31 or east>4.31: print('HALLEND',u,round(west,2),round(east,2))
            else:
                print('HALL few doors',u,len(ds))
    print('--- balcony/other ---')
    print('unused', round(sum(p.area for p in unl),3), 'plate', round(OUT.area,2))

run()
