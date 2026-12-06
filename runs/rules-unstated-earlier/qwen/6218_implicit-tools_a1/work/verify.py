from build_full import full
from check import build, label_faces, door_sides
from shapely.geometry import Point
from frame import cores_f

def face_of(faces, pt):
    for i,f in enumerate(faces):
        if f.covers(Point(pt)):
            return i
    return None

def main():
    W,L,D = full()
    comps,faces,solid = build(W)
    labelled = label_faces(faces, L)
    # face -> unit set
    face_unit = {}
    for lab,f in labelled:
        if f is None:
            print('UNMATCHED', lab); continue
        i = faces.index(f)
        face_unit.setdefault(i, set()).add(lab.get('unit','public'))
    corridor_faces = [i for i,us in face_unit.items() if 'public' in us]
    print('corridor faces', corridor_faces, [round(faces[i].area,2) for i in corridor_faces])
    # adjacency via doors
    adj = {i:set() for i in range(len(faces))}
    for dr in D:
        s = door_sides(W, dr, solid)
        if s is None:
            print('DOOR not on wall', dr); continue
        i = face_of(faces, s[0]); j = face_of(faces, s[1])
        if i is None or j is None:
            # one side may be a core
            ci = any(c.covers(s[0]) for c in cores_f) if i is None else False
            cj = any(c.covers(s[1]) for c in cores_f) if j is None else False
            print('door side missing', dr, 'i',i,'j',j,'core',ci,cj)
            continue
        adj[i].add(j); adj[j].add(i)
    # BFS from corridor
    seen=set(corridor_faces); stack=list(corridor_faces)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); stack.append(y)
    # check each unit's faces reachable
    for u in range(6):
        uf = [i for i,us in face_unit.items() if u in us]
        unreached = [i for i in uf if i not in seen]
        print(f'unit {u}: faces {len(uf)} unreached {[(i,round(faces[i].area,2)) for i in unreached]}')
    # stairs reachable: check the two stair doors connect corridor to stair core
    for dr in D:
        if dr['kind']=='room' and (abs(dr['at'][0]-10.395)<0.01 or abs(dr['at'][0]-34.095)<0.01):
            s=door_sides(W,dr,solid)
            i=face_of(faces,s[0]); j=face_of(faces,s[1])
            print('stair door',dr['at'],'faces',i,j,'corridor?',i in corridor_faces or j in corridor_faces)

if __name__=='__main__':
    main()
