import json
d=json.load(open("layout.json"))
outline=[[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
cores=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
S=22; H=24*S
def X(x): return x*S
def Y(y): return H-y*S
def pts(poly): return " ".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in poly)
col={0:"#e57373",1:"#64b5f6",2:"#81c784",3:"#ffb74d",4:"#ba68c8",5:"#4db6ac"}
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{40*S}" height="{H}" font-family="sans-serif">']
svg.append(f'<rect width="100%" height="100%" fill="white"/>')
svg.append(f'<polygon points="{pts(outline)}" fill="#fafafa" stroke="#333" stroke-width="{d["facade"]*S}"/>')
for c in cores: svg.append(f'<polygon points="{pts(c)}" fill="#9e9e9e" stroke="#616161" stroke-width="1"/>')
for w in d["walls"]:
    t=w["thickness"]; p=w["path"]
    if t==0:
        svg.append(f'<polyline points="{pts(p)}" fill="none" stroke="#aaa" stroke-width="1" stroke-dasharray="3,3"/>')
    else:
        svg.append(f'<polyline points="{pts(p)}" fill="none" stroke="#222" stroke-width="{t*S}" stroke-linecap="butt"/>')
for lb in d["labels"]:
    x,y=lb["at"]; u=lb.get("unit"); c=col.get(u,"#000")
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="2" fill="{c}"/>')
    tag=lb["type"][:4]+(str(u) if u is not None else "P")
    svg.append(f'<text x="{X(x)+3:.1f}" y="{Y(y)-3:.1f}" font-size="9" fill="{c}">{tag}</text>')
for dr in d["doors"]:
    x,y=dr["at"]; c="#d32f2f" if dr["kind"]=="entrance" else "#1565c0"
    svg.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="none" stroke="{c}" stroke-width="1.5"/>')
svg.append('</svg>')
open("plan.svg","w").write("\n".join(svg))
print("ok")
