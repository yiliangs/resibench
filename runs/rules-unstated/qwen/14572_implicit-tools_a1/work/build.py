import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geo import INPUT, OUTLINE, CORES, to_world

FACADE = 0.30

def W(pts): return to_world(pts)
def wall(path, t): return {"path": W(path), "thickness": t}
def label(at, typ, unit=None):
    d = {"at": W([at])[0], "type": typ}
    if unit is not None: d["unit"] = unit
    return d
def door(at, width, kind): return {"at": W([at])[0], "width": width, "kind": kind}

walls, labels, doors = [], [], []

# ---- public circulation: band Y7.8..9.03 + west lobby (..9.31) + east lobby (17.68..) Y9.03..10.45
walls += [
 wall([[1.36,7.8],[25.79,7.8]],0.2),            # band south (units 3/4 north)
 wall([[1.36,10.45],[11.88,10.45]],0.2),        # lobby north / units 0,2 south
 wall([[13.46,10.45],[13.73,10.45]],0.2),
 wall([[16.26,10.45],[25.79,10.45]],0.2),
 wall([[7.7,10.45],[7.7,19.07]],0.2),           # unit0 | unit2
 wall([[19.55,10.45],[19.55,21.07]],0.2),       # unit2 | unit1
 wall([[13.73,10.45],[13.73,13.54],[16.26,13.54],[16.26,10.45]],0.15),  # protrusion
 wall([[11.88,10.45],[11.88,12.34],[13.46,12.34],[13.46,10.45]],0.15), # elevator sides+north
 wall([[11.88,10.70],[13.46,10.70]],0.15),      # elevator south (lift door faces landing gap)
 wall([[13.595,10.45],[13.595,12.4]],0.27),     # fill between elevator and stair protrusion
]
DX = 15.55
walls += [wall([[DX,0.06],[DX,7.8]],0.2)]

# ================= UNIT 4 (4.5r, 100) SW  X1.66..15.55 =================
walls += [
 wall([[10.2,0.06],[10.2,7.8]],0.1),
 wall([[12.0,0.06],[12.0,7.8]],0.1),
 wall([[10.2,2.6],[12.0,2.6]],0.1),
 wall([[5.0,0.06],[5.0,4.15]],0.1),
 wall([[5.0,4.15],[10.2,4.15]],0.1),
 wall([[1.36,4.15],[5.0,4.15]],0.0),
 wall([[12.0,4.15],[15.55,4.15]],0.1),
]
labels += [
 label([6.0,6.0],'living',4), label([3.3,2.2],'kitchen',4),
 label([7.6,2.2],'bedroom',4), label([13.7,6.0],'bedroom',4),
 label([13.7,2.2],'bedroom',4), label([11.1,1.5],'bathroom',4),
 label([11.1,5.2],'corridor',4),
]
doors += [
 door([11.1,7.8],1.0,'entrance'),
 door([10.2,6.0],0.85,'room'),
 door([10.2,3.4],0.85,'room'),
 door([12.0,6.0],0.85,'room'),
 door([12.0,3.4],0.85,'room'),
 door([11.1,2.6],0.75,'room'),
]

# ================= UNIT 3 (3.5r, 72) SE  X15.55..25.49 =================
walls += [
 wall([[20.2,0.06],[20.2,7.8]],0.1),
 wall([[22.0,0.06],[22.0,7.8]],0.1),
 wall([[20.2,3.8],[22.0,3.8]],0.1),
 wall([[20.2,2.0],[22.0,2.0]],0.1),
 wall([[15.55,3.75],[20.2,3.75]],0.0),
 wall([[22.0,4.7],[25.79,4.7]],0.1),
]
labels += [
 label([17.8,5.8],'living',3), label([17.8,2.0],'kitchen',3),
 label([23.9,6.2],'bedroom',3), label([23.9,2.4],'bedroom',3),
 label([21.1,3.0],'bathroom',3), label([21.1,1.2],'storeroom',3),
 label([21.1,6.0],'corridor',3),
]
doors += [
 door([21.1,7.8],1.0,'entrance'),
 door([20.2,5.8],0.85,'room'),
 door([22.0,6.2],0.85,'room'),
 door([22.0,4.25],0.8,'room'),
 door([21.1,3.8],0.75,'room'),
 door([20.2,1.2],0.75,'room'),
]

# ================= UNIT 0 (2.5r, 45) NW  X1.66..7.7 =================
walls += [
 wall([[1.36,14.65],[7.7,14.65]],0.1),
 wall([[4.6,14.65],[4.6,19.07]],0.1),
 wall([[6.0,14.65],[6.0,19.07]],0.1),
 wall([[6.0,16.9],[7.7,16.9]],0.1),
 wall([[5.6,10.45],[5.6,14.65]],0.0),
]
labels += [
 label([3.5,12.5],'living',0), label([6.6,12.5],'kitchen',0),
 label([3.0,16.7],'bedroom',0), label([6.85,15.7],'bathroom',0),
 label([6.85,17.8],'storeroom',0), label([5.3,16.7],'corridor',0),
]
doors += [
 door([3.5,10.45],1.0,'entrance'),
 door([5.1,14.65],0.8,'room'),
 door([4.6,16.5],0.85,'room'),
 door([6.0,15.7],0.75,'room'),
 door([6.0,17.8],0.75,'room'),
]

# ================= UNIT 1 (2.5r, 45) NE  shift +17.67 =================
S = 17.67
def sh(p): return [p[0]+S, p[1]]
walls += [
 wall([[19.33,14.65],[25.79,14.65]],0.1),
 wall([sh([4.6,14.65]),sh([4.6,19.07])],0.1),
 wall([sh([6.0,14.65]),sh([6.0,19.07])],0.1),
 wall([[23.67,16.9],[25.79,16.9]],0.1),
 wall([sh([5.6,10.45]),sh([5.6,14.65])],0.0),
]
labels += [
 label(sh([3.5,12.5]),'living',1), label(sh([6.6,12.5]),'kitchen',1),
 label(sh([3.0,16.7]),'bedroom',1), label(sh([6.85,15.7]),'bathroom',1),
 label(sh([6.85,17.8]),'storeroom',1), label(sh([5.3,16.7]),'corridor',1),
]
doors += [
 door(sh([3.5,10.45]),1.0,'entrance'),
 door(sh([5.1,14.65]),0.8,'room'),
 door(sh([4.6,16.5]),0.85,'room'),
 door(sh([6.0,15.7]),0.75,'room'),
 door(sh([6.0,17.8]),0.75,'room'),
]

# ================= UNIT 2 (3.5r, 78) N center =================
walls += [
 wall([[9.3,10.45],[9.3,15.55]],0.1),          # hall east
 wall([[9.3,13.55],[11.83,13.55]],0.1),        # kitchen | bath
 wall([[11.83,13.55],[13.73,13.55]],0.1),      # pocket | bath/bed1
 wall([[11.83,12.4],[11.83,13.55]],0.1),       # kitchen | pocket
 wall([[11.83,12.4],[13.73,12.4]],0.1),         # pocket south
 wall([[7.7,15.55],[12.55,15.55]],0.1),        # hall/bath/kitchen | living
 wall([[12.55,13.55],[12.55,18.95]],0.1),      # living | bed1/passage
 wall([[12.55,17.45],[16.31,17.45]],0.1),      # bed1 | passage
 wall([[16.31,13.55],[16.31,18.75]],0.1),      # bed1/passage | dining/bed2
 wall([[16.31,14.6],[19.55,14.6]],0.1),        # bed2 | dining
 wall([[7.7,18.75],[19.55,18.75]],0.1),        # loggia
]
labels += [
 label([8.5,12.5],'corridor',2),
 label([10.5,11.8],'kitchen',2),
 label([10.5,14.5],'bathroom',2),
 label([12.7,12.9],'storeroom',2),
 label([10.0,17.2],'living',2),
 label([14.4,15.5],'bedroom',2),
 label([14.4,18.2],'corridor',2),
 label([17.8,17.0],'dining',2),
 label([17.8,12.5],'bedroom',2),
 label([13.5,19.8],'balcony',2),
]
doors += [
 door([8.5,10.45],1.0,'entrance'),
 door([9.3,11.8],0.85,'room'),
 door([9.3,14.5],0.75,'room'),
 door([11.83,12.9],0.75,'room'),
 door([8.5,15.55],0.9,'room'),
 door([12.55,18.2],0.9,'room'),
 door([14.4,17.45],0.85,'room'),
 door([16.31,18.2],0.9,'room'),
 door([17.8,14.6],0.85,'room'),
 door([10.0,18.75],0.9,'room'),
]

labels += [label([12.0,8.4],'corridor')]

layout = {"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}

def build(lay):
    fac = lay['facade']
    fb = OUTLINE.difference(OUTLINE.buffer(-fac, join_style=2))
    wbs = [LineString(w['path']).buffer(w['thickness']/2, cap_style=1, join_style=1)
           for w in lay['walls'] if w['thickness'] > 0]
    wb = unary_union(wbs) if wbs else Polygon()
    cores = unary_union([p for _,p in CORES])
    free = OUTLINE.difference(fb).difference(wb).difference(cores)
    def parts(g):
        if g.geom_type == 'Polygon': return [g]
        if hasattr(g, 'geoms'):
            out = []
            for gg in g.geoms: out += parts(gg)
            return out
        return []
    free = parts(free)
    for w in lay['walls']:
        if w['thickness'] == 0:
            c = np.array(w['path']); v = c[-1]-c[0]; v = v/np.linalg.norm(v)
            ext = LineString([c[0]-v*0.1, c[-1]+v*0.1])
            nxt = []
            for p in free:
                if p.intersects(ext):
                    nxt += parts(split(p, ext))
                else:
                    nxt.append(p)
            free = nxt
    polys = [p for p in free if p.area > 1e-6]
    return fb, wb, cores, polys

def check(lay, render=None):
    fb, wb, cores, polys = build(lay)
    spaces = []
    for p in polys:
        lab = None
        for l in lay['labels']:
            if p.contains(Point(l['at'])): lab = l; break
        spaces.append((p, lab))
    unused = sum(p.area for p,l in spaces if l is None)
    print('n spaces', len(spaces), 'unused %.2f'%unused)
    print('coverage %.2f%%'%(100*(OUTLINE.area-unused)/OUTLINE.area))
    nets = {}
    for p,l in spaces:
        if l is None:
            c = p.representative_point(); print('  UNUSED %.2f (%.2f,%.2f)'%(p.area,c.x,c.y)); continue
        u = l.get('unit')
        if u is not None and l['type']!='balcony': nets[u] = nets.get(u,0)+p.area
    for u in sorted(nets):
        tgt = INPUT['programme'][u]['net_area']
        print('unit %d net %.1f / %d  (%+.1f%%)'%(u,nets[u],tgt,100*(nets[u]-tgt)/tgt))
    for u in range(INPUT['units']):
        cnt = sum((1 if l['type'] in ('living','bedroom') else 0.5 if l['type']=='kitchen' else 0)
                  for p,l in spaces if l and l.get('unit')==u)
        print('unit %d rooms %.1f / %.1f'%(u,cnt,INPUT['programme'][u]['rooms']))
    for p,l in spaces:
        if l: print('  %-9s u%s %6.2f'%(l['type'],str(l.get('unit')),p.area))
    for d in lay['doors']:
        pt = Point(d['at'])
        if not any(LineString(w['path']).distance(pt) <= w['thickness']/2+0.011 for w in lay['walls'] if w['thickness']>0):
            print('  DOOR NOT ON WALL', d)
    # door connectivity: sample both sides
    for d in lay['doors']:
        pt = np.array(d['at']); best=None
        for w in lay['walls']:
            ls = LineString(w['path'])
            if ls.distance(Point(pt)) <= w['thickness']/2+0.011 and w['thickness']>0:
                # find segment direction
                coords = np.array(w['path']); dd=np.diff(coords,axis=0)
                seglen = np.linalg.norm(dd,axis=1)
                # project
                t=0; acc=0
                for i,sl in enumerate(seglen):
                    v = dd[i]/sl; rel = pt-coords[i]; proj = np.dot(rel,v)
                    if 0<=proj<=sl:
                        n = np.array([-v[1],v[0]]); best=n; break
                if best is not None: break
        if best is None: continue
        off = best*(0.3)
        sides=[]
        for s in (+1,-1):
            q = Point(pt+off*s)
            found=None
            for p,l in spaces:
                if p.contains(q): found=(l['type'] if l else 'UNUSED', l.get('unit') if l else None); break
            if found is None:
                for t,p in CORES:
                    if p.contains(q): found=(t,None); break
            sides.append(found)
        print('  door %-8s %s  %s <-> %s'%(d['kind'],[round(x,1) for x in d['at']],sides[0],sides[1]))
    if render:
        fig, ax = plt.subplots(figsize=(16,14))
        xo,yo = OUTLINE.exterior.xy; ax.plot(xo,yo,'k-',lw=1)
        for g in [fb,wb,cores]:
            if g.is_empty: continue
            for gg in (g.geoms if hasattr(g,'geoms') else [g]):
                if gg.geom_type!='Polygon': continue
                x,y = gg.exterior.xy; ax.fill(x,y,color='0.35')
        cols = {'living':'#f4a259','kitchen':'#f9c74f','bedroom':'#90be6d','bathroom':'#4cc9f0','corridor':'#dddddd','storeroom':'#b5838d','balcony':'#98c1d9','dining':'#f3722c'}
        for p,l in spaces:
            x,y = p.exterior.xy
            if l:
                ax.fill(x,y,color=cols.get(l['type'],'#ee9999'),alpha=0.7)
                c = p.representative_point()
                ax.text(c.x,c.y,l['type'][:4]+(' '+str(l['unit']) if l.get('unit') is not None else '')+'\n%.1f'%p.area,ha='center',va='center',fontsize=7)
            else:
                ax.fill(x,y,color='red',alpha=0.6)
        for d in lay['doors']: ax.plot(d['at'][0],d['at'][1],'b+',ms=8)
        ax.set_aspect('equal'); ax.grid(True,ls=':')
        fig.savefig(render,dpi=110,bbox_inches='tight'); plt.close(fig)
    return spaces

if __name__ == '__main__':
    json.dump(layout, open('/home/agent/work/layout.json','w'))
    check(layout, render='/home/agent/work/plan.png')
