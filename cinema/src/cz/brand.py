# channel branding renders: python3 brand.py nut 800 | ship W H | plant W H
import sys
sys.argv,A_V=['film.py'],sys.argv
from film import *
atlas()
def nutgrid(R=10.,r=5.0,ang=52.,w0=.75,w1=1.6):
    """(angle column, radial level) grid of the face with a jagged crack; boundary loop"""
    a=np.radians(ang);d=np.array([np.cos(a),np.sin(a)]);q=np.array([-d[1],d[0]]);Rh=lambda th:R*np.cos(np.pi/6)/np.cos((th%(np.pi/3))-np.pi/6)
    k=np.linspace(0,1,8);jag=np.array([0,.75,-.5,.85,-.75,.45,-.55,0]);Ro=Rh(a);c=np.array([d*(r+(Ro-r)*t)+q*j for t,j in zip(k,jag)]);w=(w0+(w1-w0)*k)[:,None];A=c+q*w;B=c-q*w
    for S in(A,B):
        S[0]*=r/np.linalg.norm(S[0]);S[-1]*=Rh(np.arctan2(*S[-1][::-1]))/np.linalg.norm(S[-1])
    g0=np.arctan2(*A[-1][::-1]);h0=np.arctan2(*A[0][::-1]);g1=np.arctan2(*B[-1][::-1])+2*np.pi;h1=np.arctan2(*B[0][::-1])+2*np.pi
    cs=[t for t in np.arange(1,8)*np.pi/3 if g0+.06<t<g1-.06];th=np.array(sorted(list(np.linspace(g0,g1,60))+cs));G=[]
    for t in th:
        u=(t-g0)/(g1-g0);hi=h0+(h1-h0)*u;I=np.array([np.cos(hi),np.sin(hi)])*r;O=np.array([np.cos(t),np.sin(t)])*Rh(t);L=I+(O-I)*k[:,None]
        for S,x in((A,t-g0),(B,g1-t)):L=L+(S-(S[0]+(S[-1]-S[0])*k[:,None]))*np.exp(-x*3.2)
        G.append(L)
    return np.array(G),c
def inset(p,e):
    u=nz2(np.roll(p,-1,0)-p);v=nz2(p-np.roll(p,1,0));n1_=np.c_[-v[:,1],v[:,0]];n2=np.c_[-u[:,1],u[:,0]];m=n1_+n2;return p+m/np.maximum((m*n2).sum(1,keepdims=True),.6)*e
def nz2(x):return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-6)
def nutmesh():
        m=Mesh();st=M_('nst',(.50,.50,.52),.27,21,1.1,(.20,.15,.12),.42,bump=.035,metal=.95);hot=M_('hotn',(1.,.34,.07),.6,27,em=7.)
        G,c=nutgrid();h=3.0;e=.42;n,l=G.shape[:2];ix=np.arange(n*l).reshape(n,l);loop=np.r_[ix[:,-1],ix[-1,-2::-1],ix[-2::-1,0],ix[0,1:-1]];P0=G.reshape(-1,2);p=P0[loop];qn=inset(p,e);P1=P0.copy();P1[loop]=qn;n_=len(loop);i=np.arange(n_);j=(i+1)%n_
        L=[(qn,-h),(p,-h+e),(p,h-e),(qn,h)]
        for (a,z0),(b,z1) in zip(L[:-1],L[1:]):m.add(np.r_[np.c_[a,np.full(n_,z0)],np.c_[b,np.full(n_,z1)]],list(np.c_[i,j,j+n_])+list(np.c_[i,j+n_,i+n_]),st)
        a,b,c0,d0=ix[:-1,:-1].ravel(),ix[:-1,1:].ravel(),ix[1:,1:].ravel(),ix[1:,:-1].ravel();T=list(np.c_[a,b,c0])+list(np.c_[a,c0,d0])
        for z,t in((h,T),(-h,[x[::-1] for x in T])):m.add(np.c_[P1,np.full(len(P1),z)],t,st)
        for y in np.arange(-2.6,2.7,.52):m.torus((0,0,y),5.0,.20,st,80,8,'z',np.radians(61),np.radians(403))
        return m,c
class Nut(Shot):
    spp=4;ex=1.25;bloom=.8;tint=(1.02,1.,.97);sat=1.15;vig=.45
    def build(s):
        setsky(skygrad((.008,.016,.040),(.05,.035,.03),(.02,.008,.004)));m,c=nutmesh()
        upmats();s.cast=[];s.c=c;s.obj=[m.up()]
    def frame(s,t):
        M=mtx((0,0,0),-20,13,0)@mtx((0,0,0),0,0,-6);Rt.xform(s.obj[0],P(xfm(M)),P(xfm(M)));w=lambda x,y,z=0:(M@np.r_[x,y,z,1])[:3]
        cs=[w(*(s.c[k]*.5+s.c[k+1]*.5),z) for k in(1,3,5) for z in(-1.,)];O=w(*(s.c[3]),0.)
        nn=w(0,0,1)-w(0,0,0);rf=2*nn*nn[2]-np.array([0,0,1.])
        setlights([L_rect(rf*48+np.array([-9,7,0]),(0,0,0),30,24,np.array([.70,.84,1.])*1.5)]+[L_sph(q,.55,np.array([1.,.40,.09])*75) for q in cs]+[L_rect((-4,34,40),(0,0,0),30,8,np.array([.8,.88,1.])*9.),L_rect((-26,20,30),(0,0,0),16,16,np.array([.62,.78,1.])*13.),L_rect((-6,-30,16),(0,0,0),20,8,np.array([1.,.45,.15])*3.),L_rect((24,-4,-22),(0,0,0),8,26,np.array([1.,.55,.22])*13.)],(0,1,0),(0,0,0),.01)
        s.glob=dict(fog=.0,amb=(.01,.012,.018),far=9000.,env=1.,sclamp=6.);s.am=(-.5,.6,.5,.10,.12,.18,.012,.014,.02);s.pl=(*O,*(np.array([1.,.36,.08])*900),30.)
        g=np.random.default_rng(4);d=nz(w(*s.c[-1],.5)-w(0,0,0))
        for i in range(16):s.puf.append(PF(O+d*g.uniform(-3,16)+g.normal(0,7,3)+[0,0,-15],g.uniform(6,11),.42,0,(.060,.050,.050),i*2.3,i,.36))
        for i in range(300):
            v=nz(d*1.25+g.normal(0,.52,3)+[0,0,.35]);a=3.+g.random()**.75*16;k=g.integers(1,7);o=w(*s.c[k],g.uniform(0,3));q=lambda x:o+v*x+np.array([0,-.011*x*x,0]);ln=g.uniform(.35,1.7);f=np.exp(-a*.09)
            s.stk.append([*q(a),*q(a+ln),g.uniform(.03,.085),9.*f,(3.6+g.uniform(-1,1.6))*f,.75*f,1.])
        for z in(-.5,1.5):
            for k in range(1,8):
                a,b=w(*s.c[k-1],z),w(*s.c[k],z);s.stk.append([*a,*b,.20,9.,3.6,.7,.8])
        return cam((0,0,52),(.5,.6,0),26.5)
class Ship(Sea):
    ap=0.;ex=1.9;bloom=.65
    def build(s):s.setup()
    def frame(s,t):
        M=mtx((-820,-30,-1500),56,0)@mtx((0,0,0),0,-17.,0);s.put(s.sh,M);s.night(lamps(M,1.3),.08);s.smoke(t,M,.6,30);return cam((0,110,3600),(0,110,0),25.)
class Plant(Expl):
    def frame(s,t):
        c=super().frame(t);e=c[:3];return cam(e,np.array([-640,420,-150]),40.)
class Ban(Sea):
    ap=0.;ex=1.75;bloom=.65;vig=.5;spp=3
    def build(s):m,s.c=nutmesh();s.setup(extra=[m])
    def frame(s,t):
        px=.4434/1440;up=(850-720)*px;B=np.array([0,110.,3600]);z=10400.;X=(1850-1280)*px*z
        M=mtx((X,-30,3600-z),56,0)@mtx((0,0,0),0,-17.,0);s.put(s.sh,M)
        d=172.;ce=B+np.array([(694-1280)*px*d,(720-728)*px*d+up*d,-d]);N=mtx(tuple(ce),-14,11,0)@mtx((0,0,0),0,0,-26);s.put(s.xt[0],N);w=lambda x,y,z=0:(N@np.r_[x,y,z,1])[:3]
        cs=[w(*(s.c[k]*.5+s.c[k+1]*.5),-1.) for k in(1,3,5)];nn=w(0,0,1)-w(0,0,0);rf=2*nn*nn[2]-np.array([0,0,1.])
        def K(*a):q=L_rect(*a);q[13]=1.;return q
        s.night([K(ce+rf*48+np.array([-9,7,0]),ce,30,24,np.array([.70,.84,1.])*1.9),K(ce+np.array([-26,20,30]),ce,16,16,np.array([.62,.78,1.])*9.),K(ce+np.array([24,-4,-22]),ce,8,26,np.array([1.,.55,.22])*13.)]+[L_sph(q,.55,np.array([1.,.40,.09])*75) for q in cs]+lamps(M,3.2),.08,0.);s.smoke(t,M,.6,30)
        g=np.random.default_rng(4);dr=nz(w(*s.c[-1],.5)-w(0,0,0))
        for i in range(620):
            v=nz(dr*1.5+g.normal(0,.40,3)*[1,1,.5]);a=2.+g.random()**1.5*62;k=g.integers(1,7);o=w(*s.c[k],g.uniform(0,3));q=lambda x:o+v*x+np.array([0,-.0042*x*x,0]);ln=g.uniform(.4,2.2);f=np.exp(-a*.022)
            s.stk.append([*q(a),*q(a+ln),g.uniform(.03,.10),9.*f,(3.6+g.uniform(-1,1.6))*f,.75*f,1.])
        for zz in(-.5,1.5):
            for k in range(1,8):s.stk.append([*w(*s.c[k-1],zz),*w(*s.c[k],zz),.20,9.,3.6,.7,.8])
        return cam(B,B+np.array([0,up*100,-100.]),25.)
if __name__=='__main__':
    k=A_V[1];w,h=int(A_V[2]),int(A_V[3]) if len(A_V)>3 else int(A_V[2]);s=dict(nut=Nut,ship=Ship,plant=Plant,ban=Ban)[k]();Rt.newshot();p=None
    for i in range(8,-1,-1):im,p=s.draw(dict(plant=1.55).get(k,.5)-i/30*(k=='plant'),100-i,w,h,p)
    cv2.imwrite(f'br_{k}.png',grade(s,im,0)[...,::-1])
