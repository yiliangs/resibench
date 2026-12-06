import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
from collections import defaultdict
exec(open('/home/agent/work/check.py').read())
# reuse faces, room_face, unit_rooms, adj, etc from check.py top portion
INNER=OUTPOLY.buffer(-FAC).boundary
def minrect(g):
    r=g.minimum_rotated_rectangle
    c=list(r.exterior.coords)
    e=[np.linalg.norm(np.array(c[i+1])-np.array(c[i])) for i in range(4)]
    return min(e),max(e),r.area
print("\n=== GEOM RULES ===")
for k,lb in room_face.items():
    g=faces[k]; t=lb['type']; u=lb['unit']
    if t in ('bedroom','living'):
        s,l,ra=minrect(g)
        fac=g.boundary.intersection(INNER.buffer(0.08)).length
        if s/l<0.37: print(f" R14 proportion u{u} {t} {s/l:.3f}")
        if fac<1.0: print(f" R13 facade u{u} {t} fac={fac:.2f}")
        if fac*1.4 < g.area/10: print(f" R21 glazing u{u} {t} fac={fac:.2f} area={g.area:.2f}")
    if t=='kitchen':
        if g.area<3.2: print(f" R15 kitchen small u{u} {g.area:.2f}")
        s,l,ra=minrect(g)
        if g.area/ra<0.759: print(f" R20 kitchen shape u{u} {g.area/ra:.3f}")
    if t=='bathroom':
        if g.area<1.2: print(f" R16 bath small u{u} {g.area:.2f}")
# bath width largest per unit
for u in sorted(unit_area):
    baths=[(ar,k) for t,ar,k in unit_rooms[u] if t=='bathroom']
    if baths:
        ar,k=max(baths); s,l,ra=minrect(faces[k])
        if s<1.26: print(f" R19 bath width u{u} {s:.2f}")
    liv=[ar for t,ar,k in unit_rooms[u] if t=='living']
    kits=[ar for t,ar,k in unit_rooms[u] if t=='kitchen']
    if liv and kits and max(kits)>max(liv): print(f" R27 kitchen>living u{u}")
    beds=[ar for t,ar,k in unit_rooms[u] if t=='bedroom']
    if len(beds)>=3:
        nb=sum(1 for t,ar,k in unit_rooms[u] if t=='bathroom')
        if nb<2: print(f" R30 need 2 baths u{u}")
# circulation rule25/26: BFS from entrance public room through public rooms
pub={'corridor','living','dining'}
# find entrance face per unit
ent_face={}
for dr in L['doors']:
    if dr['kind']!='entrance': continue
    p=np.array(dr['at'])
    best=None;bd=1e9
    for w in L['walls']:
        ls=LineString(w['path']);dd=ls.distance(Point(p))
        if dd<bd:bd=dd;best=w
    ls=LineString(best['path']);coords=list(ls.coords);seg=None;sd=1e9
    for a,b in zip(coords,coords[1:]):
        s=LineString([a,b]);dd=s.distance(Point(p))
        if dd<sd:sd=dd;seg=(np.array(a),np.array(b))
    t=seg[1]-seg[0];t=t/np.linalg.norm(t);n=np.array([-t[1],t[0]]);off=best['thickness']/2+0.06
    for sgn in (1,-1):
        pp=Point(p+n*off*sgn)
        for k,f in enumerate(faces):
            if f.covers(pp) and k in room_face:
                ent_face[room_face[k]['unit']]=k
print("\nentrance faces:",{u:room_face[k]['type'] for u,k in ent_face.items()})
for u in sorted(unit_area):
    ks={k for t,ar,k in unit_rooms[u]}
    if u not in ent_face: print(" R6 no entrance u",u);continue
    ef=ent_face[u]
    if room_face[ef]['type'] not in pub: print(f" R25 entrance not public u{u} {room_face[ef]['type']}")
    # public-reachable set
    seen={ef};stack=[ef]
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y in ks and y not in seen and room_face[y]['type'] in pub:
                seen.add(y);stack.append(y)
    # every non-balcony/storeroom room must be reachable via public path (dest can be private)
    for t,ar,k in unit_rooms[u]:
        if t in ('balcony','storeroom'): continue
        if k in seen: continue
        # reachable if adjacent to a public-reached room
        ok=any(y in seen for y in adj[k])
        if t=='bathroom':
            # allow via bedroom/bath if another bath public
            ok=ok or any(room_face[y]['type'] in ('bedroom','bathroom') for y in adj[k])
        if not ok: print(f" R25 unreachable u{u} {t}")
    # bedroom entry rule26
    for t,ar,k in unit_rooms[u]:
        if t!='bedroom': continue
        for y in adj[k]:
            if y not in ks: continue
            ty=room_face[y]['type']
            if ty in pub: continue
            if ty in ('bathroom','storeroom'): continue
            if ty=='balcony': continue
            print(f" R26 bedroom->{ty} u{u}")
