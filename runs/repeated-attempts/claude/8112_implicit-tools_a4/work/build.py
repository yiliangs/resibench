F=0.3; P=0.3; I=0.12
UL=36.29
walls=[]; labels=[]; doors=[]
def half(side, s0, s1, units):
    m = (lambda s: s) if side=='L' else (lambda s: UL-s)
    def W(pts,t): walls.append(([(m(s),v) for s,v in pts],t))
    def Lb(s,v,typ,unit=None): labels.append(((m(s),v),typ,unit))
    def D(s,v,w,kind='room'): doors.append(((m(s),v),w,kind))
    X,Y,Z = units
    sw=s0-P/2; se=s1+P/2
    cw=4.05; vz=5.6; vb=4.3; ce=11.6; vt=6.5; vc=8.2; vj=JOG; sz=14.8; sy=6.7
    W([(sw,0.95),(sw,vt)],P); W([(se,0.95),(se,vt)],P)
    W([(cw,vt),(sw,vt)],P); W([(se,vt),(ce,vt)],P)
    W([(ce,vz),(sz,vz)],P)
    W([(cw,4.0),(cw,vj)],P)
    W([(0.1,vj),(sy,vj),(sy,vc),(ce,vc)],P)
    W([(ce,vz),(ce,vc)],P)
    W([(sz,vz),(sz,11.15)],P); W([(sz,vb),(sz,vz)],I)
    # X
    W([(0.1,4.0),(sw,4.0)],I)
    W([(5.5,4.0),(5.5,vt)],I)
    W([(5.2,1.0),(5.2,4.0)],0)
    Lb(2.0,6.0,'bedroom',X); Lb(2.0,2.0,'living',X); Lb(6.3,2.5,'kitchen',X)
    Lb(4.75,5.2,'corridor',X); Lb(6.5,5.2,'bathroom',X)
    D(4.75,vt,1.0,'entrance'); D(cw,5.0,0.8); D(5.5,5.0,0.8); D(4.6,4.0,0.8)
    # Y
    W([(3.5,vj),(3.5,13.05)],I)
    W([(3.5,10.6),(sy,10.6)],I)
    W([(sy,vc),(sy,11.15)],I)
    W([(9.8,vc),(9.8,11.1)],0)
    W([(ce,vc),(ce,11.1)],0)
    Lb(1.8,10.8,'bedroom',Y); Lb(5.1,9.7,'corridor',Y); Lb(5.1,11.7,'bathroom',Y)
    Lb(8.2,9.6,'kitchen',Y); Lb(10.7,9.6,'dining',Y); Lb(13.2,8.6,'living',Y)
    D(5.1,vj,1.0,'entrance'); D(3.5,9.7,0.8); D(5.1,10.6,0.8); D(sy,9.5,0.9)
    Lb(8.0,7.35,'corridor')
    # Z
    W([(se,3.4),(12.2,3.4)],I)
    W([(12.2,0.95),(12.2,vb)],I)
    W([(12.2,vb),(15.8,vb)],I)
    W([(15.8,0.95),(15.8,vb)],I)
    W([(15.8,vb),(MIDs(side),vb)],0)
    Lb(11.1,2.2,'bathroom',Z); Lb(11.1,5.0,'corridor',Z); Lb(13.8,2.8,'bedroom',Z)
    Lb(17.0,2.8,'kitchen',Z); Lb(16.5,8.0,'living',Z)
    D(10.85,vt,0.9,'entrance'); D(11.1,3.4,0.8); D(13.5,vb,0.8); D(sz,(vb+vz)/2,0.9)
def MIDs(side): return 18.15 if side=='L' else UL-18.15
JOG=8.5
half('L',7.682,9.92,(1,0,2))
half('R',UL-28.692,UL-26.408,(5,3,4))
walls.append(([(18.15,0.95),(18.15,13.1)],P))
