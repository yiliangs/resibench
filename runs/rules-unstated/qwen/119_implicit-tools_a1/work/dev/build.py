import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

D = json.load(open('/home/agent/work/dev/input.json'))
OUT = Polygon(D['outline'])
CORES = [Polygon(c['polygon']) for c in D['cores']]
CORE_U = unary_union(CORES)

FAC = 0.30

def band(path, t):
    if t <= 0:
        return LineString(path).buffer(1e-6)
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def facade_band():
    return OUT.difference(OUT.buffer(-FAC))

# ---------------- parameters ----------------
P = dict(
    aw_x0=0.6, aw_y0=21.9, aw_x1=12.0, aw_y1=14.6, aw_w=1.7,   # west arm centreline+width
    lw_x0=12.0, lw_x1=19.0, lw_y0=13.8, lw_y1=15.4,           # west landing
    u1u3_x=19.0,                                              # u1|u3 wall
    u2u3_y_at19=12.6, u2u3_slope=-0.27,                       # u2|u3 wall
    u2u4_x=33.0,                                              # u2|L_E wall
    u3u5_x=33.0,                                              # u3|L_E wall
    le_x0=33.0, le_y0=6.6, le_y1=13.3,                        # east landing
    ae_y0=5.3, ae_y1=6.7, ae_x1=43.5,                         # east arm
    u4u5_y_at39=9.05, u4u5_y_at435=8.6, u4u5_y_at55=7.9,      # u4|u5 east of arm
)

def aw_line():
    return LineString([(P['aw_x0'], P['aw_y0']), (P['aw_x1'], P['aw_y1'])])

def aw_edges():
    l = aw_line()
    w = P['aw_w']
    n = l.parallel_offset(w/2, 'left')
    s = l.parallel_offset(w/2, 'right')
    return n, s

def u2u3_y(x):
    return P['u2u3_y_at19'] + P['u2u3_slope']*(x-19.0)

def build_regions():
    """Return dict of region polygons (gross, centreline-bounded) for units+public."""
    free = OUT.difference(CORE_U)
    aw_n, aw_s = aw_edges()
    # west arm corridor polygon: extend to facade
    awc = band([(P['aw_x0']-3, P['aw_y0']+3*(P['aw_y0']-P['aw_y1'])/(P['aw_x1']-P['aw_x0'])),
                (P['aw_x1'], P['aw_y1'])], P['aw_w'])
    lw = box(P['lw_x0'], P['lw_y0'], P['lw_x1'], P['lw_y1'])
    # u0: north of arm, west lobe
    west = free.intersection(box(-1, -1, P['u1u3_x'], 31))
    # split west by arm north edge extended
    ext_n = LineString([(P['aw_x0']-4, P['aw_y0']+4*0.641), (P['aw_x1']+1, P['aw_y1']-0.641)])
    from shapely.ops import split
    parts = split(west.difference(awc).difference(lw), ext_n)
    u0 = max(parts.geoms, key=lambda p: p.centroid.y)
    u1 = min(parts.geoms, key=lambda p: p.centroid.y)
    # middle
    mid = free.intersection(box(P['u1u3_x'], -1, P['u2u4_x'], 31))
    y19 = u2u3_y(19.0); y33 = u2u3_y(33.0)
    u2 = mid.intersection(Polygon([(19, y19), (33, y33), (33, 31), (19, 31)]))
    u3 = mid.intersection(Polygon([(19, -1), (33, -1), (33, y33), (19, y19)]))
    u2 = u2.difference(lw)
    # east landing
    le = box(P['le_x0'], P['le_y0'], 36.9, P['le_y1']).difference(CORE_U)
    # east arm
    ae = box(36.0, P['ae_y0'], P['ae_x1'], P['ae_y1']).difference(CORE_U)
    east = free.intersection(box(36.9, -1, 56, 31)).difference(CORE_U)
    # u4/u5 boundary polyline
    b = [(39.13, P['u4u5_y_at39']), (43.5, P['u4u5_y_at435']), (55.5, P['u4u5_y_at55'])]
    bl = LineString(b)
    east2 = east.difference(ae).difference(le)
    parts = split(east2, LineString([(36.0, 9.6), (39.13, P['u4u5_y_at39']), (43.5, P['u4u5_y_at435']), (56, P['u4u5_y_at55'])]))
    u4 = max(parts.geoms, key=lambda p: p.centroid.y)
    u5 = min(parts.geoms, key=lambda p: p.centroid.y)
    # strip south of stair between arm and u4 boundary belongs to u4
    return dict(u0=u0, u1=u1, u2=u2, u3=u3, u4=u4, u5=u5, lw=lw, le=le, ae=ae, awc=awc)

if __name__ == '__main__':
    r = build_regions()
    for k, v in r.items():
        print(k, round(v.area, 1))
