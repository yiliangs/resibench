from layout_south import *
b = Builder(); build_south(b)
n = mirror(b)
for w in n.walls: b.walls.append(w)
for l in n.labels: b.labels.append(l)
for d in n.doors: b.doors.append(d)
asg,net,unused = report(b)
print('--- faces ---')
for f,lab in sorted(asg, key=lambda fl:-fl[0].area):
    c=f.centroid
    print(round(f.area,2), lab, (round(c.x,2),round(c.y,2)))
