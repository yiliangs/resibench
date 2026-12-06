import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
d=json.load(open('/home/agent/work/layout.json'))
OUT=[[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
CORES=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
outline=Polygon(OUT); cores=unary_union([Polygon(c) for c in CORES]); F=d['facade']
fb=outline.difference(outline.buffer(-F))
wp=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in d['walls'] if w['thickness']>0]
zl=[LineString(w['path']) for w in d['walls'] if w['thickness']<=0]
walls=unary_union(wp) if wp else Polygon()
# zero-thickness walls block movement too (they separate rooms) but doors open them
zero=unary_union([l.buffer(0.03,cap_style=2) for l in zl]) if zl else Polygon()
blocked=unary_union([fb,walls])  # cores walkable; zero-thickness walls are open plan (traversable)
# door openings: rectangle centered at door, along nearest wall, width w, length thickness+0.3
opens=[]
for dr in d['doors']:
    p=Point(dr['at']); best=None;bd=1e9
    for w in d['walls']:
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<bd: bd=dd;best=(ls,w['thickness'])
    ls,t=best
    # local direction
    coords=list(ls.coords);seg=None
    for i in range(len(coords)-1):
        if LineString([coords[i],coords[i+1]]).distance(p)<0.08: seg=(coords[i],coords[i+1]);break
    if seg is None: seg=(coords[0],coords[-1])
    (ax,ay),(bx,by)=seg;dx=bx-ax;dy=by-ay;ln=math.hypot(dx,dy);dx/=ln;dy/=ln
    w=dr['width']; L=t+0.4
    # rectangle corners
    cx,cy=p.x,p.y
    pts=[(cx+dx*w/2+(-dy)*L/2, cy+dy*w/2+dx*L/2),(cx+dx*w/2-(-dy)*L/2, cy+dy*w/2-dx*L/2),
         (cx-dx*w/2-(-dy)*L/2, cy-dy*w/2-dx*L/2),(cx-dx*w/2+(-dy)*L/2, cy-dy*w/2+dx*L/2)]
    opens.append(Polygon(pts))
openU=unary_union(opens)
free=outline.difference(blocked).union(openU.intersection(outline))
# raster
res=0.06
minx,miny,maxx,maxy=outline.bounds
nx=int((maxx-minx)/res)+1; ny=int((maxy-miny)/res)+1
xs=minx+(np.arange(nx)+0.5)*res; ys=miny+(np.arange(ny)+0.5)*res
freeP=prep(free)
grid=np.zeros((ny,nx),bool)
for j,y in enumerate(ys):
    for i,x in enumerate(xs):
        grid[j,i]=freeP.contains(Point(x,y))
# label cells
labcell={}
for lab in d['labels']:
    i=int((lab['at'][0]-minx)/res); j=int((lab['at'][1]-miny)/res)
    labcell[(lab['type'],lab.get('unit'))]=(j,i)
# flood fill from a public corridor cell
from collections import deque
def flood(start):
    seen=np.zeros_like(grid); q=deque([start]); seen[start]=True
    while q:
        j,i=q.popleft()
        for dj,di in ((1,0),(-1,0),(0,1),(0,-1)):
            nj,ni=j+dj,i+di
            if 0<=nj<ny and 0<=ni<nx and grid[nj,ni] and not seen[nj,ni]:
                seen[nj,ni]=True;q.append((nj,ni))
    return seen
# start from public corridor
start=labcell[('corridor',None)]
seen=flood(start)
print('public corridor cell reachable count', seen.sum())
units={0,1,2,3,4,5}
for u in units:
    rooms=[(t,uu) for (t,uu) in labcell if uu==u]
    miss=[(t,uu) for (t,uu) in rooms if not seen[labcell[(t,uu)]]]
    print(f'u{u}: rooms={len(rooms)} unreachable={miss}')
# core reachability: check a cell inside core adjacent to corridor is reachable via door (core not in free). skip
