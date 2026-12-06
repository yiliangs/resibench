import json, math
from shapely.geometry import Point
import harness as H
design=json.load(open('/home/agent/work/design_ts.json'))
layout=H.build(design)
rooms=H.extract_rooms(layout)
ar=H.assign(rooms,layout['labels'])
def ts(p):
    x,y=p; return (round(x*H.C+y*H.S,2), round(-x*H.S+y*H.C,2))
for p,lab in ar:
    b=p.bounds
    tb=[ts((b[0],b[1])),ts((b[2],b[3]))]
    # approximate ts bounds via centroid
    c=p.centroid
    print(f"area={p.area:6.2f} lab={lab} centroid_ts={ts((c.x,c.y))}")
