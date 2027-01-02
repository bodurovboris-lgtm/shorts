from cloth import *
ry=lambda r:r[:,1]
def neckf(r,d=0.):
    q=np.hypot(r[:,0]/(.78+d),(r[:,2]-.10)/(.72+d))-1;return np.minimum(np.maximum(.6*q,5.80-.42*sst(.1,.8,r[:,2])-d-ry(r)),6.02-ry(r))
def top(V1,sl=1.94,neck=0.,hem=-.1,ease=1.06,**k):
    f=lambda r:np.minimum(np.minimum(neckf(r,neck)*1.,ry(r)-hem),(sl-armt(r))*.8);tu=k.pop('tuck',False);return garment(V1,f,ease,pin=lambda r:((neckf(r,neck)<.17)&(ry(r)>4.9))|(tu&(ry(r)<1.10)&(armt(r)<.02)),**k)
def buttonshirt(V1,sp):
    tk=sp.get('tuck');G=top(V1,1.95,-.06,.35 if tk else .12,sp.get('ease',1.10),off=.045,steps=70,seed=sp['seed'],over=0. if tk else .07,tuck=bool(tk),cut=.93 if tk else None);r=G['rest'];fr=(r[:,2]>.3);a_=armt(r);X_=G['X'];q_=np.argmin(np.linalg.norm(r-np.array([.82,4.02,1.35]),axis=1));cx,cy=X_[q_,0],X_[q_,1];pk=box2d(X_[:,0]-cx,X_[:,1]-cy+.10*np.maximum(0,.18-abs(X_[:,0]-cx))*(X_[:,1]<cy)*-2.,-.33,.33,-.38,.36);ins=(abs(X_[:,0]-cx)<.33)&(abs(X_[:,1]-cy)<.37)&fr&(a_<.02);po=np.where(ins&bool(sp.get('pocket')),1.,0.);pk=np.where(fr&(a_<.02)&bool(sp.get('pocket')),pk,9.);plk=np.where(fr&(r[:,1]<5.6),abs(abs(X_[:,0])-.135),9.);G['extra']=.008*(sst(.14,.13,abs(X_[:,0]))*fr)+.009*po+.010*sst(1.695,1.705,a_);Y=[shell(G,lambda r,d:0*d,.10,seam=lambda r:np.minimum(np.minimum(topseams(r,1.70),pk),plk))];X=G['X'];N=G['N']
    bd=G['bd'];i=np.unique(bd);i=i[(r[i,1]>5.2)&(abs(r[i,0])<1.)];c=X[i].mean(0);a=np.arctan2(X[i,0]-c[0],X[i,2]-c[2]);o=np.argsort(a);i=i[o];a=a[o];P0=X[i];m=260;ph=np.linspace(-np.pi+1e-3,np.pi-1e-3,m)
    # start at the front: shift so that the opening is at angle 0
    P0=c+(P0-c)*np.array([.97,1,.97]);ph=np.linspace(.035,2*np.pi-.035,m);Q=np.stack([np.interp(ph,a%(2*np.pi),P0[:,j],period=2*np.pi) for j in range(3)],1);
    for _ in range(25):Q[1:-1]=.25*Q[:-2]+.5*Q[1:-1]+.25*Q[2:]
    ou=Q-c;ou[:,1]=0;ou=nz(ou);front=np.minimum(ph,2*np.pi-ph);s=np.exp(-(front/.34)**2);prof=[(0,0),(.006,.08),(-.004,.16),(-.012,.225),(-.004,.262),(.018,.275),(.042,.262),(.058,.215),(.072,.135),(.092,.02),(.114,-.085)];K=[];
    for j,(x,y) in enumerate(prof):
        ex=max(0,(.215-y)/.245) if j>6 else 0;y_=y-ex*.17*np.exp(-(front/.50)**2)+0*ph;Qj=c+(Q-c)*(1-np.array([.155,0,.135])*(min(1,max(y,0)/.20) if j<5 else 1));K.append(Qj+ou*(x+.012+ex*.06)+np.array([0,1,0])*(y_*1.-.05)[:,None]+np.stack([np.sign(np.sin(ph))*ex*s*.05,0*ph,0*ph],1))
    K=np.stack(K,0);k=len(prof);tg_=cKDTree(X)
    for _ in range(6):
        q_=K[5:].reshape(-1,3);d_,i_=tg_.query(q_);h_=((q_-X[i_])*N[i_]).sum(1);q_=q_+N[i_]*np.clip(.034-h_,0,.25)[:,None]*(d_<.35)[:,None];q_=q_.reshape(K[5:].shape);q_[:,1:-1]=.25*q_[:,:-2]+.5*q_[:,1:-1]+.25*q_[:,2:];K[5:]=q_
    V=K.reshape(-1,3);I=np.arange(k*m).reshape(k,m);f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);at=np.c_[np.tile(ph,k)*.9,np.repeat(np.arange(k)*.1,m)]
    for _ in range(2):f,mm,_p=cc(f,len(V));V=mm@V;at=mm@at
    n=len(V);b=border(f,n);e=np.unique(np.sort(np.stack([f,np.roll(f,-1,1)],-1).reshape(-1,2),1),axis=0);GG=sparse.csr_matrix((np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1),(e[:,0],e[:,1])),(n,n));low=np.unique(b);d=np.minimum(dijkstra(GG,False,low,min_only=True,limit=1.),1.);Nn=normals(V,f);col=dict(X=V,F=f,N=Nn,rest=np.c_[at,0*at[:,:1]],uv=at/19.*1.,d=d,bd=b,thick=.014);
    if (Nn[(V-c)@np.array([0,0,1])>.5][:,2].mean())<0:col['F']=f[:,::-1];col['N']=-Nn;col['bd']=b[:,::-1]
    Y.append(shell(col,lambda r,d:0*d,.055,.0,19.))
    # buttons
    F1=G['F'];cen=np.where((abs(X[:,0])<.03)&fr)[0];cen=cen[np.argsort(-X[cen,1])];ys=np.arange(X[cen[0],1]-.14,X[cen[-1],1]+.2,-.85);B=[]
    for y in ys:
        q=cen[np.argmin(abs(X[cen,1]-y))];p=X[q]+N[q]*.034;z=N[q];x=nz(np.cross([0,1,0],z));yy=np.cross(z,x);rr=np.array([0,.016,.030,.040,.046,.049,.049]);hh=np.array([.004,.004,.005,.010,.010,.004,-.01]);th=np.arange(28)*2*np.pi/28;W=(p+(rr[:,None]*np.cos(th))[...,None]*x+(rr[:,None]*np.sin(th))[...,None]*yy+hh[:,None,None]*z).reshape(-1,3);I=np.arange(7*28).reshape(7,28);ff=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)[:,::-1];nn=normals(W,ff);nn*=np.sign((nn@z).sum());A=np.zeros((len(W),16),f32);A[:,:3]=W;B.append((W,nn,A,tris(ff)))
    return G,Y,B
def pants(V1,seed,ease=1.08,tuck=False):
    f=lambda r:np.minimum(np.minimum(.98-ry(r),ry(r)+7.42),.5);G=garment(V1,f,ease,pin=lambda r:ry(r)>.72,off=.05,steps=60,seed=seed,thick=.02,fill=60,len_t=.6,len_s=.6,xlift=lambda r:.20*sst(-6.5,-7.2,ry(r))+(.085 if tuck else 0)*sst(.2,.45,ry(r)),smooth=30);r=G['rest'];e=abs(r[:,0]);bp=(r[:,2]<-.1)&(e>.42)&(e<1.14)&(r[:,1]>-.52)&(r[:,1]<.22);G['extra']=.012*sst(.79,.81,r[:,1])+.008*bp+.006*((r[:,2]>.3)&(r[:,0]>-.02)&(r[:,0]<.2)&(r[:,1]>-.05));return G
def belt(G,y0=.765,y1=.965):
    r=G['rest'];X=G['X'];N=G['N'];o=[];k=(r[:,1]>y0-.05)&(r[:,1]<y1+.06);P0=X[k];c=P0.mean(0);a=np.arctan2(P0[:,0]-c[0],P0[:,2]-c[2]);ph=np.linspace(-np.pi,np.pi,361)[:-1];ring=[]
    for y in(y0,y1):
        q=np.abs(r[k][:,1]-y)<.05;aa=a[q];oo=np.argsort(aa);ring.append(np.stack([np.interp(ph,aa[oo],P0[q][oo][:,j],period=2*np.pi) for j in range(3)],1))
    for _ in range(12):ring=[(np.roll(x,1,0)+2*x+np.roll(x,-1,0))/4 for x in ring]
    ou=nz((ring[0]+ring[1])/2-c);ou[:,1]=0;ou=nz(ou);pr=[(.02,0),(.068,.02),(.076,.08),(.076,.92),(.068,.98),(.02,1)];V=np.concatenate([ring[0]*(1-v)+ring[1]*v+ou*(d+.012) for d,v in pr]);m=360;I=np.arange(6*m).reshape(6,m);f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);nn=normals(V,f)
    if (nn*(V-c)).sum()<0:f=f[:,::-1];nn=-nn
    A=np.zeros((len(V),16),f32);A[:,:3]=V;o.append((V,nn,A,tris(f),5));mid=(ring[0]+ring[1])/2+ou*.105;i0=np.argmin(abs(ph));T=nz(mid[(i0+4)%m]-mid[i0-4]);U=nz(ring[1][i0]-ring[0][i0]);Z=np.cross(T,U);Z*=np.sign(Z@ou[i0]);p0=mid[i0]
    def rod(a_,b_,w):
        d=b_-a_;L_=np.linalg.norm(d);d/=L_;s_=nz(np.cross(d,Z));t=np.linspace(0,2*np.pi,14,endpoint=False);v=np.stack([a_+ (s_*np.cos(t)[:,None]+Z*np.sin(t)[:,None]*.7)*w,b_+(s_*np.cos(t)[:,None]+Z*np.sin(t)[:,None]*.7)*w]).reshape(-1,3);I=np.arange(28).reshape(2,14);f=np.stack([I[0],np.roll(I[0],-1),np.roll(I[1],-1),I[1]],1);nn=normals(v,f);ct=np.repeat(np.stack([a_,b_]),14,0)
        if (nn*(v-ct)).sum()<0:f=f[:,::-1];nn=-nn
        A=np.zeros((28,16),f32);A[:,:3]=v;o.append((v,nn,A,tris(f),11))
    h=.118;w=.115;C=[p0+T*x*w+U*y*h for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
    for j in range(4):rod(C[j]+(C[j]-C[(j+1)%4])*.08,C[(j+1)%4]+(C[(j+1)%4]-C[j])*.08,.016)
    rod(p0-T*w,p0+T*w*.9+Z*.012,.009)
    for an in(-2.55,-1.45,-.72,.72,1.45,2.55):   # belt loops
        i=np.argmin(abs(ph-an));T_=nz(mid[(i+3)%m]-mid[i-3]);q=ou[i];a0=ring[0][i]+q*.104-np.array([0,.035,0]);a1=ring[1][i]+q*.104+np.array([0,.03,0]);v=np.stack([a0-T_*.045,a0+T_*.045,a1+T_*.045,a1-T_*.045]);v=np.concatenate([v,v-q*.02]);f=np.array([[0,1,2,3],[7,6,5,4],[0,3,7,4],[1,5,6,2]]);nn=np.repeat(q[None],8,0);A=np.zeros((8,16),f32);A[:,:3]=v;A[:,10:12]=np.tile([[0,0],[.09,0],[.09,.25],[0,.25]],(2,1));A[:,12]=1;A[:,14]=9;o.append((v,nn,A,tris(f),4))
    return o
def lace(o,c,w):
    t=np.linspace(0,2*np.pi,10,endpoint=False);s=np.linspace(0,1,len(c));S=np.linspace(0,1,24);c=np.stack([np.interp(S,s,c[:,j]) for j in range(3)],1)
    for _ in range(4):c[1:-1]=(c[:-2]+2*c[1:-1]+c[2:])/4
    T=nz(np.gradient(c,axis=0));U=nz(np.cross(T,[0,0,1.]));W=np.cross(T,U);v=(c[:,None]+(U[:,None]*np.cos(t)[None,:,None]+W[:,None]*np.sin(t)[None,:,None])*w).reshape(-1,3);I=np.arange(240).reshape(24,10);f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);nn=normals(v,f)
    if (nn*(v-np.repeat(c,10,0))).sum()<0:f=f[:,::-1];nn=-nn
    A=np.zeros((240,16),f32);A[:,:3]=v;o.append((v,nn,A,tris(f),6))
def shoes(V1):
    """derby shoe built on a proper last: section widths and heights along the foot"""
    F,M,uv,rest=topo(1);X=M@V1[:13380];o=[];gy=X[:,1].min()
    for sd in(1,-1):
        k=(rest[:,1]<-7.45)&(rest[:,0]*sd>0);q=X[k];c=q.mean(0);P2=q[:,[0,2]]-c[[0,2]];w_,v_=np.linalg.eigh(P2.T@P2);d=v_[:,1];d=d*np.sign(d[1]);t=P2@d;z=np.array([d[0],0,d[1]]);xa=np.array([d[1],0,-d[0]]);t0,t1=t.min()-.10,t.max()+.20;Ln=t1-t0;org=np.array([c[0],gy+.155,c[2]])+z*t0
        sx=[0,.03,.08,.16,.27,.38,.50,.62,.72,.82,.90,.96,1.];wd=[.004,.078,.104,.116,.113,.110,.124,.144,.149,.138,.112,.075,.004];ht=[.11,.185,.222,.232,.228,.236,.222,.176,.146,.126,.110,.086,.030];nu,nv=130,65
        from scipy.interpolate import PchipInterpolator as Pc
        s=.5-.5*np.cos(np.linspace(0,np.pi,nu));W=Pc(sx,wd)(s)*Ln*.93;H=Pc(sx,ht)(s)*Ln;cx=sd*Ln*(-.020*np.exp(-((s-.95)/.25)**2)+.012*np.exp(-((s-.5)/.2)**2)*-1);a=np.linspace(0,np.pi,nv);ca,sa=np.cos(a),np.sin(a);px=np.sign(ca)*abs(ca)**.80;py=sa**.72
        lean=.05*np.sin(a*2)*0;crease=.010*np.exp(-((s-.66)/.012)**2)+.007*np.exp(-((s-.62)/.010)**2)
        V=org+(z*((s*Ln)[:,None,None]))+xa*((cx[:,None]+W[:,None]*px)[...,None])+np.array([0,1,0])*(((H-crease*0)[:,None]*py)[...,None]);V[...,1]-=(crease[:,None]*np.maximum(py,0)**2*.9);V[...,1]+=(.055*np.clip((s-.72)/.28,0,1)**2)[:,None]
        V=V.reshape(-1,3);I=np.arange(nu*nv).reshape(nu,nv);f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);nn=normals(V,f);ct=np.repeat(org+z*(s*Ln)[:,None]+np.array([0,.1,0]),nv,0)
        if (nn*(V-ct)).sum()<0:f=f[:,::-1];nn=-nn
        S=np.repeat(s,nv);U=np.tile(px,nu);capl=abs(S-(.765-.035*U**2))*Ln;fac=np.where((S>.36)&(S<.64),abs(abs(U)-(.30+.55*np.clip((S-.50)/.14,0,1)**3*-.55))*.30,9.);vmp=np.where(abs(U)>.14,abs(S-(.64-.16*np.clip((abs(U)-.14)/.86,0,1)))*Ln,9.);hc=np.where(S<.3,abs(S-.17-.06*(1-np.tile(py,nu)))*Ln,9.);A=np.zeros((len(V),16),f32);A[:,:3]=V;A[:,14]=np.minimum(np.minimum(capl,fac),np.minimum(vmp,hc));o.append((V,nn,A,tris(f),5))
        top=lambda s_,u_:org+z*(s_*Ln)+xa*(np.interp(s_,s,cx)+np.interp(s_,s,W)*np.sign(u_)*abs(u_)**1.)+np.array([0,1,0])*(np.interp(s_,s,H)*np.clip(1-abs(u_)**2.5,0,1)**.58+.020)
        for j,s_ in enumerate((.425,.475,.525,.575)):
            lace(o,np.array([top(s_+.010*(u/.26)*(1 if j%2 else -1),u) for u in np.linspace(-.27,.27,9)]),.020)
        bw=top(.415,0.);          # bow
        for g in(1,-1):
            th=np.linspace(0,1,12);lp=np.stack([bw+xa*(g*.26*np.sin(np.pi*t_)**.8*(.6+.4*t_))+z*(.20*t_*(1-t_)*2-.03)+np.array([0,.035*np.sin(np.pi*t_)-.035*t_,0]) for t_ in th]);lace(o,lp,.016);lace(o,np.stack([top(.42+.10*t_,g*(.04+.52*t_))+np.array([0,.012,0]) for t_ in np.linspace(0,1,9)]),.016)
        # welt, sole and heel
        for (e,y0,y1,s0,s1) in((.050,-.040,.010,0,1),(.040,-.105,-.040,0,1),(.022,-.155,-.100,0,.27)):
            m_=90;ss_=s0+(s1-s0)*(.5-.5*np.cos(np.linspace(0,np.pi,m_)));wi=np.interp(ss_,s,W)*1.0+e;wi[0]*=.55;wi[-1]*=.55 if s1==1 else 1.;ce=np.interp(ss_,s,cx);zz=ss_*Ln+np.where(ss_>.97,e*.6,0)-np.where(ss_<.03,e*.6,0);loop=np.r_[np.c_[ce+wi,zz],np.c_[ce-wi,zz][::-1]];L_=len(loop);tl=np.linspace(0,L_,2*L_,endpoint=False);loop=np.stack([np.interp(tl,np.arange(L_),loop[:,i],period=L_) for i in(0,1)],1)
            for _ in range(5):loop=(np.roll(loop,1,0)+2*loop+np.roll(loop,-1,0))/4
            L_=len(loop);cn=loop.mean(0);ts=.055*np.clip((loop[:,1]/Ln-.72)/.28,0,1)**2;rg_=[]
            for q_,y in((.0,y0),(.985,y0),(1.,y0+.010),(1.,y1-.010),(.985,y1),(.0,y1)):pp=cn+(loop-cn)*q_;rg_.append(org+xa*pp[:,:1]+z*pp[:,1:]+np.array([0,1,0])*(y+ts*(q_>0))[:,None])
            v=np.concatenate(rg_);I=np.arange(6*L_).reshape(6,L_);f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);nn=normals(v,f)
            if (nn*(v-v.mean(0))).sum()<0:f=f[:,::-1];nn=-nn
            A=np.zeros((len(v),16),f32);A[:,:3]=v;o.append((v,nn,A,tris(f),6))
    return o,gy
MATS=dict(denim=dict(seam=1,c=(.085,.12,.19),c2=(.30,.34,.40),pt=4,sc=60,ro=.85,sh=.1,st=.14,sc2=2.2),wool=dict(seam=1,sc2=.8,c=(.055,.055,.062),pt=2,sc=70,ro=.9,sh=.3),leather=dict(c=(.115,.055,.027),pt=5,sc=16,ro=.34,seam=1),sole=dict(c=(.018,.014,.012),pt=5,sc=4,ro=.6),shirt=dict(seam=1,c=(.50,.58,.68),pt=2,sc=75,ro=.75,sh=.10,st=.055,sc2=.75),knit=dict(seam=1,sc2=1.,c=(.42,.36,.29),pt=3,sc=17,ro=.9,sh=.45,rib=9),tee=dict(seam=1,c=(.06,.07,.085),pt=2,sc=90,ro=.85,sh=.15,st=.13,sc2=1.6,rib=22),button=dict(c=(.62,.58,.50),pt=5,sc=3,ro=.22))
def mat(k):m=np.zeros(16,f32);m[:3]=k['c'];m[3]=k['ro'];m[4]=k.get('f0',.035);m[15]=k.get('seam',0);m[5]=k.get('sh',0);m[6]=k['pt'];m[7]=k['sc'];m[8:11]=k.get('c2',(0,0,0));m[11]=.5;m[12]=k.get('st',0);m[13]=k.get('sc2',1);m[14]=k.get('rib',0);return m
def express(V,sp):
    w=sp['macro']['race']
    for k,a in sp.get('ex',{}).items():
        if '/' in k:V=detail(V,{k:a});continue
        for rc,q in zip(('african','asian','caucasian'),w):
            p=B+f'targets/expression/units/{rc}/{k}.target'
            if q>0:i,d=target(p);V[i]+=a*q*d
    return V
class Char:
    def __init__(s,sp,lv=3):
        s.sp=sp;V=base()['V'].copy();V=macro(V,**sp['macro']);V=detail(V,sp.get('detail',{}));V=asym(V,sp['seed'],sp.get('asym',.25));V=express(V,sp);V=detail(V,{'armslegs/*-upperarm-shoulder-muscle':-.7,'armslegs/*-upperarm-fat':-.35});V=relaxed(V,**sp.get('pose',{}));s.V=V;B=s.B=body(V,lv);h=sp.get('hair') or {};r=B['rest'];B['A'][:,8]=jaw(r)*sp.get('male',0)*(1-np.clip(B['A'][:,6]*3,0,1))*(np.linalg.norm((r-np.array([.80,7.0,.45]))*[1,1,1],axis=1)>.17)*(np.linalg.norm((r-np.array([-.80,7.0,.45])),axis=1)>.17);B['A'][:,9]=scalp(r,h.get('front',8.02),h.get('temple',0),sp['seed'],h.get('soft',.07),h.get('nape',6.55),h.get('side',7.02))*(1-B['A'][:,6])*(r[:,1]>6.3);B['A'][:,9]=sst(.55,1.,B['A'][:,9])*sst(-.05,.1,.95-r[:,2]-0*r[:,1]+1.2*(r[:,1]>7.6));s.o=[];s.cov=np.zeros(len(r),bool)
        w=sp.get('wear','knit');r1=r
        if w=='shirt':G,Y,Bt=buttonshirt(V,sp);s.o+=[(*y,2) for y in Y]+[(*b,3) for b in Bt];f=lambda r:np.minimum(np.minimum(neckf(r,-.06),ry(r)-.12),(1.95-armt(r))*.8)
        elif w in('knit','tee'):
            a=dict(knit=(1.96,.02,.20,1.09),tee=(.66,.0,.15,1.09))[w];G=top(V,*a,off=.05 if w=='tee' else .075,thick=.016 if w=='tee' else .035,seed=sp['seed'],steps=75,over=.06,pull=.90 if w=='knit' else 1.);rib=lambda r,d:np.where((r[:,1]>5)|(w=='knit'),sst(.25,.22,d),0);s.o.append((*shell(G,rib,.22 if w=='knit' else .17,seam=lambda r:topseams(r,yoke=False)),2));f=lambda r:np.minimum(np.minimum(neckf(r,a[1]),ry(r)-a[2]),(a[0]-armt(r))*.8)
        s.cov=f(r)>.28
        if sp.get('full'):
            G=pants(V,sp['seed'],tuck=sp.get('tuck'));s.o.append((*shell(G,lambda r,d:0*d,.15,seam=pantseams),4));s.o+=belt(G) if sp.get('tuck') else [];so,s.gy=shoes(V);s.o+=so;s.cov|=(r[:,1]<.6)
            Q=[];q_=np.linspace(-1,1,61);q_=np.sign(q_)*abs(q_)**1.5*95
            for z in q_:
                for x_ in q_:Q.append([x_,s.gy+max(0,np.hypot(x_,z)-55)**2*.03,z])
            Q=np.array(Q);I=np.arange(61*61).reshape(61,61);ff=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4);nn=normals(Q,ff);nn*=np.sign(nn[:,1:2]);a=np.zeros((len(Q),16),f32);a[:,:3]=Q;s.o.append((Q,nn,a,tris(ff),7))
        s.m={2:mat({**MATS[w],**sp.get('cloth',{})}),3:mat(MATS['button']),4:mat({**MATS[sp.get('leg','denim')],**sp.get('legc',{})}),5:mat({**MATS['leather'],**sp.get('shoe',{})}),8:mat(dict(c=(.80,.75,.64),pt=0,sc=1,ro=.17)),9:mat(dict(c=(.46,.145,.125),pt=5,sc=14,ro=.28)),11:mat(dict(c=(.62,.58,.50),pt=0,sc=1,ro=.18,f0=.55)),10:mat(dict(c=(.58,.27,.23),pt=5,sc=30,ro=.16)),6:mat(MATS['sole']),7:mat(dict(c=(.40,.40,.41),pt=0,sc=1,ro=.7))}
        s.ne=len(s.o);s.o+=[None,None];s.aim(None,False)
        s.o+=teeth(V)+caruncle(V);kw=np.zeros(len(r));ks=np.zeros(len(r))
        for g in(1,-1):
            for f in(1,2,3,4,5):
                for k in(2,3):
                    S='L' if g>0 else 'R';a=JR[f'finger{f}-{k}.{S}____head'];d=JR[f'finger{f}-{k}.{S}____tail']-a;d/=np.linalg.norm(d);q=r-a;u=q@d;w_=np.exp(-(np.linalg.norm(q,axis=1)/.115)**4);m_=w_>kw;kw[m_]=w_[m_];ks[m_]=u[m_]
        B['A'][:,14]=kw;B['A'][:,15]=ks;nl=B['A'][:,5]>.02
        for g in(1,-1):
            for f in(1,2,3,4,5):
                S='L' if g>0 else 'R';a=JR[f'finger{f}-3.{S}____head'];d=JR[f'finger{f}-3.{S}____tail']-a;k=nl&(np.linalg.norm(r-(a+d*.8),axis=1)<.20)&(r[:,1]<3)
                if k.any():u=(r[k]-a)@(d/np.linalg.norm(d));B['A'][k,12]=(u-u.min())/max(u.max()-u.min(),1e-6)
        for k_ in'lr':
            c_,r_=eye(V,k_);q=B['V']-c_;dd=np.linalg.norm(q,axis=1)/r_;B['A'][:,13]=np.maximum(B['A'][:,13],np.where((q[:,2]>0)&(r[:,2]>.9),sst(1.13,1.05,dd),0))
        B['cov']=s.cov;B['worn']=[(y[0][:len(y[0])//2][::3],y[1][:len(y[0])//2][::3]) for y in s.o if y[4]==2];s.ec=(eye(V,'l')[0]+eye(V,'r')[0])/2;rg=np.random.default_rng(sp['seed']);H=s.H=Strands();brows(H,B,sp,rg);lashes(H,V,sp,rg);fuzz(H,B,rg);beard(H,B,sp,rg);hair(H,V,B,sp,rg)
    def aim(s,target,up=True):
        V=s.V;sp=s.sp;n0=sum(len(o[0]) for o in s.o[:s.ne]) if up else 0
        for j,k in enumerate('lr'):
            c,rr=eye(V,k)
            if target is None:g=np.array(sp.get('gaze',(0,0)));hd_=sp.get('pose',{}).get('head',(0,0,0));z=rot([0,1,0],np.radians(hd_[0]))@rot([1,0,0],np.radians(hd_[2]))@np.array([(-.012 if k=='l' else .012),-.01,1.])
            else:z=np.asarray(target,float)-c
            e=eyemesh(c,rr,z,j+sp['seed']);s.o[s.ne+j]=(*[q if i<3 else tris(q) for i,q in enumerate(e)],1)
        if up:s.load(s.bump)
    def load(s,bump=1.):
        s.bump=bump
        B=s.B;T=tris(B['F']);T=T[~s.cov[T].all(1)].astype(np.int32);L.mesh(0,P(C(B['V'])),P(C(B['N'])),P(C(B['A'])),len(B['V']),P(C(T,np.int32)),P(np.zeros(len(T),np.uint8)),len(T));n=0;W=[[],[],[],[],[]]
        for w,nn,a,f,m in s.o:W[0].append(w);W[1].append(nn);W[2].append(a);W[3].append(f+n);W[4].append(np.full(len(f),m,np.uint8));n+=len(w)
        W=[np.concatenate(w) for w in W];L.mesh(1,P(C(W[0])),P(C(W[1])),P(C(W[2])),n,P(C(W[3],np.int32)),P(C(W[4],np.uint8)),len(W[3]));s.H.up();sp=s.sp;k=sp['skin'];q=np.zeros(64,f32);q[:3]=k['c'];q[3]=k.get('mel',.5);q[4]=k.get('red',.5);q[5]=k['age'];q[6]=k.get('oil',.5);q[7]=k.get('freck',.05);q[8]=k.get('stub',.5);q[9:12]=k['lip'];q[13]=sp['seed'];q[14]=k.get('mfp',1);q[15]=k.get('pore',1);q[16]=k.get('mole',.1);q[17:20]=k.get('hc',(.03,.02,.015));q[20]=k.get('scalp',.5);q[21]=k.get('bump',1)*bump
        mt=np.zeros((32,16),f32);i=sp['iris'];mt[1,:12]=[*i[0],.05,.03,0,1,i[2] if len(i)>2 else .36,*i[1],.8]
        for a,b in s.m.items():mt[a]=b
        L.params(P(q),P(mt))
def light(kind,c,ex=1,yaw=0.):
    l,e=studio(kind,c);l=C(l);Y=rot([0,1,0],yaw).astype(f32);l[:,:3]=(l[:,:3]-np.array(c,f32))@Y.T+np.array(c,f32);l[:,3:6]=l[:,3:6]@Y.T;l[:,6:9]=l[:,6:9]@Y.T;l[:,9:]*=ex;e=C(e);L.lights(P(l),len(l),P(e))
M1=dict(seed=3,male=1,gaze=(.20,0),pose=dict(head=(3,-2,0)),beard=dict(n=15000,len=.020,c=(1.9,.1),r=.0004),wear='shirt',macro=dict(gender=1,age=.58,muscle=.6,weight=.52,race=(0,0,1)),detail={'nose/nose-hump':.35,'head/head-scale-horiz':-.25,'chin/chin-width':.2,'eyes/*-eye-height2':.55,'eyes/*-eye-bag':-.3},
 skin=dict(c=(.62,.385,.27),age=.35,red=.38,lip=(.47,.22,.185),stub=.9,hc=(.06,.04,.03)),iris=((.05,.075,.09),(.22,.27,.28)),lash=.72,brow_c=(2.2,.12),brow_w=1.1,brow_n=780,hair=dict(style='crop',n=90000,c=(1.9,.08),top=.33,sides=.075,temple=.02,front=7.98,quiff=.30,sweep=.35,vol=.10))
F1=dict(seed=8,male=0,gaze=(.17,0),pose=dict(head=(-3,2.5,0)),legc=dict(c=(.05,.06,.085)),wear='knit',macro=dict(gender=0,age=.5,muscle=.45,weight=.45,race=(0,0,1)),detail={'mouth/mouth-upperlip-volume':.2,'nose/nose-scale-horiz':-.2,'mouth/mouth-angles':.10},asym=.2,
 skin=dict(c=(.67,.44,.33),age=.06,red=.38,lip=(.52,.21,.185),freck=.25,pore=.7,oil=.5,mole=.08,hc=(.05,.03,.02),scalp=.9),iris=((.06,.07,.035),(.20,.20,.10)),brow_c=(1.9,.2),brow_w=.85,brow_arch=.01,brow_n=560,lash=1.2,hair=dict(style='long',n=100000,c=(1.05,.10),len=2.1,part=.20,wave=.085,freq=.7,vol=.10,front=8.06))
