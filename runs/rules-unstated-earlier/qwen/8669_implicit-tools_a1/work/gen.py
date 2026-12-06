from build import *
import json

vb,vt,sw = 2.13,14.87,9.0
T=0.1      # internal
D=0.15     # demising / spine
walls=[]   # (path_local, thickness)
labels=[]  # dict at(local),type,unit
doors=[]   # dict at(local),width,kind

def W(path,t): walls.append((path,t))
def L(u,v,typ,unit=None):
    d={'at':(u,v),'type':typ}
    if unit is not None: d['unit']=unit
    labels.append(d)
def Dr(u,v,w,kind): doors.append({'at':(u,v),'width':w,'kind':kind})

# ---- outer / demising ----
cb,ct = 6.6,10.34   # public landing bottom / top edges
W([(sw,vb),(sw,cb)],D)
W([(sw,ct),(sw,vt)],D)
W([(sw,vb),(20.1,vb)],D)
W([(sw,vt),(20.1,vt)],D)
W([(7.71,cb),(13.35,cb),(13.35,6.87)],D)   # corridor bottom
W([(7.71,ct),(13.32,ct),(13.32,10.07)],D)  # corridor top
W(list(CO.exterior.coords),D)     # core ring
L(10.5,8.5,'corridor')            # public landing
Dr(12.95,8.5,1.0,'room')          # landing -> staircase

# ================= UNIT 0 (bottom) =================
# bottom band clear u[8.02,18.34] v[-2.49,2.02]; tongue u[8.01,8.93] v[2.1,6.79]; left bayA
W([(13.5,-2.6),(13.5,2.1)],T)     # left zone | living
W([(8.02,0.9),(13.5,0.9)],T)      # hall above | bed+bath below
W([(11.8,-2.6),(11.8,0.9)],T)     # bedroom | bathroom
W([(13.5,0.9),(18.34,0.9)],0.0)   # open kitchen line
L(8.47,4.0,'corridor',0)          # tongue+hall+bayA
L(9.9,-1.2,'bedroom',0)
L(12.65,-1.2,'bathroom',0)
L(15.9,-0.8,'living',0)
L(15.9,1.5,'kitchen',0)
Dr(8.47,cb,0.9,'entrance')
Dr(9.9,0.9,0.8,'room')            # hall->bedroom
Dr(12.65,0.9,0.8,'room')          # hall->bathroom
Dr(13.5,1.45,0.8,'room')          # hall->living

# ================= UNIT 3 (top, mirror of 0) =================
# top band clear u[8.01,18.3] v[14.88,19.51]; tongue u[8.01,8.93] v[10.14,14.8]; left bayB
W([(13.5,14.8),(13.5,19.7)],T)
W([(8.01,16.0),(13.5,16.0)],T)    # hall below | bed+bath above
W([(11.8,16.0),(11.8,19.7)],T)
W([(13.5,16.0),(18.4,16.0)],0.0)
L(8.47,12.9,'corridor',3)
L(9.9,17.8,'bedroom',3)
L(12.65,17.8,'bathroom',3)
L(15.9,17.8,'living',3)
L(15.9,15.4,'kitchen',3)
Dr(8.47,ct,0.9,'entrance')
Dr(9.9,16.0,0.8,'room')
Dr(12.65,16.0,0.8,'room')
Dr(13.5,15.4,0.8,'room')

# ================= UNIT 1 (lower-middle) =================
W([(10.4,2.1),(10.4,cb)],T)       # hall strip | rooms
W([(10.4,3.5),(19.8,3.5)],T)      # bedroom below | living above
W([(12.8,4.8),(12.8,cb)],T)       # bath corner
W([(10.4,4.8),(12.8,4.8)],T)
W([(12.8,5.6),(18.4,5.6)],0.0)    # open kitchen
L(9.7,4.5,'corridor',1)
L(14.5,2.9,'bedroom',1)
L(11.6,5.7,'bathroom',1)
L(14.5,4.3,'living',1)
L(15.7,6.0,'kitchen',1)
Dr(9.7,cb,0.9,'entrance')
Dr(10.4,2.9,0.8,'room')           # hall->bedroom
Dr(10.4,4.3,0.8,'room')           # hall->living
Dr(10.4,5.7,0.7,'room')           # hall->bath

# ================= UNIT 2 (upper-middle) =================
W([(10.4,ct),(10.4,14.8)],T)
W([(10.4,13.47),(19.8,13.47)],T)  # living below | bedroom above
W([(12.8,ct),(12.8,12.17)],T)     # bath corner
W([(10.4,12.17),(12.8,12.17)],T)
W([(12.8,11.37),(18.4,11.37)],0.0)
L(9.7,12.7,'corridor',2)
L(14.5,14.1,'bedroom',2)
L(11.6,11.3,'bathroom',2)
L(14.5,12.7,'living',2)
L(15.7,10.9,'kitchen',2)
Dr(9.7,ct,0.9,'entrance')
Dr(10.4,14.1,0.8,'room')
Dr(10.4,12.7,0.8,'room')
Dr(10.4,11.3,0.7,'room')

def face_of(pt,polys):
    for i,g in enumerate(polys):
        if g.contains(Point(pt)): return i
    return None

def checks():
    res,assigned,polys=measure(walls,labels)
    usable=OL.buffer(-FAC,join_style=2)
    ok=True
    for u in range(4):
        tot=unit_total(res,u)
        print("UNIT",u,"total",round(tot,2),{k:round(v,2) for k,v in res.get(u,{}).items()})
    print("public corridor",round(res.get(None,{}).get('corridor',0),2))
    for lab,g,a in assigned:
        if g is None: print("UNASSIGNED LABEL",lab); ok=False
    # facade contact for habitable rooms
    near=OL.buffer(-FAC+0.08,join_style=2)
    for lab,g,a in assigned:
        if lab['type'] in ('living','bedroom','kitchen') and g is not None:
            if g.intersection(near).area<0.05:
                print("NO WINDOW",lab); ok=False
    # connectivity graph
    import collections
    adj=collections.defaultdict(set)
    def link(p,q):
        if p is not None and q is not None and p!=q:
            adj[p].add(q); adj[q].add(p)
    for d in doors:
        p=d['at']; w=d['width']
        # find wall direction near door
        best=None
        for path,t in walls:
            ls=LineString(path)
            if ls.distance(Point(p))<0.06:
                # tangent
                proj=ls.project(Point(p))
                a=ls.interpolate(max(0,proj-0.1)); b=ls.interpolate(min(ls.length,proj+0.1))
                dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy)
                if n==0: continue
                nx,ny=-dy/n,dx/n
                off=t/2+0.03
                best=(nx,ny,off); break
        if best is None:
            print("DOOR NOT ON WALL",d); ok=False; continue
        nx,ny,off=best
        f1=face_of((p[0]+nx*off,p[1]+ny*off),polys)
        f2=face_of((p[0]-nx*off,p[1]-ny*off),polys)
        link(f1,f2)
    # open (zero-thickness) connections
    for path,t in walls:
        if t==0:
            ls=LineString(path)
            for frac in (0.2,0.5,0.8):
                pt=ls.interpolate(frac,normalized=True)
                a=ls.interpolate(max(0,ls.project(pt)-0.1)); b=ls.interpolate(min(ls.length,ls.project(pt)+0.1))
                dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy)
                if n==0: continue
                nx,ny=-dy/n,dx/n
                link(face_of((pt.x+nx*0.02,pt.y+ny*0.02),polys),face_of((pt.x-nx*0.02,pt.y-ny*0.02),polys))
    # label -> face
    lab_face={}
    for lab,g,a in assigned:
        lab_face[(lab.get('unit'),lab['type'])]=face_of(lab['at'],polys)
    pub=lab_face[(None,'corridor')]
    def reachable(start):
        seen={start}; st=[start]
        while st:
            x=st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        return seen
    pubreach=reachable(pub)
    for u in range(4):
        ent=[d for d in doors if d['kind']=='entrance']
        # unit entrance face = unit corridor
        uf=lab_face.get((u,'corridor'))
        for typ in ('living','bedroom','kitchen','bathroom'):
            f=lab_face.get((u,typ))
            if f is None: print("missing room",u,typ); ok=False; continue
            if f not in reachable(uf):
                print("DISCONNECTED",u,typ); ok=False
        if uf not in pubreach:
            print("UNIT NOT REACHED FROM PUBLIC",u); ok=False
    print("CHECKS OK" if ok else "CHECKS FAILED")
    return ok

def export():
    out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
    for path,t in walls:
        out['walls'].append({'path':[to_global(p) for p in path],'thickness':t})
    for lab in labels:
        d={'at':to_global(lab['at']),'type':lab['type']}
        if 'unit' in lab: d['unit']=lab['unit']
        out['labels'].append(d)
    for d in doors:
        out['doors'].append({'at':to_global(d['at']),'width':d['width'],'kind':d['kind']})
    with open('layout.json','w') as f:
        json.dump(out,f)
    print("wrote layout.json")

if __name__=='__main__':
    import sys
    checks()
    if '--export' in sys.argv: export()
