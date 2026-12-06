import json
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, linemerge
d=json.load(open('/home/agent/work/input.json'))
OUT=Polygon(d['outline'])
CORES=[Polygon(c['polygon']) for c in d['cores']]
