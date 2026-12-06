import json, math
from shapely.geometry import LineString, Polygon, Point
from frame import OUTLINE, CORES, OF, from_frame
import layout_build as LB
from engine import report

def clip_path(path):
    out=[]
    for i in range(len(path)-1):
        seg=LineString([path[i],path[i+1]])
        inter=seg.intersection(OF)
        if inter.is_empty: continue
        parts=list(inter.geoms) if inter.geom_type=='MultiLineString' else [inter]
        for g in parts:
            if g.geom_type=='LineString' and g.length>0.05:
                out.append([[round(x,2),round(y,2)] for x,y in g.coords])
    return out

def tr(pt):
    x,y=from_frame(pt[0],pt[1])
    return [round(x,2),round(y,2)]

def main():
    walls,labels,doors=LB.build(LB.P)
    owalls=[]
    for w in walls:
        for cp in clip_path(w['path']):
            owalls.append({'path':[tr(p) for p in cp],'thickness':w['thickness']})
    olabels=[{'at':tr(L['at']),'type':L['type'],**({'unit':L['unit']} if 'unit' in L else {})} for L in labels]
    odoors=[{'at':tr(d['at']),'width':d['width'],'kind':d['kind']} for d in doors]
    obj={'facade':LB.FAC,'walls':owalls,'labels':olabels,'doors':odoors}
    json.dump(obj,open('/home/agent/work/layout.json','w'),indent=1)
    print("wrote layout.json:",len(owalls),"walls",len(olabels),"labels",len(odoors),"doors")
    print("=== VERIFY IN ORIGINAL COORDS (rounded) ===")
    ua,regs,asg,unused=report(OUTLINE,LB.FAC,owalls,CORES,olabels)
    print("TARGETS: u0=92 u1=117 u2=117 u3=93")
    return obj

if __name__=='__main__':
    main()
