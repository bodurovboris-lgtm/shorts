from human import *
t=time.time();V=base()['V'].copy();V=macro(V,1,.55,.55,.5);V=asym(V,3,.25);B=body(V,3);B['A'][:,8]=jaw(B['rest']);print('body',time.time()-t,len(B['V']))
T=tris(B['F']).astype(np.int32);L.mesh(0,P(C(B['V'])),P(C(B['N'])),P(C(B['A'])),len(B['V']),P(C(T,np.int32)),P(np.zeros(len(T),np.uint8)),len(T));print('bvh',time.time()-t)
W=[];N=[];A=[];F=[];n=0
for s in'lr':
    c,r=eye(V,s);print(c,r);w,nn,a,f=eyemesh(c,r,np.array([0,0,1.]),0);W.append(w);N.append(nn);A.append(a);F.append(tris(f)+n);n+=len(w)
W,N,A,F=map(np.concatenate,(W,N,A,F));L.mesh(1,P(C(W)),P(C(N)),P(C(A)),len(W),P(C(F,np.int32)),P(np.full(len(F),1,np.uint8)),len(F))
Strands().up()
sp=np.zeros(64,f32);sp[:22]=[.60,.37,.265,.5,.6,.25,.6,.1,.5,.50,.22,.19,0,3,1,1,.12,.03,.02,.015,0,1];mt=np.zeros((32,16),f32);mt[1,:12]=[.10,.055,.025,.05,.03,0,1,.34,.25,.17,.08,1];L.params(P(sp),P(mt))
c=(0,(eye(V,'l')[0][1])-.25,1.0);l,e=studio('soft',c);l=C(l);e=C(e);L.lights(P(l),len(l),P(e))
t=time.time();o=shot((1.6,c[1]+.1,12),c,17,800,1000,24);print('render',time.time()-t);cv2.imwrite('out/t1.png',grade(o[0]))
