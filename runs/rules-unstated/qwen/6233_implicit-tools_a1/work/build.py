import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
import check as C

# layout defined in rotated frame (u,v); transform to global at end
W=[]; L=[]; D=[]
def wall(pts,t): W.append({'path':[list(p) for p in pts],'thickness':t})
def lab(u,v,t,unit=None):
    d={'at':[u,v],'type':t}
    if unit is not None: d['unit']=unit
    L.append(d)
def door(u,v,w,k): D.append({'at':[u,v],'width':w,'kind':k})

F=0.30
# ---- public corridor walls ----
# H1 landing v9.25..10.55
wall([[11.70,9.25],[18.13,9.25]],0.20)
wall([[20.77,9.25],[25.10,9.25]],0.20)
wall([[11.70,10.55],[25.10,10.55]],0.20)
# H0 lift lobby u14.30..18.13 v1.20..2.50
wall([[14.30,1.20],[16.18,1.20]],0.15)
wall([[14.30,1.20],[14.30,2.50]],0.15)
wall([[14.30,2.50],[18.13,2.50]],0.15)
wall([[18.13,1.20],[18.13,2.50]],0.15)
# spine west wall u23.90 v10.55..31.67
wall([[23.90,10.55],[23.90,31.67]],0.20)
# L2 u18.97..25.10 v31.67..33.17
wall([[18.97,31.67],[25.10,31.67]],0.20)
wall([[18.97,31.67],[18.97,33.17]],0.20)
# J west wall u18.97 v33.17..37.86 ; east core wall
wall([[18.97,33.17],[18.97,37.86]],0.20)
wall([[20.17,33.17],[20.17,37.86]],0.15)
# L3 u18.97..25.10 v37.86..39.16
wall([[18.97,37.86],[18.97,39.16]],0.20)
wall([[20.17,37.86],[25.09,37.86]],0.15)
wall([[18.97,39.16],[25.10,39.16]],0.20)
# (no E2: unit5 uses full north width)
# core demising walls south stair S west/east faces
wall([[18.13,-0.64],[18.13,9.25]],0.20)
wall([[20.77,-0.64],[20.77,9.25]],0.20)
wall([[16.18,-0.64],[16.18,1.20]],0.15)
wall([[18.05,-0.64],[18.05,1.20]],0.20)
wall([[16.18,-0.67],[20.77,-0.67]],0.15)
wall([[18.13,9.25],[20.77,9.25]],0.15)
wall([[16.18,1.20],[17.96,1.20]],0.15)
# north stair core west face already J east wall; south face L2 (core) draw wall
wall([[20.17,33.17],[25.09,33.17]],0.15)

# ---- unit shell demising ----
V21=21.30   # unit2/unit3 boundary
V45=44.80   # unit4/unit5 wing boundary
# unit2/unit3
wall([[11.70,V21],[23.90,V21]],0.20)
# unit3 north / unit4+L2 south  v31.67
wall([[11.70,31.67],[18.97,31.67]],0.20)
# unit4 east u18.97 v31.67..V45
wall([[18.97,31.67],[18.97,V45]],0.20)
# unit4/unit5 v V45
wall([[11.70,V45],[18.97,V45]],0.20)
# unit1 west u20.87 v-0.64..9.25
wall([[20.87,-0.64],[20.87,9.25]],0.20)
# unit1/balcony v6.30
wall([[20.87,6.30],[25.10,6.30]],0.15)

# ---- labels (shells only for now) ----
lab(22.5,7.5,'balcony',1)
lab(16.0,9.9,'corridor')      # H1
lab(16.0,1.85,'corridor')     # H0
lab(24.5,20.0,'corridor')     # spine
lab(22.0,32.4,'corridor')     # L2
lab(19.57,35.5,'corridor')    # J
lab(22.0,38.5,'corridor')     # L3

# ---- doors ----
door(19.45,9.25,1.0,'entrance')   # stairS north -> H1
door(17.07,1.20,0.9,'room')       # liftS -> H0
door(18.13,1.85,0.9,'entrance')   # stairS west -> H0
door(24.45,33.17,1.0,'entrance')  # stairN south -> L2
door(22.85,33.17,0.9,'room')      # liftN -> L2
door(22.60,37.86,1.0,'entrance')  # stairN north -> L3
door(20.87,1.9,1.0,'entrance')    # unit1 -> stairS
door(23.90,15.0,1.0,'entrance')   # unit2 -> spine
door(23.90,26.0,1.0,'entrance')   # unit3 -> spine
door(21.0,39.16,1.0,'entrance')   # unit5 -> L3
door(24.0,6.30,0.8,'room')        # unit1 -> balcony

# ================= INTERIORS =================
IW=0.12
def iw(pts): wall(pts,IW)
# ---- UNIT 2 (116, 4.5) rect u11.7..23.9 v10.55..20.9 ----
iw([[18.0,10.55],[18.0,15.6]])            # living | kitchen/hall
iw([[18.0,13.0],[23.9,13.0]])            # kitchen | hall
iw([[11.7,15.6],[23.9,15.6]])            # south | north bedrooms
iw([[15.7,15.6],[15.7,V21]])
iw([[19.7,15.6],[19.7,V21]])
iw([[22.4,15.6],[22.4,V21]])
iw([[22.4,18.5],[23.9,18.5]])            # bath | store
lab(14.8,13.0,'living',2); lab(21.0,11.7,'kitchen',2); lab(21.0,14.3,'corridor',2)
lab(13.7,18.3,'bedroom',2); lab(17.7,18.3,'bedroom',2); lab(21.0,18.3,'bedroom',2)
lab(23.1,16.9,'bathroom',2); lab(23.1,19.6,'storeroom',2)
door(18.0,14.3,0.8,'room'); door(21.0,13.0,0.8,'room')
door(13.7,15.6,0.8,'room'); door(17.7,15.6,0.8,'room'); door(21.0,15.6,0.8,'room')
door(23.1,15.6,0.8,'room'); door(23.1,18.5,0.8,'room')
# ---- UNIT 3 (114, 4.5) rect u11.7..23.9 v20.9..31.67 ----
iw([[18.0,V21],[18.0,26.6]])
iw([[18.0,24.3],[23.9,24.3]])
iw([[11.7,26.6],[23.9,26.6]])
iw([[15.7,26.6],[15.7,31.67]])
iw([[19.7,26.6],[19.7,31.67]])
iw([[22.4,26.6],[22.4,31.67]])
iw([[22.4,29.2],[23.9,29.2]])
lab(14.8,23.0,'living',3); lab(21.0,22.7,'kitchen',3); lab(21.0,25.3,'corridor',3)
lab(13.7,29.1,'bedroom',3); lab(17.7,29.1,'bedroom',3); lab(21.0,29.1,'bedroom',3)
lab(23.1,27.9,'bathroom',3); lab(23.1,30.4,'storeroom',3)
door(18.0,25.3,0.8,'room'); door(21.0,24.3,0.8,'room')
door(13.7,26.6,0.8,'room'); door(17.7,26.6,0.8,'room'); door(21.0,26.6,0.8,'room')
door(23.1,26.6,0.8,'room'); door(23.1,29.2,0.8,'room')
# ---- UNIT 4 (92, 3.5) u11.7..18.97 v31.67..V45 ----
iw([[15.3,31.67],[15.3,V45]])
iw([[15.3,34.0],[18.97,34.0]])
iw([[15.3,39.5],[18.97,39.5]])
iw([[15.3,42.3],[18.97,42.3]])
iw([[11.7,38.2],[15.3,38.2]])
lab(17.1,32.8,'corridor',4); lab(17.1,36.7,'living',4); lab(17.1,40.7,'kitchen',4); lab(17.1,43.5,'bathroom',4)
lab(13.5,34.8,'bedroom',4); lab(13.5,41.5,'bedroom',4)
door(18.97,32.8,1.0,'entrance')
door(17.1,34.0,0.8,'room'); door(15.3,32.8,0.8,'room'); door(15.3,38.8,0.8,'room')
door(17.1,39.5,0.8,'room'); door(17.1,42.3,0.8,'room')
# ---- UNIT 5 (118, 4.5) L: main u18.97..25.1 v39.16..50.52 + wing u11.7..18.97 vV45..50.52 ----
iw([[18.97,40.6],[25.1,40.6]])           # hall | living
iw([[17.5,46.0],[25.1,46.0]])           # living | kitchen
iw([[17.5,48.3],[25.1,48.3]])           # kitchen | store
iw([[17.5,V45],[17.5,50.52]])            # wing hall
iw([[11.7,47.3],[17.5,47.3]])
iw([[14.6,47.3],[14.6,50.52]])
iw([[14.6,V45],[14.6,47.3]])
lab(22.0,39.9,'corridor',5); lab(22.0,43.3,'living',5); lab(22.0,47.1,'kitchen',5); lab(22.0,49.4,'storeroom',5)
lab(18.2,47.0,'corridor',5); lab(13.1,45.7,'bedroom',5); lab(16.0,45.7,'bedroom',5)
lab(13.1,48.9,'bedroom',5); lab(16.0,48.9,'bathroom',5)
door(22.0,40.6,0.8,'room'); door(22.0,46.0,0.8,'room'); door(22.0,48.3,0.8,'room')
door(18.97,45.0,0.8,'room'); door(17.5,45.7,0.8,'room'); door(17.5,48.9,0.8,'room')
door(14.6,45.7,0.8,'room'); door(13.1,47.3,0.8,'room'); door(16.0,47.3,0.8,'room')
# ---- UNIT 1 (51, 2.5) LE u20.87..31.64 v-0.7..4.15 + SES u22.5..25.1 v4.15..6.3 ----
iw([[25.4,-0.7],[25.4,4.15]])
iw([[20.87,1.2],[25.4,1.2]])
iw([[20.87,2.6],[25.4,2.6]])
iw([[22.5,2.6],[22.5,6.3]])
lab(28.0,1.7,'living',1); lab(23.0,0.2,'kitchen',1); lab(23.0,1.9,'corridor',1)
lab(24.0,3.4,'bedroom',1); lab(21.6,4.5,'bathroom',1)
door(25.4,1.9,0.8,'room'); door(23.0,1.2,0.8,'room')
door(24.0,2.6,0.8,'room'); door(21.6,2.6,0.8,'room')
# ---- UNIT 0 (80, 3.5) L lower-west + strip ----
iw([[11.7,-0.7],[11.7,4.2]])
iw([[11.7,1.2],[16.18,1.2]])
iw([[11.7,4.2],[18.13,4.2]])
iw([[14.9,4.2],[14.9,9.25]])
iw([[8.0,-0.7],[8.0,1.2]])
iw([[5.15,1.2],[8.0,1.2]])
lab(9.0,2.6,'living',0); lab(13.5,0.2,'kitchen',0); lab(13.0,3.3,'corridor',0)
lab(13.3,6.7,'bedroom',0); lab(16.5,6.7,'bedroom',0); lab(6.5,0.2,'bathroom',0)
door(14.3,1.85,1.0,'entrance')
door(11.7,3.3,0.8,'room'); door(13.0,1.2,0.8,'room')
door(13.3,4.2,0.8,'room'); door(16.5,4.2,0.8,'room'); door(8.0,0.2,0.8,'room')

def extend_walls(W):
    segs=[]
    for w in W:
        if w['thickness']>0:
            for a,b in zip(w['path'][:-1],w['path'][1:]):
                segs.append((a,b))
    import numpy as np
    def near_seg(p,a,b):
        p=np.array(p);a=np.array(a);b=np.array(b)
        ab=b-a; L2=ab@ab
        if L2==0: return np.linalg.norm(p-a)<0.06
        t=np.clip((p-a)@ab/L2,0,1)
        return np.linalg.norm(p-(a+t*ab))<0.06
    for w in W:
        if w['thickness']<=0 or len(w['path'])<2: continue
        for end in (0,-1):
            p=w['path'][end]
            q=w['path'][1] if end==0 else w['path'][-2]
            d=np.array(p)-np.array(q); n=np.linalg.norm(d)
            if n==0: continue
            d=d/n
            w['path'][end]=[round(p[0]+d[0]*0.10,3),round(p[1]+d[1]*0.10,3)]
    # seal ends that meet the facade: push outward until inside the facade band
    from shapely.geometry import Point as Pt
    inner = C.O.buffer(-F, join_style=2)
    for w in W:
        if w['thickness']<=0 or len(w['path'])<2: continue
        for end in (0,-1):
            p=w['path'][end]; q=w['path'][1] if end==0 else w['path'][-2]
            d=np.array(p)-np.array(q); n=np.linalg.norm(d)
            if n==0: continue
            d=d/n
            gp=C.unrot(Pt(p)).coords[0]
            if inner.distance(Pt(gp)) < 0.9:
                for k in range(1,25):
                    np_=[p[0]+d[0]*0.05*k, p[1]+d[1]*0.05*k]
                    gpp=C.unrot(Pt(np_)).coords[0]
                    if C.O.contains(Pt(gpp)) and not inner.contains(Pt(gpp)):
                        w['path'][end]=[round(np_[0],3),round(np_[1],3)]; break
    return W

def transform(layout):
    out={'facade':layout['facade'],'walls':[],'labels':[],'doors':[]}
    for w in layout['walls']:
        pts=[C.unrot(Point(p)).coords[0] for p in w['path']]
        out['walls'].append({'path':[[round(x,2),round(y,2)] for x,y in pts],'thickness':w['thickness']})
    for l in layout['labels']:
        x,y=C.unrot(Point(l['at'])).coords[0]
        d={'at':[round(x,2),round(y,2)],'type':l['type']}
        if 'unit' in l: d['unit']=l['unit']
        out['labels'].append(d)
    for d in layout['doors']:
        x,y=C.unrot(Point(d['at'])).coords[0]
        out['doors'].append({'at':[round(x,2),round(y,2)],'width':d['width'],'kind':d['kind']})
    return out

if __name__=='__main__':
    layout={'facade':F,'walls':extend_walls(W),'labels':L,'doors':D}
    g=transform(layout)
    json.dump(g,open('/home/agent/work/layout.json','w'))
    C.analyze(g)
