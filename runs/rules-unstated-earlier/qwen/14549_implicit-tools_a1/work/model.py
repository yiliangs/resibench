import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

OUTLINE = [[0.0,1.85],[0.0,19.31],[0.39,19.31],[4.38,19.3],[5.82,19.3],[6.12,19.31],[6.12,20.7],[5.94,20.7],[5.94,21.33],[6.26,21.33],[6.26,21.15],[12.29,21.15],[12.29,21.21],[12.5,21.21],[12.5,21.15],[18.53,21.15],[18.53,21.33],[18.85,21.33],[18.85,20.7],[18.68,20.7],[18.68,19.31],[24.84,19.31],[24.84,18.98],[24.83,18.98],[24.83,1.85],[24.66,1.85],[24.66,0.0],[0.18,0.0],[0.18,1.85]]
STAIR = [[8.24,9.09],[8.24,10.52],[9.69,10.52],[9.69,13.68],[12.26,13.68],[12.26,10.8],[12.25,10.8],[12.25,10.53],[16.74,10.53],[16.74,9.09]]
ELEV = [[12.54,10.8],[12.54,12.46],[14.14,12.46],[14.14,10.8]]
FAC = 0.3
outline = Polygon(OUTLINE)
interior = outline.buffer(-FAC, join_style=2)
cores = unary_union([Polygon(STAIR), Polygon(ELEV)])
TARGET = {0:46,1:79,2:73,3:102,4:47}

def build(p):
    a=p['a']; b=p['b']; c=p['c']; d=p['d']
    e=p['e']; f=p['f']; g=p['g']; h=p['h']; k=p['k']; m=p['m']; n=p['n']; lg=p['lg']
    q=p['q']; s1=p['s1']; s2=p['s2']; u0=p['u0']; j=p['j']; sc=p['sc']
    W=[]
    def w(path,t): W.append({"path":[[round(x,2),round(y,2)] for x,y in path],"thickness":t})
    # ---- public corridor / demising / core walls ----
    w([(0.15,sc),(c,sc)],0.12)
    w([(0.15,j),(8.34,j)],0.12)
    w([(8.24,9.19),(16.84,9.19)],0.2)
    w([(8.34,9.19),(8.34,10.62)],0.2)
    w([(8.34,10.62),(9.79,10.62)],0.2)
    w([(9.79,10.62),(9.79,13.78)],0.2)
    w([(8.24,13.78),(18.3,13.78)],0.2)
    w([(12.4,10.63),(12.4,12.56)],0.28)
    w([(12.36,10.63),(16.84,10.63)],0.2)
    w([(12.54,10.73),(14.14,10.73)],0.14)
    w([(14.24,10.63),(14.24,12.56)],0.2)
    w([(12.36,12.52),(14.24,12.52)],0.12)
    w([(12.36,12.46),(12.36,13.78)],0.2)
    w([(16.84,9.19),(16.84,10.63)],0.2)
    w([(c,sc),(c,13.78)],0.2)
    w([(c,d),(24.68,d)],0.2)
    w([(a,0.15),(a,sc)],0.2)
    w([(b,0.15),(b,sc)],0.2)
    w([(8.24,j),(8.24,13.78),(q,13.78),(q,19.16)],0.2)
    w([(q,19.16),(q,21.0)],0.15)
    w([(6.12,19.16),(18.68,19.16)],0.3)   # north loggia wall (facade line)
    # ---- unit 0 ----
    w([(0.15,g),(a,g)],0.1)
    w([(2.4,g),(2.4,sc)],0.0)
    w([(u0,g),(u0,sc)],0.1)
    w([(u0,0.15),(u0,g)],0.1)
    # ---- unit 4 ----
    w([(a,g),(b,g)],0.1)
    w([(a+2.2,g),(a+2.2,sc)],0.0)
    w([(a+4.4,g),(a+4.4,sc)],0.1)
    w([(a+4.4,0.15),(a+4.4,g)],0.1)
    # ---- unit 1 ----
    w([(b,f),(e,f)],0.1)
    w([(b+3.0,0.15),(b+3.0,f)],0.1)
    w([(e,1.85),(e,sc)],0.1)
    w([(b+2.0,f),(b+2.0,sc)],0.1)
    w([(c,sc),(e,sc)],0.1)
    w([(e,sc),(24.68,sc)],0.0)
    w([(lg,0.15),(lg,1.85)],0.15)
    w([(lg,1.85),(24.68,1.85)],0.2)
    # ---- unit 2 ----
    w([(0.15,14.0),(2.8,14.0)],0.0)
    w([(2.8,14.0),(h,14.0)],0.1)
    w([(h,j),(h,14.0)],0.1)
    w([(h,11.0),(7.0,11.0)],0.1)
    w([(7.0,11.0),(7.0,14.0)],0.1)
    w([(h,14.0),(7.0,14.0)],0.1)
    w([(4.8,15.0),(q,15.0)],0.1)
    w([(4.8,15.0),(4.8,19.16)],0.1)
    w([(0.15,k),(4.8,k)],0.1)
    w([(2.8,14.0),(2.8,k)],0.0)
    # ---- unit 3 ----
    w([(8.24,m),(n,m)],0.1)
    w([(s1,m),(s1,19.16)],0.1)
    w([(s2,m),(s2,19.16)],0.1)
    w([(n,13.7),(n,19.16)],0.1)
    w([(21.0,13.88),(21.0,m)],0.1)
    w([(21.0,m),(21.0,19.16)],0.0)
    w([(21.0,m),(24.68,m)],0.1)
    w([(21.0,13.88),(24.68,13.88)],0.1)
    w([(21.0,d),(21.0,13.88)],0.1)
    w([(18.4,12.2),(21.0,12.2)],0.1)
    w([(18.2,13.88),(21.0,13.88)],0.1)
    labels=[]
    def L(x,y,t,u=None):
        lab={"at":[round(x,2),round(y,2)],"type":t}
        if u is not None: lab["unit"]=u
        labels.append(lab)
    L(12.0,8.5,'corridor')
    L(1.3,6.4,'kitchen',0); L(3.4,6.4,'corridor',0); L((u0+a)/2,6.4,'bathroom',0)
    L(2.2,2.5,'living',0); L((u0+a)/2,2.5,'bedroom',0)
    L(a+1.1,6.4,'kitchen',4); L(a+3.3,6.4,'corridor',4); L(a+5.7,6.4,'bathroom',4)
    L(a+2.2,2.5,'living',4); L(a+5.7,2.5,'bedroom',4)
    L(b+1.5,2.2,'bedroom',1); L(b+4.5,2.6,'bedroom',1)
    L(e+2.0,4.5,'living',1); L(21.5,8.8,'kitchen',1)
    L(b+1.0,f+1.5,'bathroom',1); L(b+4.0,f+1.5,'corridor',1)
    L(22.0,1.0,'balcony',1)
    L(2.5,11.5,'living',2); L(6.5,10.0,'corridor',2); L(6.1,12.5,'bathroom',2)
    L(1.4,15.0,'kitchen',2); L(2.0,17.6,'bedroom',2); L((4.8+q)/2,17.0,'bedroom',2)
    L(7.3,20.0,'balcony',2)
    L(9.0,12.0,'storeroom',2)
    L((q+s1)/2,17.0,'bedroom',3); L((s1+s2)/2,17.0,'bedroom',3); L((s2+n)/2,17.0,'bathroom',3)
    L((n+21.0)/2,17.0,'living',3); L(22.8,17.0,'kitchen',3); L(22.8,14.5,'storeroom',3)
    L(12.0,14.5,'corridor',3); L(19.7,13.0,'corridor',3)
    L(22.8,12.0,'bedroom',3); L(19.7,11.2,'bathroom',3)
    L(13.0,20.0,'balcony',3)
    doors=[
        {"at":[12.0,9.19],"width":1.2,"kind":"room"},
        {"at":[14.24,11.6],"width":1.0,"kind":"room"},
        {"at":[3.4,sc],"width":0.95,"kind":"entrance"},
        {"at":[round(a+3.3,2),sc],"width":0.95,"kind":"entrance"},
        {"at":[round(b+4.0,2),sc],"width":0.95,"kind":"entrance"},
        {"at":[6.5,j],"width":0.95,"kind":"entrance"},
        {"at":[c,13.0],"width":0.95,"kind":"entrance"},
        {"at":[3.4,g],"width":0.85,"kind":"room"},
        {"at":[u0,6.4],"width":0.75,"kind":"room"},
        {"at":[u0,2.5],"width":0.85,"kind":"room"},
        {"at":[round(a+3.3,2),g],"width":0.85,"kind":"room"},
        {"at":[round(a+4.4,2),6.4],"width":0.75,"kind":"room"},
        {"at":[round(a+4.4,2),2.5],"width":0.85,"kind":"room"},
        {"at":[round(b+2.6,2),f],"width":0.85,"kind":"room"},
        {"at":[round(b+4.0,2),f],"width":0.85,"kind":"room"},
        {"at":[round(b+2.0,2),6.0],"width":0.75,"kind":"room"},
        {"at":[e,6.0],"width":0.85,"kind":"room"},
        {"at":[22.0,1.85],"width":0.9,"kind":"room"},
        {"at":[h,10.45],"width":0.8,"kind":"room"},
        {"at":[7.0,12.5],"width":0.75,"kind":"room"},
        {"at":[6.5,15.0],"width":0.85,"kind":"room"},
        {"at":[3.8,k],"width":0.85,"kind":"room"},
        {"at":[7.3,19.16],"width":0.9,"kind":"room"},
        {"at":[8.24,12.0],"width":0.8,"kind":"room"},
        {"at":[round((q+s1)/2+0.2,2),m],"width":0.85,"kind":"room"},
        {"at":[round((s1+s2)/2,2),m],"width":0.85,"kind":"room"},
        {"at":[round((s2+n)/2,2),m],"width":0.75,"kind":"room"},
        {"at":[n,14.5],"width":0.85,"kind":"room"},
        {"at":[21.0,14.5],"width":0.8,"kind":"room"},
        {"at":[21.0,13.0],"width":0.85,"kind":"room"},
        {"at":[19.7,12.2],"width":0.75,"kind":"room"},
        {"at":[19.7,13.88],"width":0.85,"kind":"room"},
        {"at":[17.5,19.16],"width":0.9,"kind":"room"},
    ]
    return W,labels,doors

def spaces(W):
    walls=[LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2) for w in W if w["thickness"]>0]
    wu=unary_union(walls)
    free=interior.difference(cores).difference(wu)
    for w in W:
        if w["thickness"]==0:
            free=free.difference(LineString(w["path"]).buffer(1e-4, cap_style=2))
    return [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02], wu

def evaluate(p, verbose=False):
    W,labels,doors=build(p)
    sp,wu=spaces(W)
    res={}; unmatched=[]
    for g in sp:
        hits=[l for l in labels if g.contains(Point(l['at']))]
        if len(hits)!=1:
            unmatched.append((round(g.area,2), round(g.centroid.x,2), round(g.centroid.y,2),
                              [(l['type'],l.get('unit')) for l in hits]))
            continue
        l=hits[0]
        res.setdefault(l.get('unit'),{}).setdefault(l['type'],0.0)
        res[l.get('unit')][l['type']]+=g.area
    nets={u:sum(v for t,v in res.get(u,{}).items() if t!='balcony') for u in range(5)}
    if verbose:
        for u in range(5):
            print(u,{t:round(v,2) for t,v in sorted(res.get(u,{}).items())},'net',round(nets[u],2),'diff',round(nets[u]-TARGET[u],2))
        print('public',{t:round(v,2) for t,v in res.get(None,{}).items()})
        print('unmatched',unmatched)
    return nets,unmatched

P=dict(a=6.8,b=13.5,c=18.3,d=10.2,e=19.6,f=4.5,g=5.0,h=5.2,k=16.0,m=15.1,n=16.8,lg=19.6,
       q=8.9,s1=12.8,s2=15.4,u0=4.5,j=9.6,sc=7.83)

if __name__=='__main__':
    evaluate(P, verbose=True)
