import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, split
from shapely import affinity

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None
# input embedded
inp = {"floor_id": 5972, "units": 6, "outline": [[7.69, 16.4], [8.65, 16.53], [8.6, 16.88], [8.63, 16.88], [8.59, 17.16], [8.3, 19.21], [7.73, 23.36], [6.76, 23.22], [6.69, 23.71], [6.12, 27.82], [5.98, 27.8], [5.5, 31.26], [4.81, 31.16], [4.57, 31.13], [3.92, 35.76], [4.18, 35.8], [4.84, 35.89], [4.56, 37.92], [4.26, 40.05], [4.2, 40.51], [3.95, 42.32], [3.92, 42.32], [3.87, 42.69], [2.88, 42.55], [2.24, 47.16], [2.15, 47.15], [2.13, 47.26], [2.09, 47.26], [1.63, 50.6], [0.64, 50.46], [0.37, 52.41], [0.0, 55.06], [0.98, 55.19], [0.95, 55.4], [0.48, 58.83], [0.61, 58.84], [0.6, 58.88], [4.88, 59.47], [5.55, 59.56], [5.4, 60.65], [5.74, 60.7], [5.75, 60.69], [9.39, 61.2], [11.39, 61.47], [11.39, 61.48], [11.77, 61.53], [11.88, 60.79], [13.07, 52.16], [15.38, 52.48], [15.63, 52.52], [15.92, 52.56], [16.2, 50.57], [15.9, 50.53], [14.48, 50.33], [14.61, 49.37], [14.75, 48.35], [15.26, 44.64], [15.9, 40.07], [16.82, 33.41], [16.82, 33.38], [16.9, 32.83], [17.49, 32.91], [19.49, 33.19], [19.49, 33.2], [19.74, 33.23], [20.02, 31.24], [19.97, 31.24], [19.97, 31.22], [18.36, 31.0], [18.4, 30.71], [18.42, 30.6], [18.44, 30.48], [18.64, 29.01], [19.21, 24.9], [19.57, 22.3], [20.79, 13.5], [23.22, 13.84], [23.6, 13.89], [23.64, 13.59], [23.63, 13.59], [23.77, 12.61], [23.86, 11.92], [23.85, 11.91], [23.85, 11.88], [22.15, 11.64], [22.2, 11.3], [22.2, 11.27], [22.36, 10.09], [22.42, 9.68], [22.5, 9.09], [23.64, 0.92], [23.49, 0.9], [23.5, 0.86], [17.28, 0.0], [17.26, 0.13], [17.23, 0.35], [17.12, 1.11], [12.07, 0.41], [12.06, 0.49], [12.05, 0.48], [11.55, 4.03], [10.57, 3.9], [9.93, 8.53], [9.78, 8.51], [9.76, 8.6], [9.73, 8.85], [9.66, 9.4], [9.48, 10.66], [9.35, 11.61], [9.33, 11.61], [9.29, 11.94], [8.51, 11.83], [8.32, 11.8], [7.88, 14.99]], "plate_area": 751.28, "cores": [{"type": "staircase", "polygon": [[21.96, 10.52], [17.3, 9.88], [16.92, 12.64], [20.51, 13.14], [20.51, 13.15], [21.59, 13.3], [21.79, 11.9], [21.77, 11.9], [21.79, 11.75]]}, {"type": "elevator", "polygon": [[23.34, 13.54], [23.53, 12.15], [21.97, 11.93], [21.77, 13.33]]}, {"type": "staircase", "polygon": [[13.94, 51.94], [14.32, 49.2], [9.64, 48.55], [9.26, 51.29], [13.15, 51.83]]}, {"type": "elevator", "polygon": [[15.86, 50.8], [14.44, 50.6], [14.25, 51.98], [15.67, 52.18]]}, {"type": "staircase", "polygon": [[17.79, 32.61], [18.17, 29.86], [13.52, 29.21], [13.14, 31.96], [16.68, 32.45], [16.68, 32.46]]}, {"type": "elevator", "polygon": [[18.33, 31.27], [18.14, 32.66], [19.54, 32.85], [19.73, 31.46]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 81}, {"unit_index": 1, "rooms": 4.5, "net_area": 100}, {"unit_index": 2, "rooms": 3.5, "net_area": 81}, {"unit_index": 3, "rooms": 4.5, "net_area": 107}, {"unit_index": 4, "rooms": 3.5, "net_area": 88}, {"unit_index": 5, "rooms": 4.5, "net_area": 101}]}
json.dump(inp, open('/home/agent/work/input.json','w'))

m = 0.138
def kc(k,c):
    x = (k - m*c)/(1+m*m)
    y = c + m*x
    return (x,y)
def to_kc(x,y):
    return (x+m*y, y-m*x)

outline = Polygon(inp['outline'])
print('outline area', outline.area, 'valid', outline.is_valid)
if not outline.is_valid:
    outline = outline.buffer(0)
    print('fixed area', outline.area)
cores = [Polygon(c['polygon']) for c in inp['cores']]
for i,c in enumerate(cores):
    print('core',i,inp['cores'][i]['type'],'area',round(c.area,2),'valid',c.is_valid)
    if not c.is_valid:
        c2=c.buffer(0); print('  fixed',c2.area, c2.geom_type)

facade=0.3
usable = outline.buffer(-facade, join_style=2)
print('usable area', usable.area)
coreunion = unary_union([c.buffer(0) for c in cores])
free = usable.difference(coreunion)
print('free area', free.area)

# zone areas between c levels
def zone(c0,c1):
    # big rectangle in kc space
    pts=[kc(-5,c0),kc(40,c0),kc(40,c1),kc(-5,c1)]
    return Polygon(pts).intersection(free).area
levels=[-3,7.49,10.31,18.6,27.35,30.15,40.0,47.22,50.01,61]
for a,b in zip(levels,levels[1:]):
    print(f'zone c {a}..{b}: {zone(a,b):.1f}')
print('S-tip', zone(-3,7.49))
print('S-M gap', zone(10.31,27.35))
print('M-N gap', zone(30.15,47.22))
print('N-tip', zone(50.01,61))
