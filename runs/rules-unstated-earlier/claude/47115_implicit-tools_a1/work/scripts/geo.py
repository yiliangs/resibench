import sys, json, math; sys.path.insert(0,'/home/agent/work/scripts')
from inp import *
from shapely.geometry import Polygon, box, LineString, MultiLineString, Point, GeometryCollection
from shapely.ops import unary_union, linemerge
MIT=dict(join_style=2, mitre_limit=5)
OUT=Polygon([rot(p) for p in D['outline']])
FAC=0.35
I=OUT.buffer(-FAC/2, **MIT)
INNER=OUT.buffer(-FAC, **MIT)
CORES=[Polygon([rot(p) for p in c['polygon']]) for c in D['cores']]
CTYPES=[c['type'] for c in D['cores']]
CB=[c.buffer(0.1, **MIT) for c in CORES]
F=I.difference(unary_union(CB))
def B(*a): return box(*a)
def lines(g):
    out=[]
    if g.is_empty: return out
    if g.geom_type=='LineString': return [g]
    if g.geom_type=='MultiLineString': 
        m=linemerge(g); return [m] if m.geom_type=='LineString' else list(m.geoms)
    if g.geom_type=='GeometryCollection':
        ls=[x for x in g.geoms if x.geom_type in('LineString','MultiLineString')]
        if not ls: return out
        return lines(unary_union(ls))
    return out
