import sys,os,pickle,time;sys.path.insert(0,'/home/claude/hum')
import chars as CH,cloth as CL
from chars import *
from cast import ALL,EX
MORPH=sorted(f[:-7] for f in os.listdir(B+'targets/expression/units/caucasian') if f.endswith('.target') and 'platysma' not in f)
_cap={}
_pose0=CL.pose
def _pose(V,R):X,M=_pose0(V,R);_cap['R']=R;_cap['M']=M;_cap['V']=V;return X,M
CL.pose=_pose
Rt=ctypes.CDLL('/home/claude/cz/rt.so')
_g0=CL.garment
def garment(*a,**k):k['up']=0;return _g0(*a,**k)
CH.garment=garment
_e0=CH.eyemesh
import human as HU,inspect
_src=inspect.getsource(HU.eyemesh).replace('n,m=150,192','n,m=64,80');exec(_src,HU.__dict__);CH.eyemesh=HU.eyemesh
_src=inspect.getsource(CH.buttonshirt).replace('m=260','m=180').replace('for _ in range(2):f,mm','for _ in range(1):f,mm');assert 'm=180' in _src;exec(_src,CH.__dict__)
_src=inspect.getsource(CH.shoes).replace('nu,nv=130,65','nu,nv=90,45');exec(_src,CH.__dict__)
FING=[f'finger{f}-{k}' for f in(1,2,3,4,5) for k in(1,2,3)]
MT={}  # name -> index
def tshell(X,F,uvs=1.,m=2,thick=.02):
    """closed thin shell from a quad sheet"""
    N=normals(X,F);n=len(X);bd=border(F,n);f=np.r_[F,F[:,::-1]+n,np.stack([bd[:,1],bd[:,0],bd[:,0]+n,bd[:,1]+n],1)];Y=np.r_[X+N*thick*.5,X-N*thick*.5];A=np.zeros((2*n,16),f32);A[:,:3]=Y;A[:,12]=1;A[:,14]=9;return [Y,normals(Y,f),A,tris(f),m]
def gridmesh(P,wrap=True):
    k,m=P.shape[:2];I=np.arange(k*m).reshape(k,m)
    if wrap:f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4)
    else:f=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    return P.reshape(-1,3),f
def outward(X,f,c):
    n=normals(X,f)
    return f if (n*(X-c)).sum()>0 else f[:,::-1]
def tube(P,r,m,k=10,caps=True):
    P=np.asarray(P,float);T=nz(np.gradient(P,axis=0));u=nz(np.cross(T,[.03,1,.02]));v=np.cross(T,u);a=np.linspace(0,2*np.pi,k,endpoint=False);r=np.broadcast_to(r,len(P));G=P[:,None]+(u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None])*r[:,None,None]
    if caps:G=np.concatenate([P[:1,None]+0*G[:1],G,P[-1:,None]+0*G[-1:]])
    X,f=gridmesh(G);ct=np.repeat(np.concatenate([P[:1],P,P[-1:]]) if caps else P,k,0);f=outward(X,f,ct);A=np.zeros((len(X),16),f32);A[:,:3]=X;A[:,14]=9;return [X,normals(X,f),A,tris(f),m]
def headframe(c):
    V=c.V;rest=c.B['rest'];X=c.B['V'];return X,rest
def support(c,ys,nph=120,tilt=0.,pad=0.):
    """radius of the head (with ears left out) around a vertical axis at heights ys"""
    X=c.B['V'];r=c.B['rest'];k=(r[:,1]>7.15)&(c.B['A'][:,6]<.05)&(r[:,1]<9);Q=X[k];cx=np.array([Q[:,0].mean(),0,Q[:,2].min()*.5+Q[:,2].max()*.5-.05]);ph=np.arange(nph)*2*np.pi/nph;D=np.stack([np.sin(ph),0*ph,np.cos(ph)],1);R=[]
    for y in ys:
        yy=Q[:,1]-tilt*(Q[:,2]-cx[2]);s=np.abs(yy-y)<.11
        R.append(((Q[s]-cx)@D.T).max(0) if s.sum()>5 else np.full(nph,.01))
    R=np.array(R)
    for _ in range(3):R=(np.roll(R,1,1)+2*R+np.roll(R,-1,1))/4
    return cx,D,R+pad
def cap(c,m,puff=.10,band=.50,y0=None):
    """white cotton operator cap: tall band, soft pleated crown"""
    X=c.B['V'];r=c.B['rest'];top_=X[r[:,1]>7.5][:,1].max();y0=top_-.66 if y0 is None else y0;tl=-.16;ys=[y0,y0+.10,y0+.3,y0+.5,y0+band];cx,D,R=support(c,ys,160,tl,.075);P=[];ph=np.arange(160)*2*np.pi/160
    R=np.maximum(R,R[0]*.90)
    for j,(y,rr) in enumerate(zip(ys,R)):rr=rr*(.5)+R[0]*.5*(1-.03*j);P.append(cx+D*rr[:,None]+np.array([0,1,0])*(y+tl*(D[:,2:]*rr[:,None])))
    Rb=np.linalg.norm((P[-1]-cx)[:,[0,2]],axis=1);yt=max(top_+.10,ys[-1]+.16)
    fold=.022*np.sin(ph*17+np.sin(ph*3)*2)
    for s,h in((1.055,.05),(1.05,.14),(.98,.24),(.80,.32),(.55,.37),(.28,.39),(.02,.40)):
        rr=Rb*s*(1+fold*(s>.3)*min(1,(1.1-s)*4+.5));P.append(cx+D*rr[:,None]+np.array([0,1,0])*(ys[-1]+(yt-ys[-1])*h/.40+tl*(D[:,2:]*rr[:,None])+puff*0)[...])
    P=np.array(P);X_,f=gridmesh(P);at=X_
    for _ in range(1):f,mm,_p=cc(f,len(X_));X_=mm@X_
    f=outward(X_,f,cx+np.array([0,y0+.5,0]));o=tshell(X_,f,1,m,.03);c.capplane=(y0+.05,tl,cx[2]);o[2][:,10]=np.arctan2(o[0][:,0]-cx[0],o[0][:,2]-cx[2])*.9;o[2][:,11]=o[0][:,1];return [o]
def helmet(c,m,mt):
    """KP type fire helmet: shell, brim, comb"""
    X=c.B['V'];r=c.B['rest'];top_=X[r[:,1]>7.5][:,1].max();y0=top_-.74;cx,D,R=support(c,[y0+.12],160,0,.12);R=R[0];ph=np.arange(160)*2*np.pi/160;P=[];H=top_+.17-y0
    fr=np.clip(D[:,2],0,1);bk=np.clip(-D[:,2],0,1)
    for s,h in((1.30,-.08),(1.27,-.05),(1.13,.02),(1.06,.05),(1.02,.10),(1.,.30),(.95,.52),(.84,.72),(.66,.87),(.42,.96),(.18,.995),(.01,1.)):
        b=max(0,(s-1.02)/.28);rr=R*(s+b*(.18*bk+.05*fr));P.append(cx+D*rr[:,None]+np.array([0,1,0])*(y0+H*h-b*.20*bk+b*.03*fr)[:,None])
    X_,f=gridmesh(np.array(P))
    for _ in range(1):f,mm,_p=cc(f,len(X_));X_=mm@X_
    f=outward(X_,f,cx+np.array([0,y0+.3,0]));o=[tshell(X_,f,1,m,.03)];t=np.linspace(-1.25,1.35,26);zR=float(np.interp(0,ph,R));cr=np.stack([0*t+cx[0],y0+H*np.cos(t)**.8*1.0+.03+.06*np.cos(t),cx[2]+zR*np.sin(t)*1.0],1);o.append(tube(cr,.045*np.cos(t*.95)+.008,mt,10));s_=np.linspace(-1,1,24)
    ch=[];jx=.80
    for u in s_:ch.append([cx[0]+np.sin(u*1.5)*(.86),y0+.08-1.42*np.cos(u*1.5)**.8,cx[2]+.02+.42*np.cos(u*1.5)])
    o.append(tube(ch,.022,6,8));c.capplane=(y0+.0,0.,cx[2]);return o
def glasses(c,m,w=.235,h=.19,sq=3.,thick=.020,top=1.):
    o=[];E_=[eye(c.V,k) for k in 'lr'];a=np.linspace(0,2*np.pi,49);ce=[]
    X=c.B['V'];r=c.B['rest'];nose=X[np.argmin(np.linalg.norm(r-[0,7.20,1.52],axis=1))]
    for (q,rr),sg in zip(E_,(1,-1)):
        cc_=q+np.array([sg*.012,-.03,rr+.215]);ca,sa=np.cos(a),np.sin(a);px=np.sign(ca)*abs(ca)**(2/sq)*w;py=np.sign(sa)*abs(sa)**(2/sq)*h;py=np.where(py<0,py*1.05,py);L_=np.stack([cc_[0]+px,cc_[1]+py,cc_[2]-.10*abs(px*sg+.0)*0-.16*np.maximum(0,px*sg/w)**2*.9],1);rd=thick*(1+top*np.clip(py/h,0,1));o.append(tube(L_,rd,m,10,False));ce.append((cc_,L_))
        ear=X[np.argmin(np.linalg.norm(r-[sg*.80,7.28,.28],axis=1))];p0=L_[np.argmax(L_[:,0]*sg)]+[0,.07,0];p1=ear+np.array([sg*.05,.10,.05]);p2=p1+np.array([0,-.16,-.17]);t=np.linspace(0,1,14)[:,None];mid=(p0+p1)/2;mid[0]=sg*max(abs(mid[0]),abs(X[(abs(r[:,1]-7.35)<.1)&(r[:,2]>.55)&(r[:,2]<.9)][:,0]).max()+.04);o.append(tube(np.r_[(1-t)**2*p0+2*t*(1-t)*mid+t*t*p1,p2[None]],thick*.9,m,8))
    a_,b_=ce[0][0],ce[1][0];t=np.linspace(0,1,12)[:,None];p0=a_+[-w*.93,.05,0];p1=b_+[w*.93,.05,0];o.append(tube(p0*(1-t)+p1*t+np.array([0,.05,.03])*np.sin(np.pi*t),thick*.95,m,8));return o
def jacket(V1,sp,m,mt2):
    """suit jacket; shirt front, lapels and edges are resolved per pixel in rest space (pattern 7)"""
    ins=lambda r:np.minimum(np.minimum(neckf(r,.0),ry(r)+.30),(1.90-armt(r))*.8)
    G=garment(V1,ins,1.12,pin=lambda r:(neckf(r,.0)<.2)&(ry(r)>4.9),off=.11,steps=60,thick=.03,seed=sp['seed'],over=.10,smooth=90,bend=.5);r=G['rest'];fr=(r[:,2]>.1)&(armt(r)<.02);lw=np.clip((r[:,1]-2.3)/3.5,0,1.05);e=abs(r[:,0]);edge=.03+lw*.43;wd=.06+.46*np.sin(np.pi*np.clip((r[:,1]-2.2)/3.9,0,1))**.8;u=e-edge
    G['extra']=np.where(fr&(r[:,1]>2.2),.045*sst(-.06,.04,u)+.028*sst(wd+.03,wd-.05,u),.045)
    sm=lambda q:np.minimum(topseams(q,1.72,yoke=False),np.where((q[:,2]>.2)&(armt(q)<.02),np.minimum(box2d(abs(q[:,0]),q[:,1],.55,1.28,.62,.80),box2d(q[:,0],q[:,1],.66,1.12,3.75,3.84)),9.));o=[[*shell(G,lambda r,d:0*d,.12,seam=sm),m]];X=G['X']
    for y in(2.0,1.2):
        k=np.where(fr&(abs(r[:,0]-(.10))<.06))[0];q=k[np.argmin(abs(r[k,1]-y))];p=X[q]+G['N'][q]*.075;t=np.linspace(0,1,2)[:,None];o.append(tube(p+G['N'][q]*(t*.03),.055,6,16))
    return G,o
def tie(c,m,G):
    r=G['rest'];k=(abs(r[:,0])<.10)&(r[:,2]>.3)&(r[:,1]>1.5);Q=G['X'][k]+G['N'][k]*.05;ys=np.linspace(Q[:,1].max()+.17,Q[:,1].max()-2.9,40);z=np.array([Q[abs(Q[:,1]-y)<.2][:,2].max() for y in np.minimum(ys,Q[:,1].max()-.1)]);z=np.convolve(np.r_[[z[0]]*6,z,[z[-1]]*6],np.ones(13)/13,'valid')+.035;w=np.interp(np.linspace(0,1,40),[0,.03,.06,.09,1],[.10,.125,.085,.10,.24]);th=np.interp(np.linspace(0,1,40),[0,.05,.1,1],[.07,.08,.035,.02]);a=np.linspace(0,2*np.pi,20,endpoint=False);P=np.stack([np.stack([np.sign(np.cos(a))*abs(np.cos(a))**.7*w_,0*a+y,z_+np.sin(a)*t_],1) for y,z_,w_,t_ in zip(ys,z,w,th)]);X_,f=gridmesh(P);f=outward(X_,f,np.repeat(P.mean(1),20,0));A=np.zeros((len(X_),16),f32);A[:,:3]=X_;A[:,10]=X_[:,0];A[:,11]=X_[:,1];A[:,12]=1;A[:,14]=9;return [[X_,normals(X_,f),A,tris(f),m]]
class Actor:
    """a library character, rigged for animation"""
    def __init__(s,name,spec,lv=1,strands=22000):
        fn=f'/home/claude/cz/cache/{name}_{lv}.pkl'
        if os.path.exists(fn):s.__dict__.update(pickle.load(open(fn,'rb')))
        else:s.build(spec,lv,strands);os.makedirs('/home/claude/cz/cache',exist_ok=True);pickle.dump(s.__dict__,open(fn,'wb'))
        s.name=name;s.init()
    def build(s,sp,lv,ns):
        sp=dict(sp,full=1);suit=sp.get('suit')
        c=Char(sp,lv);r_0=c.B['rest'];wr=sp.get('wear','knit')
        if wr=='shirt':c.cov|=np.minimum(np.minimum(neckf(r_0,-.06),r_0[:,1]-.4),(1.95-armt(r_0))*.8)>.13
        R=dict(_cap['R']);M={k:v.copy() for k,v in _cap['M'].items()};Vb=_cap['V'];mats_=dict(c.m);outfit=[list(o) for o in c.o if o[4]!=7]
        ex=[]
        if sp.get('cap'):ex+=cap(c,12);mats_[12]=mat(dict(MATS['tee'],c=sp['cap'],seam=0,st=0,rib=0))
        if sp.get('helmet'):ex+=helmet(c,13,14);mats_[13]=envm((.50,.50,.47),.34,21,k=.7,c2=(.16,.14,.12),metal=.35);mats_[14]=envm((.42,.33,.14),.3,21,metal=.8)
        if sp.get('glasses'):g=dict(sp['glasses']);col=g.pop('c',(.03,.018,.012));ro=g.pop('ro',.18);ex+=glasses(c,15,**g);mats_[15]=envm(col,ro,20)
        if suit:
            G,o=jacket(c.V,sp,16,17);ex+=o;ex+=tie(c,17,G);mats_[16]=mat(dict(MATS['wool'],c=suit,sc=60,sh=.25,pt=7,c2=sp['cloth']['c']));mats_[17]=mat(dict(c=sp.get('tie',(.16,.02,.025)),pt=2,sc=40,ro=.5,sh=.2));JK=G
        outfit+=ex
        s.sp=q=np.zeros(64,f32);k=sp['skin'];q[:3]=k['c'];q[3]=k.get('mel',.5);q[4]=k.get('red',.5);q[5]=k['age'];q[6]=k.get('oil',.5);q[7]=k.get('freck',.05);q[8]=k.get('stub',.5);q[9:12]=k['lip'];q[13]=sp['seed'];q[14]=1;q[15]=k.get('pore',1);q[16]=k.get('mole',.1);q[17:20]=k.get('hc',(.03,.02,.015));q[20]=k.get('scalp',.5);q[21]=k.get('bump',1)
        mt=np.zeros((24,16),f32);i=sp['iris'];mt[1,:12]=[*i[0],.05,.03,0,1,i[2] if len(i)>2 else .36,*i[1],.8]
        for a,b in mats_.items():
            if a<24:mt[a]=b
        s.mt=mt;S_,w=rig();order=[];bones=S_['bones']
        def add(b):
            if b in order:return
            p=bones[b]['parent'];p and add(p);order.append(b)
        [add(b) for b in bones];s.order=order;s.par=[order.index(bones[b]['parent']) if bones[b]['parent'] else -1 for b in order];J=joints(Vb);s.H=np.array([J[bones[b]['head']] for b in order]);s.T=np.array([J[bones[b]['tail']] for b in order]);s.R0={k:np.asarray(v) for k,v in R.items()};s.Mr=np.stack([M.get(b,np.eye(4)) for b in order])
        # M of bones that carry no weights
        for j,b in enumerate(order):
            if b not in M:
                P_=s.Mr[s.par[j]] if s.par[j]>=0 else np.eye(4);L_=np.eye(4);r_=s.R0.get(b,np.eye(3));L_[:3,:3]=r_;L_[:3,3]=s.H[j]-r_@s.H[j];s.Mr[j]=P_@L_
        nv=len(c.V);Wm=np.zeros((nv,len(order)),f32)
        for j,b in enumerate(order):
            if b in w:a=np.array(w[b],float).reshape(-1,2);Wm[a[:,0].astype(int),j]=a[:,1]
        Wm[Wm.sum(1)==0,order.index('head')]=1;F,Ms,uv,rest=topo(lv);W1=Ms@Wm[:13380]
        # face bones just follow the head: expressions come from the sculpted targets
        hi=order.index('head');sub=[j for j,b in enumerate(order) if j!=hi and s._under(j,hi)];W1[:,hi]+=W1[:,sub].sum(1);W1[:,sub]=0
        leg=[j for j,b in enumerate(order) if b.startswith(('upperleg','lowerleg','foot','toe'))];arm=[j for j,b in enumerate(order) if b.startswith(('lowerarm','wrist','finger','metac'))]
        def top4(W):i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);v=v/np.maximum(v.sum(1,keepdims=True),1e-9);return i.astype(np.uint16),v.astype(f32)
        P,N,A,Fq,Mi,Jn,Wt,Kd=[],[],[],[],[],[],[],[];n=0
        def push(p,nn,a,f,m,W,kd):
            nonlocal n
            j,v=top4(W);P.append(p);N.append(nn);A.append(a);Fq.append(np.asarray(f)+n);Mi.append(np.full(len(f),m,np.uint8));Jn.append(j);Wt.append(v);Kd.append(np.full(len(p),kd,np.uint8));n+=len(p)
        Xb=c.B['V'];cov=c.cov.copy();T=tris(F)
        if suit:cov|=(rest[:,1]<4.4)&(armt(rest)<1.9)
        T=T[~cov[T].all(1)];push(Xb,c.B['N'],c.B['A'],T,0,W1,0);s.nb=len(Xb);s.bF=T.astype(np.int32)
        T0=tris(F);T0=T0[cov[T0].all(1)];T0=T0[(rest[T0][:,:,1]>.9).all(1)];A0=np.zeros((len(Xb),16),f32);A0[:,:3]=rest;A0[:,10:12]=uv*19;A0[:,12]=1;A0[:,14]=9;u0=np.unique(T0);mp0=np.zeros(len(Xb),int);mp0[u0]=np.arange(len(u0));push((Xb-c.B['N']*.15)[u0],c.B['N'][u0],A0[u0],mp0[T0],16 if suit else 2,W1[u0],2)
        s._dq=None;tb=cKDTree(Xb);tr=cKDTree(rest);eyes=0;s.eyes=[]
        for o in outfit:
            q,nn,a,f,m=o[:5];on=m in(2,4,16) and len(a)>1500 and np.abs(a[:,1]).max()>.5 and tr.query(a[:400,:3])[0].max()<.35
            if suit and m==2 and on:   # the shirt only shows in the jacket opening and at the cuffs
                kv=neckf(a[:,:3],-.06)<.22;f=f[kv[f].all(1)]
            if suit and (m==4 and on):kv=a[:,1]<.15;f=f[kv[f].all(1)]
            if suit and m in(3,) :continue
            if suit and m in(4,5,11) and q[:,1].mean()>-2 and not on:continue
            if on:
                hn=len(a)//2;inn=(f>=hn).all(1)&(a[:,12][f]>.55).all(1);f=f[~inn]
            d,i=(tr.query(a[:,:3],k=8,workers=2) if on else tb.query(q,k=6,workers=2));ww=1/(d+.05)**1.5;ww/=ww.sum(1,keepdims=True);Wq=np.einsum('nk,nkj->nj',ww,W1[i])
            if m in(2,3,16,17):
                up_=q[:,1]>-99;ht=sst(.9,.0,a[:,1] if on else q[:,1]*0+9.)[:,None]*(.55 if m==16 else .8)*0;sm=Wq[:,leg].sum(1);Wq[:,order.index('root')]+=sm*.45;Wq[:,leg]*=.55
            if on and m in(2,16):
                e_=np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1),axis=0);nn_=len(a);Ad=sparse.csr_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(nn_,nn_));dg=np.maximum(np.asarray(Ad.sum(1)).ravel(),1)[:,None]
                for _ in range(8):Wq=.5*Wq+.5*(Ad@Wq)/dg
                wc=(np.exp(-(np.maximum(abs(abs(a[:,0])-.85)-.15,0)/.45)**2-(np.maximum(abs(a[:,1]-3.70)-.65,0)/.50)**2)*sst(.1,.5,a[:,2])*(armt(a[:,:3].astype(float))<.02))[:,None]
                if m==2 and not suit:   # loose sweater: drape a smooth front over the chest instead of hugging it
                    from scipy import ndimage as ndi
                    hn=len(q)//2;Q=np.asarray(q[:hn],float);c_=.04;y0=a[:hn,1].min()-.5;nq=vnorm(Q,f[(f<hn).all(1)]) if False else None
                    fr=(a[:hn,2]>.15)&(armt(a[:hn,:3].astype(float))<.05);gx=((Q[:,0]+3)/c_).round().astype(int).clip(0,149);yb=Q[:,1].min();gy=((Q[:,1]-yb)/c_).round().astype(int);H=np.full((gy.max()+1,150),-9.)
                    np.maximum.at(H,(gy[fr],gx[fr]),Q[fr,2]);bad=H<-8;ix=ndi.distance_transform_edt(bad,return_distances=False,return_indices=True);H=H[tuple(ix)]
                    D_=ndi.gaussian_filter(ndi.grey_dilation(ndi.gaussian_filter(H,1.5),size=(25,19),mode='nearest'),(11,9),mode='nearest');Z=ndi.map_coordinates(D_,[(Q[:,1]-yb)/c_,(Q[:,0]+3)/c_],order=1,mode='nearest')
                    w_=sst(1.55,1.0,abs(a[:hn,0]))*sst(1.6,2.5,a[:hn,1])*sst(5.3,4.6,a[:hn,1])*sst(.15,.75,a[:hn,2])*fr;dz=(w_*(Z-Q[:,2]))[:,None]*np.array([0,0,1.]);q=np.asarray(q,float).copy();q[:hn]+=dz;q[hn:2*hn]+=dz
                    s._dq=(cKDTree(Q[fr]),dz[fr,2])
                    print('drape',dz[:,2].min(),dz[:,2].max(),a[:hn,1].min(),a[:hn,1].max())
                    wc=wc*0+(sst(1.9,1.2,abs(a[:,0]))*sst(1.3,2.2,a[:,1])*sst(5.5,4.8,a[:,1])*sst(-.2,.3,a[:,2])*(armt(a[:,:3].astype(float))<.05))[:,None]
                for _ in range((25 if sp.get('wear')=='knit' else 12) if m==2 and not suit else 140):q=q+((Ad@q)/dg-q)*(.6*wc)
            if m==3 and not on and len(q)<400 and getattr(s,'_dq',None) is not None:q=q+np.array([0,0,1.],q.dtype)*s._dq[1][s._dq[0].query(q.mean(0))[1]]
            if m in(2,16,3):
                sh_=[j for j,b in enumerate(order) if b.startswith(('clavicle','shoulder','upperarm'))];ex_=abs(a[:,0]) if on else np.zeros(len(q));kf=(sst(.75,1.45,ex_)*1. if on else 0*ex_)[:,None];mv=(Wq[:,sh_]*(1-kf)).sum(1);Wq[:,sh_]*=kf;Wq[:,order.index('spine01')]+=mv
            if on and m in(2,4,16):Wq[len(a)//2:]=Wq[:len(a)//2]
            if m in(3,17):Wq[:,arm]=0
            if m in(8,9,10,12,13,14,15) or (m==6 and sp.get('helmet') and q[:,1].mean()>5.5):Wq=np.zeros((len(q),len(order)),f32);Wq[:,hi]=1
            if m in(5,6) and q[:,1].mean()<-5:
                sd='L' if q[:,0].mean()>0 else 'R';Wq=np.zeros((len(q),len(order)),f32);fo=order.index(f'foot.{sd}');tj=order.index(f'toe1-1.{sd}') if f'toe1-1.{sd}' in order else fo;z=q@nz(s.toe(sd)-s.ank(sd));z0=s.ank(sd)@nz(s.toe(sd)-s.ank(sd));L_=np.linalg.norm(s.toe(sd)-s.ank(sd));u=sst(.55*L_,1.0*L_,z-z0);Wq[:,fo]=1-u;Wq[:,tj]=u
            if m==1:s.eyes.append((n,n+len(q)))
            kd=1 if m in(8,9) else 2;push(q,nn,a,f,m,Wq,kd)
            if m==8:Kd[-1][:len(q)//2]=3
            if m==9:Kd[-1][:1800]=3
        s.P=np.concatenate(P).astype(f32);s.N=np.concatenate(N).astype(f32);s.A=np.concatenate(A).astype(f32);s.F=np.concatenate(Fq).astype(np.int32);s.M=np.concatenate(Mi);s.J=np.concatenate(Jn);s.W=np.concatenate(Wt);s.K=np.concatenate(Kd)
        # facial morphs on the posed head
        Rh=s.Mr[hi][:3,:3];s.mo={};base_V=Vb
        for k_ in MORPH:
            V2=express(Vb.copy(),dict(macro=sp['macro'],ex={k_:1.}));d=(Ms@(V2-Vb)[:13380])@Rh.T;i=np.where(np.abs(d).max(1)>2e-4)[0];s.mo[k_]=(i,d[i].astype(f32))
        s.jawv=np.argsort(np.linalg.norm(rest-np.array([0,6.38,1.25]),axis=1))[:60]
        # hair: scalp hair rides rigidly with the head, brows/lashes/beard follow the face
        H=c.H;rg=np.random.default_rng(5);s.h0=[];s.h1=[];cp=getattr(c,'capplane',None)
        for Pq,Rq,Sq in zip(H.P,H.R,H.S):
            k=len(Sq);K=len(Pq)//k;Pq=Pq.reshape(k,K,3);Rq=Rq.reshape(k,K)
            if Rq.max()<.00013 and k>=8000:continue
            face=(k<2000 and Pq[:,0,1].mean()<c.ec[1]+.33) or (sp.get('beard') and k==sp['beard']['n']);keep=np.arange(k)
            if not face and cp is not None:keep=np.where((Pq[:,:,1]-cp[1]*(Pq[:,:,2]-cp[2])).max(1)<cp[0]+.06)[0]
            mx=2600 if face else ns*(sp.get('dens',1.));sc=1.
            if len(keep)>mx:sc=(len(keep)/mx)**.5*1.05;keep=rg.choice(keep,int(mx),replace=False)
            kk=np.unique(np.linspace(0,K-1,min(K,6 if face else 10)).astype(int));q=(Pq[keep][:,kk].astype(f32),(Rq[keep][:,kk]*sc*1.1).astype(f32),Sq[keep].astype(f32));(s.h1 if face else s.h0).append(q)
        s.h1b=[]
        for q in s.h1:s.h1b.append(tb.query(q[0][:,0])[1])
        s.ec=np.array([eye(c.V,k)[0] for k in'lr']);s.spec=sp;s.sole=float(s.P[s.K==2][:,1].min())
    def _under(s,j,h):
        while j>=0:
            if j==h:return True
            j=s.par[j]
        return False
    def ank(s,d):return (s.Mr[s.order.index(f'foot.{d}')]@np.r_[s.H[s.order.index(f'foot.{d}')],1])[:3]
    def toe(s,d):j=s.order.index(f'foot.{d}');return (s.Mr[j]@np.r_[s.T[j],1])[:3]
    def init(s):
        s.ix={b:i for i,b in enumerate(s.order)};s.Mri=np.linalg.inv(s.Mr);s.hl=None
        up_=lambda b,e=0:(s.H if e==0 else s.T)[s.ix[b]]
        s.len={}
        for d in'LR':
            a,b,c=up_(f'upperarm01.{d}'),up_(f'lowerarm01.{d}'),up_(f'wrist.{d}');s.len['a'+d]=(np.linalg.norm(b-a),np.linalg.norm(c-b));a,b,c=up_(f'upperleg01.{d}'),up_(f'lowerleg01.{d}'),up_(f'foot.{d}');s.len['l'+d]=(np.linalg.norm(b-a),np.linalg.norm(c-b))
        s.hip=(up_('upperleg01.L')+up_('upperleg01.R'))/2;s.legh=s.hip[1]-s.sole
def envm(c,ro=.6,pt=20,sc=1.,c2=(.1,.1,.1),k=.3,bump=.0,metal=0.,em=0.,f0=.04):m=np.zeros(16,f32);m[:3]=c;m[3]=ro;m[4]=f0;m[6]=pt;m[7]=sc;m[8:11]=c2;m[11]=k;m[12]=bump;m[13]=metal;m[14]=em;return m

# ---------- animation state -> deformed mesh
r_=lambda ax,d:rot(ax,np.radians(d))
XA,YA,ZA=(1,0,0),(0,1,0),(0,0,1)
def yawm(a):c,q=np.cos(a),np.sin(a);return np.array([[c,0,q],[0,1,0],[-q,0,c]])
def frame2(d,n):d=nz(d);n=n-d*(n@d);n=nz(n);return np.stack([d,n,np.cross(d,n)],1)
class Pose:
    """everything in world decimetres. yaw 0 faces +z"""
    def __init__(s,pos=(0,0,0),yaw=0.):
        s.pos=np.array(pos,float);s.yaw=yaw;s.drop=0.;s.hipoff=np.zeros(3);s.pel=np.zeros(3);s.spine=np.zeros(3);s.neck=np.zeros(3);s.look=None;s.lookw=.75;s.hand={};s.foot={};s.arm={'L':(26,8,18),'R':(26,8,18)};s.curl={'L':1.45,'R':1.45};s.point={'L':0,'R':0};s.ex={};s.gaze=None;s.breath=0.;s.blink=0.;s.shrug=0.
def solve_pose(a,p):
    """bone matrices (world) for a pose"""
    nb=len(a.order);ix=a.ix;R={k:v.copy() for k,v in a.R0.items()};H=a.H;Y=yawm(p.yaw);G=np.zeros((nb,4,4));root=Y@(r_(ZA,p.pel[2])@r_(YA,p.pel[1])@r_(XA,p.pel[0]))
    base=np.array([p.pos[0],p.pos[1]-a.sole,p.pos[2]]);hip=a.hip;pel=base+Y@(hip*[0,0,0]+p.hipoff)+np.array([0,hip[1]-p.drop,0])
    M0=np.eye(4);M0[:3,:3]=root;M0[:3,3]=pel-root@hip;done={}
    sb=['spine05','spine04','spine03','spine02','spine01'];w=[.1,.2,.25,.25,.2]
    for b,k in zip(sb,w):R[b]=r_(YA,p.spine[1]*k)@r_(ZA,p.spine[2]*k)@r_(XA,(p.spine[0]-(1.2*p.breath if b in('spine02','spine03') else 0))*k)
    for d,g in(('L',1),('R',-1)):R[f'clavicle.{d}']=r_(ZA,g*(-4.5+p.shrug+1.0*p.breath))
    def mat_(j):
        if j in done:return done[j]
        b=a.order[j];P_=mat_(a.par[j]) if a.par[j]>=0 else M0
        L_=np.eye(4)
        if b in R:L_[:3,:3]=R[b];L_[:3,3]=H[j]-R[b]@H[j]
        done[j]=P_@L_;return done[j]
    pt=lambda M,q:M[:3,:3]@q+M[:3,3]
    for d,g in(('L',1),('R',-1)):
        # leg
        if d in p.foot:
            t=p.foot[d];j=ix[f'upperleg01.{d}'];PM=mat_(a.par[j]);h=pt(PM,H[j]);k0=H[ix[f'lowerleg01.{d}']];an=H[ix[f'foot.{d}']];l1,l2=a.len['l'+d];tg=np.asarray(t['p'],float);v=tg-h;D=np.linalg.norm(v);D2=min(D,(l1+l2)*.9985);v=v/max(D,1e-6);kn=Y@yawm(np.radians(t.get('yaw',0)+g*6))@np.array([0,0,1.]);kn=kn-v*(kn@v);kn=nz(kn) if np.linalg.norm(kn)>1e-3 else Y@np.array([0,.0,1.]);c=np.clip((l1*l1+D2*D2-l2*l2)/(2*l1*D2),-1,1);K=h+v*(l1*c)+kn*(l1*np.sqrt(1-c*c));A_=h+v*D2
            d0=k0-H[j];e0=an-k0;ax0=np.array([1.,0,0]);axw=nz(np.cross(kn,K-h)*1.);axw=np.cross(v,kn);axw=-nz(axw)
            if axw@(Y@np.array([1,0,0]))<0:axw=-axw
            Ru=frame2(K-h,axw)@frame2(d0,ax0).T;R[f'upperleg01.{d}']=PM[:3,:3].T@Ru;done={k:v_ for k,v_ in done.items() if not a._under(k,j)};jl=ix[f'lowerleg01.{d}'];PL=mat_(a.par[jl]);Rl=frame2(A_-K,axw)@frame2(e0,ax0).T;R[f'lowerleg01.{d}']=PL[:3,:3].T@Rl;done={k:v_ for k,v_ in done.items() if not a._under(k,jl)}
            jf=ix[f'foot.{d}'];PF=mat_(a.par[jf]);Fw=Y@yawm(np.radians(t.get('yaw',0)+g*6))@r_(XA,t.get('pitch',0.));R[f'foot.{d}']=PF[:3,:3].T@Fw@np.eye(3);done={k:v_ for k,v_ in done.items() if not a._under(k,jf)}
            tp=t.get('toe',0.)
            if tp:
                for f in range(1,6):
                    for b in(f'toe{f}-1.{d}',):
                        if b in ix:R[b]=r_(XA,-tp)
    nk=p.neck.copy()
    if p.look is not None:
        j=ix['neck01'];PM=mat_(a.par[j]);jh=ix['head'];hp=pt(PM,H[jh])+np.array([0,.9,0]);v=PM[:3,:3].T@(np.asarray(p.look,float)-hp);v=nz(v);ya=np.degrees(np.arctan2(v[0],v[2]));pi_=-np.degrees(np.arcsin(np.clip(v[1],-1,1)));nk=nk+np.array([np.clip(pi_,-32,38)*p.lookw,np.clip(ya,-72,72)*p.lookw,0])
    for b,k in zip(('neck01','neck02','neck03','head'),(.18,.20,.22,.40)):R[b]=r_(YA,nk[1]*k)@r_(ZA,nk[2]*k)@r_(XA,nk[0]*k)
    for d,g in(('L',1),('R',-1)):
        j=ix[f'upperarm01.{d}'];jl=ix[f'lowerarm01.{d}'];jw=ix[f'wrist.{d}'];S0,E0,W0=H[j],H[jl],H[jw];PM=mat_(a.par[j]);S=pt(PM,S0);l1,l2=a.len['a'+d];d0=E0-S0;f0=W0-E0;n0=np.cross(d0,np.array([0,0,1.]));pn0=np.cross(H[ix[f'finger2-1.{d}']]-W0,H[ix[f'finger5-1.{d}']]-W0)*-g;hd0=H[ix[f'finger3-1.{d}']]-W0
        if d in p.hand:
            t=p.hand[d];tg=np.asarray(t['p'],float);v=tg-S;D=np.linalg.norm(v);D2=np.clip(D,abs(l1-l2)+.2,(l1+l2)*.992);v=v/max(D,1e-6);po=Y@np.asarray(t.get('pole',(g*.55,-.75,-.45)),float);po=po-v*(po@v);po=nz(po);c=np.clip((l1*l1+D2*D2-l2*l2)/(2*l1*D2),-1,1);E=S+v*(l1*c)+po*(l1*np.sqrt(1-c*c));Wp=S+v*D2;nw=np.cross(E-S,Wp-E);nw=nz(nw) if np.linalg.norm(nw)>1e-4 else nz(np.cross(E-S,Y@np.array([0,0,1.])))
        else:
            ab,fl,el=p.arm[d];T_=PM[:3,:3]
            u=r_(XA,-fl)@r_(ZA,-g*0.)@np.array([g*np.sin(np.radians(ab-16)),-np.cos(np.radians(ab-16)),0.]);u=nz(u);ax=nz(np.cross(u,np.array([-g*.35,0,1.])));fo=rot(ax,np.radians(el))@u;E=S+T_@u*l1;Wp=E+T_@fo*l2;nw=T_@ax
        Ru=frame2(E-S,nw)@frame2(d0,n0).T;R[f'upperarm01.{d}']=PM[:3,:3].T@Ru;done={k:v_ for k,v_ in done.items() if not a._under(k,j)};PL=mat_(a.par[jl]);Rl=frame2(Wp-E,nw)@frame2(f0,n0).T
        if d in p.hand and 'dir' in p.hand[d]:
            t=p.hand[d];hw=frame2(np.asarray(t['dir'],float),np.asarray(t['palm'],float))@frame2(hd0,pn0).T
            # twist of the forearm: half the roll between elbow and hand
            q=Rl.T@hw;ax=nz(f0);tw=np.degrees(2*np.arctan2((np.array([q[2,1]-q[1,2],q[0,2]-q[2,0],q[1,0]-q[0,1]])/2)@ax,1+(np.trace(q)-1)/2+1e-6));tw=np.clip(tw,-110,110)
        else:hw=None;tw=-g*(-10)*-1.
        R[f'lowerarm01.{d}']=PL[:3,:3].T@Rl@rot(nz(f0),np.radians(tw*.25));done={k:v_ for k,v_ in done.items() if not a._under(k,jl)};R[f'lowerarm02.{d}']=rot(nz(f0),np.radians(tw*.45));PW=mat_(a.par[jw])
        R[f'wrist.{d}']=PW[:3,:3].T@hw if hw is not None else rot(nz(f0),np.radians(tw*.3))@rot(np.cross(hd0,pn0),np.radians(6.))
        done={k:v_ for k,v_ in done.items() if not a._under(k,jw)}
        cu=p.curl[d];po_=p.point[d];pn=nz(pn0)
        for f,an_ in((2,13),(3,17),(4,21),(5,25)):
            for k,m in((1,1.),(2,1.35),(3,.8)):
                b=f'finger{f}-{k}.{d}';v=a.T[ix[b]]-H[ix[b]];c_=cu
                if f==2:c_=cu*(1-po_)+.12*po_
                elif po_:c_=cu*(1-po_)+3.3*po_
                R[b]=rot(np.cross(v,pn),np.radians(min(an_*m*c_,92)))@(rot(pn,np.radians(-g*(f-3.2)*-6.5*max(0,1-c_*.35))) if k==1 else np.eye(3))
        for k,an_ in((1,0),(2,9),(3,12)):
            b=f'finger1-{k}.{d}';v=a.T[ix[b]]-H[ix[b]];c_=max(cu,2.*po_);R[b]=rot(np.cross(v,pn),np.radians(an_*c_))@(rot(nz(hd0),np.radians(g*9*max(0,c_-1)))if k==1 else np.eye(3))
    return np.stack([mat_(j) for j in range(nb)])
class Inst:
    """one performer on set (own copy of an Actor, own renderer objects)"""
    def __init__(s,a,mb,swap=None,lowhair=1.):
        s.a=a;s.mb=mb;s.o=Rt.newobj();s.h=None;s.fh=[];s.prev=None;m=a.mt.copy()
        for k,v in (swap or {}).items():m[k,:3]=v
        Rt.mats(P(C(m)),mb,len(m));s.first=True;s.hb=s._hair(a.h0,lowhair);s.Hp=None;s.face=False;s.Mp=None
    def _hair(s,hs,low=1.):
        if not hs:return None
        o=Rt.newobj();s._up(o,hs);return o
    def _up(s,o,hs,P_=None):
        pp=[];rr=[];off=[0];ss=[]
        for i,(p,r,q) in enumerate(hs):
            p=p if P_ is None else P_[i];pp.append(p.reshape(-1,3));rr.append(r.ravel());k=p.shape[1];off+=list(off[-1]+k*np.arange(1,len(p)+1));ss.append(q)
        Rt.hair(o,P(C(np.concatenate(pp))),P(C(np.concatenate(rr))),P(np.array(off,np.int32)),P(C(np.concatenate(ss))),len(off)-1)
    def set(s,p,face=False,fp=None):
        """p: Pose now"""
        a=s.a;G_=solve_pose(a,p);hi=a.ix['head'];K=np.einsum('nij,njk->nik',G_,a.Mri);P0=a.P;ex=dict(p.ex);bl=p.blink
        if bl>0:
            for k in('eye-left-closure','eye-right-closure'):ex[k]=max(ex.get(k,0),bl)
            for k in('eye-left-opened-up','eye-right-opened-up','eye-left-slit','eye-right-slit'):
                if k in ex:ex[k]*=1-bl
        if ex:
            P0=P0.copy()
            for k,w in ex.items():
                if abs(w)>1e-3:i,d=a.mo[k];P0[i]+=d*w
            dj=(P0[a.jawv]-a.P[a.jawv]).mean(0);low=a.K==1;P0[low]+=dj*1.55
        M34=K[:,:3,:].astype(f32);n=len(P0);oP=np.zeros((n,3),f32);oN=np.zeros((n,3),f32);Rt.skinv(P(C(P0)),P(C(a.N)),P(a.J),P(C(a.W)),n,P(C(M34)),P(oP),P(oN))
        if not hasattr(a,'sg'):
            r0=np.zeros((n,3),f32);Rt.vnorm(P(C(a.P)),P(a.F),len(a.F),n,P(r0));d_=(r0*a.N).sum(1);a.sg=np.where((np.abs(d_)>.75)&((a.K==2)|(a.K==0)),np.sign(d_),0).astype(f32)
            for e0,e1 in a.eyes:a.sg[e0:e1]=0
        nb=np.zeros((n,3),f32);Rt.vnorm(P(C(oP)),P(a.F),len(a.F),n,P(nb));ok=a.sg!=0;oN[ok]=nb[ok]*a.sg[ok][:,None];A=a.A
        # eyes
        Hm=K[hi];s.Hm=Hm;A=a.A.copy() if s.first or True else a.A
        for e,(n0,n1) in enumerate(a.eyes):
            c=Hm[:3,:3]@a.ec[e]+Hm[:3,3];z0=nz(a.A[n0,7:10]);zr=Hm[:3,:3]@z0
            tgt=p.gaze if p.gaze is not None else p.look
            if tgt is None:z=zr
            else:
                fw=Hm[:3,:3]@nz(np.array([0,0,1.]));z=nz(np.asarray(tgt,float)-c);an=np.arccos(np.clip(z@fw,-1,1));mx=np.radians(30)
                if an>mx:z=nz(fw*np.cos(mx)+nz(z-fw*(z@fw))*np.sin(mx))
            x0=a.A[n0,4:7];Re=frame2(z,Hm[:3,:3]@x0)@frame2(z0,x0).T;oP[n0:n1]=((a.P[n0:n1]-a.ec[e])@Re.T+c);oN[n0:n1]=a.N[n0:n1]@Re.T;A[n0:n1,4:7]=Re@x0;A[n0:n1,7:10]=z
        if s.first:Rt.mesh(s.o,P(C(oP)),P(C(oN)),P(C(A)),n,P(a.F),P(a.M),len(a.F),s.mb,P(a.sp));s.first=False
        Rt.deform(s.o,P(C(oP)),P(C(oN)),P(C(s.prev if s.prev is not None else oP)),P(C(A)));s.prev=oP
        def xf(M):return np.concatenate([M[:3,0],M[:3,1],M[:3,2],M[:3,3]]).astype(f32)
        Hp=s.Hp if s.Hp is not None else Hm
        if s.hb is not None:Rt.xform(s.hb,P(xf(Hm)),P(xf(Hp)))
        if a.h1:
            if s.h is None:s.h=Rt.newobj();s.face_done=False
            if face or not s.face_done:
                dl=[(P0[i]-a.P[i])[:,None] for i in a.h1b];s._up(s.h,a.h1,[(q[0]+d).astype(f32) for q,d in zip(a.h1,dl)]);s.face_done=True
            Rt.xform(s.h,P(xf(Hm)),P(xf(Hp)))
        s.Hp=Hm;s.G=G_;s.K=K
    def jawline(s):
        if not hasattr(s.a,'_jl'):t=s.a.K==1;y=s.a.P[t][:,1];s.a._jl=(y.min()+y.max())/2
        return s.a._jl
    def objs(s):return [o for o in(s.o,s.hb,s.h) if o is not None]
    def joint(s,b,tail=False):j=s.a.ix[b];return s.G[j][:3,:3]@(s.a.T if tail else s.a.H)[j]+s.G[j][:3,3]
    def headpt(s,off=(0,0,0)):return s.Hm[:3,:3]@(s.a.ec.mean(0)+np.asarray(off))+s.Hm[:3,3]
