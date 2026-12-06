import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from shapely import affinity
import numpy as np

INP = json.load(open('/home/agent/work/input.json'))
def poly(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
ang = math.degrees(math.atan2(5.51, 31.5-4.93))
def rot(g): return affinity.rotate(g, -ang, origin=(0,0))
O = rot(poly(INP['outline']))
cores = [rot(poly(c['polygon'])) for c in INP['cores']]
F = 0.3
inner = O.buffer(-F, join_style=2)
print('inner area', inner.area)
coreU = unary_union(cores)
print('cores area', coreU.area)
free = inner.difference(coreU)
print('free (inner-cores)', free.area)

def clip(b):
    return free.intersection(box(*b)).area

# regions (u0,v0,u1,v1)
regions = {
 'lower_west_of_stairS (u5..18.13,v-1..9.25)': (4, -1.1, 18.13, 9.25),
 'lower_east_of_stairS (u20.77..32,v-1..4.2)': (20.77, -1.1, 32.1, 4.2),
 'strip_east_south (u20.77..25.4,v4.2..9.25)': (20.77, 4.2, 25.5, 9.25),
 'strip_west_south (u11..18.13,v4.2..9.25)': (11, 4.2, 18.13, 9.25),
 'H1 band (v9.25..10.55 full)': (11, 9.25, 25.5, 10.55),
 'strip mid west (u11..23.9,v10.55..31.67)': (11, 10.55, 23.9, 31.67),
 'strip mid east spine (u23.9..25.4,v10.55..31.67)': (23.9, 10.55, 25.5, 31.67),
 'Z2 west of stairN (u11..18.97,v31.67..39.16)': (11, 31.67, 18.97, 39.16),
 'L2 (u20.17..25.4,v31.67..33.17)': (20.17, 31.67, 25.5, 33.17),
 'J (u18.97..20.17,v33.17..37.86)': (18.97, 33.17, 20.17, 37.86),
 'L3 (u18.97..25.4,v37.86..39.16)': (18.97, 37.86, 25.5, 39.16),
 'north west (u11..23.9,v39.16..51.6)': (11, 39.16, 23.9, 51.6),
 'north east (u23.9..25.4,v39.16..51.6)': (23.9, 39.16, 25.5, 51.6),
}
for k,b in regions.items():
    print(f'{k}: {clip(b):.1f}')
print('sum check', sum(clip(b) for b in regions.values()))
