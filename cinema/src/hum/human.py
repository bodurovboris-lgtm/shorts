import numpy as np,cv2,ctypes,time,sys
from scipy.spatial import cKDTree
from geo import *
L=ctypes.CDLL('/home/claude/hum/pt.so');f32=np.float32
def P(a):return a.ctypes.data_as(ctypes.c_void_p)
def C(a,t=f32):return np.ascontiguousarray(a,t)
MK={k:cv2.imread(f'/home/claude/hum/src/mp/src/mpfb/data/textures/mpfb_{k}.jpg',0) for k in('lips','inside-mouth','fingernails','toenails','ears','eyelids','face','aureolae')}
def samp(im,uv):
    im=im.astype(f32)/255;x=np.clip(uv[:,0]*im.shape[1]-.5,0,im.shape[1]-1.01);y=np.clip((1-uv[:,1])*im.shape[0]-.5,0,im.shape[0]-1.01);i=x.astype(int);j=y.astype(int);a=x-i;b=y-j
    return (im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b
def sst(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def tris(F):return np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]])
@functools.lru_cache(None)
def topo(lv):
    """subdivision operators are the same for every character"""
    b=base();F=b['F'][b['G']==list(b['names']).index('body')];n=13380;M=None;FT=b['FT'][b['G']==list(b['names']).index('body')];T=b['T'];nt=len(T)
    for _ in range(lv):
        F,m,_p=cc(F,n);n=m.shape[0];M=m if M is None else m@M;FT,mt,_p=cc(FT,nt,True);nt=mt.shape[0];T=mt@T
    uv=np.zeros((n,2));uv[F.ravel()]=T[FT.ravel()];rest=M@b['V'][:13380];return F,M,uv,rest
def body(V,lv):
    F,M,uv,rest=topo(lv);X=M@V[:13380];N=normals(X,F);A=np.zeros((len(X),16),f32);A[:,:3]=rest
    for k,n in((3,'lips'),(4,'inside-mouth'),(6,'ears'),(7,'eyelids')):A[:,k]=samp(cv2.GaussianBlur(MK[n],(0,0),3 if n!='lips' else 2.),uv)
    A[:,5]=np.maximum(samp(MK['fingernails'],uv),samp(MK['toenails'],uv));A[:,10:12]=uv;return dict(V=X,F=F,N=N,A=A,uv=uv,rest=rest)
def jaw(r):   # beard growth area in rest space
    e=abs(r[:,0]);y=r[:,1];z=r[:,2]
    low=sst(7.02,6.80,y-.50*np.clip(e-.25,0,1))*sst(6.17,6.36,y+.17*z-.0)*sst(.05,.35,z)
    mu=np.exp(-((y-6.755)/.075)**2)*sst(.36,.28,e)*sst(1.3,1.45,z);ch=low*sst(6.72,6.58,y-.75*np.clip(e-.22,0,1))+low*sst(.42,.62,e)
    return np.clip(np.maximum(mu,np.minimum(ch,1)),0,1)*sst(.84,.76,e)
def eye(V,side,gaze=(0,0)):
    b=base();g=list(b['names']).index(f'helper-{side}-eye');i=np.unique(b['F'][b['G']==g]);Q=V[i];lo,hi=Q.min(0),Q.max(0);c=(lo+hi)/2;r=(hi-lo)[:2].mean()/2;nm=list(b['names']);m=[]
    for k in(1,2):   # seat the eyeball in the middle of the lid opening
        j=np.unique(b['F'][b['G']==nm.index(f'helper-{side}-eyelashes-{k}')]);d=np.linalg.norm(b['V'][j]-b['V'][i].mean(0),axis=1);j=j[d<np.sort(d)[10]];q=V[j];m.append(q[np.argsort(abs(q[:,0]-c[0]))[:4],1].mean())
    o=(m[0]+m[1])/2+.05*r-c[1];c=c.copy();c[1]+=np.clip(o,-.16*r,.16*r);return c,r
def eyemesh(c,r,z,sid):
    z=z/np.linalg.norm(z);x=np.cross([0,1,0],z);x/=np.linalg.norm(x);y=np.cross(z,x);n,m=150,192;th=np.linspace(0,1,n)**1.25*np.pi*.72;ph=np.arange(m)*2*np.pi/m;T,Ph=np.meshgrid(th,ph,indexing='ij')
    rr=np.sin(T);bul=.085*sst(.475,.20,rr)*(T<1.5);R=1+bul;q=np.stack([R*np.sin(T)*np.cos(Ph),R*np.sin(T)*np.sin(Ph),R*np.cos(T)],-1).reshape(-1,3)
    I=np.arange(n*m).reshape(n,m);a=I[:-1];b_=I[1:];F=np.stack([a,b_,np.roll(b_,-1,1),np.roll(a,-1,1)],-1).reshape(-1,4);W=c+r*(q[:,:1]*x+q[:,1:2]*y+q[:,2:]*z);N=normals(W,F);N[:m]=z
    if (N*(W-c)).sum()<0:N=-N
    A=np.zeros((len(W),16),f32);A[:,:3]=q;A[:,3]=sid;A[:,4:7]=x;A[:,7:10]=z;return W,N,A,F
class Strands:
    def __init__(s):s.P=[];s.R=[];s.n=[];s.S=[]
    def add(s,P,R,S):   # P (ns,k,3) R (ns,k) S (ns,5)
        ns,k=P.shape[:2];s.P.append(P.reshape(-1,3));s.R.append(np.broadcast_to(R,(ns,k)).ravel());s.n+= [k]*ns;s.S.append(np.broadcast_to(S,(ns,5)))
    def up(s):
        if not s.n:L.hair(None,None,None,None,0);return
        L.hair(P(C(np.concatenate(s.P))),P(C(np.concatenate(s.R))),P(np.r_[0,np.cumsum(s.n)].astype(np.int32)),P(C(np.concatenate(s.S))),len(s.n))
def melanin(eu,ph=0.):return np.array([eu*.50+ph*.187,eu*.73+ph*.4,eu*1.18+ph*1.05])
def rect(c,t,w,h,col,p):
    c=np.array(c,float);d=np.array(t,float)-c;d/=np.linalg.norm(d);u=np.cross([0,1,0],d);u/=np.linalg.norm(u);v=np.cross(d,u);return [*c,*(u*w/2),*(v*h/2),*(np.array(col)*p)]
KEL={'w':(1.,.80,.60),'n':(1.,.95,.88),'c':(.80,.90,1.)}
def studio(kind,c):
    c=np.array(c,float)
    if kind=='soft':return [rect(c+[-6.5,3.9,9.5],c,4.,4.,KEL['n'],12.5),rect(c+[9,1.5,7],c,6,8,KEL['c'],1.1),rect(c+[5,6,-8],c,3,6,KEL['n'],3.2),rect(c+[-7,4,-8],c,2.5,6,KEL['n'],2.),rect(c+[-1.5,10,2],c,4,4,KEL['n'],3.5)],[.05,.055,.06,.11,.12,.135,0.13,0]
    if kind=='full':l,e=studio('soft',c);return l+[rect(c+[.01,34,0],c+[0,0,0],70,70,KEL['n'],.28)],e
    if kind=='window':return [rect(c+[-11,2,2.5],c,7,10,KEL['c'],6.0),rect(c+[7,5,-8],c,2.5,5,KEL['w'],5.0)],[.03,.028,.026,.05,.052,.058,0.07,0]
    if kind=='sun':return [rect(c+[8,11,9],c,1.9,1.9,KEL['w'],105.)],[.26,.25,.22,.48,.60,.82,0.07,0]
    if kind=='top':return [rect(c+[1,11,4],c,4,4,KEL['w'],9.),rect(c+[-6,2,-9],c,2.5,6,KEL['c'],7.)],[.018,.018,.022,.03,.033,.042,0.07,0]
def aces(x):x=x*np.array(1.);return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def atrous(D,A,N):
    """edge-aware smoothing of demodulated irradiance only: pores, colour and highlights stay untouched"""
    cov=A.mean(2);I=np.where(cov[...,None]>1e-3,D/np.maximum(A,1e-3),0).astype(f32);w=(cov>.03).astype(f32);k=np.array([1,4,6,4,1],f32)/16;nn=N/np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6);g=cv2.GaussianBlur(I.mean(2)*w,(0,0),4.)/np.maximum(cv2.GaussianBlur(w,(0,0),4.),1e-3);sn=cv2.GaussianBlur(nn,(0,0),1.)
    for it in range(5):
        st=1<<it;S=np.zeros_like(I);W=np.zeros_like(w)
        for a in range(-2,3):
            for b in range(-2,3):
                M=np.float32([[1,0,-b*st],[0,1,-a*st]]);sh=lambda X:cv2.warpAffine(X,M,(X.shape[1],X.shape[0]),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
                q=k[a+2]*k[b+2]*sh(w)*np.exp(-((sh(sn)-sn)**2).sum(2)/.018-((sh(g)-g)/(.34*g+.03))**2);W+=q;S+=sh(I)*q[...,None]
        I=S/np.maximum(W,1e-6)[...,None]
    return I*A
def shot(eye_,tgt,fov,W,H,spp,ap=0,focus=None,seed=1,den=True):
    e=np.array(eye_,float);t=np.array(tgt,float);z=t-e;D=np.linalg.norm(z);z/=D;x=np.cross(z,[0,1,0]);x/=np.linalg.norm(x);y=np.cross(x,z);c=np.r_[e,x,y,z,np.tan(np.radians(fov)/2),ap,focus or D].astype(f32);o=[np.zeros((H,W,3),f32) for _ in range(4)];L.render(P(c),W,H,spp,seed,*[P(q) for q in o])
    if not den:return [o[0]]
    s=o[0]-o[3];cov=o[1].mean(2)>.05;m=cv2.medianBlur(s,5);lo=m.mean(2)*1.9+.035;k=(s.mean(2)>lo)&cov;s[k]=m[k];return [s+atrous(o[3],o[1],o[2])]
def grade(rgb,ex=1.):
    x=rgb*ex;g=cv2.GaussianBlur(np.minimum(x,4),(0,0),x.shape[0]/90.);x=x*.965+g*.035;l=x.mean(2,keepdims=True);x=np.maximum(l+(x-l)*1.07,0);y=aces(x*.72)**(1/2.2);y=y+(y-.5)*.04;H_,W_=y.shape[:2];yy,xx=np.mgrid[0:H_,0:W_];y=y*(1-.10*np.clip(((xx/W_-.5)**2+(yy/H_-.45)**2)*2.2,0,1))[...,None]*np.array([1.012,1.,.985]);y=y+np.random.default_rng(0).normal(0,.006,y.shape[:2])[...,None];return (np.clip(y,0,1)*255+.5).astype(np.uint8)[...,::-1]
