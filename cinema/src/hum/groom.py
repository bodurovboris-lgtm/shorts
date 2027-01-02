from human import *
EZ=np.array([0,0,1.])
def nz(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def roots(B,mask,n,rg,F=None):
    """area-uniform roots on the skin where rng < mask(rest)"""
    F=B['F'] if F is None else F;T=tris(F);a=B['V'][T];w=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);m=mask[T].mean(1)*w;k=m>0;T=T[k];m=m[k];i=rg.choice(len(T),n,p=m/m.sum());u=rg.random(n);v=rg.random(n);f=u+v>1;u[f]=1-u[f];v[f]=1-v[f];w=np.stack([1-u-v,u,v],1)[...,None]
    g=lambda X:(X[T[i]]*w).sum(1)
    return g(B['V']),nz(g(B['N'])),g(B['rest'])
class Coll:
    def __init__(s,B,sel,ex=()):s.V=np.concatenate([B['V'][sel]]+[e[0] for e in ex]);s.N=np.concatenate([B['N'][sel]]+[e[1] for e in ex]);s.t=cKDTree(s.V)
    def push(s,P,cl):
        d,i=s.t.query(P,workers=2);h=((P-s.V[i])*s.N[i]).sum(1);k=np.maximum(cl-h,0);return P+s.N[i]*k[:,None],h,s.N[i]
def scalp(rest,fr=8.02,temple=0.,seed=0,soft=.07,nape=6.55,side=7.02):
    e=abs(rest[:,0]);z=rest[:,2]-.35;ph=np.degrees(np.arctan2(z,e));X=[-90,-35,-12,-4,3,10,17,23,29,37,49,65,90];Y=[nape,nape+.05,6.95,7.20,7.56,7.50,side+.12,side,7.50,7.76+.2*temple,7.97+.8*temple,fr+.03+.6*temple,fr]
    lim=np.interp(ph,X,Y);r=np.random.default_rng(seed);f=r.normal(size=(6,3))*9;n=sum(np.sin(rest@q+k) for k,q in enumerate(f))/6
    return sst(-soft,soft,rest[:,1]-lim+.026*n)
def grow(P0,N0,K,length,field,coll,clear,rg,lift=.6,jit=.05,stiff=.55,fix=None):
    n=len(P0);P=np.zeros((n,K,3));P[:,0]=P0-N0*.004;D=nz(N0*lift+field(P0,N0,0)*(1-lift));st=(length/(K-1))[:,None];cl=np.broadcast_to(clear,(n,))
    for k in range(1,K):
        q=P[:,k-1]+D*st;t=k/(K-1);q,h,nn=coll.push(q,cl*min(1,t*4)+.0015);q=fix(q,t) if fix else q;P[:,k]=q;D=nz(q-P[:,k-1]);f=field(q,nn,t);D=nz(D*stiff+f*(1-stiff)+rg.normal(size=(n,3))*jit)
    return P
def clump(P,rg,ng,amt,pw=1.5,spread=.25):
    G=P[rg.choice(len(P),ng,replace=False)];i=cKDTree(G[:,0]).query(P[:,0],workers=2)[1];t=np.linspace(0,1,P.shape[1])**pw*amt*rg.uniform(.35,1.,(len(P),1));off=P[:,:1]-G[i][:,:1];tgt=G[i]+off*spread;return P*(1-t[...,None])+tgt*t[...,None]
def curl(P,rg,amp,freq,ramp=.25,coh=None):
    """helical offset, phase shared within clumps through a low-frequency function of the root"""
    n,K=P.shape[:2];s=np.r_['1,2,0',np.zeros((n,1)),np.cumsum(np.linalg.norm(np.diff(P,axis=1),axis=2),1)];T=nz(np.gradient(P,axis=1));a=nz(np.cross(T,np.array([.3,.9,.2])));b=np.cross(T,a);ph=(coh if coh is not None else rg.random(n)*6.28)[:,None]+s*freq*6.283;e=np.minimum(1,s/ramp);return P+(a*np.cos(ph)[...,None]+b*np.sin(ph)[...,None])*(np.broadcast_to(amp,(n,))[:,None]*e)[...,None]
def taper(n,K,r,tip=.35):return r*np.interp(np.linspace(0,1,K),[0,.1,.7,1],[.8,1,.9,tip])*np.ones((n,1))
def cols(n,c,rg,var=.18,grey=0.,bm=.26,bn=.3):
    eu,ph=c;S=np.zeros((n,5));k=np.exp(rg.normal(0,var,n))[:,None];S[:,:3]=melanin(eu,ph)[None]*k;g=rg.random(n)<grey;S[g,:3]=np.array([.10,.108,.122])*rg.uniform(.5,2.6,(g.sum(),1));S[:,3]=bm;S[:,4]=bn;return S
# ---------- face hair
def brows(H,B,sp,rg):
    r=B['rest'];n=sp.get('brow_n',420);m0=r[:,2]>.6
    for s in(1,-1):
        bx=np.array([.085,.20,.33,.46,.575]);by=np.array([7.425,7.450,7.475,7.468,7.412])+np.array([0,0,.7,1,.3])*sp.get('brow_arch',0.)+sp.get('brow_y',0);hw=np.array([.044,.049,.044,.033,.020])*sp.get('brow_w',1.)
        x=s*r[:,0];c=np.interp(x,bx,by);w=np.interp(x,bx,hw);m=(x>.085)&(x<.585)&m0;k=np.where(m,np.exp(-(abs(r[:,1]-c)/np.maximum(w,1e-3))**3.2),0)*(1-.60*sst(.18,.09,x))*(1-.72*sst(.43,.575,x))
        P0,N0,R=roots(B,k,n,rg);x=s*R[:,0];u=np.clip((x-.09)/.5,0,1);v=(R[:,1]-np.interp(x,bx,by))/np.interp(x,bx,hw)
        d=np.stack([s*(.35+.75*u),.85-1.05*u-.45*np.clip(v,-1,1)*sst(.1,.5,u),np.zeros(n)],1)+rg.normal(0,.13,(n,3));d=nz(d);d=d-N0*(d*N0).sum(1)[:,None];d=nz(nz(d)+N0*.38)
        l=(.055+.045*np.sin(np.pi*np.clip(u*.85+.1,0,1)))*rg.uniform(.35,1.15,n)*sp.get('brow_l',1.);K=6;t=np.linspace(0,1,K)[None,:,None];P=P0[:,None]-N0[:,None]*.002+d[:,None]*l[:,None,None]*t-N0[:,None]*(l[:,None,None]*.34*t**2)+np.array([s*.3,-.25,0])*(l[:,None,None]*t**2*.5)
        H.add(P,taper(n,K,.00050*sp.get('brow_r',1.),.25),cols(n,sp['brow_c'],rg,.15,sp.get('grey',0)*.6))
def lashes(H,V,sp,rg):
    b=base();names=list(b['names'])
    for s,sg in(('l',1),('r',-1)):
        c,r=eye(V,s)
        for k,(num,ln) in {2:(95,.088),1:(60,.046)}.items():
            i=np.unique(b['F'][b['G']==names.index(f'helper-{s}-eyelashes-{k}')]);Q=V[i];bd=np.linalg.norm(b['V'][i]-eye(b['V'],s)[0],axis=1)/eye(b['V'],s)[1];Q=Q[bd<1.16];Q=Q[np.argsort(Q[:,0]*sg)];x=np.linspace(0,1,len(Q));t=np.clip(rg.random(num)*.94+.04,0,1);P0=np.stack([np.interp(t,x,Q[:,j]) for j in range(3)],1)+rg.normal(0,.0016,(num,3));up=1 if k==2 else -1;P0=P0+np.array([0,-.013*up if k==2 else .007,-.004])
            l=ln*(.55+.5*np.sin(np.pi*np.clip(t*.8+.14,0,1)))*rg.uniform(.7,1.1,num)*sp.get('lash',1.);cl_=np.round(t*22)/22;f=(cl_-.42)*1.5+rg.normal(0,.10,num);d=nz(np.stack([sg*f,np.full(num,-.10*up)+rg.normal(0,.07,num),np.full(num,1.)],1));K=7;u=np.linspace(0,1,K)[None,:,None];P=P0[:,None]+d[:,None]*(l[:,None,None]*u)+np.array([0,up*(.62 if k==2 else .45),-.12])*(l[:,None,None]*u**2)
            H.add(P,taper(num,K,(.00062 if k==2 else .00042)*sp.get('lash_r',1.),.2),cols(num,sp.get('lash_c',(4.,0)),rg,.1))
def fuzz(H,B,rg,n=9000):
    r=B['rest'];m=(r[:,2]>.2)*sst(6.05,6.25,r[:,1])*(1-B['A'][:,3])*(1-B['A'][:,4])*(1-B['A'][:,7])*(r[:,1]<8.1);P0,N0,R=roots(B,m,n,rg);d=nz(np.stack([np.sign(R[:,0])*.35,np.full(n,-.8),np.zeros(n)],1)+rg.normal(0,.25,(n,3)));d=nz(d-N0*(d*N0).sum(1)[:,None]+N0*.45);l=rg.uniform(.012,.03,n);t=np.linspace(0,1,4)[None,:,None];H.add(P0[:,None]+d[:,None]*l[:,None,None]*t,taper(n,4,.00011,.3),cols(n,(.15,.05),rg))
def beard(H,B,sp,rg):
    k=sp.get('beard')
    if not k:return
    n=k['n'];m=B['A'][:,8]*(B['A'][:,3]<.15);r=B['rest']
    if k.get('only')=='mustache':m=m*np.exp(-((r[:,1]-6.765)/.07)**4)*(abs(r[:,0])<.40)
    m=m**1.5;P0,N0,R=roots(B,m,n,rg);mu=np.exp(-((R[:,1]-6.77)/.075)**2)*(abs(R[:,0])<.42);d=np.stack([np.sign(R[:,0])*(.25+1.0*mu),-.95+.35*mu,.10+0*mu],1)+rg.normal(0,.22,(n,3));d=nz(d);d=nz(d-N0*(d*N0).sum(1)[:,None]);l=k['len']*rg.uniform(.45,1.1,n)*(1+.5*k.get('chin',0)*np.exp(-((R[:,1]-6.3)/.2)**2)*(R[:,2]>1));K=7;c=Coll(B,(r[:,1]>5.6)&(r[:,2]>-.2));P=grow(P0,N0,K,l,lambda p,nn,t:nz(d+nn*.25),c,np.minimum(l*.3,.05)*rg.random(n),rg,.5,.10,.6)
    if k['len']>.12:P=clump(P,rg,n//22,.45);P=curl(P,rg,k['len']*.07,3.5,.1)
    g=k.get('grey',sp.get('grey',0));H.add(P,taper(n,K,k.get('r',.00055),.45),cols(n,k['c'],rg,.25,g,.3))
# ---------- scalp styles
def hair(H,V,B,sp,rg):
    h=sp.get('hair')
    if not h:return
    off=(eye(V,'l')[0]+eye(V,'r')[0]-eye(base()['V'],'l')[0]-eye(base()['V'],'r')[0])/2
    r=B['rest'];hd=np.where(r[:,1]>(4.2 if h['style'] in('long','bob') else 6.0))[0];hd=hd[~B['cov'][hd]] if 'cov' in B else hd;coll=Coll(B,hd,B.get('worn',()) if h['style'] in('long','bob') else ());m=scalp(r,h.get('front',8.02),h.get('temple',0),sp['seed'],h.get('soft',.07),h.get('nape',6.55),h.get('side',7.02))*(1-B['A'][:,6]);m=np.where(r[:,1]>6.3,m,0)
    if h.get('bald'):bd=sst(.35,.95,np.linalg.norm((r-np.array([0,8.35,.25]))*np.array([1,1.,.8]),axis=1)/h['bald']);m=m*(.03+.97*bd)
    n=h['n'];m=m*(1+2.2*np.exp(-((r[:,0]-h.get('part',9))/.07)**2)) if h['style'] in('long','bob') else m;P0,N0,R=roots(B,m**.8,n,rg);ed=np.clip(cKDTree(B['rest'][hd]).query(R,workers=2)[1],0,len(hd)-1);ed=m[hd][ed];S=cols(n,h['c'],rg,h.get('var',.2),sp.get('grey',0),h.get('bm',.25),h.get('bn',.3));top=sst(7.55,8.15,R[:,1]-.25*np.clip(R[:,2]-.9,0,1)*0);c0=np.array([0,7.6,.35]);st=h['style'];sg=np.sign(R[:,0]);rad=h.get('r',.00048);lf=.03
    f=rg.normal(size=(5,3))*2.6;lownoise=lambda p,k:sum(np.sin(p@q*1.+k*2.1+j) for j,q in enumerate(f))/3.
    if st=='short':
        part=h.get('part',-.28);side=np.where(R[:,0]>part,1.,-1.);tp=sst(7.72,8.25,R[:,1]);L0=h['top']*tp+h['sides']*(1-tp);L0=L0*(1+.25*sst(.6,1.3,R[:,2])*top)*rg.uniform(.72,1.05,n)*(.30+.70*ed);swp=h.get('sweep',1.);bk=h.get('back',.35)
        def fld(p,nn,t):
            d=np.stack([side*swp*top+.12*sg*(1-top),.35*top*(1-1.6*t)-.9*(1-top),-bk*top-.45*(1-top)*(R[:,2]<1.)+.0*top],1);d=nz(d)+.28*np.stack([lownoise(p,0),lownoise(p,1),lownoise(p,2)],1)*h.get('messy',.5);d=d-nn*(d*nn).sum(1)[:,None]*.85;return nz(d)
        K=14;cl=(.02+h.get('vol',.09)*top*rg.random(n)**.7+.02*(1-top)*rg.random(n));P=grow(P0,N0,K,L0,fld,coll,cl,rg,(.10+(h.get('lift',.45)-.10)*tp)[:,None],.045,.66);P=clump(P,rg,h.get('clumps',n//45),h.get('clump',.6),1.3,.35)
        if h.get('wave'):P=curl(P,rg,h['wave']*(.3+.7*top),h.get('freq',1.5),.25,lownoise(R,5)*3+rg.normal(0,.35,n))
    elif st=='crop':
        cw=np.array([.06,8.30,-.30]);tp=sst(7.78,8.42,R[:,1]+.10*sst(.6,1.1,R[:,2]))*(.25+.75*sst(.74,.46,abs(R[:,0])));L0=(h['top']*tp+h['sides']*(1-tp))*(1+h.get('fringe',.25)*sst(.7,1.25,R[:,2])*tp)*rg.uniform(.55,1.05,n)*(.35+.65*ed)*(1+.12*lownoise(R*2.4,7));qf=h.get('quiff',.3);sw=h.get('sweep',.25);ms=h.get('messy',.5)
        def fld(p,nn,t):
            q=p-off;d=nz(q-cw);d=nz(d-nn*(d*nn).sum(1)[:,None]);f=(sst(.55,1.2,q[:,2])*tp)[:,None];d=d*(1-.8*f*(qf>0))+np.array([sw,1.1-1.9*t,-.10])*f*qf*2+np.array([sw*.8,0,0])*tp[:,None]+ms*.42*np.stack([lownoise(R*1.6,0),lownoise(R*1.6,1),lownoise(R*1.6,2)],1)*tp[:,None]+np.array([0,-.5,-.25])*(1-tp)[:,None];return nz(d-nn*(d*nn).sum(1)[:,None]*.8)
        K=12;cl=.012+h.get('vol',.10)*tp*rg.random(n)**.6+.014*(1-tp)*rg.random(n);P=grow(P0,N0,K,L0,fld,coll,cl,rg,(.14+h.get('lift',.45)*tp)[:,None],.05,.60);P=P*(1-tp[:,None,None])+clump(P,rg,h.get('clumps',n//38),h.get('clump',.7)*.9,1.2,.30)*tp[:,None,None]
        if h.get('wave'):P=curl(P,rg,h['wave']*(.2+.8*tp),h.get('freq',2.),.15,lownoise(R,5)*3+rg.normal(0,.35,n))
    elif st=='buzz':
        L0=h['top']*rg.uniform(.7,1.1,n);P=grow(P0,N0,5,L0,lambda p,nn,t:nz(nn*.8+np.array([0,-.3,.25])),coll,np.full(n,.004),rg,.8,.1,.7);K=5
    elif st=='afro':
        L0=h['top']*(.78+.22*top)*rg.uniform(.72,1.05,n);K=26;dv=nz(P0-off-np.array([0,7.55,.35]));P=grow(P0,N0,K,L0,lambda p,nn,t:dv,coll,np.full(n,.01),rg,.8,.05,.5);G=rg.choice(n,n//60,replace=False);i=cKDTree(P[G,0]).query(P[:,0])[1];P=clump(P,rg,n//60,.7,.9,.5);P=curl(P,rg,h.get('wave',.035)*rg.uniform(.6,1.3,n),h.get('freq',5.5),.08,(i*2.39996)%6.283+rg.normal(0,.5,n))
    elif st in('long','bob'):
        part=h.get('part',0.)+.03*np.sin(R[:,2]*9);side=np.where(R[:,0]+rg.normal(0,.03,n)>part,1.,-1.);K=44 if st=='long' else 30;L0=h['len']*rg.uniform(.74,1.03,n)*(1+.07*lownoise(R*2.,7));L0=np.where(R[:,1]<7.3,L0*.84,L0);fw=h.get('face',.74);back=h.get('tuck',0.);cl=.02+h.get('vol',.05)*rg.random(n)**.8*(.5+.5*top)
        def fld(p,nn,t):
            q=p-off;hi=sst(7.5,8.25,q[:,1]);fr=sst(.45,1.1,q[:,2]);d=np.stack([side*(1.1*hi-.30*sst(7.8,7.0,q[:,1])*(abs(q[:,0])>.60)*sst(5.2,5.9,q[:,1])+.9*fr*(abs(q[:,0])<fw)*sst(8.25,7.8,q[:,1])),-.35*hi-1.15*(1-hi),-.18*hi-1.15*fr*(1-.55*hi)-back*(1-hi)*(q[:,1]>6.4)],1)+.10*np.stack([lownoise(q*.6,0),0*hi,lownoise(q*.6,1)],1);return nz(d-nn*(d*nn).sum(1)[:,None]*(.9*hi+.1)[:,None])
        rf=rg.random(n)
        def fix(p,t):
            q=p-off;lim=(fw+.10*rf+.045*lownoise(R*2.2,11))*sst(8.15,7.55,q[:,1])*sst(.35,.8,q[:,2])*sst(4.6,5.6,q[:,1]);k=np.abs(q[:,0])<lim;p=p.copy();p[k,0]+=((side*lim-q[:,0])*.55)[k];zl=1.02-.25*rf;k2=(q[:,2]>zl)&(q[:,1]<7.8)&(q[:,1]>5.9);p[k2,2]-=((q[:,2]-zl)*.5)[k2];return p
        P=grow(P0,N0,K,L0,fld,coll,cl,rg,(h.get('lift',.06)+.22*np.exp(-((R[:,0]-part)/.12)**2))[:,None],.018,.52,fix);P=clump(P,rg,h.get('clumps',n//70),h.get('clump',.55),1.2,.55)
        if h.get('wave'):P=curl(P,rg,h['wave']*rg.uniform(.6,1.2,n),h.get('freq',.55),1.4,lownoise(R,5)*2.2+rg.normal(0,.3,n))
        P=clump(P,rg,n//14,.35,1.,.35)
    elif st=='bun':
        bc=off+np.array(h.get('bun',[0,7.95,-.95]));K=26;dist=np.linalg.norm(P0-bc,axis=1);L0=dist*1.18*rg.uniform(.97,1.03,n)
        def fld(p,nn,t):d=nz(bc-p);d=nz(d-nn*(d*nn).sum(1)[:,None]*.95);return d
        P=grow(P0,N0,K,L0,fld,coll,.012+.05*rg.random(n)*(.5+.5*top),rg,.12,.012,.55);P=clump(P,rg,n//60,.35,1.,.6)
        nb=n//3;a=rg.random(nb)*6.283;q=rg.random(nb)*6.283;sp_=rg.uniform(1.6,2.6,nb);t=np.linspace(0,1,40)[None];R0=h.get('bunr',.30);rr=R0*.62*np.sqrt(rg.uniform(.55,1,nb))[:,None];th=a[:,None]+t*sp_[:,None]*1.5;psi=q[:,None]+t*3.4+.3*np.sin(th*2);ax=nz(bc-np.array([0,7.6,.2]));u=nz(np.cross(ax,[1,0,0]));v=np.cross(ax,u);Rr=R0*.55+rr*np.cos(psi);Q=bc+u*(Rr*np.cos(th))[...,None]+v*(Rr*np.sin(th))[...,None]+ax*(rr*np.sin(psi)*.95+.02)[...,None];H.add(Q,taper(nb,40,rad,.8),S[:nb])
    H.add(P,taper(n,P.shape[1],rad,h.get('tip',.45))*(.6+.4*ed[:,None]),S)
    if st!='afro' and st!='buzz':     # baby hairs soften the hairline
        mb=np.where((m>.03)&(m<.75)&(r[:,2]>-.1),1.,0.)*(1-B['A'][:,6])*(r[:,1]>6.9);nb_=h.get('baby',2600);Pb,Nb_,Rb=roots(B,mb,nb_,rg);q=Pb-off-np.array([0,7.9,.2]);d=nz(q*[1,.2,1]);d=nz(np.stack([np.sign(Rb[:,0])*.5,np.full(nb_,.25),np.full(nb_,-.55 if st in('long','bob','bun') else .35)],1)+rg.normal(0,.35,(nb_,3)));d=d-Nb_*(d*Nb_).sum(1)[:,None];l=rg.uniform(.05,.20,nb_)*h.get('babyl',1.);Q=grow(Pb,Nb_,7,l,lambda p,nn,t:nz(d+nn*.12+np.array([0,-.35,0])*t),coll,np.full(nb_,.004),rg,.25,.07,.6);H.add(Q,taper(nb_,7,.00026,.3),cols(nb_,h['c'],rg,.25,sp.get('grey',0),.3))
    fl=h.get('fly',.02)
    if fl and st!='buzz':
        k=rg.choice(n,int(n*fl));Q=P[k].copy();t=np.linspace(0,1,Q.shape[1])[None,:,None];nn=nz(Q-off-np.array([0,7.3,.2]));am=rg.uniform(.02,.16,len(k))[:,None,None]*h.get('flyamp',1.);Q+=nn*am*t+np.cumsum(rg.normal(0,.006,Q.shape),1);H.add(Q,taper(len(k),Q.shape[1],rad*.75,.4),S[k])
