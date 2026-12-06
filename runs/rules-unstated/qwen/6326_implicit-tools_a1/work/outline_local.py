import json
from shapely.geometry import Polygon
data = json.load(open('/home/agent/work/input.json'))
c, s = 0.94923, -0.31449
def to_local(p):
    x, y = p
    return (round(c*x + s*y + 1.21, 2), round(-s*x + c*y - 3.645, 2))
pts = [to_local(p) for p in data['outline']]
for p in pts:
    print(p)
