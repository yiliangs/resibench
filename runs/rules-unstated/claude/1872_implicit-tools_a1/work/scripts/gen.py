import json, numpy as np
d=json.load(open('/home/agent/work/inp.json'))
a=np.array([28.11,-31.64]);a/=np.linalg.norm(a); n=np.array([-a[1],a[0]]);O=np.array([0,31.64])
def G(p): q=O+p[0]*a+p[1]*n; return [round(float(q[0]),2),round(float(q[1]),2)]
TD=0.25; TP=0.1
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(p,t,u=None): labels.append((p,t,u))
def D(p,w,k='room'): doors.append((p,w,k))
VS=0.15; VN_W=12.75; VN_M=11.5; VN_E=12.72
m1=14.3; m2=28.31
# ---- cores / stairs
# stair A
W([(5.945,7.09),(5.945,VN_W)],TD); W([(8.545,7.09),(8.545,VN_W)],TD)
W([(5.82,7.09),(8.67,7.09)],0.3)
W([(6.46,8.34),(6.46,7.97),(7.22,7.97),(7.22,8.34)],TP)
W([(7.26,VS),(7.26,7.09)],TD)
L((7.9,7.75),'corridor')
# stair B
W([(19.885,6.86),(19.885,VN_M)],TD); W([(22.445,6.86),(22.445,VN_M)],TD)
W([(19.76,6.86),(22.57,6.86)],0.4)
W([(21.56,VS),(21.56,6.86)],TD)
# stair C
W([(33.775,7.09),(33.775,VN_E)],TD); W([(36.415,7.09),(36.415,VN_E)],TD)
W([(33.65,7.09),(36.54,7.09)],0.3)
W([(35.08,8.32),(35.08,7.96),(35.9,7.96),(35.9,8.32)],TP)
W([(35.055,VS),(35.055,7.09)],TD)
L((34.4,7.75),'corridor')
# demising
W([(m1,VS),(m1,VN_M)],TD); W([(m2,VS),(m2,VN_M)],TD)

def end_unit(unit, mir, cs, csplit, uend, vn):
    # mir: function mapping template u (W-unit coordinates) to actual u
    M=mir
    W([(M(0.15),4.55),(csplit,4.55)],TP)            # P1
    W([(M(3.05),4.55),(M(3.05),vn)],TP)            # P2
    W([(M(0.15),7.95),(M(3.05),7.95)],TP)          # P3
    W([(M(3.05),8.95),(cs,8.95)],TP)               # P4
    W([(M(4.55),4.55),(M(4.55),6.95)],TP)          # P5
    W([(M(4.55),6.95),(cs,6.95)],TP)               # P6
    W([(M(4.5),VS),(M(4.5),4.55)],0)               # living|kitchen
    L((M(2.4),2.4),'living',unit); L((M(5.9),2.4),'kitchen',unit)
    L((M(1.7),10.3),'bedroom',unit); L((M(1.7),6.2),'bedroom',unit)
    L((M(4.4),10.8),'bedroom',unit); L((M(5.9),5.8),'bathroom',unit)
    L((M(3.8),7.9),'corridor',unit)
    D((cs,7.8),1.0,'entrance')
    D((M(3.05),8.45),0.8); D((M(3.05),6.4),0.8); D((M(4.5),8.95),0.8)
    D((M(5.2),6.95),0.8); D((M(3.8),4.55),0.9)

end_unit(1, lambda u:u, 5.945, 7.26, 0.15, VN_W)
end_unit(5, lambda u:round(42.32-u,3), 36.415, 35.055, 42.15, VN_E)

def mid_unit(unit, cs, css, cf, off, vent):
    s = 1 if cf>cs else -1
    wcol = cf - s*off
    wst = wcol - s*1.2
    W([(cs,8.35),(cf,8.35)],TP)                      # BR1 south
    W([(wcol,VS),(wcol,8.35)],TP)                    # column wall
    W([(wcol,5.8),(cf,5.8)],TP)                      # BR2|bath
    W([(wst,4.75),(wst,6.95)],TP)                    # stem|kitchen
    W([(wst,6.95),(cs,6.95)],TP)                     # kitchen top
    W([(wst,4.8),(wcol,4.8)],TP)                     # stem bottom
    W([(css,4.75),(wst,4.75)],0)                     # living|kitchen
    mid=lambda x,y:(x+y)/2
    L((mid(cs,cf),9.8),'bedroom',unit)
    L((mid(wcol,cf),2.5),'bedroom',unit)
    L((mid(wcol,cf),7.0),'bathroom',unit)
    L((mid(wcol,css),2.5),'living',unit)
    L((mid(wst,css),5.8),'kitchen',unit)
    L((mid(wst,wcol),6.0),'corridor',unit)
    D((cs,vent),0.95,'entrance')
    D((mid(cs,wcol),8.35),0.8)
    D((wcol,7.65),0.8); D((wcol,5.3),0.8)
    D((mid(wst,wcol),4.8),0.9)

mid_unit(0, 8.545, 7.26, m1, 2.8, 7.8)
mid_unit(3, 19.885, 21.56, m1, 2.8, 7.65)
mid_unit(4, 22.445, 21.56, m2, 2.65, 7.65)
mid_unit(2, 33.775, 35.055, m2, 2.65, 7.8)

out={"facade":0.33,
 "walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=G(p),type=t,**({"unit":u} if u is not None else {})) for p,t,u in labels],
 "doors":[{"at":G(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(walls),len(labels),len(doors))
