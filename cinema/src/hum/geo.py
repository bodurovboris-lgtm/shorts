"""CC0 MakeHuman base mesh + shape targets -> posed, subdivided human geometry. Units: decimetres, y up, face +z."""
import numpy as np,json,os,re,glob,functools
from scipy import sparse
B='/home/claude/hum/src/mh/makehuman/data/'
@functools.lru_cache(None)
def base():
    f='/home/claude/hum/out/base.npz'
    if not os.path.exists(f):
        V=[];T=[];F=[];FT=[];G=[];names=[];g=-1
        for l in open(B+'3dobjs/base.obj'):
            if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
            elif l.startswith('vt '):T.append([float(x) for x in l.split()[1:3]])
            elif l.startswith('g '):
                n=l.split()[1]
                if n not in names:names.append(n)
                g=names.index(n)
            elif l.startswith('f '):
                a=[x.split('/') for x in l.split()[1:]]
                if len(a)==3:a.append(a[2])
                F.append([int(x[0])-1 for x in a]);FT.append([int(x[1])-1 if len(x)>1 and x[1] else 0 for x in a]);G.append(g)
        np.savez(f,V=np.array(V),T=np.array(T),F=np.array(F),FT=np.array(FT),G=np.array(G),names=np.array(names))
    d=np.load(f);return {k:d[k] for k in d.files}
@functools.lru_cache(None)
def target(p):
    i=[];d=[]
    for l in open(p):
        if l[0]=='#':continue
        a=l.split()
        if len(a)==4:i.append(int(a[0]));d.append([float(x) for x in a[1:]])
    return np.array(i,int),np.array(d).reshape(-1,3)
def tri(x,lo,mid,hi):   # 0..1 -> weights
    return {lo:max(0,1-2*x),hi:max(0,2*x-1),mid:1-max(0,1-2*x)-max(0,2*x-1)}
def macro(V,gender=1.,age=.5,muscle=.5,weight=.5,height=.5,prop=.7,race=(0,0,1),cup=.5,firm=.5,kid=0.):
    """gender 1=male; age .5=25y 1=90y"""
    W={'male':gender,'female':1-gender,'young':(1-max(0,2*age-1))*(1-kid),'old':max(0,2*age-1),'baby':0,'child':kid,'african':race[0],'asian':race[1],'caucasian':race[2]}
    W.update(tri(muscle,'minmuscle','averagemuscle','maxmuscle'));W.update(tri(weight,'minweight','averageweight','maxweight'))
    W.update({'minheight':max(0,1-2*height),'maxheight':max(0,2*height-1),'idealproportions':max(0,2*prop-1),'uncommonproportions':max(0,1-2*prop)})
    W.update(tri(cup,'mincup','averagecup','maxcup'));W.update(tri(firm,'minfirmness','averagefirmness','maxfirmness'))
    for p in glob.glob(B+'targets/macrodetails/**/*.target',recursive=True)+(glob.glob(B+'targets/breast/*cup*.target') if gender<.5 else []):
        t=os.path.basename(p)[:-7].split('-');w=1.
        for k in t:
            if k=='universal':continue
            w*=W.get(k,0)
        if w>1e-4:i,d=target(p);V[i]+=w*d
    return V
def detail(V,D):
    """{'nose/nose-hump':.3} positive = second name of the pair, sides with lr: {'eyes/*-eye-scale':..}"""
    P=[('decr','incr'),('down','up'),('in','out'),('backward','forward'),('concave','convex'),('compress','uncompress')]
    for k,w in D.items():
        for s in (['l','r'] if '*' in k else ['']):
            q=B+'targets/'+k.replace('*',s)
            if os.path.exists(q+'.target'):i,d=target(q+'.target');V[i]+=w*d;continue
            for a,b in P:
                if os.path.exists(f'{q}-{a}.target') and os.path.exists(f'{q}-{b}.target'):
                    i,d=target(f'{q}-{b if w>0 else a}.target');V[i]+=abs(w)*d;break
            else:raise KeyError(k)
    return V
def asym(V,seed,amt):
    r=np.random.default_rng(seed)
    for p in sorted(glob.glob(B+'targets/asym/asym-*.target')):
        w=max(0,r.normal(0,amt))*(.45 if '-eye-' in p else 1)
        if w>0:i,d=target(p);V[i]+=w*d
    return V
# ---------- skeleton
@functools.lru_cache(None)
def rig():
    s=json.load(open(B+'rigs/default.mhskel'));w=json.load(open(B+'rigs/default_weights.mhw'))['weights'];return s,w
def joints(V):
    s,_=rig();return {k:V[np.array(v)].mean(0) for k,v in s['joints'].items()}
def rot(ax,a):
    ax=np.asarray(ax,float);ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def pose(V,R):
    """R: bone -> 3x3 world-space rotation about the bone head, applied down the hierarchy (linear blend skinning)"""
    s,w=rig();J=joints(V);M={}
    def get(b):
        if b in M:return M[b]
        p=s['bones'][b]['parent'];P=get(p) if p else np.eye(4);h=J[s['bones'][b]['head']];L=np.eye(4)
        if b in R:L[:3,:3]=R[b];L[:3,3]=h-R[b]@h
        M[b]=P@L;return M[b]
    acc=np.zeros((len(V),4,4));tot=np.zeros(len(V))
    for b,lst in w.items():
        a=np.array(lst,float).reshape(-1,2);i=a[:,0].astype(int);np.add.at(acc,i,a[:,1][:,None,None]*get(b));np.add.at(tot,i,a[:,1])
    o=tot<1e-6;acc[o]=np.eye(4);tot[o]=1;acc/=tot[:,None,None];Vh=np.c_[V,np.ones(len(V))]
    return np.einsum('nij,nj->ni',acc,Vh)[:,:3],M
# ---------- Catmull-Clark on quads, carries any per-vertex attributes; uv subdivided separately (linear edges on seams)
def cc(F,n,linear=False):
    """returns (new faces, sparse matrix new_from_old, parent face index)"""
    nf=len(F);E=np.sort(np.stack([F,np.roll(F,-1,1)],-1).reshape(-1,2),1);key=E[:,0]*n+E[:,1];u,inv=np.unique(key,return_inverse=True);ne=len(u);e0,e1=u//n,u%n
    fe=inv.reshape(-1,4);deg=np.array([len(set(f)) for f in F]) if False else None
    FP=sparse.csr_matrix((np.full(nf*4,.25),(np.repeat(np.arange(nf),4),F.ravel())),(nf,n))
    EM=sparse.csr_matrix((np.full(2*ne,.5),(np.r_[np.arange(ne),np.arange(ne)],np.r_[e0,e1])),(ne,n))
    cnt=np.bincount(inv,minlength=ne)
    if linear:EP=EM;VP=sparse.identity(n,format='csr')
    else:
        EF=sparse.csr_matrix((np.ones(nf*4),(inv,np.repeat(np.arange(nf),4))),(ne,nf));bd=cnt!=2
        D=sparse.diags(np.where(bd,0,.25));EP=sparse.diags(np.where(bd,1,.5))@EM+D@EF@FP
        val=np.bincount(F.ravel(),minlength=n).astype(float);VF=sparse.csr_matrix((np.ones(nf*4),(F.ravel(),np.repeat(np.arange(nf),4))),(n,nf))
        VE=sparse.csr_matrix((np.ones(2*ne),(np.r_[e0,e1],np.r_[np.arange(ne),np.arange(ne)])),(n,ne));nv=np.maximum(np.asarray(VE.sum(1)).ravel(),1)
        isb=np.zeros(n,bool);isb[e0[bd]]=1;isb[e1[bd]]=1;ok=(~isb)&(val>2)
        VP=sparse.diags(np.where(ok,1/np.maximum(val,1)**2,0))@VF@FP+sparse.diags(np.where(ok,2/nv**2,0))@VE@EM+sparse.diags(np.where(ok,(val-3)/np.maximum(val,1),1.))
        be=sparse.diags(bd.astype(float));nb=np.maximum(np.asarray((VE@be).sum(1)).ravel(),1);keep=isb
        VB=sparse.diags(np.where(keep,.5,0))+sparse.diags(np.where(keep,.5/nb,0))@VE@be@EM;VP=sparse.diags(np.where(keep,0,1.))@VP+VB
    M=sparse.vstack([VP,EP,FP]).tocsr();i=np.arange(nf);fp=n+ne+i;e=n+fe
    N=np.stack([np.stack([F[:,k],e[:,k],fp,e[:,(k-1)%4]],1) for k in range(4)],1).reshape(-1,4);return N,M,np.repeat(i,4)
def normals(V,F):
    n=np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]]);N=np.zeros_like(V)
    for k in range(4):np.add.at(N,F[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
