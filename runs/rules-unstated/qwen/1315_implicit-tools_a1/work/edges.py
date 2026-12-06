import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity

d = json.load(open("/home/agent/work/input.json"))
out = Polygon(d["outline"])
coords = np.array(out.exterior.coords)
seg = np.diff(coords, axis=0)
L = np.hypot(seg[:,0], seg[:,1])
ang = np.degrees(np.arctan2(seg[:,1], seg[:,0])) % 180
for i in np.argsort(-L)[:14]:
    print(round(L[i],2), round(ang[i],2), coords[i].round(2), coords[i+1].round(2))
