import sys; sys.path.insert(0,'/home/agent/work/tools')
exec(open('/home/agent/work/tools/run.py').read())
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
# door checks: snap to nearest wall centreline, verify two different spaces on either side
spaces=[(c['name'],c['space']) for c in P.cells if 'space' in c]
out_doors=[]
for (p,w,k) in P.doors:
    pt=Point(p); best=None
    for wl in walls:
        if wl['t']<=0: continue
        L=LineString(wl['path']); dd=L.distance(pt)
        if best is None or dd<best[0]: best=(dd,wl,L)
    dd,wl,L=best
    q=L.interpolate(L.project(pt))
    # direction
    s0=L.project(q); a=L.interpolate(max(0,s0-0.01)); b=L.interpolate(min(L.length,s0+0.01))
    tx,ty=b.x-a.x,b.y-a.y; n=math.hypot(tx,ty); tx,ty=tx/n,ty/n; nx,ny=-ty,tx
    off=wl['t']/2+0.08
    sides=[]
    for sg in (1,-1):
        pp=Point(q.x+sg*nx*off,q.y+sg*ny*off)
        nm=[nmn for nmn,g in spaces if g.contains(pp)]
        if not nm:
            nm=['core' if CORE_U.buffer(0.05).contains(pp) else '?']
        sides.append(nm[0])
    # free length along the wall on both sides
    ok=True
    for sg in (1,-1):
        for t in (-w/2,w/2):
            pp=Point(q.x+tx*t+sg*nx*off,q.y+ty*t+sg*ny*off)
            nm=[nmn for nmn,g in spaces if g.contains(pp)]
            if (nm[0] if nm else 'core') != sides[0 if sg==1 else 1]: ok=False
    flag='' if ok and dd<0.02 else '  <-- CHECK'
    print(f"door {k:8s} w{w} at ({q.x:.2f},{q.y:.2f}) snap{dd:.3f} {sides}{flag}")
    out_doors.append(dict(at=list(G((q.x,q.y))),width=w,kind=k))
def g2(p): x,y=G(p); return [round(x,2),round(y,2)]
res={"facade":FAC,"walls":[],"labels":[],"doors":[]}
for wl in walls:
    res['walls'].append({"path":[g2(p) for p in wl['path']],"thickness":round(wl['t'],2)})
for c in P.cells:
    lab={"at":g2((c['labpt'].x,c['labpt'].y)),"type":c['type']}
    if c['unit'] is not None: lab['unit']=c['unit']
    res['labels'].append(lab)
for dd in out_doors:
    res['doors'].append({"at":[round(dd['at'][0],2),round(dd['at'][1],2)],"width":dd['width'],"kind":dd['kind']})
json.dump(res,open('/home/agent/work/layout.json','w'))
print('walls',len(res['walls']),'labels',len(res['labels']),'doors',len(res['doors']))
