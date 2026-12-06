import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from model import OUT, CORE_U, FAC, band

D = json.load(open('/home/agent/work/dev/input.json'))
TARGET = {0:82,1:106,2:82,3:104,4:100,5:99}

# ---- boundary walls (parametric) ----
BP = dict(aw_west_y=23.6, aw_east_y=14.6, aw_w=1.7,
          u2u3_y19=13.3, u2u3_slope=-0.27,
          le_x0=34.6, le_y1=13.3,
          ae_y0=5.6, ae_y1=6.9, ae_x1=43.5,
          u4u5_y39=8.6, u4u5_y435=7.4, u4u5_y55=6.7,
          u3u5_x=32.2)

def boundary_walls():
    W=[]
    def w(p,t): W.append({"path":[[round(x,2),round(y,2)] for x,y in p],"thickness":t})
    wy=BP['aw_west_y']; ey=BP['aw_east_y']; hw=BP['aw_w']/2
    slope=(ey-wy)/(12.0-0.6)
    # arm edges
    w([(0.0,wy+hw*1.2),(12.0,ey+hw)],0.15)
    w([(0.6,wy-hw*1.2),(12.0,ey-hw)],0.15)
    w([(12.0,15.4),(12.91,15.51),(14.52,16.52),(14.84,16.39),(17.81,15.79),(19.0,15.4)],0.2)
    w([(12.0,13.8),(19.0,13.8)],0.2)
    w([(12.0,15.4),(12.91,15.51),(11.86,17.13),(13.43,18.18),(13.61,18.3),(14.77,19.07),(14.9,19.15),(15.9,21.26),(16.2,21.77),(16.75,22.13),(17.03,22.39)],0.2)
    w([(19.0,BP['u2u3_y19']),(19.0,19.65)],0.2)
    w([(19.0,5.4),(19.0,BP['u2u3_y19'])],0.2)
    y33=BP['u2u3_y19']+BP['u2u3_slope']*14
    w([(19.0,BP['u2u3_y19']),(33.0,y33)],0.2)
    w([(33.0,1.0),(33.0,16.0)],0.2)
    w([(33.0,15.0),(36.6,15.0)],0.2)
    w([(36.84,7.04),(36.84,7.43),(37.25,9.44),(37.28,9.61),(36.91,13.75),(36.57,13.44),(36.64,13.81),(36.78,14.47),(36.6,15.0)],0.2)
    w([(33.0,BP['ae_y1']),(BP['ae_x1'],BP['ae_y1']),(55.5,BP['ae_y1']+3.6)],0.15)
    w([(33.0,BP['ae_y0']),(BP['ae_x1'],BP['ae_y0']),(55.5,BP['ae_y0']+3.6)],0.15)
    w([(37.25,9.44),(39.13,BP['ae_y1'])],0.2)
    w([(38.72,7.04),(39.13,BP['ae_y1'])],0.2)
    w([(39.04,15.12),(40.01,13.63),(40.03,13.64),(42.02,10.66)],0.2)
    w([(36.91,13.75),(39.04,15.12)],0.2)
    # u3/u5 lower wall
    w([(BP['u3u5_x'],1.0),(BP['u3u5_x'],BP['ae_y0'])],0.2)
    return W

def compute_faces(walls):
    fb = OUT.difference(OUT.buffer(-FAC))
    obs = unary_union([fb, CORE_U] + [band(w['path'], w['thickness']) for w in walls])
    free = OUT.difference(obs)
    polys=[p for p in polygonize(unary_union([OUT.boundary, free.boundary])) if p.area>0.05]
    return [p for p in polys if free.contains(p.representative_point())]

def unit_regions():
    """gross unit polygons (centreline) for assigning faces & subdividing"""
    free = OUT.difference(CORE_U)
    wy=BP['aw_west_y']; ey=BP['aw_east_y']; hw=BP['aw_w']/2
    armN = LineString([(0.0,wy+hw*1.2),(12.0,ey+hw),(19.0,ey+hw)])
    west = free.intersection(box(-1,-1,19.0,31))
    parts = split(west, armN)
    u0 = max(parts.geoms, key=lambda p:p.centroid.y)
    u1 = min(parts.geoms, key=lambda p:p.centroid.y)
    y19=BP['u2u3_y19']; y33=y19+BP['u2u3_slope']*14
    mid = free.intersection(box(19.0,-1,33.0,31))
    u2 = mid.intersection(Polygon([(19,y19),(33,y33),(33,31),(19,31)]))
    u3 = mid.intersection(Polygon([(19,-1),(33,-1),(33,y33),(19,y19)]))
    u3 = u3.difference(box(BP['u3u5_x'],-1,33,BP['ae_y0']))
    east = free.intersection(box(33.0,-1,56,31))
    nline = LineString([(33.0,BP['ae_y1']),(BP['ae_x1'],BP['ae_y1']),(56,BP['ae_y1']+3.6)])
    sline = LineString([(33.0,BP['ae_y0']),(BP['ae_x1'],BP['ae_y0']),(56,BP['ae_y0']+3.6)])
    parts = split(east, nline)
    u4 = max(parts.geoms, key=lambda p:p.centroid.y)
    rest = min(parts.geoms, key=lambda p:p.centroid.y)
    parts = split(rest, sline)
    u5 = min(parts.geoms, key=lambda p:p.centroid.y)
    u5 = u5.union(free.intersection(box(BP['u3u5_x'],-1,33.0,BP['ae_y0'])))
    u4 = u4.difference(box(33.0,BP['ae_y1'],36.9,15.0))
    return {0:u0,1:u1,2:u2,3:u3,4:u4,5:u5}

if __name__=='__main__':
    W=boundary_walls()
    fs=compute_faces(W)
    regs=unit_regions()
    tot={k:0 for k in regs}
    for p in fs:
        c=p.representative_point()
        for k,r in regs.items():
            if r.contains(c): tot[k]+=p.area; break
    for k in sorted(tot): print('unit',k,'net~',round(tot[k],1),'target',TARGET[k])
    print('public', round(sum(p.area for p in fs)-sum(tot.values()),1))
