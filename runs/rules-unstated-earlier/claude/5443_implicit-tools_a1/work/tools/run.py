import sys
sys.path.insert(0,'/home/agent/work/tools')
exec(open('/home/agent/work/tools/sim.py').read())
exec(open('/home/agent/work/tools/lay.py').read())
polys,sp,ua=analyze(walls,labels,doors)
tgt={0:32,1:66,2:55,3:51,4:51,5:55,6:32,7:49,8:66}
for u in sorted(ua): print(u, round(ua[u],1), tgt[u], f'{100*(ua[u]-tgt[u])/tgt[u]:+.1f}%')
P_,C,_,_,_=build(walls,labels,doors)
print(check_doors(walls,labels,doors,polys,sp,C))
