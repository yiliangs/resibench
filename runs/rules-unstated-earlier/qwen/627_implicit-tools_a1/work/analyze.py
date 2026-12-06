import json
from shapely.geometry import Polygon, box, LineString
from shapely.ops import split

data = json.load(open('/home/agent/work/prompt.md'.replace('prompt.md','input.json'))) if False else None

outline = [[13.5, 34.19], [13.37, 26.97], [13.37, 26.61], [13.36, 26.48], [13.58, 26.47], [13.58, 26.45], [13.54, 23.88], [13.48, 20.59], [13.5, 20.59], [13.46, 17.87], [13.45, 17.83], [13.45, 17.37], [14.41, 17.36], [15.03, 17.35], [15.03, 16.94], [15.02, 16.94], [14.87, 8.1], [14.88, 8.1], [14.88, 7.66], [14.59, 7.67], [14.55, 5.39], [14.46, 0.0], [14.09, 0.01], [14.09, 0.0], [1.53, 0.22], [1.53, 0.24], [1.3, 0.24], [1.36, 3.55], [1.42, 6.71], [1.42, 7.14], [1.44, 8.25], [1.57, 15.74], [1.57, 16.17], [1.58, 16.49], [1.24, 16.49], [1.16, 16.5], [1.16, 17.02], [1.09, 17.02], [0.41, 17.04], [0.41, 17.03], [0.0, 17.04], [0.19, 27.95], [0.25, 31.14], [0.3, 34.4], [0.72, 34.4], [0.72, 34.39], [13.04, 34.18], [13.04, 34.2]]
P = Polygon(outline)
print('plate area', P.area)

stairA = Polygon([[5.12, 29.5], [7.85, 29.45], [7.74, 23.17], [5.01, 23.21]])
stairB = Polygon([[9.13, 11.18], [9.02, 4.89], [6.31, 4.94], [6.42, 11.22], [6.51, 11.22], [6.51, 11.21], [6.52, 11.21], [6.52, 11.22]])
shaft = Polygon([[1.3, 16.64], [1.3, 17.02], [1.59, 17.01], [1.58, 16.64]])
print('stairA', stairA.area, stairA.bounds)
print('stairB', stairB.area, stairB.bounds)
print('shaft', shaft.area)

# split at y=17.1 (through the jog)
top = P.intersection(box(-1, 17.1, 16, 40))
bot = P.intersection(box(-1, -1, 16, 17.1))
print('top gross', top.area, 'bot gross', bot.area)
print('top minus stair', top.area - stairA.area)
print('bot minus stair', bot.area - stairB.area - shaft.area)

fac = 0.3
inner = P.buffer(-fac, join_style=2)
top_inner = inner.intersection(box(-1, 17.1, 16, 40))
bot_inner = inner.intersection(box(-1, -1, 16, 17.1))
print('top inner', top_inner.area, 'bot inner', bot_inner.area)
print('top usable (inner - stair - wall around stair approx)', top_inner.area - stairA.buffer(0.1).area)
print('bot usable', bot_inner.area - stairB.buffer(0.1).area - shaft.buffer(0.1).area)
