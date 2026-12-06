import json,math,zlib,struct,sys
exec(open('/home/agent/work/geo.py').read())
from shapely import contains_xy
import numpy as np
F=0.5
INNER=OUT.buffer(-F,join_style=2)
MID=OUT.buffer(-F/2,join_style=2)
COREU=unary_union(CORES)
def wall_geom(path,t):
    ls=LineString(path)
    return ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2)
def clipwall(path):
    # extend endpoints that lie outside MID polygon / clip to MID
    ls=LineString(path)
    g=ls.intersection(MID)
    if g.geom_type=='LineString': return [list(c) for c in g.coords]
    # multi: take longest
    parts=list(g.geoms); parts.sort(key=lambda p:-p.length)
    return [list(c) for c in parts[0].coords]
def simulate(walls,labels):
    W=unary_union([wall_geom(w['path'],w['thickness']) for w in walls])
    free=INNER.difference(W).difference(COREU)
    faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res=[]
    used=set()
    for L in labels:
        p=Point(L['at']); hit=None
        for i,fc in enumerate(faces):
            if fc.contains(p): hit=i
        if hit is None: print('LABEL IN WALL',L)
        elif hit in used: print('DUP LABEL',L)
        used.add(hit)
        res.append((L,faces[hit] if hit is not None else None))
    for i,fc in enumerate(faces):
        if i not in used and fc.area>0.05: print('unlabelled face',round(fc.area,2),fc.representative_point())
    return res,W
COL={'living':(255,200,120),'kitchen':(255,150,150),'dining':(255,220,170),'bedroom':(150,200,255),'bathroom':(150,255,230),'corridor':(220,220,220),'storeroom':(200,170,255),'balcony':(200,255,150)}
def png(fn,res,W,doors,scale=25):
    x0,y0,x1,y1=OUT.bounds
    w=int((x1-x0)*scale)+2;h=int((y1-y0)*scale)+2
    xs=x0+(np.arange(w)+0.5)/scale; ys=y1-(np.arange(h)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    img=np.full((h,w,3),255,np.uint8)
    img[contains_xy(OUT,X,Y)]=(60,60,60)
    for L,fc in res:
        if fc is None: continue
        c=COL[L['type']]
        if L.get('unit') is not None:
            k=L['unit']; c=tuple(int(v*(0.75+0.08*k)) if v*(0.75+0.08*k)<255 else 255 for v in c)
        img[contains_xy(fc,X,Y)]=c
    for c in CORES: img[contains_xy(c,X,Y)]=(120,60,60)
    for d in doors:
        g=Point(d['at']).buffer(d['width']/2)
        img[contains_xy(g.intersection(W.buffer(0.01)),X,Y)]=(0,180,0) if d['kind']=='room' else (255,0,255)
    # grid lines every 1m
    for gx in range(int(x0),int(x1)+1):
        i=int((gx-x0)*scale)
        if 0<=i<w: img[:,i]=np.minimum(img[:,i],(200,200,200)) if gx%5 else (255,0,0)
    for gy in range(int(y0),int(y1)+1):
        j=int((y1-gy)*scale)
        if 0<=j<h: img[j,:]=np.minimum(img[j,:],(200,200,200)) if gy%5 else (255,0,0)
    raw=b''.join(b'\x00'+img[j].tobytes() for j in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def report(res,walls,doors):
    from collections import defaultdict
    ua=defaultdict(float)
    for L,fc in res:
        if fc is None: continue
        a=fc.area; u=L.get('unit')
        ua[u]+=a
        # touches facade?
        ext=fc.buffer(0.05).intersects(INNER.exterior.buffer(0.01))
        mr=fc.minimum_rotated_rectangle; 
        print(f"  u{u} {L['type']:9s} {a:6.2f} ext={ext} bounds={tuple(round(v,1) for v in fc.bounds)}")
    tgt={p['unit_index']:p['net_area'] for p in D['programme']}
    for u in sorted(ua,key=lambda x:(x is None,x)):
        print('unit',u,round(ua[u],1),'target',tgt.get(u))

def check(res,walls,doors,WG):
    faces=[(L,fc) for L,fc in res if fc is not None]
    import itertools
    adj={i:set() for i in range(len(faces))}
    # zero walls: faces sharing boundary across 0-thickness wall
    for w_ in walls:
        if w_['thickness']==0:
            g=LineString(w_['path'])
            for i,j in itertools.combinations(range(len(faces)),2):
                a,b=faces[i][1],faces[j][1]
                if a.distance(b)<0.01 and a.buffer(0.01).intersection(b.buffer(0.01)).intersection(g.buffer(0.02)).area>0.005:
                    adj[i].add(j);adj[j].add(i)
    ents=[]
    for d in doors:
        p=Point(d['at'])
        # find wall containing
        tw=[w_ for w_ in walls if LineString(w_['path']).distance(p)<0.02]
        t=max([w_['thickness'] for w_ in tw],default=None)
        if t is None: print('DOOR NOT ON WALL',d); continue
        near=[i for i,(L,fc) in enumerate(faces) if fc.distance(p)<t/2+0.05]
        cores=[k for k,c in enumerate(CORES) if c.distance(p)<t/2+0.05]
        # check door width fits: faces contact length
        if d['kind']=='entrance':
            if len(near)!=1 and not (len(near)==2): print('ENT?',d,near)
            if len(near)==2:
                adj[near[0]].add(near[1]);adj[near[1]].add(near[0])
            ents.append((near,cores))
        else:
            if len(near)!=2: print('ROOM DOOR BAD',d,[faces[i][0]['type'] for i in near]); continue
            i,j=near
            if faces[i][0].get('unit')!=faces[j][0].get('unit'): print('door between units',d)
            adj[i].add(j);adj[j].add(i)
        # opening length check
        for i in near:
            seg=LineString([(p.x-d['width']/2*1,p.y),(p.x+d['width']/2,p.y)])
    # connectivity from public
    pub=[i for i,(L,fc) in enumerate(faces) if L.get('unit') is None]
    for near,cores in ents:
        if cores:
            for i in near: pub.append(i)
    seen=set(pub);st=list(pub)
    while st:
        i=st.pop()
        for j in adj[i]:
            if j not in seen: seen.add(j);st.append(j)
    for i,(L,fc) in enumerate(faces):
        if i not in seen: print('UNREACHABLE',L)
