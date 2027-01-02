"""character -> .glb : quad-derived mesh, 163-joint skeleton with skin weights, facial morph targets, PBR maps"""
from cast import *
import numba as nb,struct,json as js,io
X=ctypes.CDLL('/home/claude/hum/ptx.so')
@nb.njit(cache=True)
def raster(uv,T,S,I,W):
    for t in range(len(T)):
        a,b,c=uv[T[t,0]]*S,uv[T[t,1]]*S,uv[T[t,2]]*S;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9:continue
        x0=max(0,int(min(a[0],b[0],c[0])-.5));x1=min(S-1,int(max(a[0],b[0],c[0])+.5));y0=max(0,int(min(a[1],b[1],c[1])-.5));y1=min(S-1,int(max(a[1],b[1],c[1])+.5))
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+.5;py=y+.5;u=((px-a[0])*(c[1]-a[1])-(c[0]-a[0])*(py-a[1]))/d;v=((b[0]-a[0])*(py-a[1])-(px-a[0])*(b[1]-a[1]))/d
                if u>=-.02 and v>=-.02 and u+v<=1.02:I[y,x]=t;W[y,x,0]=1-u-v;W[y,x,1]=u;W[y,x,2]=v
def corner(lv):
    b=base();k=list(b['names']).index('body');F=b['F'][b['G']==k];FT=b['FT'][b['G']==k];T=b['T'];n=13380;nt=len(T)
    for _ in range(lv):F,m,_p=cc(F,n);n=m.shape[0];FT,mt,_p=cc(FT,nt,True);nt=mt.shape[0];T=mt@T
    key=F.ravel().astype(np.int64)*nt+FT.ravel();u,i=np.unique(key,return_inverse=True);return u//nt,T[u%nt],i.reshape(-1,4)
def bakemaps(c,S=2048):
    sp=c.sp;c_=c.B;vi,uv,f=corner(1);F,M,_,rest=topo(1);B1=body(c.V,1);A=B1['A'];r=B1['rest'];h=sp.get('hair') or {};A[:,8]=jaw(r)*sp.get('male',0)*(1-np.clip(A[:,6]*3,0,1));A[:,9]=sst(.55,1,scalp(r,h.get('front',8.02),h.get('temple',0),sp['seed'],h.get('soft',.07),h.get('nape',6.55),h.get('side',7.02))*(1-A[:,6])*(r[:,1]>6.3))*sst(-.05,.1,.95-r[:,2]+1.2*(r[:,1]>7.6));Ac=A[vi];T=tris(f).astype(np.int64);uvp=np.c_[uv[:,0],1-uv[:,1]];I=-np.ones((S,S),np.int32);W=np.zeros((S,S,3));raster(uvp,T,S,I,W);ok=I>=0;t=T[I[ok]];w=W[ok][...,None];At=(Ac[t]*w).sum(1).astype(f32);P0=r[vi];e1=P0[T[:,1]]-P0[T[:,0]];e2=P0[T[:,2]]-P0[T[:,0]];d1=uv[T[:,1]]-uv[T[:,0]];d2=uv[T[:,2]]-uv[T[:,0]];tn=nz(e1*d2[:,1:]-e2*d1[:,1:])*np.sign(d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1])[:,None];n=nz(np.cross(e1,e2));bt=nz(np.cross(n,tn));g=I[ok];m=ok.sum();o=[np.zeros((m,k),f32) for k in(3,1,3,1)];X.bake(P(C(At)),P(C(tn[g])),P(C(bt[g])),P(C(n[g])),int(m),*[P(q) for q in o])
    def img(q,fill,k):
        im=np.full((S,S,k),fill,f32);im[ok]=q;d=ok.astype(np.uint8)
        for _ in range(3):
            e=cv2.dilate(d,np.ones((3,3)))>0;b_=cv2.blur(im*d[...,None],(3,3)).reshape(S,S,k)/np.maximum(cv2.blur(d.astype(f32),(3,3)),1e-6)[...,None];new=e&(d==0);im[new]=b_[new];d=e.astype(np.uint8)
        return im
    srgb=lambda x:np.clip(np.where(x<.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055),0,1);al=img(srgb(o[0]),.5,3);ro=img(o[1],.5,1);no=img(o[2]*.5+.5,.5,3);he=img(o[3],0,1);return al,ro,no,he
def params_to(Xl,sp):
    k=sp['skin'];q=np.zeros(64,f32);q[:3]=k['c'];q[3]=k.get('mel',.5);q[4]=k.get('red',.5);q[5]=k['age'];q[6]=k.get('oil',.5);q[7]=k.get('freck',.05);q[8]=k.get('stub',.5);q[9:12]=k['lip'];q[13]=sp['seed'];q[14]=1;q[15]=k.get('pore',1);q[16]=k.get('mole',.1);q[17:20]=k.get('hc',(.03,.02,.015));q[20]=k.get('scalp',.5);q[21]=1;Xl.params(P(q),P(np.zeros((32,16),f32)))
class G:
    def __init__(s):s.b=bytearray();s.v=[];s.a=[];s.im=[];s.tx=[0,0,0]
    def raw(s,d,tg=None):
        while len(s.b)%4:s.b.append(0)
        v=dict(buffer=0,byteOffset=len(s.b),byteLength=len(d));tg and v.update(target=tg);s.b+=d;s.v.append(v);return len(s.v)-1
    def acc(s,x,ty,ct,tg=None,mm=False):
        x=np.ascontiguousarray(x);a=dict(bufferView=s.raw(x.tobytes(),tg),componentType=ct,count=len(x),type=ty)
        if mm:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        s.a.append(a);return len(s.a)-1
MORPH=sorted(f[:-7] for f in os.listdir(B+'targets/expression/units/caucasian') if f.endswith('.target'))
def export(n,path):
    sp=dict(ALL[n],full=1);c=Char(sp,1);sp=ALL[n];H=c.H;c.sp=sp;params_to(X,sp);al,ro,no,he=bakemaps(c)
    V=base()['V'].copy();V=macro(V,**sp['macro']);V=detail(V,sp.get('detail',{}));V=asym(V,sp['seed'],sp.get('asym',.25));V=detail(V,{'armslegs/*-upperarm-shoulder-muscle':-.7,'armslegs/*-upperarm-fat':-.35});s,w=rig();J=joints(V);bn=list(s['bones']);order=[]
    def add(b):
        if b in order:return
        p=s['bones'][b]['parent'];p and add(p);order.append(b)
    [add(b) for b in bn];Wm=np.zeros((len(V),len(order)),f32)
    for j,b in enumerate(order):
        if b in w:a=np.array(w[b],float).reshape(-1,2);Wm[a[:,0].astype(int),j]=a[:,1]
    Wm[Wm.sum(1)==0,order.index('head')]=1;vi,uv,f=corner(1);F,M,_,rest=topo(1);P0=M@V[:13380];N0=normals(P0,F);W1=M@Wm[:13380]
    def top4(W):i=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,i,1);v=v/np.maximum(v.sum(1,keepdims=True),1e-9);return i.astype(np.uint16),v.astype(f32)
    g=G();sc=.1;oy=-P0[:,1].min();pos=lambda q:((q+[0,oy,0])*sc).astype(f32);mats=[];prims=[];
    def image(im,q=93):e=cv2.imencode('.jpg',(np.clip(im,0,1)*255).astype(np.uint8)[...,::-1] if im.shape[2]==3 else im,[1,q])[1].tobytes();g.im.append(dict(bufferView=g.raw(e),mimeType='image/jpeg'));return len(g.im)-1
    mr=np.dstack([np.ones_like(ro[...,0]),ro[...,0],0*ro[...,0]]);ia,ir,ino=image(al),image(mr),image(no);mats.append(dict(name='skin',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=1),metallicFactor=0),normalTexture=dict(index=2)))
    srgbl=lambda x:[float(v) for v in x]+[1.]
    for nm,col,r_ in [('eye',(.9,.9,.9),.1),('top',c.m[2][:3],.8),('button',c.m[3][:3],.3),('trousers',c.m[4][:3],.85),('shoe',c.m[5][:3],.35),('sole',c.m[6][:3],.6),('teeth',(.8,.75,.64),.2),('gum',(.46,.145,.125),.3),('metal',(.62,.58,.5),.2),('hair',(1,1,1),.45)]:mats.append(dict(name=nm,doubleSided=True,pbrMetallicRoughness=dict(baseColorFactor=srgbl(col),metallicFactor=0,roughnessFactor=r_)))
    ji,jw=top4(W1[vi]);cov=c.cov;T=tris(f);T=T[~cov[vi[T]].all(1)];at=dict(POSITION=g.acc(pos(P0[vi]),'VEC3',5126,34962,True),NORMAL=g.acc(N0[vi].astype(f32),'VEC3',5126,34962),TEXCOORD_0=g.acc(np.c_[uv[:,0],1-uv[:,1]].astype(f32),'VEC2',5126,34962),JOINTS_0=g.acc(ji,'VEC4',5123,34962),WEIGHTS_0=g.acc(jw,'VEC4',5126,34962));tg=[]
    for k in MORPH:
        V2=express(V.copy(),dict(macro=sp['macro'],ex={k:1.}));d=(M@(V2-V)[:13380])[vi]*sc;tg.append(dict(POSITION=g.acc(d.astype(f32),'VEC3',5126,34962,True)))
    meshes=[dict(name=n+'_body',primitives=[dict(attributes=at,indices=g.acc(T.astype(np.uint32).ravel(),'SCALAR',5125,34963),material=0,targets=tg)],weights=[0.]*len(MORPH),extras=dict(targetNames=MORPH))]
    # everything worn was simulated in the relaxed pose: bring it back to bind pose through the nearest body vertex
    Vp=c.V;Xp=M@Vp[:13380];tr=cKDTree(Xp);trr=cKDTree(rest);prm=[];big=set();leg=[j for j,b in enumerate(order) if b.startswith(('upperleg','lowerleg','foot','toe'))]
    def local(q):
        i=tr.query(q,workers=2)[1];return i
    # local frames from rest/posed edge pairs
    def frames(Q,Fq):a=Q[Fq[:,2]]-Q[Fq[:,0]];b=Q[Fq[:,3]]-Q[Fq[:,1]];nn=nz(np.cross(a,b));t=nz(a);return np.stack([t,np.cross(nn,t),nn],2)
    vf=np.zeros(len(Xp),int);vf[F.ravel()]=np.repeat(np.arange(len(F)),4);Ra=frames(Xp,F)[vf];Rb=frames(P0,F)[vf];mi={1:1,2:2,3:3,4:4,5:5,6:6,8:7,9:8,10:8,11:9}
    for q,nn,a,fq,m in c.o:
        if m==7:continue
        on=m in(2,4) and len(a)>1500 and np.abs(a[:,1]).max()>.5 and trr.query(a[:400,:3])[0].max()<.2;d,i=(trr.query(a[:,:3],k=6,workers=2) if on else tr.query(q,k=6,workers=2));ww=1/(d+.02);ww/=ww.sum(1,keepdims=True);loc=np.einsum('nkji,nkj->nki',Ra[i],q[:,None]-Xp[i]);b=(np.einsum('nkij,nkj->nki',Rb[i],loc)+P0[i]);b=(b*ww[...,None]).sum(1);Wq=(W1[i]*ww[...,None]).sum(1)
        if m in(2,3):Wq[:,order.index('root')]+=Wq[:,leg].sum(1);Wq[:,leg]=0
        if m in(1,8,9,10):Wq=np.zeros((len(q),len(order)),f32);Wq[:,order.index('head')]=1
        ff=fq if m!=2 else fq;ji,jw=top4(Wq);Q4=None;nq=np.zeros_like(b);cr=np.cross(b[ff[:,1]]-b[ff[:,0]],b[ff[:,2]]-b[ff[:,0]]);[np.add.at(nq,ff[:,k],cr) for k in range(3)];nq=nz(nq);prm.append(dict(attributes=dict(POSITION=g.acc(pos(b),'VEC3',5126,34962,True),NORMAL=g.acc(nq.astype(f32),'VEC3',5126,34962),JOINTS_0=g.acc(ji,'VEC4',5123,34962),WEIGHTS_0=g.acc(jw,'VEC4',5126,34962)),indices=g.acc(np.ascontiguousarray(ff).astype(np.uint32).ravel(),'SCALAR',5125,34963),material=mi[m]))
        if m==1:prm[-1]['attributes']['TEXCOORD_0']=g.acc(np.c_[.5+a[:,0]/2.3,.5-a[:,1]/2.3].astype(f32),'VEC2',5126,34962)
        if m in(2,4) and len(a)>1500:prm[-1]['attributes']['TEXCOORD_0']=g.acc((a[:,10:12]*c.m[m][7]/8).astype(f32),'VEC2',5126,34962)
    def tex(im,q=92):g.tx.append(dict(source=image(im,q)));return len(g.tx)-1
    S=512;yy,xx=np.mgrid[0:S,0:S];u=((xx+.5)/S-.5)*2.3;v=-((yy+.5)/S-.5)*2.3;rr=np.hypot(u,v)/.415;an=np.arctan2(v,u);rg=np.random.default_rng(sp['seed']);fib=sum(np.sin(an*k+rg.uniform(0,6.3)+rr*rg.uniform(-2,2)) for k in rg.integers(18,90,22))/22**.5*.5+.5;i1,i2=np.array(sp['iris'][0]),np.array(sp['iris'][1]);pu=sp['iris'][2] if len(sp['iris'])>2 else .36;co=sst(pu+.22,pu+.06,rr)[...,None];irc=(i1*(1-co)+i2*co)*(.45+1.3*np.clip(fib,0,1)[...,None])*2.2;irc*=(1-.8*sst(.8,1.,rr))[...,None];irc*=sst(pu-.02,pu+.03,rr)[...,None];lb=sst(1.1,.94,rr)[...,None];vein=np.array([.68,.62,.58])*(1-np.array([.05,.25,.25])*sst(1.3,2.4,rr)[...,None]);srgb_=lambda x:np.clip(x,0,1)**(1/2.2);mats[1]['pbrMetallicRoughness'].update(baseColorTexture=dict(index=tex(srgb_(vein*(1-lb)+irc*lb),95)),baseColorFactor=[1,1,1,1],roughnessFactor=.06)
    def tile(pt):
        S=256;y,x=np.mgrid[0:S,0:S]/S*8.;cu,cv=x%1,y%1
        if pt==2:o=(np.floor(x)+np.floor(y))%2;h=np.where(o>0,np.sin(np.pi*cu),np.sin(np.pi*cv));dx=np.where(o>0,np.cos(np.pi*cu)*.3,0);dy=np.where(o>0,0,np.cos(np.pi*cv)*.3)
        elif pt==3:k_=abs(cu-.5)*2;q=(cv+(1-k_)*.5)%1;h=np.sin(np.pi*q)*(1-.6*k_**2);dx=(cu-.5)*.5;dy=np.cos(np.pi*q)*.25
        else:q=(cu+cv)%1;h=np.sin(np.pi*q);dx=dy=np.cos(np.pi*q)*.2
        N_=np.dstack([dx*.5+.5,-dy*.5+.5,np.ones_like(h)]);return np.repeat((.78+.22*h)[...,None],3,2),N_
    for q_,mm in((2,c.m[2]),(4,c.m[4])):
        b_,nn_=tile(int(mm[6]));mats[q_]['pbrMetallicRoughness']['baseColorTexture']=dict(index=tex(b_));mats[q_]['normalTexture']=dict(index=tex(nn_),scale=.7)
    hv=rest[:,1]>7.0;A0,B0=Xp[hv],P0[hv];a0,b0=A0.mean(0),B0.mean(0);U_,_s,Vt=np.linalg.svd((A0-a0).T@(B0-b0));Rk=(Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U_.T))])@U_.T)
    off_=0;ps=[];k0=0
    for Pq,Rq,Sq in zip(H.P,H.R,H.S):
        ns=len(Sq);K=len(Pq)//ns;Pq=Pq.reshape(ns,K,3);Rq=Rq.reshape(ns,K);mx=9000 if ns>20000 else ns;
        if ns==9000 and Rq.max()<.00013:continue   # skin down, invisible at this scale
        pick=rg.choice(ns,min(ns,mx),replace=False);kk=np.unique(np.linspace(0,K-1,min(K,9 if K<40 else 14)).astype(int));q=Pq[pick][:,kk];wd=Rq[pick][:,kk]*min(14.,max(1.,.75*ns/len(pick)))*1.0;T_=nz(np.gradient(q,axis=1));ct=c.ec+np.array([0,.25,-.9]);sd=nz(np.cross(T_,q-ct));L_=q-sd*wd[...,None];R_=q+sd*wd[...,None];v=np.stack([L_,R_],2).reshape(-1,3);nn=nz(np.repeat((q-ct)[:,:,None],2,2).reshape(-1,3));k_=len(kk);I=(np.arange(len(pick)*k_*2).reshape(len(pick),k_,2));f_=np.concatenate([np.stack([I[:,:-1,0],I[:,:-1,1],I[:,1:,1]],-1).reshape(-1,3),np.stack([I[:,:-1,0],I[:,1:,1],I[:,1:,0]],-1).reshape(-1,3)]);col=np.repeat(np.clip(np.exp(-Sq[pick][:,:3]*2.6)*.42,0.004,1),k_*2,0);ps.append((v,nn,f_+k0,col));k0+=len(v)
    v,nn,f_,col=[np.concatenate(z) for z in zip(*ps)];v=(v-a0)@Rk.T+b0;nn=nn@Rk.T;wj=np.zeros((len(v),4),f32);wj[:,0]=1;jj=np.zeros((len(v),4),np.uint16);jj[:,0]=order.index('head');meshes_h=dict(name=n+'_hair',primitives=[dict(attributes=dict(POSITION=g.acc(pos(v),'VEC3',5126,34962,True),NORMAL=g.acc(nn.astype(f32),'VEC3',5126,34962),COLOR_0=g.acc(col.astype(f32),'VEC3',5126,34962),JOINTS_0=g.acc(jj,'VEC4',5123,34962),WEIGHTS_0=g.acc(wj,'VEC4',5126,34962)),indices=g.acc(f_.astype(np.uint32).ravel(),'SCALAR',5125,34963),material=10)])
    meshes.append(dict(name=n+'_outfit_eyes_teeth',primitives=prm));meshes.append(meshes_h);nodes=[];H={b:pos(J[s['bones'][b]['head']]) for b in order}
    for b in order:p=s['bones'][b]['parent'];nodes.append(dict(name=b,translation=[float(x) for x in H[b]-(H[p] if p else 0)]))
    for j,b in enumerate(order):
        p=s['bones'][b]['parent']
        if p:nodes[order.index(p)].setdefault('children',[]).append(j)
    ibm=np.tile(np.eye(4,dtype=f32),(len(order),1,1));
    for j,b in enumerate(order):ibm[j,3,:3]=-H[b]
    k=len(order);nodes+=[dict(name=n+'_body',mesh=0,skin=0),dict(name=n+'_outfit',mesh=1,skin=0),dict(name=n+'_hair',mesh=2,skin=0)];doc=dict(asset=dict(version='2.0',generator='human library (MakeHuman CC0 base)'),scene=0,scenes=[dict(nodes=[0,k,k+1,k+2])],nodes=nodes,meshes=meshes,materials=mats,skins=[dict(joints=list(range(k)),inverseBindMatrices=g.acc(ibm.reshape(-1,16),'MAT4',5126),skeleton=0)],samplers=[dict(wrapS=10497,wrapT=10497,magFilter=9729,minFilter=9987)],textures=[dict(source=ia,sampler=0),dict(source=ir,sampler=0),dict(source=ino,sampler=0)]+[dict(x,sampler=0) for x in g.tx[3:]],images=g.im,accessors=g.a,bufferViews=g.v)
    while len(g.b)%4:g.b.append(0)
    doc['buffers']=[dict(byteLength=len(g.b))];j=js.dumps(doc,default=lambda o:o.tolist() if hasattr(o,'tolist') else str(type(o))).encode();j+=b' '*(-len(j)%4);open(path,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(g.b))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(g.b),0x004E4942)+g.b);return al,ro,no,he
if __name__=='__main__':
    os.makedirs('glb',exist_ok=True)
    for n in sys.argv[1:]:
        t=time.time();al,ro,no,he=export(n,f'glb/{n}.glb');cv2.imwrite(f'glb/{n}_maps.jpg',np.hstack([cv2.resize(x,(900,900)) for x in((al*255).astype(np.uint8)[...,::-1],cv2.cvtColor((ro*255).astype(np.uint8),8),(no*255).astype(np.uint8)[...,::-1],cv2.cvtColor((np.clip(he*60+.6,0,1)*255).astype(np.uint8),8))]),[1,90]);print(n,round(time.time()-t),os.path.getsize(f'glb/{n}.glb')/1e6)
