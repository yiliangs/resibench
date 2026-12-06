import json, math
data = json.load(open('/home/agent/work/input.json'))
pts = data['outline']
for i,a in enumerate(pts):
    b = pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
    print(f'{i:2d} ({a[0]:6.2f},{a[1]:6.2f}) -> ({b[0]:6.2f},{b[1]:6.2f})  L={L:6.2f} ang={ang:7.2f}')
