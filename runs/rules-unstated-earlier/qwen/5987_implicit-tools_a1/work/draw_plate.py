import math
import numpy as np
from frame import OF, CF, DATA, to_frame, from_frame, OUTLINE, CORES
from render import Canvas

def draw(fname, walls=None, labels=None, doors=None, frame=True, scale=30):
    if frame:
        plate=OF; cores=CF
        def tf(p): return p
    else:
        plate=OUTLINE; cores=CORES
        def tf(p): return p
    b=plate.bounds
    cv=Canvas((b[0]-1,b[1]-1,b[2]+1,b[3]+1),scale=scale)
    cv.grid(1,(235,235,235))
    cv.grid(5,(200,200,200))
    # axis labels every 5
    gx=math.floor(b[0]/5)*5
    while gx<=b[2]+1:
        cv.text((gx,b[1]-0.6),str(int(gx)),(120,120,120),2); gx+=5
    gy=math.floor(b[1]/5)*5
    while gy<=b[3]+1:
        cv.text((b[0]-0.9,gy),str(int(gy)),(120,120,120),2); gy+=5
    cv.fill_poly(list(plate.exterior.coords),(245,245,220))
    cv.grid(1,(228,228,210))
    cv.grid(5,(205,205,185))
    cv.stroke_poly(list(plate.exterior.coords),(0,0,0),2)
    for p in cores:
        cv.fill_poly(list(p.exterior.coords),(150,150,150))
        cv.stroke_poly(list(p.exterior.coords),(0,0,0),1)
    if walls:
        for w in walls:
            path=w['path']; t=w['thickness']
            col=(0,0,0) if t>0 else (0,150,0)
            ww=max(1,t*scale)
            for i in range(len(path)-1):
                cv.line(path[i],path[i+1],col,ww)
    if labels:
        cmap={'living':(255,140,0),'kitchen':(0,160,0),'bedroom':(70,130,255),
              'bathroom':(0,190,190),'corridor':(160,160,160),'storeroom':(150,100,50),
              'dining':(200,120,200),'balcony':(120,200,120)}
        ab={'living':'L','kitchen':'K','bedroom':'B','bathroom':'W','corridor':'C',
            'storeroom':'S','dining':'D','balcony':'U'}
        for L in labels:
            c=cmap.get(L['type'],(0,0,0))
            cv.dot(L['at'],c,4)
            tag=ab.get(L['type'],'?')
            if 'unit' in L: tag+=str(L['unit'])
            cv.text((L['at'][0]+0.15,L['at'][1]+0.15),tag,(0,0,0),2)
    if doors:
        for d in doors:
            cv.dot(d['at'],(255,0,0),4)
    cv.save(fname)

if __name__=='__main__':
    draw('/home/agent/work/plate.png')
    print('ok')
