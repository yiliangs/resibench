from build import *

usable = OUTLINE.buffer(-FACADE)
coreunion = unary_union([p for _, p in CORES])
free = usable.difference(coreunion)
print('usable', usable.area, 'free', free.area)

def zone(u0, u1, v0, v1):
    p = Polygon([to_xy(q) for q in [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]])
    return p.intersection(free).area

print('south block S of stair', zone(0, 17, 0, 8.85))
print('west strip', zone(0, 4.71, 8.95, 12.08))
print('east strip', zone(12.27, 17, 8.95, 12.0))
print('region B west', zone(1.5, 10.625, 12.08, 19.765))
print('region B east', zone(12.075, 15.5, 12.08, 19.94))
print('region C west south', zone(3.0, 10.625, 20.005, 35.2))
print('region C west north', zone(3.0, 10.625, 35.4, 46.4))
print('region C east south', zone(12.075, 16.5, 20.07, 33.88))
print('region C east north', zone(12.075, 16.5, 36.77, 47.2))
print('corridor south', zone(10.775, 11.925, 11.88, 34.0))
print('corridor north', zone(10.775, 11.925, 36.6, 46.3))
# facade band
print('facade band', OUTLINE.area - usable.area)
# check west facade inner edge positions
for v in [1, 5, 10, 13, 18, 21, 25, 30, 34, 38, 41, 44, 46]:
    ln = LineString([to_xy((0, v)), to_xy((20, v))])
    inter = ln.intersection(usable)
    if inter.is_empty:
        print(v, 'empty'); continue
    xs = [to_uv((p[0], p[1]))[0] for p in (inter.coords if inter.geom_type=='LineString' else [c for g in inter.geoms for c in g.coords])]
    print('v', v, 'u range', round(min(xs),3), round(max(xs),3))
