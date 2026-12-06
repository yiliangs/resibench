import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None

outline = [[0.0, 8.54], [0.22, 8.76], [6.41, 14.69], [6.59, 14.87], [6.85, 15.12], [7.24, 14.71], [7.25, 14.72], [7.63, 15.08], [9.64, 17.01], [15.17, 22.32], [15.14, 22.35], [15.38, 22.58], [16.13, 21.81], [16.8, 22.45], [18.71, 20.48], [18.04, 19.82], [18.25, 19.6], [23.71, 13.93], [23.68, 13.89], [20.7, 11.0], [20.56, 10.86], [20.37, 10.68], [21.02, 10.02], [18.34, 7.42], [17.68, 8.1], [17.57, 8.0], [17.55, 8.02], [15.88, 6.39], [15.21, 5.74], [15.19, 5.72], [15.82, 5.07], [13.16, 2.49], [12.0, 3.69], [8.16, 0.0], [7.94, 0.22], [7.96, 0.24], [4.76, 3.57], [2.58, 5.85], [1.96, 5.24], [0.16, 7.12], [0.78, 7.72]]
stair = [[13.02, 12.23], [11.12, 10.38], [11.01, 10.49], [11.02, 10.49], [7.32, 14.36], [9.21, 16.17]]
shafts = [[[14.74, 10.8], [14.86, 10.67], [14.71, 10.53], [14.59, 10.66]],
          [[6.55, 10.81], [6.72, 10.98], [6.86, 10.83], [6.69, 10.67]],
          [[13.24, 15.7], [13.1, 15.85], [13.37, 16.12], [13.52, 15.97]],
          [[14.47, 11.08], [14.63, 10.91], [14.48, 10.77], [14.32, 10.94]]]

poly = Polygon(outline)
print("area", poly.area, "perimeter", poly.length)

# edge directions weighted by length, mod 90
from collections import defaultdict
edges = []
n = len(outline)
for i in range(n):
    a = np.array(outline[i]); b = np.array(outline[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    edges.append((L, ang, a, b))
tot = sum(e[0] for e in edges)
# cluster mod 90 around 44
for target in [43.9]:
    s = sum(L for L,ang,_,_ in edges if min(abs(ang-target), 90-abs(ang-target)) < 5)
    print("share near", target, s/tot)
# weighted mean direction near 44
num = sum(L*math.cos(math.radians(4*ang)) for L,ang,_,_ in edges if min(abs(ang-44),90-abs(ang-44))<5)
den = sum(L*math.sin(math.radians(4*ang)) for L,ang,_,_ in edges if min(abs(ang-44),90-abs(ang-44))<5)
theta = math.degrees(math.atan2(den,num))/4
print("main direction theta =", theta)

def rot(pts, th):
    c, s = math.cos(math.radians(-th)), math.sin(math.radians(-th))
    return [[round(x*c - y*s,3), round(x*s + y*c,3)] for x,y in pts]

print("rotated outline:")
for p in rot(outline, theta): print(p)
print("rotated stair:", rot(stair, theta))
for sh in shafts: print("shaft:", rot(sh, theta))
rp = Polygon(rot(outline, theta))
print("rot bounds", rp.bounds)
