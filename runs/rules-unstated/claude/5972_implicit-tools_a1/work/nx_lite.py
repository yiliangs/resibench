class Graph:
    def __init__(s): s.adj={}
    def add_nodes_from(s,ns):
        for n in ns: s.adj.setdefault(n,set())
    def add_edge(s,a,b): s.adj.setdefault(a,set()).add(b); s.adj.setdefault(b,set()).add(a)
def node_connected_component(G,n):
    seen={n};st=[n]
    while st:
        x=st.pop()
        for y in G.adj.get(x,()):
            if y not in seen: seen.add(y);st.append(y)
    return seen
