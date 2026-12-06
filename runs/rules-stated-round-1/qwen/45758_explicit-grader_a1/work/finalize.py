import check
from check import report, emit
import layout as LY

FAC = 0.45
check.FAC = FAC
check.INNER = check.P.buffer(-FAC, join_style=2)

# thickness policy: partitions 0.3, demising 0.4, core rings & corridor walls 0.2
CORRIDOR_LINES = []
def is_corridor(w):
    pts=w['path']
    # band north/south, arm walls
    for a,b in zip(pts,pts[1:]):
        if abs(a[1]-13.44)<1e-6 and abs(b[1]-13.44)<1e-6: return True
        if abs(a[1]-15.1)<1e-6 and abs(b[1]-15.1)<1e-6: return True
        if abs(a[0]-12.85)<1e-6 and abs(b[0]-12.85)<1e-6: return True
        if abs(a[0]-14.35)<1e-6 and abs(b[0]-14.35)<1e-6 and a[1]>=13.44 and b[1]<=17.5: return True
        if abs(a[1]-17.5)<1e-6 and abs(b[1]-17.5)<1e-6 and min(a[0],b[0])>=12.85: return True
    return False

def in_unit0(w):
    return all(p[1]<=13.44+1e-6 and p[0]<=12.0+1e-6 for p in w['path'])

walls=[]
for w in LY.W:
    t=w['thickness']; path=w['path']
    closed=len(path)>=5 and path[0]==path[-1]
    if t==0: nt=0
    elif t==0.25: nt=0.4          # demising
    elif closed: nt=0.2           # core rings
    elif is_corridor(w): nt=0.2   # corridor walls
    elif in_unit0(w): nt=0.4      # unit0 partitions (trim net)
    else: nt=0.3                  # partitions
    walls.append({'path':path,'thickness':nt})

# void wall in unit2 upper-middle (enclose unlabeled service void X8-10.5,Y17.5-20.95)
walls.append({'path':[[10.5,17.5],[10.5,20.95]],'thickness':0.3})

labels=[dict(l) for l in LY.L if not (l['type']=='storeroom' and l.get('unit')==0)]
for l in labels:
    if l['type']=='bedroom' and l.get('unit')==2 and l['at'][1]>15:
        l['at']=[12.3,19.3]   # bedA2 shifted east of void
doors=[d for d in LY.D if not (abs(d['at'][0]+1.3)<1e-6 and abs(d['at'][1]-11.0)<1e-6)]

if __name__=='__main__':
    report(walls,labels,doors)
    emit(walls,labels,doors)
