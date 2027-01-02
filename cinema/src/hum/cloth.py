from groom import *
import numba as nb
from scipy.sparse.csgraph import dijkstra
JR=joints(base()['V'])
def armt(r):
    e=r.copy();e[:,0]=abs(e[:,0]);s,l,w=[JR[k] for k in('upperarm01.L____head','lowerarm01.L____head','wrist.L____head')]
    def pr(a,b):d=b-a;return ((e-a)@d)/(d@d),np.linalg.norm(e-a-np.clip(((e-a)@d)/(d@d),0,1)[:,None]*d,axis=1)
    t1,d1=pr(s,l);t2,d2=pr(l,w);t=np.where(d2<d1,1+t2,np.minimum(t1,1.));return np.where(e[:,0]>1.75,t,0.)
def rotv(q):a=np.linalg.norm(q);return rot(q,a) if a>1e-7 else np.eye(3)
@functools.lru_cache(None)
def units():
    """60 facial action units of the rig: bone -> rotation vector"""
    from scipy.spatial.transform import Rotation as Ro
    L_=open(B+'poseunits/face-poseunits.bvh').read().split('MOTION');ch=[];n=None
    for l in L_[0].splitlines():
        t=l.split()
        if t and t[0] in('ROOT','JOINT'):n=t[1]
        if t and t[0]=='CHANNELS':ch.append((n,t[2:]))
    M=np.array([[float(x) for x in l.split()] for l in L_[1].strip().splitlines()[2:] if l.strip()]);nm=json.load(open(B+'poseunits/face-poseunits.json'))['framemapping'];o={}
    for f,k in enumerate(nm):
        j=0;d={}
        for b,cs in ch:
            a=[(c[0],M[f,j+i]) for i,c in enumerate(cs) if 'rotation' in c];j+=len(cs)
            if any(abs(x)>1e-4 for _,x in a):d[b]=Ro.from_euler(''.join(x for x,_ in a),[x for _,x in a],degrees=True).as_rotvec()
        o[k]=d
    return o
def teeth(V):
    """individual crowns on the dental arches, gums and tongue"""
    b=base();nm=list(b['names']);o=[];cr=[[],[],[],[]];gm=[[],[],[],[]]
    for up in(1,0):
        Q=V[np.unique(b['F'][b['G']==nm.index('helper-'+('upper' if up else 'lower')+'-teeth')])];c=Q.mean(0);X=Q[:,0].max()-Q[:,0].min();ax=X/2*.93;zf=Q[:,2].max()-(.0 if up else .06);zb=Q[:,2].min();bz=zf-zb;cx=(Q[:,0].max()+Q[:,0].min())/2;edge=(Q[:,1].min()-.015) if up else (Q[:,1].max()-.115)
        t=np.linspace(-np.pi/2,np.pi/2,2001);px=ax*np.sin(t);pz=zb+bz*np.cos(t)**.85;s=np.r_[0,np.cumsum(np.hypot(np.diff(px),np.diff(pz)))];s-=s[1000];W=[.086,.068,.078,.072,.070,.098] if up else [.056,.060,.070,.072,.072,.105];H=[.108,.094,.106,.088,.082,.078] if up else [.090,.092,.104,.090,.084,.078];D=[.045,.042,.055,.07,.075,.095]
        for sd in(1,-1):
            a=0.
            for j,(w,h,d) in enumerate(zip(W,H,D)):
                m=sd*(a+w/2);a+=w;x=np.interp(m,s,px);z=np.interp(m,s,pz);i=np.searchsorted(s,m);tx=px[min(i+1,2000)]-px[i-1];tz=pz[min(i+1,2000)]-pz[i-1];T=np.array([tx,0,tz])/np.hypot(tx,tz);N=np.cross(T,[0,1,0]);N*=np.sign(N@np.array([x*.6,0,max(z-zb,.01)]));nu,nv=28,20;u=np.linspace(0,2*np.pi,nu,endpoint=False);v=np.linspace(-1,1,nv)
                U,Vv=np.meshgrid(u,v);f=(1-np.where(Vv>0,abs(Vv)**(16 if j!=2 else 7),abs(Vv)**5))**(1/3.2);f=np.maximum(f,.02);tp=1-.16*np.clip(-Vv,0,1)+.02;cu=np.sign(np.cos(U))*abs(np.cos(U))**.62;su=np.sign(np.sin(U))*abs(np.sin(U))**.75;lx=w*.492*cu*f*tp;ln=d*su*f*(1-.45*np.clip(Vv,0,1)*(j<3))-.012*(1-Vv)*0;ly=(h/2)*Vv;ly=ly+(.010*np.exp(-((Vv-1)/.5)**2)*(-abs(cu)*1.)*(j==2))
                jit=np.random.default_rng(j*7+up*3+(sd>0)).normal(0,1,4);sy=-1 if up else 1;y=edge-sy*h/2+sy*ly+jit[0]*.0022;P_=np.array([cx+x,0,z])+T*(lx[...,None])+N*((ln-d*.55+jit[1]*.0025)[...,None]);P_[...,1]=y;P_=P_.reshape(-1,3);I=np.arange(nu*nv).reshape(nv,nu);ff=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);nn=normals(P_,ff)
                if (nn*(P_-P_.mean(0))).sum()<0:nn=-nn;ff=ff[:,::-1]
                A=np.zeros((len(P_),16),f32);A[:,:3]=P_*3;n=sum(len(q) for q in cr[0]);cr[0].append(P_);cr[1].append(nn);cr[2].append(A);cr[3].append(tris(ff)+n)
        t=np.linspace(-1.45,1.45,90);u=np.linspace(0,2*np.pi,20,endpoint=False);C0=np.stack([cx+ax*np.sin(t),0*t+edge+(1 if up else -1)*.175,zb+bz*np.cos(t)**.85-.045],1);sc=.0+.010*np.cos(np.interp(ax*np.sin(t),px,s)*2*np.pi/.078);T=nz(np.gradient(C0,axis=0));N=nz(np.cross(T,[0,1,0]));P_=(C0[:,None]+N[:,None]*(np.cos(u)*.040)[None,:,None]+np.array([0,1,0])*((np.sin(u)[None]*(.092+sc[:,None]))[...,None])).reshape(-1,3);I=np.arange(90*20).reshape(90,20);ff=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);nn=normals(P_,ff);ct=np.repeat(C0,20,0)
        if (nn*(P_-ct)).sum()<0:nn=-nn;ff=ff[:,::-1]
        n=sum(len(q) for q in gm[0]);A=np.zeros((len(P_),16),f32);A[:,:3]=P_;gm[0].append(P_);gm[1].append(nn);gm[2].append(A);gm[3].append(tris(ff)+n)
    F=b['F'][b['G']==nm.index('helper-tongue')];u=np.unique(F);mp=np.zeros(len(V),int);mp[u]=np.arange(len(u));f=mp[F];x=V[u]
    for _ in range(2):f,m,_p=cc(f,len(x));x=m@x
    nn=normals(x,f);n=sum(len(q) for q in gm[0]);A=np.zeros((len(x),16),f32);A[:,:3]=x;gm[0].append(x);gm[1].append(nn);gm[2].append(A);gm[3].append(tris(f)+n);cat=lambda q:tuple(np.concatenate(w) for w in q);g9=list(cat(gm));FF,M_,uv_,re_=topo(1);Xb=M_@V[:13380];Nb=normals(Xb,FF);out=(samp(MK['inside-mouth'],uv_)<.05)&(re_[:,1]>5.7)&(re_[:,1]<6.48);Xb,Nb=Xb[out],Nb[out];tb=cKDTree(Xb)
    for _ in range(4):
        i=tb.query(g9[0])[1];h_=((g9[0]-Xb[i])*Nb[i]).sum(1);k_=np.clip(h_+.055,0,.3);g9[0]=g9[0]-Nb[i]*k_[:,None]
    return [(*cat(cr),8),(*g9,9)]
def caruncle(V):
    o=[]
    for s,g in(('l',1),('r',-1)):
        c,r=eye(V,s);u=np.linspace(0,np.pi,18);v=np.linspace(0,2*np.pi,24,endpoint=False);U,W=np.meshgrid(u,v,indexing='ij');q=np.stack([np.sin(U)*np.cos(W),np.cos(U),np.sin(U)*np.sin(W)],-1).reshape(-1,3);b=c+r*np.array([-g*.905,-.11,.47]);x=b+q*np.array([.021,.017,.016])*(1+.08*np.sin(q[:,:1]*9+q[:,1:2]*7));I=np.arange(18*24).reshape(18,24);f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);A=np.zeros((len(x),16),f32);A[:,:3]=x;o.append((x,nz(q),A,tris(f),10))
    return o
def relaxed(V,arm=27,leg=3.6,elbow=21,head=(0,0,0),twist=-10,expr=None,curl=1.):
    R={};R['head']=rot([0,1,0],np.radians(head[0]))@rot([0,0,1],np.radians(head[1]))@rot([1,0,0],np.radians(head[2]))
    for s,g in(('L',1),('R',-1)):
        R[f'upperarm01.{s}']=rot([0,0,1],-g*np.radians(arm));R[f'lowerarm01.{s}']=rot([1,0,0],np.radians(elbow))@rot([0,1,0],-g*np.radians(6));R[f'upperleg01.{s}']=rot([0,0,1],-g*np.radians(leg));R[f'foot.{s}']=rot([0,0,1],g*np.radians(leg))
        R[f'clavicle.{s}']=rot([0,0,1],-g*np.radians(4.5))
        for f,a in((2,6),(3,9),(4,12),(5,15)):
            for k in(1,2,3):R[f'finger{f}-{k}.{s}']=rot([1,0,.0],np.radians(a*.0))
    J=joints(V)
    for s,g in(('L',1),('R',-1)):
        h=lambda b,e='head':J[f'{b}.{s}____{e}'];w=h('wrist');pn=np.cross(h('finger2-1')-w,h('finger5-1')-w)*-g;pn/=np.linalg.norm(pn);fa=h('wrist')-h('lowerarm01');fa/=np.linalg.norm(fa)
        R[f'lowerarm02.{s}']=rot(fa,g*np.radians(-twist*.5));R[f'wrist.{s}']=rot(fa,g*np.radians(-twist*.5))
        for f,a in((2,13),(3,17),(4,21),(5,25)):
            for k,m in((1,1.),(2,1.35),(3,.8)):
                d=h(f'finger{f}-{k}','tail')-h(f'finger{f}-{k}');ax=np.cross(d,pn);R[f'finger{f}-{k}.{s}']=rot(ax,np.radians(a*m*curl))@(rot(pn,np.radians(-g*(f-3.2)*-6.5)) if k==1 else np.eye(3))
        for k,a in((2,10),(3,14)):
            d=h(f'finger1-{k}','tail')-h(f'finger1-{k}');R[f'finger1-{k}.{s}']=rot(np.cross(d,pn),np.radians(a*.5))
    for k,w in (expr or {}).items():
        for b,q in units()[k].items():R[b]=rotv(q*w)@R.get(b,np.eye(3))
    X=pose(V,R)[0];r0=base()['V'];e=abs(r0[:,0]);d=np.exp(-(((e-1.95)/.55)**2+((r0[:,1]-5.15)/.75)**2));X[:,0]-=np.sign(r0[:,0])*.13*d;X[:,1]-=.05*d;return X
@nb.njit(cache=True,fastmath=True)
def solve(X,I,J,L0,K,inv,it):
    for _ in range(it):
        for c in range(len(I)):
            i=I[c];j=J[c];dx=X[i,0]-X[j,0];dy=X[i,1]-X[j,1];dz=X[i,2]-X[j,2];d=np.sqrt(dx*dx+dy*dy+dz*dz)+1e-9;w=inv[i]+inv[j]
            if w==0:continue
            k=K[c]
            if k<0:
                if d>=L0[c]:continue
                k=-k
            f=k*(d-L0[c])/(d*w);X[i,0]-=f*inv[i]*dx;X[i,1]-=f*inv[i]*dy;X[i,2]-=f*inv[i]*dz;X[j,0]+=f*inv[j]*dx;X[j,1]+=f*inv[j]*dy;X[j,2]+=f*inv[j]*dz
def border(F,n):
    E=np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2);k=np.sort(E,1);key=k[:,0]*n+k[:,1];u,i,c=np.unique(key,return_inverse=True,return_counts=True);return E[c[i]==1]
def springs(X,f,r,ease,bend,len_t,len_s):
    n=len(X);e=np.unique(np.sort(np.stack([f,np.roll(f,-1,1)],-1).reshape(-1,2),1),axis=0);dia=np.r_[f[:,[0,2]],f[:,[1,3]]];E=sparse.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n));ln=lambda q:np.linalg.norm(X[q[:,0]]-X[q[:,1]],axis=1);adj=(E@E).tocoo();k=adj.row<adj.col;cand=np.stack([adj.row[k],adj.col[k]],1);d=ln(cand);cand=cand[d>np.median(ln(e))*1.75];dv=np.abs(X[e[:,0]]-X[e[:,1]]);dv=dv[:,1]/np.maximum(np.linalg.norm(dv,axis=1),1e-9);a=armt(r)[e].mean(1);fac=1+(ease-1)*np.where(a>.02,1+(len_s-1)*dv,1+(len_t-1)*dv)
    I=np.r_[e[:,0],dia[:,0],cand[:,0]];J=np.r_[e[:,1],dia[:,1],cand[:,1]];L0=np.r_[ln(e)*fac,ln(dia)*(1+(ease-1)*.7),ln(cand)*(1+(ease-1)*.6)];K=np.r_[np.full(len(e),1.),np.full(len(dia),.30),np.full(len(cand),-bend)];o=np.random.default_rng(1).permutation(len(I));return E,I[o].astype(np.int64),J[o].astype(np.int64),L0[o],K[o]
def garment(V1,inside,ease=1.05,off=.05,steps=70,pin=None,thick=.016,bend=.25,seed=0,up=1,grav=30.,fill=200,over=0.,xlift=None,smooth=70,fine=34,len_t=.25,len_s=.9,pull=1.,cut=None):
    """pattern cut from the posed body, draped coarse, then refined at double resolution so that real small folds appear"""
    F,M,uv,rest=topo(1);X0=M@V1[:13380];N0=normals(X0,F);g=inside(rest);keep=(g[F]>0).all(1);f=F[keep];u=np.unique(f);mp=-np.ones(len(X0),int);mp[u]=np.arange(len(u));f=mp[f];n=len(u);X=X0[u].copy();r=rest[u];uvv=uv[u]
    bd=border(f,n);A=sparse.csr_matrix((np.ones(2*len(bd)),(np.r_[bd[:,0],bd[:,1]],np.r_[bd[:,1],bd[:,0]])),(n,n));dg=np.asarray(A.sum(1)).ravel();b=dg>0
    for _ in range(14):Y=A@X;X[b]=.5*X[b]+.5*(Y[b]/dg[b][:,None])
    rg=np.random.default_rng(seed);eb=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1),axis=0);AB=sparse.csr_matrix((np.ones(2*len(eb)),(np.r_[eb[:,0],eb[:,1]],np.r_[eb[:,1],eb[:,0]])),(len(X0),)*2);AB=sparse.diags(1/np.maximum(np.asarray(AB.sum(1)).ravel(),1))@AB;Xs=X0.copy();X4=X0.copy()
    for _ in range(fill):Xs=.4*Xs+.6*(AB@Xs)
    for _ in range(150):X4=.4*X4+.6*(AB@X4)
    au=samp(MK['aureolae'],uv)>.5;tw=np.zeros(len(X0))
    for g_ in(1,-1):q_=rest[au&(rest[:,0]*g_>0)];tw=np.maximum(tw,np.exp(-(np.linalg.norm(rest-q_.mean(0),axis=1)/.72)**4))
    X0=X0*(1-tw[:,None])+X4*tw[:,None];N0=normals(X0,F);X=X*(1-tw[u][:,None])+X4[u]*tw[u][:,None]
    hollow=sst(1.35,1.05,abs(rest[:,0]))*(rest[:,1]<5.0)*(armt(rest)<.05)
    lift=np.clip(((Xs-X0)*N0).sum(1),0,.55)*hollow+over*sst(1.25,.85,rest[:,1])+(xlift(rest) if xlift else 0);body0=X0+N0*lift[:,None];t=cKDTree(body0);X=X+N0[u]*(off+lift[u])[:,None];Xi=X.copy()
    def run(X,f,r,Xi,steps,it,amp,dt):
        E,I,J,L0,K=springs(Xi,f,r,ease,bend,len_t,len_s);ym=(r[I,1]+r[J,1])/2;am=(armt(r)[I]+armt(r)[J])/2;L0=L0*(1-(1-pull)*np.maximum(sst(.75,.25,ym)*(am<.02),sst(1.72,1.84,am)*1.6));inv=np.ones(len(X))
        if pin is not None:inv[pin(r)]=0
        vel=rg.normal(0,amp,X.shape)
        for s in range(steps):
            vel[:,1]-=grav*dt;vel*=.95;Xp=X.copy();X=X+vel*dt*inv[:,None];solve(X,I,J,L0,K,inv,it);d,i=t.query(X,workers=2);h=((X-body0[i])*N0[i]).sum(1);c=h<off*.8;X[c]+=(N0[i]*(off*.8-h)[:,None])[c];dv=X-Xp;tn=dv-N0[i]*(dv*N0[i]).sum(1)[:,None];X[c]-=.8*tn[c];vel=(X-Xp)/dt
        return X,E
    X,E=run(X,f,r,Xi,steps,24,.25,.014);at=np.c_[r,uvv]
    if fine:
        f2,m,_p=cc(f,len(X));X=m@X;Xi=m@Xi;at=m@at;f=f2;X,E=run(X,f,at[:,:3],Xi,fine,26,.5,.010)
    r=at[:,:3];w=.8*sst(2.5,3.0,r[:,1])*sst(4.9,4.5,r[:,1])*sst(.45,.8,r[:,2])*(armt(r)<.02);dE=np.maximum(np.asarray(E.sum(1)).ravel(),1)[:,None]
    w=np.maximum(w,.22)
    if over>0:w=np.maximum(w,.9*sst(1.,.7,abs(r[:,0]))*sst(-.1,-.25,r[:,2])*sst(1.7,1.3,r[:,1])*(armt(r)<.02))
    for _ in range(smooth):
        ww=w if _<6 else np.where(w>.3,w,0);X=X+(E@X/dE-X)*(.6*ww)[:,None]
        if _%8==7:d,i=t.query(X,workers=2);h=((X-body0[i])*N0[i]).sum(1);q=(h<off*.7);X[q]+=(N0[i]*(off*.7-h)[:,None])[q]
    # cloth bridges the chest and the seat like a taut membrane
    hm=np.zeros(len(X))
    for g_ in(1,-1):q_=rest[au&(rest[:,0]*g_>0)];hm=np.maximum(hm,sst(.62,.42,np.linalg.norm(at[:,:3]-q_.mean(0),axis=1)))
    hm=(hm>.5)&(np.bincount(np.unique(border(f,len(X))),minlength=len(X))==0);hi=np.where(hm)[0]
    if len(hi):
        from scipy.sparse.linalg import splu
        LL=(sparse.identity(len(X),format='csr')-sparse.diags(1/dE[:,0])@E).tocsr();LL=(LL.T@LL).tocsc() if 0 else (LL@LL).tocsr();Aii=LL[hi][:,hi].tocsc();Xo=X.copy();Xo[hi]=0;X[hi]=splu(Aii).solve(-(LL[hi]@Xo))
    for _ in range(up):f,m,_p=cc(f,len(X));X=m@X;at=m@at
    if cut is not None:
        kf=(at[:,1][f]>cut).all(1);f=f[kf];uq=np.unique(f);mp=-np.ones(len(X),int);mp[uq]=np.arange(len(uq));f=mp[f];X=X[uq];at=at[uq]
    n=len(X);bd=border(f,n);e=np.unique(np.sort(np.stack([f,np.roll(f,-1,1)],-1).reshape(-1,2),1),axis=0);G=sparse.csr_matrix((np.linalg.norm(X[e[:,0]]-X[e[:,1]],axis=1),(e[:,0],e[:,1])),(n,n));dist=dijkstra(G,False,np.unique(bd),min_only=True,limit=1.2);dist[~np.isfinite(dist)]=1.2
    return dict(X=X,F=f,N=normals(X,f),rest=at[:,:3],uv=at[:,3:],d=dist,bd=bd,cover=g,thick=thick)
def box2d(a,b,a0,a1,b0,b1):
    """distance to a rectangle outline"""
    dx=np.maximum(a0-a,a-a1);dy=np.maximum(b0-b,b-b1);o=np.hypot(np.maximum(dx,0),np.maximum(dy,0));return np.where((dx<0)&(dy<0),np.minimum(-dx,-dy),o)
def topseams(r,cuff=None,pocket=False,yoke=True,sl=1.95):
    e=abs(r[:,0]);y=r[:,1];z=r[:,2];a=armt(r);ah=(e-1.55)+(y-5.75)*.12;d=np.where(y>4.15,abs(ah),9.);to=ah<0
    d=np.minimum(d,np.where(to&(y<4.3)&(e>.75),abs(z-.42),9.))
    if yoke:d=np.minimum(d,np.where(to&(z<.2),abs(y-4.78),9.));d=np.minimum(d,np.where(to&(y>5.2)&(e>.6),abs(z-.52),9.))
    if cuff:d=np.minimum(d,np.where(a>1.2,abs(a-cuff)*2.26,9.))
    if pocket:d=np.minimum(d,np.where(z>.3,box2d(r[:,0],y,.48,1.12,3.62,4.38),9.))
    return d
def pantseams(r):
    e=abs(r[:,0]);y=r[:,1];z=r[:,2];d=np.where(e>.35+.11*np.clip(-y,0,8),abs(z-.18-.02*y),9.);d=np.where((z<.9)&(e>.9+.13*np.clip(-y,0,7)),d,9.)
    d=np.minimum(d,np.where((z>.3)&(y>-.05),abs(r[:,0]-.20),9.));d=np.minimum(d,np.where((z>.5)&(y>-.35)&(y<=.0),abs(np.hypot(r[:,0]-.02,y)-.19)+9*(r[:,0]<0),9.))
    t=np.clip((.80-y)/.85,0,1);d=np.minimum(d,np.where((z>.2)&(y>-.05)&(y<.80),abs(e-(.98+.62*t))*.8,9.));d=np.minimum(d,np.where(z<-.1,box2d(e,y,.42,1.14,-.52,.22),9.));d=np.minimum(d,np.where((z<.1)&(y>0),abs(y-.42-.10*e),9.));d=np.minimum(d,abs(y-.80));return d
def shell(G,tags,hem=.17,hemt=.010,uvs=19.,seam=None):
    """two-sided cloth with rolled edges; tags(rest,d)->(rib mask)"""
    X,F,N,d=G['X'],G['F'],G['N'],G['d'];n=len(X);t=G['thick']+hemt*(1-sst(hem,hem+.02,d))-.008*np.exp(-((d-hem-.01)/.012)**2)+G.get('extra',0);ed=1-np.exp(-(d/.02)**2)*.55;O=X+N*(t*ed)[:,None];Ii=X-N*.004;A=np.zeros((2*n,16),f32);A[:,:3]=np.r_[G['rest'],G['rest']];A[:,10:12]=np.r_[G['uv'],G['uv']]*uvs;A[:,12]=np.r_[d,d];A[:,13]=np.r_[tags(G['rest'],d)]*2 if 0 else np.r_[tags(G['rest'],d),tags(G['rest'],d)]
    sd=seam(G['rest']) if seam else np.full(n,9.);O-=N*(.0055*np.exp(-(sd/.011)**2)-.0035*np.exp(-((sd-.024)/.016)**2))[:,None];A[:,14]=np.r_[sd,sd];b=G['bd'];f=np.r_[F,F[:,::-1]+n,np.stack([b[:,1],b[:,0],b[:,0]+n,b[:,1]+n],1)];Y=np.r_[O,Ii];return Y,normals(Y,f),A,tris(f)
