import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))

# rotated frame: u along band, v across
ang = math.atan2(27.42, 20.49)
U = (math.cos(ang), math.sin(ang))
V = (math.sin(ang), -math.cos(ang))

def to_st(p):
    return (p[0]*U[0]+p[1]*U[1], p[0]*V[0]+p[1]*V[1])

def to_xy(p):
    return (p[0]*U[0]+p[1]*V[0], p[0]*U[1]+p[1]*V[1])

def poly_from(spec):
    if isinstance(spec, dict):
        return Polygon(spec['exterior'], spec.get('holes', []))
    return Polygon(spec)

OUT = Polygon(DATA['outline'])
CORES = [poly_from(c['polygon']) for c in DATA['cores']]

def ring_st(spec):
    if isinstance(spec, dict):
        return [to_st(p) for p in spec['exterior']]
    return [to_st(p) for p in spec]

if __name__ == '__main__':
    print('angle deg', math.degrees(ang), 'U', U, 'V', V)
    st = [to_st(p) for p in DATA['outline']]
    ss = [p[0] for p in st]; tt = [p[1] for p in st]
    print('s range', min(ss), max(ss), 't range', min(tt), max(tt))
    print('outline area', OUT.area)
    for c, core in zip(DATA['cores'], CORES):
        print(c['type'], 'area', round(core.area,2), 'st bbox',
              [round(v,2) for v in Polygon(ring_st(c['polygon'])).bounds])
    # print outline in st sorted by s to see edges
    for p in st:
        print(round(p[0],2), round(p[1],2))
