import sys, json
sys.path.insert(0,'/home/agent/work/tools')
from geo import *
F=0.4; TD=0.25; TP=0.12
def group(mir, s0, s1, sv0, iA, iB, iC):
    W=[]; Lb=[]; D=[]
    def w(path,t=TP): W.append((path,t))
    def lb(at,typ,unit=None): Lb.append((at,typ,unit))
    def d(at,width=0.8,kind='room'): D.append((at,width,kind))
    yS=0.2; yN=sv0+0.13; sw=s0-0.13; se=s1+0.13
    Lw=12.0; Le=18.0; xAC=22.6
    # demising / landing
    w([(6.3,yS),(xAC,yS),(xAC,-4.85)],TD)
    w([(Lw,yS),(Lw,yN),(sw,yN),(sw,7.1)],TD)
    w([(Le,yS),(Le,yN),(se,yN),(se,7.1)],TD)
    lb((15.0,1.0),'corridor')
    d((14.0,yS),0.95,'entrance'); d((12.85,yN),0.95,'entrance'); d((17.1,yN),0.95,'entrance')
    # B (north-west)
    w([(8.6,yS),(8.6,1.95),(Lw,1.95)])
    w([(10.0,1.95),(10.0,7.1)])
    w([(10.0,3.4),(sw,3.4)])
    w([(6.3,3.0),(8.6,3.0),(8.6,1.95)],0)
    lb((7.5,1.5),'kitchen',iB); lb((8.0,5.0),'living',iB); lb((11.0,1.0),'bathroom',iB)
    lb((12.0,2.6),'corridor',iB); lb((11.8,5.0),'bedroom',iB)
    d((10.0,2.6)); d((11.0,1.95)); d((11.0,3.4))
    # A (south strip)
    w([(11.2,yS),(11.2,-4.85)],0)
    w([(13.4,yS),(13.4,-2.9)])
    w([(13.4,-1.15),(17.6,-1.15)])
    w([(17.6,yS),(17.6,-2.9)])
    w([(15.8,-1.15),(15.8,-2.9)])
    lb((9.0,-2.0),'living',iA); lb((12.3,-2.0),'kitchen',iA); lb((15.5,-0.5),'corridor',iA)
    lb((14.6,-2.0),'bathroom',iA); lb((16.7,-2.0),'storeroom',iA); lb((19.5,-1.5),'bedroom',iA)
    d((13.4,-0.5)); d((14.6,-1.15)); d((16.7,-1.15),0.7); d((17.6,-0.5))
    # C (north-east)
    w([(20.4,yS),(20.4,7.1)])
    w([(se,3.5),(20.4,3.5)])
    w([(Le,yN),(Le,2.1),(20.4,2.1)])
    w([(xAC,yS),(24.3,yS)],0)
    lb((19.2,1.2),'bathroom',iC); lb((19.0,2.8),'corridor',iC); lb((18.2,5.0),'bedroom',iC)
    lb((22.3,3.5),'living',iC); lb((23.4,-2.0),'kitchen',iC)
    d((19.2,2.1)); d((18.0,3.5)); d((20.4,2.8))
    def m(p): return (48.6-p[0],p[1]) if mir else p
    return ([([m(p) for p in pa],t) for pa,t in W],[(m(a),t,u) for a,t,u in Lb],[(m(a),wd,k) for a,wd,k in D])
def build():
    gw=group(False,13.83,16.07,1.82,0,1,2)
    ge=group(True,48.6-34.84,48.6-32.55,1.75,3,5,4)
    walls=[{'path':[G(p) for p in pa],'thickness':t} for g in (gw,ge) for pa,t in g[0]]
    walls.append({'path':[G((24.3,-4.85)),G((24.3,7.1))],'thickness':TD})
    labels=[]
    for g in (gw,ge):
        for a,t,u in g[1]:
            x={'at':list(G(a)),'type':t}
            if u is not None: x['unit']=u
            labels.append(x)
    doors=[{'at':list(G(a)),'width':wd,'kind':k} for g in (gw,ge) for a,wd,k in g[2]]
    return {'facade':F,'walls':walls,'labels':labels,'doors':doors}
if __name__=='__main__':
    lay=build()
    json.dump(lay,open('/home/agent/work/layout.json','w'))
    evaluate(lay,plot='/home/agent/work/plan.png')
