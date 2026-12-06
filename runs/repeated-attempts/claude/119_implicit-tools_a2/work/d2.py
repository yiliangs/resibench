exec(open('/home/agent/work/base.py').read())
dw=BF.l(*RSW)[0]
WF([RSW,B(dw,10)],T,s=False,e=True)   # D/F wall
split=-5.7
eu=RF.l(*RSE)[0]
W([RSE,R(eu,split)],T)
WF([R(eu,split),R(5,split)],T,s=False,e=True)
WF([B(23.65,10),B(23.65,20)],T)
Lab(L(-4,5),'living',4); Lab(L(2,6),'living',0); Lab(B(19,15),'living',3)
Lab(L(-0.8,0),'corridor'); Lab(B(29,15),'living',1); Lab(R(4,0),'living',2); Lab(R(4,-8),'living',5)
Lab(B(35.5,13.7),'corridor')
save()
