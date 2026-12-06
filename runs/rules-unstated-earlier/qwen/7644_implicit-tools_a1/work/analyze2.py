import json, math
import numpy as np
from shapely.geometry import Polygon, box
from shapely import affinity

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
mrr = outline.minimum_rotated_rectangle
xs, ys = mrr.exterior.coords.xy
P = np.array(list(zip(xs, ys))[:4])
edges = np.roll(P, -1, axis=0) - P
lens = np.linalg.norm(edges, axis=1)
v = edges[int(np.argmax(lens))] / lens.max()
ang = math.atan2(v[1], v[0])
rot = -ang
OX, OY = -35.05323618874117, -38.574267724401025
def to_frame(g):
    g = affinity.rotate(g, math.degrees(rot), origin=(0,0))
    return affinity.translate(g, -OX, -OY)
def from_frame(g):
    g = affinity.translate(g, OX, OY)
    return affinity.rotate(g, math.degrees(ang), origin=(0,0))
of = to_frame(outline)
interior = of.difference(of.boundary.buffer(0.3))
print('interior area', interior.area)
cores = [to_frame(Polygon(c['polygon'])) for c in data['cores']]
for c in cores: print('core bounds', tuple(round(q,2) for q in c.bounds))
# stair x bands
bands = [c.bounds for c in cores]
# unit x ranges
xs_edges = [0.0, bands[0][0], bands[0][2], (bands[0][2]+bands[1][0])/2, bands[1][0], bands[1][2], (bands[1][2]+bands[2][0])/2, bands[2][0], bands[2][2], of.bounds[2]]
print('x edges', [round(q,2) for q in xs_edges])
units_x = [(xs_edges[0],xs_edges[1]),(xs_edges[2],xs_edges[3]),(xs_edges[3],xs_edges[4]),(xs_edges[5],xs_edges[6]),(xs_edges[6],xs_edges[7]),(xs_edges[8],xs_edges[9])]
for i,(a,b) in enumerate(units_x):
    clip = interior.intersection(box(a, -10, b, 20))
    print('unit',i,'x',round(a,2),round(b,2),'w',round(b-a,2),'area',round(clip.area,2),'ybounds',tuple(round(q,2) for q in clip.bounds))
    # sample y top/bottom at several x
    tops=[]; bots=[]
    for xx in np.linspace(a+0.3,b-0.3,7):
        col = clip.intersection(box(xx-0.01,-10,xx+0.01,20))
        if not col.is_empty:
            tops.append(col.bounds[3]); bots.append(col.bounds[1])
    print('   top min/max', round(min(tops),2), round(max(tops),2), 'bot min/max', round(min(bots),2), round(max(bots),2))
json.dump({'ang':ang,'OX':OX,'OY':OY,'units_x':units_x}, open('frame.json','w'))
