import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/prompt.md')) if False else None
outline = [[12.73,0.26],[12.69,0.0],[10.81,0.32],[10.8,0.27],[10.59,0.3],[7.31,0.87],[5.48,1.19],[5.36,1.21],[4.55,1.35],[0.0,2.14],[0.02,2.23],[0.07,2.52],[1.41,10.26],[2.55,16.82],[2.77,16.78],[2.94,16.75],[2.94,16.74],[5.3,16.33],[13.43,14.92],[13.42,14.84],[14.81,14.6],[15.18,14.54],[15.14,14.28],[15.12,14.28],[14.77,12.22],[14.66,12.24],[14.65,12.24],[14.62,12.02],[13.95,8.17],[13.55,8.24],[11.67,8.57],[11.62,8.26],[11.6,8.19],[11.54,7.85],[11.36,6.8],[11.74,6.74],[11.75,6.74],[11.71,6.54],[12.37,6.42],[13.04,6.31],[13.08,6.57],[13.32,6.53],[13.66,6.47],[13.46,5.33],[12.95,2.34],[13.06,2.32],[12.9,1.39],[12.7,0.27]]
stair = [[6.87,7.26],[5.74,7.45],[5.75,7.46],[5.65,7.47],[6.25,10.9],[7.78,10.63],[7.59,9.64],[7.19,9.72],[6.93,8.22],[6.94,8.22],[7.3,8.17],[7.16,7.2],[6.87,7.25]]
shaft = [[6.69,3.58],[6.86,3.55],[6.49,1.41],[6.31,1.44],[6.64,3.34],[6.65,3.34]]

# main direction from long top edge
dx = 13.43-5.3; dy = 14.92-16.33
theta = math.degrees(math.atan2(dy,dx))
print("edge angle", theta)
rot = -theta  # rotate CCW by 9.84
def R(pts):
    return [(round(x,3),round(y,3)) for x,y in [(p[0]*math.cos(math.radians(rot))-p[1]*math.sin(math.radians(rot)), p[0]*math.sin(math.radians(rot))+p[1]*math.cos(math.radians(rot))) for p in pts]]

po = Polygon(outline)
print("area", po.area)
ro = R(outline)
print("rotated outline:")
for p in ro: print(p)
print("stair:", R(stair))
print("shaft:", R(shaft))
pr = Polygon(ro)
print("rot bounds", pr.bounds)
print("stair area", Polygon(R(stair)).area, "shaft area", Polygon(R(shaft)).area)
# perimeter
print("perimeter", po.length)
