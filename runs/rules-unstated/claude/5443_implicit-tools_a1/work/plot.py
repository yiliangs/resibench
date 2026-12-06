import pickle,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.geometry import Point
pieces,labels,walls,doors=pickle.load(open('/tmp/st.pkl','rb'))
xa,xb=float(sys.argv[1]),float(sys.argv[2])
fig,ax=plt.subplots(figsize=(18,9))
cols=plt.cm.tab10.colors
for at,typ,u in labels:
    for pc in pieces:
        if pc.contains(Point(at)):
            x,y=pc.exterior.xy
            ax.fill(x,y,color=(cols[u%10] if u is not None else (0.8,0.8,0.8)),alpha=0.35)
            ax.text(at[0],at[1],f'{typ[:4]}{u if u is not None else ""}\n{pc.area:.1f}',ha='center',va='center',fontsize=8)
for pc in pieces:
    x,y=pc.exterior.xy; ax.plot(x,y,'k-',lw=0.6)
for at,w,k in doors:
    ax.plot(at[0],at[1],'o',color='r' if k=='entrance' else 'g',ms=6)
ax.set_xlim(xa,xb); ax.set_ylim(-1.5,13); ax.set_aspect('equal'); ax.grid(alpha=0.3)
plt.savefig('/tmp/p.png',dpi=70,bbox_inches='tight')
