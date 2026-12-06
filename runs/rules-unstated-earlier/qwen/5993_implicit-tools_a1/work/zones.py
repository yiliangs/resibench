import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from geom import D, OUT, CORES
from frame import to_st, to_xy
from build import Layout, report, regions, INNER, FAC

def core_walls(L, th=0.2, ext=0.15):
    for core in CORES:
        c = orient(core, 1.0)
        cs = [to_st(p) for p in c.exterior.coords]
        rings = [cs]
        for h in c.interiors:
            rings.append([to_st(p) for p in h.coords])
        for ring in rings:
            for a, b in zip(ring[:-1], ring[1:]):
                dx, dy = b[0]-a[0], b[1]-a[1]
                L_ = math.hypot(dx, dy)
                if L_ < 1e-6: continue
                ux, uy = dx/L_, dy/L_
                nx, ny = uy, -ux
                mid = ((a[0]+b[0])/2, (a[1]+b[1])/2)
                test = to_xy((mid[0]+nx*0.02, mid[1]+ny*0.02))
                if core.contains(Point(test)):
                    nx, ny = -nx, -ny
                o = th/2
                base0 = (a[0]+nx*o, a[1]+ny*o)
                base1 = (b[0]+nx*o, b[1]+ny*o)
                def seg(e0, e1):
                    return [(base0[0]-ux*e0, base0[1]-uy*e0),
                            (base1[0]+ux*e1, base1[1]+uy*e1)]
                def ov(e0, e1):
                    from shapely.geometry import LineString as LS
                    return LS([to_xy(q) for q in seg(e0,e1)]).buffer(th/2, cap_style=2).intersection(core).area
                e0 = ext
                while e0 > 0 and ov(e0, 0) > 0.004: e0 -= 0.05
                e1 = ext
                while e1 > 0 and ov(e0, e1) > 0.004: e1 -= 0.05
                L.wall(seg(max(e0,0), max(e1,0)), th)

def zones():
    L = Layout()
    core_walls(L)
    # corridor
    L.h(9.83, 0.5, 41.0, 0.2)     # south wall (also demising west units / NE unit east of 31.26)
    L.h(11.33, 0.5, 27.6, 0.2)    # north wall west part
    L.h(11.47, 29.2, 31.26, 0.2)  # north wall east of lift B
    L.v(31.26, 9.83, 13.9, 0.2)   # east end wall
    L.v(9.45, 11.33, 14.5, 0.2)   # unit3 / lobby A
    L.v(14.05, 11.33, 14.5, 0.2)  # unit2 / pocket
    # west demising
    L.v(16.8, 0.0, 9.83, 0.2)
    L.v(31.8, 0.0, 9.83, 0.2)
    lay = L.build()
    # temp labels to measure zones
    lay['labels'] = []
    def lab(s,t,ty,un=None):
        x,y = to_xy((s,t)); l={'at':[round(x,2),round(y,2)],'type':ty}
        if un is not None: l['unit']=un
        lay['labels'].append(l)
    lab(8,5,'living',1); lab(24,5,'living',4); lab(36,5,'living',0)
    lab(5,16,'living',3); lab(20,16,'living',2); lab(35,16,'living',5)
    lab(10,10.6,'corridor')
    return lay

if __name__ == '__main__':
    lay = zones()
    report(lay)
    json.dump(lay, open('/home/agent/work/zones.json','w'))
