import json
from model import OUT, CORE_U, FAC, band, faces
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

W = []
def w(path, t):
    W.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})

# west arm
w([(0.0,22.42),(12.0,15.45)],0.15)
w([(1.15,21.32),(12.0,13.75)],0.15)
# west landing
w([(12.0,15.4),(12.91,15.51),(14.52,16.52),(14.84,16.39),(17.81,15.79),(19.0,15.4)],0.2)
w([(12.0,13.8),(19.0,13.8)],0.2)
# u0 core wall
w([(12.0,15.4),(12.91,15.51),(11.86,17.13),(13.43,18.18),(13.61,18.3),(14.77,19.07),(14.9,19.15),(15.9,21.26),(16.2,21.77),(16.75,22.13),(17.03,22.39)],0.2)
# u2 west / landing east
w([(19.0,12.6),(19.0,19.65)],0.2)
# u1/u3
w([(19.0,5.4),(19.0,12.6)],0.2)
# u2/u3
w([(19.0,12.6),(33.0,8.82)],0.2)
# x33 wall
w([(33.0,1.0),(33.0,16.0)],0.2)
# east landing north
w([(33.0,15.0),(36.6,15.0)],0.2)
# east landing / core E west
w([(36.84,7.04),(36.84,7.43),(37.25,9.44),(37.28,9.61),(36.91,13.75),(36.57,13.44),(36.64,13.81),(36.78,14.47),(36.6,15.0)],0.2)
# east arm
w([(33.0,6.7),(43.5,6.7)],0.15)
w([(33.0,5.3),(43.5,5.3)],0.15)
w([(43.5,5.3),(43.5,8.6)],0.2)
# u4/u5
w([(39.13,9.05),(43.5,8.6),(55.5,7.9)],0.2)
# core E walls (elevator N/E, stair NE/NW)
w([(37.25,9.44),(39.13,9.05)],0.2)
w([(38.72,7.04),(39.13,9.05)],0.2)
w([(39.04,15.12),(40.01,13.63),(40.03,13.64),(42.02,10.66)],0.2)
w([(36.91,13.75),(39.04,15.12)],0.2)

if __name__ == '__main__':
    fs = faces(W)
    fs.sort(key=lambda p: -p.area)
    for p in fs:
        c = p.centroid
        print(round(p.area,1), round(c.x,1), round(c.y,1))
    print('total free faces', round(sum(p.area for p in fs),1))
    json.dump(W, open('/home/agent/work/dev/wb.json','w'))
