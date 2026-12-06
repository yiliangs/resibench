import json, sys
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import geom

def load(path):
    return json.loads(open(path).read())

def analyze(layout, verbose=True):
    facade=layout['facade']; walls=layout['walls']; labels=layout['labels']; doors=layout['doors']
    sp=geom.spaces(walls,facade)
    # assign labels to spaces
    assigned={}
    problems=[]
    for l in labels:
        pt=Point(l['at'])
        found=None
        for i,p in enumerate(sp):
            if p.contains(pt):
                found=i;break
        if found is None:
            problems.append(f"label {l} not in any space (in wall/band?)")
        else:
            if found in assigned:
                problems.append(f"space {found} has multiple labels: {assigned[found]} and {l}")
            assigned[found]=l
    # per unit areas
    unit_area={}; unit_rooms={}
    unlabeled=[]
    for i,p in enumerate(sp):
        if i in assigned:
            l=assigned[i]; u=l.get('unit'); t=l['type']
            if u is not None:
                unit_area[u]=unit_area.get(u,0)+p.area
                unit_rooms.setdefault(u,[]).append((t,round(p.area,2)))
            elif t=='corridor':
                unit_area['corridor']=unit_area.get('corridor',0)+p.area
        else:
            unlabeled.append((i,round(p.area,2),tuple(round(v,2) for v in p.bounds)))
    # core contact check for unit spaces
    contacts=[]
    for i,p in enumerate(sp):
        if i in assigned and assigned[i].get('unit') is not None:
            for ci,c in enumerate(geom.cores):
                if p.buffer(0.03).intersects(c):
                    contacts.append((assigned[i]['type'],assigned[i]['unit'],ci,geom.INPUT['cores'][ci]['type']))
    if verbose:
        print('=== unit net areas ===')
        for u in sorted(unit_area, key=str):
            tgt={0:72,1:87,2:87,3:99}.get(u,'')
            print(f'unit {u}: net={unit_area[u]:.2f} target={tgt} rooms={unit_rooms.get(u)}')
        print('corridor area', round(unit_area.get('corridor',0),2))
        print('=== unlabeled spaces ===')
        for x in unlabeled: print('  ',x)
        print('=== problems ===')
        for p in problems: print('  ',p)
        print('=== unit-core contacts (need demising wall) ===')
        for c in contacts: print('  ',c)
    return unit_area,unit_rooms,problems,contacts,unlabeled

if __name__=='__main__':
    analyze(load(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
