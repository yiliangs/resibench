import json, math
from collections import deque

L = json.load(open('/home/agent/work/layout.json'))
outline = [[0.0,1.85],[0.0,19.31],[0.39,19.31],[4.38,19.3],[5.82,19.3],[6.12,19.31],[6.12,20.7],[5.94,20.7],[5.94,21.33],[6.26,21.33],[6.26,21.15],[12.29,21.15],[12.29,21.21],[12.5,21.21],[12.5,21.15],[18.53,21.15],[18.53,21.33],[18.85,21.33],[18.85,20.7],[18.68,20.7],[18.68,19.31],[24.84,19.31],[24.84,18.98],[24.83,18.98],[24.83,1.85],[24.66,1.85],[24.66,0.0],[0.18,0.0],[0.18,1.85]]
cores = [[[12.54,10.8],[12.54,12.46],[14.14,12.46],[14.14,10.8]],
         [[8.24,9.09],[8.24,10.52],[9.69,10.52],[9.69,13.68],[12.26,13.68],[12.26,10.8],[12.25,10.8],[12.25,10.53],[16.74,10.53],[16.74,9.09]]]
prog = {0:(2.5,46),1:(3.5,79),2:(3.5,73),3:(4.5,102),4:(2.5,47)}

def pip(pt, poly):
    x,y = pt; inside=False; n=len(poly)
    for i in range(n):
        x1,y1 = poly[i]; x2,y2 = poly[(i+1)%n]
        if (y1>y)!=(y2>y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: inside=not inside
    return inside

def segdist(px,py,ax,ay,bx,by):
    dx,dy = bx-ax,by-ay
    l2 = dx*dx+dy*dy
    t = 0 if l2==0 else max(0,min(1,((px-ax)*dx+(py-ay)*dy)/l2))
    return math.hypot(px-(ax+t*dx), py-(ay+t*dy))

RES = 0.05
W = int(24.84/RES)+2; H = int(21.33/RES)+2
# grid codes: 0 empty(uncovered), 1 facade, 2 wall, 3 core, 4 door, >=10 room id
grid = [[0]*W for _ in range(H)]
edges = [(outline[i], outline[(i+1)%len(outline)]) for i in range(len(outline))]
fac = L['facade']
for j in range(H):
    y = (j+0.5)*RES
    for i in range(W):
        x = (i+0.5)*RES
        if not pip((x,y), outline): continue
        d = min(segdist(x,y,a[0],a[1],b[0],b[1]) for a,b in edges)
        if d <= fac: grid[j][i]=1; continue
        if any(pip((x,y),c) for c in cores): grid[j][i]=3; continue
        grid[j][i]=0

walls = L['walls']
for w in walls:
    t = w['thickness']; p = w['path']
    if t<=0:
        for k in range(len(p)-1):
            ax,ay = p[k]; bx,by = p[k+1]
            i0=max(0,int((min(ax,bx)-0.1)/RES)); i1=min(W-1,int((max(ax,bx)+0.1)/RES)+1)
            j0=max(0,int((min(ay,by)-0.1)/RES)); j1=min(H-1,int((max(ay,by)+0.1)/RES)+1)
            for j in range(j0,j1+1):
                y=(j+0.5)*RES
                for i in range(i0,i1+1):
                    x=(i+0.5)*RES
                    if grid[j][i]==0 and segdist(x,y,ax,ay,bx,by)<=RES/2+1e-9:
                        grid[j][i]=5
        continue
    for k in range(len(p)-1):
        ax,ay = p[k]; bx,by = p[k+1]
        i0=max(0,int((min(ax,bx)-t)/RES)); i1=min(W-1,int((max(ax,bx)+t)/RES)+1)
        j0=max(0,int((min(ay,by)-t)/RES)); j1=min(H-1,int((max(ay,by)+t)/RES)+1)
        for j in range(j0,j1+1):
            y=(j+0.5)*RES
            for i in range(i0,i1+1):
                x=(i+0.5)*RES
                if grid[j][i] in (0,) and segdist(x,y,ax,ay,bx,by)<=t/2:
                    grid[j][i]=2

# doors: carve openings (mark door cells) along wall direction
for d in L['doors']:
    x,y = d['at']; wdt=d['width']
    # find wall containing point
    best=None
    for w in walls:
        p=w['path']
        for k in range(len(p)-1):
            ax,ay=p[k]; bx,by=p[k+1]
            if segdist(x,y,ax,ay,bx,by) <= max(w['thickness']/2,0.01)+0.001:
                best=(ax,ay,bx,by,w['thickness']); break
        if best: break
    if best is None:
        print('DOOR NOT ON WALL', d); continue
    ax,ay,bx,by,t = best
    ln = math.hypot(bx-ax,by-ay); ux,uy=(bx-ax)/ln,(by-ay)/ln
    half = wdt/2
    i0=max(0,int((x-half-0.3)/RES)); i1=min(W-1,int((x+half+0.3)/RES)+1)
    j0=max(0,int((y-half-0.3)/RES)); j1=min(H-1,int((y+half+0.3)/RES)+1)
    for j in range(j0,j1+1):
        yy=(j+0.5)*RES
        for i in range(i0,i1+1):
            xx=(i+0.5)*RES
            s = (xx-x)*ux+(yy-y)*uy
            perp = abs((xx-x)*(-uy)+(yy-y)*ux)
            if abs(s)<=half and perp<=max(t/2,0.05)+0.03 and grid[j][i] in (1,2):
                grid[j][i]=4

labels = L['labels']
rid = {}
areas = {}
for n,lab in enumerate(labels):
    x,y = lab['at']; i=int(x/RES); j=int(y/RES)
    if grid[j][i] not in (0,4):
        print('LABEL IN WALL/CORE', lab, grid[j][i]); continue
    if grid[j][i]==4: print('label on door cell', lab)
    rid[n]=10+n
    q=deque([(i,j)]); grid[j][i]=10+n; cnt=0
    while q:
        ci,cj=q.popleft(); cnt+=1
        for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
            ni,nj=ci+di,cj+dj
            if 0<=ni<W and 0<=nj<H and grid[nj][ni]==0:
                grid[nj][ni]=10+n; q.append((ni,nj))
    areas[n]=cnt*RES*RES

unit_net = {u:0.0 for u in prog}
unit_rooms = {u:[] for u in prog}
for n,lab in enumerate(labels):
    a = areas.get(n,0)
    u = lab.get('unit')
    if u is None:
        print(f'public {lab["type"]}: {a:.1f}')
        continue
    if lab['type']!='balcony': unit_net[u]+=a
    unit_rooms[u].append((lab['type'],round(a,1)))
for u in sorted(prog):
    r,t = prog[u]
    print(f'unit {u} ({r}R target {t}): net {unit_net[u]:.1f}  diff {unit_net[u]-t:+.1f}')
    print('   ', sorted(unit_rooms[u]))

tot_in = sum(1 for j in range(H) for i in range(W) if grid[j][i]!=0 or pip(((i+0.5)*RES,(j+0.5)*RES),outline))
inside = sum(1 for j in range(H) for i in range(W) if pip(((i+0.5)*RES,(j+0.5)*RES),outline))
covered = sum(1 for j in range(H) for i in range(W) if grid[j][i]!=0)
print(f'coverage {covered/inside*100:.2f}%  inside {inside*RES*RES:.1f}')
# leftover pockets
seen=set(); pockets=[]
for j in range(H):
    for i in range(W):
        if grid[j][i]==0 and (i,j) not in seen and pip(((i+0.5)*RES,(j+0.5)*RES),outline):
            q=deque([(i,j)]); seen.add((i,j)); cnt=0; sx=sy=0
            while q:
                ci,cj=q.popleft(); cnt+=1; sx+=ci; sy+=cj
                for di,dj in ((1,0),(-1,0),(0,1),(0,-1)):
                    ni,nj=ci+di,cj+dj
                    if 0<=ni<W and 0<=nj<H and grid[nj][ni]==0 and (ni,nj) not in seen:
                        seen.add((ni,nj)); q.append((ni,nj))
            if cnt*RES*RES>0.05: pockets.append((round(cnt*RES*RES,2), round((sx/cnt+0.5)*RES,2), round((sy/cnt+0.5)*RES,2)))
print('uncovered pockets >0.05m2:', sorted(pockets, reverse=True)[:20])

# connectivity via doors and open-plan lines
import itertools
adj = {}
for j in range(H):
    for i in range(W):
        if grid[j][i] in (4,5):
            ns = set()
            for dj in range(-2,3):
                for di in range(-2,3):
                    ni,nj=i+di,j+dj
                    if 0<=ni<W and 0<=nj<H and grid[nj][ni]>=10: ns.add(grid[nj][ni])
            for a,b in itertools.combinations(ns,2):
                adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
pub = [10+n for n,l in enumerate(labels) if l.get('unit') is None and 10+n in rid.values() or (l.get('unit') is None and grid[int(l['at'][1]/RES)][int(l['at'][0]/RES)]>=10)]
pubid = grid[int(14.5/RES)][int(10.5/RES)]
print('pubid', pubid, 'adj edges', sum(len(v) for v in adj.values())//2)
seen={pubid}; q=deque([pubid])
while q:
    c=q.popleft()
    for nb in adj.get(c,()):
        if nb not in seen: seen.add(nb); q.append(nb)
for n,lab in enumerate(labels):
    x,y=lab['at']; g=grid[int(y/RES)][int(x/RES)]
    if g>=10 and g not in seen: print('UNREACHABLE', lab)
# entrance doors must connect public corridor to a unit space
for d in L['doors']:
    if d['kind']!='entrance': continue
    x,y=d['at']; i=int(x/RES); j=int(y/RES)
    ns=set()
    for dj in range(-6,7):
        for di in range(-6,7):
            if 0<=i+di<W and 0<=j+dj<H and grid[j+dj][i+di]>=10: ns.add(grid[j+dj][i+di])
    print('entrance', d['at'], 'regions', sorted(ns))
