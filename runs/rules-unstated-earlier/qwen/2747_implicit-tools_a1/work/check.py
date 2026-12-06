import json, math, collections
import numpy as np
from shapely.geometry import Point, LineString
from geom import to_ab, cores, outline
import engine, design

out = design.out
rooms = engine.build_rooms(out['walls'], out['labels'], out['facade'])
labelled = [(p, l) for p, l in rooms if l is not None]

def space_at(pt):
    for i, (p, l) in enumerate(labelled):
        if p.covers(Point(pt)):
            return ('room', i)
    for t, g in cores:
        if t == 'staircase' and g.covers(Point(pt)):
            return ('stair', -1)
    return ('other', -2)

segs = []
for w in out['walls']:
    path = w['path']; t = w['thickness']
    for k in range(len(path)-1):
        a = np.array(path[k]); b = np.array(path[k+1])
        if np.linalg.norm(b-a) > 1e-9:
            segs.append((a, b, t))

def snap(pt):
    best = None; bd = 1e9
    for a, b, t in segs:
        ab = b-a; L2 = ab@ab
        tt = np.clip((np.array(pt)-a)@ab/L2, 0, 1)
        proj = a+tt*ab
        d = np.linalg.norm(np.array(pt)-proj)
        if d < bd:
            bd = d; best = (proj, ab/np.sqrt(L2), t, d)
    return best

adj = collections.defaultdict(set)
issues = []
for dr in out['doors']:
    proj, dirv, t, d = snap(dr['at'])
    if d > 0.12:
        issues.append(('offwall %.2f'%d, dr['kind'], tuple(round(x,2) for x in to_ab(dr['at']))))
    n = np.array([-dirv[1], dirv[0]])
    def side(sgn):
        for off in (0.2,0.35,0.5,0.7,0.9):
            s = space_at(proj+sgn*n*off)
            if s[0] != 'other': return s
        return ('other',-2)
    s1 = side(1); s2 = side(-1)
    if s1[0] == 'other' or s2[0] == 'other':
        issues.append(('side', dr['kind'], tuple(round(x,2) for x in to_ab(dr['at'])), s1, s2))
    adj[s1].add(s2); adj[s2].add(s1)

for w in out['walls']:
    if w['thickness'] == 0:
        a = np.array(w['path'][0]); b = np.array(w['path'][-1])
        dirv = (b-a)/np.linalg.norm(b-a); n = np.array([-dirv[1], dirv[0]]); mid = (a+b)/2
        s1 = space_at(mid+n*0.05); s2 = space_at(mid-n*0.05)
        adj[s1].add(s2); adj[s2].add(s1)

seen = {('stair', -1)}; stack = [('stair', -1)]
while stack:
    x = stack.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); stack.append(y)

print('issues:')
for x in issues: print('  ', x)
for u in range(7):
    idxs = [i for i, (p, l) in enumerate(labelled) if l.get('unit') == u]
    un = [labelled[i][1]['type'] for i in idxs if ('room', i) not in seen]
    print(f'unit {u}: unreachable={un}')
pub = [i for i, (p, l) in enumerate(labelled) if l.get('unit') is None]
print('public reachable:', [('room', i) in seen for i in pub])
