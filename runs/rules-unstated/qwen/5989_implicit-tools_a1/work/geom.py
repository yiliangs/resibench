import json, re, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

txt = open('/home/agent/work/prompt.md').read()
m = re.search(r'```json\n(.*?)\n```', txt, re.S)
DATA = json.loads(m.group(1))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUT = poly(DATA['outline'])
CORES = [poly(c['polygon']) for c in DATA['cores']]
FACADE = 0.30
INNER = OUT.buffer(-FACADE, join_style=2)
CORE_U = unary_union(CORES)

def rot(pt, ang, origin=(0.0, 0.0)):
    c, s = math.cos(ang), math.sin(ang)
    x, y = pt[0]-origin[0], pt[1]-origin[1]
    return (c*x + s*y, -s*x + c*y)

def unrot(pt, ang, origin=(0.0, 0.0)):
    c, s = math.cos(ang), math.sin(ang)
    x, y = pt
    return (c*x - s*y + origin[0], s*x + c*y + origin[1])

def R(p, ang, origin=(0.0,0.0)):
    if isinstance(p, Polygon):
        ext = [rot(q, ang, origin) for q in p.exterior.coords]
        holes = [[rot(q, ang, origin) for q in h.coords] for h in p.interiors]
        return Polygon(ext, holes)
    return rot(p, ang, origin)

def U(p, ang, origin=(0.0,0.0)):
    return unrot(p, ang, origin)
