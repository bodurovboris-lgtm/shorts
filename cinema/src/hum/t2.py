from groom import *
import sys
def build(sp,lv=3):
    V=base()['V'].copy();V=macro(V,**sp['macro']);V=detail(V,sp.get('detail',{}));V=asym(V,sp['seed'],sp.get('asym',.25));B=body(V,lv);B['A'][:,8]=jaw(B['rest'])*sp.get('male',0);h=sp.get('hair') or {};B['A'][:,9]=scalp(B['rest'],h.get('front',8.02),h.get('temple',0),sp['seed'],h.get('soft',.07),h.get('nape',6.55),h.get('side',7.02))*(1-B['A'][:,6])*(B['rest'][:,1]>6.3)
    return V,B
def load(sp,V,B):
    T=tris(B['F']).astype(np.int32);L.mesh(0,P(C(B['V'])),P(C(B['N'])),P(C(B['A'])),len(B['V']),P(C(T,np.int32)),P(np.zeros(len(T),np.uint8)),len(T));W=[];N=[];A=[];F=[];n=0
    for j,s in enumerate('lr'):
        c,r=eye(V,s);g=np.array(sp.get('gaze',(0,0)));w,nn,a,f=eyemesh(c,r,np.array([g[0]-(.03 if s=='l' else -.03),g[1],1.]),j+sp['seed']);W.append(w);N.append(nn);A.append(a);F.append(tris(f)+n);n+=len(w)
    W,N,A,F=map(np.concatenate,(W,N,A,F));L.mesh(1,P(C(W)),P(C(N)),P(C(A)),len(W),P(C(F,np.int32)),P(np.full(len(F),1,np.uint8)),len(F))
    H=Strands();rg=np.random.default_rng(sp['seed']);brows(H,B,sp,rg);lashes(H,V,sp,rg);fuzz(H,B,rg);beard(H,B,sp,rg);hair(H,V,B,sp,rg);H.up()
    k=sp['skin'];q=np.zeros(64,f32);q[:3]=k['c'];q[3]=k.get('mel',.5);q[4]=k.get('red',.5);q[5]=k['age'];q[6]=k.get('oil',.5);q[7]=k.get('freck',.05);q[8]=k.get('stub',.5);q[9:12]=k['lip'];q[13]=sp['seed'];q[14]=k.get('mfp',1);q[15]=k.get('pore',1);q[16]=k.get('mole',.1);q[17:20]=k.get('hc',(.03,.02,.015));q[20]=k.get('scalp',.5);q[21]=k.get('bump',1)
    mt=np.zeros((32,16),f32);i=sp['iris'];mt[1,:12]=[*i[0],.05,.03,0,1,i[2] if len(i)>2 else .36,*i[1],.8];L.params(P(q),P(mt))
def light(kind,c):l,e=studio(kind,c);l=C(l);e=C(e);L.lights(P(l),len(l),P(e))
M1=dict(seed=3,male=1,macro=dict(gender=1,age=.58,muscle=.6,weight=.52,race=(0,0,1)),detail={'nose/nose-hump':.35,'head/head-scale-horiz':-.25,'chin/chin-width':.2},
 skin=dict(c=(.60,.37,.265),age=.35,red=.6,lip=(.47,.22,.185),stub=.55,hc=(.06,.04,.03)),iris=((.06,.10,.13),(.30,.38,.40)),brow_c=(2.4,.15),hair=dict(style='short',n=70000,c=(2.1,.12),top=.42,sides=.10,part=-.30,temple=.06))
F1=dict(seed=8,male=0,macro=dict(gender=0,age=.5,muscle=.45,weight=.45,race=(0,0,1)),detail={'mouth/mouth-upperlip-volume':.2,'nose/nose-scale-horiz':-.2},asym=.2,
 skin=dict(c=(.66,.43,.325),age=.06,red=.5,lip=(.52,.21,.185),freck=.25,pore=.7,oil=.5,mole=.08,hc=(.06,.04,.03),scalp=.3),iris=((.07,.10,.05),(.26,.28,.13)),brow_c=(1.5,.3),brow_w=.72,brow_arch=.02,brow_n=300,lash=1.2,hair=dict(style='long',n=90000,c=(1.5,.15),len=3.9,part=.12,wave=.05,front=8.06))
if __name__=='__main__':
    im=[]
    for sp in(M1,F1):
        t=time.time();V,B=build(sp);load(sp,V,B);c=(0,eye(V,'l')[0][1]-.28,1.0);light('soft',c);print('build',time.time()-t);t=time.time();o=shot((2.2,c[1]+.1,12),c,17,800,1000,int(sys.argv[1]),ap=.025,focus=10.9);print('render',time.time()-t);im.append(grade(o[0],1.5))
    cv2.imwrite('out/t2.png',np.hstack(im))
