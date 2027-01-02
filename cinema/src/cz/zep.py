# LZ 129 airship, burning skin, frame, gas cells, field, crowd of small figures, ropes, rain, lightning.
# Units 1 = 10 cm. Ship local space: bow towards -z, centre line y=0. Length 2450, radius 206.
ZL,ZR=2450.,206.;NG=36;NBAY=49
def zf(u):
    u=np.asarray(u,float);a=np.clip((.40-u)/.40,0,1);b=np.clip((u-.40)/.60,0,1);return np.where(u<.40,(1-a**2.35)**.56,np.cos(np.pi/2*b**1.45)**.86)
zr=lambda u:ZR*zf(u)
zz_=lambda u:-ZL/2+np.asarray(u,float)*ZL
def zpt(u,th,off=0.):
    """point on the hull: th 0 = top, + towards starboard (+x), pi = keel"""
    r=zr(u)+off;return np.stack([r*np.sin(th),r*np.cos(th),zz_(u)+0*r],-1)
def silver(wet=False):return M_('silv%d'%wet,(.47,.485,.50),.27 if wet else .36,32,1.,(.27,.27,.27),.55,metal=.42,f0=.05)
class Hull:
    """skin as a grid of cells, so that it can burn away cell by cell"""
    def __init__(s,nu=250,sub=4,u0=.0015,u1=.985):
        s.U=np.r_[np.linspace(u0,.06,26)[:-1],np.linspace(.06,u1,nu)];nt=NG*sub;s.nt=nt;s.TH=(np.arange(nt+1))*2*np.pi/nt;sag=-1.5*np.sin(np.pi*np.arange(sub)/sub);n=len(s.U);R=zr(s.U)[:,None]*(np.cos(np.pi/NG)/np.cos((np.arange(nt+1)%sub)*2*np.pi/nt-np.pi/NG))[None]+sag[np.arange(nt+1)%sub][None]*zf(s.U)[:,None]
        X=np.stack([R*np.sin(s.TH),R*np.cos(s.TH),np.repeat(zz_(s.U)[:,None],nt+1,1)],-1);s.X=X;du=np.gradient(X,axis=0);dt=np.gradient(X,axis=1);dt[:,0]=dt[:,-1]=(X[:,1]-X[:,-2])/2;N=nz(np.cross(dt,du).reshape(-1,3)).reshape(X.shape);N*=np.sign((N*X*[1,1,0]).sum(-1,keepdims=True)+1e-9);s.N=N
        s.uv=np.stack([np.repeat((np.arange(nt+1)/sub)[None],n,0),np.repeat((s.U*NBAY)[:,None],nt+1,1)],-1);I=np.arange(n*(nt+1)).reshape(n,nt+1);s.Q=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4);s.cu=np.repeat(((s.U[:-1]+s.U[1:])/2)[:,None],nt,1).ravel();s.ct=np.repeat(((s.TH[:-1]+s.TH[1:])/2)[None],n-1,0).ravel()
        q=s.Q[len(s.Q)//3];x=X.reshape(-1,3);s.fl=np.cross(x[q[1]]-x[q[0]],x[q[2]]-x[q[0]])@N.reshape(-1,3)[q[0]]<0;s.X3=x;s.N3=N.reshape(-1,3);A=np.zeros((len(x),16),f32);A[:,:3]=x;A[:,10:12]=s.uv.reshape(-1,2);s.A=A
        g=np.random.default_rng(5);a=cv2.resize(g.normal(0,1,(60,40)).astype(f32),(nt,n-1),interpolation=cv2.INTER_CUBIC);b=cv2.resize(g.normal(0,1,(170,110)).astype(f32),(nt,n-1),interpolation=cv2.INTER_CUBIC);c=cv2.resize(g.normal(0,1,(420,260)).astype(f32),(nt,n-1),interpolation=cv2.INTER_CUBIC) if sub>4 else 0;s.noise=(a*.6+b*.5+c*.28).ravel();s.o=None
    def up(s,keep=None,mat=None,base=None):
        """keep: mask of cells, mat: material id per cell"""
        k=np.ones(len(s.Q),bool) if keep is None else keep;Q=s.Q[k]
        if s.o is None:s.o=Rt.newobj();Rt.xform(s.o,P(xfm(np.eye(4))),P(xfm(np.eye(4))))
        if len(Q)==0:Q=s.Q[:1]*0
        F=np.r_[Q[:,[0,1,2]],Q[:,[0,2,3]]];F=F[:,::-1] if s.fl else F;m=np.full(len(s.Q),base or silver(),np.uint8) if mat is None else mat;m=m[k] if k.any() else m[:1];Rt.mesh(s.o,P(C(s.X3)),P(C(s.N3)),P(C(s.A)),len(s.X3),P(C(F,np.int32)),P(C(np.r_[m,m],np.uint8)),len(F),BASE,None);return s.o
def fins(m,mt=None,frame=False):
    """four fins with rudders / elevators. No markings."""
    mt=mt or silver();al=dural();c=[(.800,0.),(.845,.52),(.885,.86),(.915,1.),(.962,1.),(.975,.90),(.975,0.)]
    for k in range(4):
        with m.push((0,0,0),rz=90*k):
            H0=zr(.975)*.5
            def rim(u):return float(np.interp(u,[a for a,_ in c[:-1]],[b for _,b in c[:-1]]))*150
            us=np.linspace(.80,.975,26);R0=zr(us)*.96;hs=np.linspace(0,1,9);S=[]
            for sg in(1,-1):
                X=np.zeros((26,9,3))
                for i,u in enumerate(us):
                    top=R0[i]+max(rim(u),.5);th=(11*(1-hs)**1.2+2.2)*np.clip(np.sin(np.pi*min(1,(u-.80)/.175*.93+.05)),.16,1)**.6;X[i,:,0]=sg*th*(hs<1)+0;X[i,:,1]=R0[i]+(top-R0[i])*hs;X[i,:,2]=zz_(u)
                x,f=gridmesh(X,False);N=normals(x,f);N*=np.sign((N[:,0]*sg).sum());fl=(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])[:,0]*sg)<0;f[fl]=f[fl][:,::-1]
                uv=np.c_[x[:,1]/44.,x[:,2]/62.+100]
                if not frame:m.add(x,tris(f),mt,N,uv)
            if not frame:
                u=.945;m.box((0,(zr(u)+zr(u)+150)/2,zz_(u)),(7.5,150,1.6),M_('seam',(.10,.10,.11),.6,21),.1)
            else:
                for i in range(0,26,3):u=us[i];m.tube([(0,R0[i],zz_(u)),(0,R0[i]+rim(u),zz_(u))],1.4,al,5)
                for h in(.33,.66,1.):m.tube([(0,R0[i]+rim(us[i])*h,zz_(us[i])) for i in range(0,26,2)],1.4,al,5)
def dural(em=0.):return M_('dur%d'%int(em*100),(.40,.42,.44),.38,21,.5,(.2,.2,.2),.4,metal=.75) if em==0 else M_('dur%d'%int(em*100),(.25,.55,1.),.4,27,em=em)
def skeleton(m,u0=.01,u1=.97,mt=None,detail=1.,wob=None,keep=lambda u,a:True,r_=1.15):
    """main rings with braced girders, longitudinals, keel, axial walkway"""
    mt=mt or dural();w=wob or (lambda p:p);us=np.linspace(u0,u1,int(64*detail));a=np.arange(NG)*2*np.pi/NG
    for k in range(NG):
        P_=[w(q) for q,u in zip(zpt(us,a[k],-3.),us)];run=[]
        for q,u in zip(P_,us):
            if keep(u,a[k]):run.append(q)
            else:
                if len(run)>1:m.tube(run,r_,mt,5)
                run=[]
        if len(run)>1:m.tube(run,r_,mt,5)
    for i,u in enumerate(np.linspace(.03,.955,17)):
        R=zr(u)-3;R2=R-13;z=zz_(u);p=[np.array([R*np.sin(x),R*np.cos(x),z]) for x in a];q=[np.array([R2*np.sin(x+np.pi/NG),R2*np.cos(x+np.pi/NG),z]) for x in a]
        for k in range(NG):
            if not keep(u,a[k]):continue
            j=(k+1)%NG;m.tube([w(p[k]),w(p[j])],r_*1.15,mt,5);m.tube([w(q[k]),w(q[j])],r_*1.15,mt,5);m.tube([w(p[k]),w(q[k])],r_*.7,mt,4);m.tube([w(q[k]),w(p[j])],r_*.7,mt,4)
        if detail>=1:
            for k in range(0,NG,3):
                if keep(u,a[k]):m.tube([w(q[k]),w(np.array([0,0,z]))],.28,mt,3)
    for u in np.linspace(.03,.955,50):   # light rings
        P_=[w(np.array([(zr(u)-3)*np.sin(x),(zr(u)-3)*np.cos(x),zz_(u)])) if keep(u,x) else None for x in np.linspace(0,2*np.pi,NG+1)]
        for x,y in zip(P_[:-1],P_[1:]):
            if x is not None and y is not None:m.tube([x,y],r_*.7,mt,4)
    m.tube([w(np.array([0,0,zz_(u)])) for u in np.linspace(.03,.95,30)],2.2,mt,6)
def gear(m,lit=1.,props=True):
    """everything fixed to the hull outside: car, engines, windows, name, ridges"""
    sv=silver();dk=M_('zdk',(.045,.047,.05),.4,21);gl=M_('zglass',(.02,.026,.03),.05,20,f0=.07);wl=M_('zwin%d'%int(lit*10),(1.,.70,.36),.5,27,em=4.2*lit) if lit>0 else gl;al=dural();sm=M_('seam',(.10,.10,.11),.6,21);rb=M_('ridge',(.40,.41,.42),.4,21,metal=.3)
    for k in range(NG):m.tube(zpt(np.linspace(.004,.972,90),k*2*np.pi/NG,.25),.42,rb,4)
    for u in np.linspace(.03,.955,17):m.tube([(zr(u)+.35)*np.array([np.sin(a),np.cos(a),0])*.9985+[0,0,zz_(u)] for a in np.linspace(0,2*np.pi,73)],.42,rb,4)
    m.lathe((0,0,-ZL/2),[(0,-7),(3.5,-6),(5,-2),(9,2),(12,6)],dk,20,'z');m.lathe((0,0,ZL/2-22),[(20,-18),(12,4),(5,18),(0,22)],sv,24,'z')
    # control car
    u=.135;y=-zr(u)+4;z=zz_(u);R=lambda w,h,cy,r:rrect(w,h,r)+[0,cy]
    loft(m,[(z-46,R(8,10,y-14,3.)),(z-42,R(17,20,y-13,5.)),(z-30,R(24,25,y-12.5,5.)),(z+20,R(24,25,y-12.5,5.)),(z+40,R(15,18,y-9,5.)),(z+52,R(5,7,y-4,2.))],sv)
    for sg in(-1,1):
        for q in range(7):m.box((sg*12.05,y-11,z-29+q*8.2),(.5,8.5,6.9),wl,.1)
        m.box((sg*12.1,y-18,z-4),(.5,1.,54),dk,.1);m.tube([(sg*12.3,y-15.6,z-34),(sg*12.3,y-15.6,z+24)],.35,al,5)
    for x in(-6,0,6):m.box((x,y-11,z-43.2-.0),(5.4,9,1.2),wl,.1)
    m.tube([(0,y-25,z),(0,y-29,z)],2.,dk,10);m.lathe((0,y-31,z),[(0,-3.4),(3.4,-2),(4,0),(3.4,2),(0,3.4)],dk,18)
    # promenade windows, two decks each side, slanted
    for sg in(-1,1):
        for th,h in((2.02,7.5),(2.22,6.5)):
            for i,u in enumerate(np.linspace(.300,.372,15)):
                if i==7:continue
                c=zpt(u,sg*th,.35);n=nz(np.array([c[0],c[1],0]));t=np.cross(n,[0,0,1.]);X=np.array([c-t*h/2-[0,0,4.4],c+t*h/2-[0,0,4.4],c+t*h/2+[0,0,4.4],c-t*h/2+[0,0,4.4]]);f=np.array([[0,1,2],[0,2,3]]);f=f if np.cross(X[1]-X[0],X[2]-X[0])@n>0 else f[:,::-1];m.add(X,f,wl,np.tile(n,(4,1)))
                for q in(-1,1):m.tube([X[0]*(q<0)+X[3]*(q>0),X[1]*(q<0)+X[2]*(q>0)],.35,rb,4)
    # engine cars
    for u,th in((.47,1.98),(.655,2.06)):
        for sg in(-1,1):
            c=zpt(u,sg*th,34.);n=nz(np.array([c[0],c[1],0.]));S=[(c[2]-26,4),(c[2]-22,9),(c[2]-8,12.5),(c[2]+12,12),(c[2]+28,6.5),(c[2]+34,2.5)];loft(m,[(z_,np.array([[c[0]+r*np.cos(a),c[1]+r*1.15*np.sin(a)] for a in np.linspace(0,2*np.pi,24,endpoint=False)])) for z_,r in S],sv)
            m.box((c[0],c[1]+3,c[2]-20),(12,5,6),gl,1.);h=zpt(u,sg*th,-2.)
            for dz in(-16,16):
                for da in(-.10,.10):m.tube([c+[0,0,dz*.5],zpt(u+dz/ZL,sg*(th+da),0.)],1.,al,6)
            m.box(tuple((c+h)/2+[0,0,2]),(3.5,26,10),sv,1.,0) if False else None
            if props:
                with m.push((c[0],c[1],c[2]+36)):
                    for q in range(4):
                        with m.push((0,0,0),rz=45+90*q):m.box((0,16,0),(3.4,30,.9),dk,.2)
    # name, both sides: text as strips of cells
    for sg in(-1,1):text_hull(m,'HINDENBURG',sg,.150,.262,1.42,26.,M_('zred',(.50,.030,.020),.5,21));text_hull(m,'D-LZ129',sg,.56,.64,1.45,30.,dk)
def text_hull(m,txt,sg,u0,u1,th,h,mt,rows=54):
    f=sf(90);bb=f.getbbox(txt);w=bb[2]-bb[0];hh=bb[3]-bb[1];im=Image.new('L',(w,hh));ImageDraw.Draw(im).text((-bb[0],-bb[1]),txt,255,font=f);a=cv2.resize(np.asarray(im),(int(rows*w/hh),rows),interpolation=cv2.INTER_AREA)>110;W_=a.shape[1];X=[];F=[];N=[]
    for j in range(rows):
        d=np.diff(np.r_[0,a[j].astype(int),0]);
        for s0,e0 in zip(np.where(d==1)[0],np.where(d==-1)[0]):
            q=[]
            for c,jj in((s0,j),(e0,j),(e0,j+1),(s0,j+1)):
                x=c/W_;x=x if sg<0 else 1-x;uu=u0+(u1-u0)*x;r=float(zr(uu));q.append(zpt(uu,sg*(th+(jj/rows-.5)*h/r),.55))
            n=nz(np.array([q[0][0],q[0][1],0]));i=len(X);X+=q;N+=[n]*4;t=[[i,i+1,i+2],[i,i+2,i+3]];F+=t if np.cross(q[1]-q[0],q[2]-q[0])@n>0 else [x_[::-1] for x_ in t]
    m.add(np.array(X),np.array(F),mt,np.array(N))
def cell_mesh(k,fill=1.,mt=None,n=16,pad=.90):
    """one gas cell between two main rings"""
    u=np.linspace(.03,.955,17);a,b=u[k]+.0015,u[k+1]-.0015;S=[];A=np.linspace(0,2*np.pi,72,endpoint=False);g=np.random.default_rng(k)
    for q in np.linspace(0,1,13):
        uu=a+(b-a)*q;e=(1-abs(2*q-1)**7)**.5;R=zr(uu)*pad*(.30+.70*e);rr=R*(1-.018*np.abs(np.cos(A*12))**6-.012*np.abs(np.cos(q*np.pi*5))**4*e);S.append(np.stack([rr*np.sin(A),rr*np.cos(A),np.full(72,zz_(uu))],1))
    X,f=gridmesh(np.array(S));f=outward(X,f,np.repeat(np.array(S).mean(1),72,0));m=Mesh();N=normals(X,f);m.add(X-[0,0,zz_((a+b)/2)],tris(f),mt or cellm(),N);z0=zz_((a+b)/2)
    for i in(0,12):
        q=S[i]-[0,0,z0];m.add(np.r_[q,q.mean(0)[None]],np.r_[np.c_[np.arange(72),(np.arange(72)+1)%72,np.full(72,72)],np.c_[(np.arange(72)+1)%72,np.arange(72),np.full(72,72)]],mt or cellm(),np.tile([0,0,-1. if i==0 else 1.],(73,1)))
    return m,float(z0)
def cellm(em=0.):return M_('cell%d'%int(em*100),(.56,.47,.33),.55,21,.12,(.42,.33,.20),.6,bump=.02) if em==0 else M_('cell%d'%int(em*100),(.56,.40,.24),.5,33,.12,(1.,.34,.08),.6,em=em)
# ------------------------------------------------ the field at Lakehurst
def field(m,S=30000.,wet=.9,mt=None):m.quad((-S,0,S),(2*S,0,0),(0,0,-2*S),mt or M_('fld%d'%int(wet*10),(.060,.062,.036),.62,25,.055,(.03,.035,.02),wet,bump=.05))
def mastm(m,x,z,h=190.):
    la=M_('mst',(.20,.045,.03),.5,21,.3,(.1,.05,.04),.5);b=34.
    for sx in(-1,1):
        for sz in(-1,1):m.tube([(x+sx*b,0,z+sz*b),(x+sx*5,h,z+sz*5)],1.7,la,6)
    L=np.linspace(0,1,9)
    for a,c in zip(L[:-1],L[1:]):
        for (p,q) in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))):
            f=lambda s_,t:np.array([x+s_[0]*(b+(5-b)*t),h*t,z+s_[1]*(b+(5-b)*t)]);m.tube([f(p,a),f(q,c)],.8,la,4);m.tube([f(q,a),f(p,c)],.8,la,4);m.tube([f(p,c),f(q,c)],.9,la,4)
    m.cyl((x,h,z),(x,h+12,z),4.5,la,14,2.);m.box((x,2,z),(90,4,90),la,1.);m.lathe((x,h+14,z),[(0,-3),(3,-1.5),(3,1.5),(0,3)],M_('mlmp',(1.,.35,.15),.5,27,em=9.),12)
def hangar(m,x,z,ry=0.,lit=1.):
    """Hangar No. 1: 290 m long, 68 m high, arched, with its doors"""
    g=M_('hgr',(.20,.215,.20),.7,21,.02,(.13,.11,.09),.7);d=M_('hgd',(.13,.14,.135),.6,21,.03,(.09,.08,.07),.7);w=M_('hgw%d'%int(lit*10),(1.,.78,.48),.5,27,em=1.6*lit);rb=M_('hgr2',(.12,.125,.12),.7,21)
    a=np.linspace(0,np.pi,25);p=[(np.cos(t)*535*(1-.10*np.sin(t)),max(0,np.sin(t))**.8*680) for t in a]
    with m.push((x,0,z),ry):
        m.extrude(p,-1450,1450,g,'z')
        for zz in np.linspace(-1450,1450,15):m.tube([(q[0]*1.006,q[1]*1.006+1,zz) for q in p],6,rb,5)
        for zz in np.linspace(-1380,1380,40):
            for sg in(-1,1):
                for y in(70,150):m.box((sg*(535-y*.10),y,zz),(6,34,46),w)
        for sg in(-1,1):
            m.box((sg*210,300,1456),(410,600,16),d,2);[m.box((sg*(30+k*62),300,1466),(5,600,6),rb) for k in range(7)]
            for y in(480,545):
                for k in range(6):m.box((sg*(40+k*62),y,1467),(40,36,3),w)
def car30(m,x,z,ry,c=(.02,.022,.028),on=True):
    b=M_('c30%d'%int(c[0]*1000+c[2]*77),c,.16,21,.5,tuple(np.array(c)*.5),.3);bl=M_('c30b',(.02,.02,.021),.5);gl=M_('zglass',(.02,.026,.03),.05,20,f0=.07);h=M_('c30h',(1.,.86,.55),.3,27,em=22. if on else .2);ch=M_('chrome',(.6,.6,.6),.18,21,metal=.95)
    with m.push((x,0,z),ry):
        loft(m,[(-22,rrect(13,7,2)+[0,7]),(-19,rrect(16,11,3)+[0,9.3]),(-8,rrect(16.5,13,3)+[0,10.6]),(3,rrect(16,12.5,3)+[0,10.4]),(6,rrect(14,7.5,2)+[0,8.4]),(20,rrect(10,7.,2)+[0,8.2]),(22,rrect(8.5,6.4,2)+[0,8.])],b)
        m.box((0,13.6,-6),(16.9,3.6,15),gl,.4);m.box((0,13.4,4.4),(12.6,4.,1.2),gl,.3);m.box((0,4,-1),(17,1.,40),bl,.2);m.box((0,8.,22.2),(7.,6,.5),ch,.1)
        for sg in(-1,1):
            for zz in(-14,15):
                wheel(m,(sg*7.6,3.6,zz),3.6,2.);t=np.linspace(.1,np.pi-.1,11);m.extrude([(zz-5.2*np.cos(q),3.6+5.*np.sin(q)) for q in t]+[(zz+4.3*np.cos(q),3.6+4.1*np.sin(q)) for q in t],sg*5.6,sg*9.6,b,'x')
            m.lathe((sg*6.3,9.4,19.6),[(1.5,-1.2),(1.7,0),(1.5,.5)],ch,16,'z');m.lathe((sg*6.3,9.4,20.2),[(1.4,0),(0,.3)],h,16,'z')
# ------------------------------------------------ small people (from 6 m away)
class Crowd:
    """n low figures in one deforming mesh. state(i,t) -> dict(p,yaw,mode,ph,k) ; modes stand run pull jump look"""
    KINDS={'sail':((.018,.024,.05),(.018,.024,.05),(.72,.72,.70),'dix'),'coat':((.055,.050,.045),(.03,.03,.034),(.07,.062,.055),'fed'),'grey':((.12,.12,.12),(.05,.05,.055),(.10,.10,.10),'fed'),'crew':((.05,.055,.075),(.03,.032,.04),(.03,.032,.045),'dix'),'lady':((.16,.05,.045),(.12,.04,.035),(.10,.04,.03),'fed'),'white':((.60,.60,.58),(.03,.03,.034),(.22,.12,.05),'none')}
    def __init__(s,kinds,seed=1):
        s.k=kinds;n=len(kinds);s.n=n;s.g=np.random.default_rng(seed);s.sz=s.g.uniform(.95,1.05,n);s.o=None;s.pv=None;ns=9;s.ns=ns;a=np.arange(ns)*2*np.pi/ns;s.ca,s.sa=np.cos(a),np.sin(a);M_('fskin',(.50,.33,.25),.6,20,2.,(.3,.18,.13),.2);s.mi=[]
        for c,(t,l,h,_) in s.KINDS.items():M_('f_t'+c,t,.8,20,3.,tuple(np.array(t)*.5),.4);M_('f_l'+c,l,.8,20,3.,tuple(np.array(l)*.5),.4);M_('f_h'+c,h,.7,20)
        s.M=[]
        for c in kinds:sk=MB['fskin'];t=MB['f_t'+c];l=MB['f_l'+c];h=MB['f_h'+c];s.M.append([t,t,sk,sk,h,h,t,t,sk,t,t,sk,l,l,l,l,l,l])
        s.M=np.array(s.M);s.K=s.M.shape[1];rg_=6;I=np.arange(rg_*ns).reshape(rg_,ns);f=np.stack([I[:-1],np.roll(I[:-1],-1,1),np.roll(I[1:],-1,1),I[1:]],-1).reshape(-1,4);f=f[:,::-1];T=np.r_[f[:,[0,1,2]],f[:,[0,2,3]]];N_=n*s.K;s.F=(T[None]+(np.arange(N_)*rg_*ns)[:,None,None]).reshape(-1,3);s.FM=np.repeat(s.M.ravel(),len(T)).astype(np.uint8);s.rg=rg_
    def joints(s,i,st):
        md=st.get('mode','stand');ph=st.get('ph',0.);k=st.get('k',1.);S=s.sz[i]*st.get('sc',1.);H=np.array
        run=md=='run';lean=.30*k if run else -.34 if md=='pull' else st.get('lean',.03);c,q=np.cos(lean),np.sin(lean);hip=H([0,9.0+(.45*abs(np.sin(ph)) if run else 0)-(1.0 if md=='pull' else 0),-.0]);up_=lambda y,x=0,z=0:hip+H([x,y*c-z*q,y*q+z*c])
        J={};L=[]
        sh=5.7;ne=6.4;hd=7.9
        def limb(a,l1,l2,w1,w2):b=a+H([0,-np.cos(w1)*l1,np.sin(w1)*l1]);return b,b+H([0,-np.cos(w2)*l2,np.sin(w2)*l2])
        legs=[];arms=[]
        for g,o in((1,0.),(-1,np.pi)):
            p=ph+o;h0=hip+H([g*.85,0,0])
            if run:w1=.10+.78*np.sin(p);w2=w1-(.25+1.25*max(0,np.cos(p)))
            elif md=='pull':w1=(.75 if g>0 else .15);w2=w1-.15
            elif md=='jump':w1=.9 if g>0 else .5;w2=w1-1.3
            else:w1=.06*g+st.get('st',0)*g;w2=w1-.04
            kn,an=limb(h0,4.3,4.2,w1,w2);legs.append((h0,kn,an,an+H([0,-.45,1.5])))
            s0=up_(sh,g*1.75)
            if run:v1=-.95*np.sin(p);v2=v1+1.35
            elif md=='pull':v1=1.15+.12*np.sin(ph+g);v2=v1+.35
            elif md=='jump':v1=2.5;v2=2.9
            elif md=='shield':v1=2.0;v2=3.4
            elif md=='look':v1=.1;v2=.3
            else:v1=.08;v2=.22
            el,ha=limb(s0,3.0,2.7,v1,v2);el[0]+=g*.45;ha[0]+=g*(.3 if md!='pull' else -.9);arms.append((s0,el,ha))
        he=up_(hd,0,.15+(.3 if md=='pull' else 0))
        nod=st.get('nod',0.);hat=he+H([0,.62*np.cos(nod),-.62*np.sin(nod)]);cap_=s.KINDS[s.k[i]][3]
        A=[(hip+H([0,-.3,0]),up_(2.8),1.55,1.45),(up_(2.6),up_(5.9),1.5,1.75),(up_(6.),up_(7.1),.55,.5),(he+H([0,-.45,0]),he+H([0,.55,0]),.92,.95)]
        A+=[(hat,hat+H([0,.55,0]),1.15,1.2),(hat+H([0,.25,0]),hat+H([0,.6,0]),1.0,.9)] if cap_=='dix' else [(hat-H([0,.02,0]),hat+H([0,.16,0]),1.62,1.6),(hat+H([0,.1,0]),hat+H([0,1.0,0]),1.0,.86)] if cap_=='fed' else [(he+H([0,.1,-.15]),he+H([0,.75,-.1]),1.0,.85),(he+H([0,.2,-.2]),he+H([0,.5,-.2]),1.,1.)]
        for a_ in arms:A+=[(a_[0],a_[1],.78,.62),(a_[1],a_[2],.60,.45),(a_[2],a_[2]+nz(a_[2]-a_[1])*.8,.42,.36)]
        for l in legs:A+=[(l[0],l[1],1.05,.80),(l[1],l[2],.78,.55),(l[2],l[3],.55,.50)]
        Y=yawm(st.get('yaw',0.))@r_(XA,st.get('pitch',0.))@r_(ZA,st.get('roll',0.));p0=np.asarray(st['p'],float);return [(p0+Y@(a*S),p0+Y@(b*S),x*S,y*S) for a,b,x,y in A]
    def put(s,sts):
        A=[q for i,st in enumerate(sts) for q in s.joints(i,st)];p0=np.array([a[0] for a in A]);p1=np.array([a[1] for a in A]);r0=np.array([a[2] for a in A]);r1=np.array([a[3] for a in A]);d=nz(p1-p0);rf=np.where(np.abs(d[:,1:2])<.95,[[0,1.,0]],[[1.,0,0]]);u=nz(np.cross(d,rf));v=np.cross(d,u);D=u[:,None]*s.ca[None,:,None]+v[:,None]*s.sa[None,:,None];ex_=np.minimum(1.,np.linalg.norm(p1-p0,axis=1)*.9/np.maximum(r0,r1));X=[];N=[]
        for tt,rr,e,nn in((0,r0*.05,-.75,-1.),(0,r0*.75,-.55,-.7),(0,r0,0,0),(1,r1,0,0),(1,r1*.75,.55,.7),(1,r1*.05,.75,1.)):
            c=(p0 if tt==0 else p1)+d*(e*ex_*(r0 if tt==0 else r1))[:,None];X.append(c[:,None]+D*rr[:,None,None]);N.append(D*np.sqrt(1-nn*nn)+d[:,None]*nn)
        X=np.stack(X,1).reshape(-1,3).astype(f32);N=np.stack(N,1).reshape(-1,3).astype(f32)
        if s.o is None:
            f=s.F;a=X[f[0]];
            if np.cross(a[1]-a[0],a[2]-a[0])@N[f[0][0]]<0:s.F=f=f[:,::-1]
            A_=np.zeros((len(X),16),f32);A_[:,:3]=X;s.A0=A_;s.o=Rt.newobj();Rt.mesh(s.o,P(C(X)),P(C(N)),P(C(A_)),len(X),P(C(f,np.int32)),P(C(s.FM,np.uint8)),len(f),BASE,None)
        Rt.deform(s.o,P(C(X)),P(C(N)),P(C(s.pv if s.pv is not None else X)),None);s.pv=X;return s.o
# ------------------------------------------------ rope
def ropemesh(path,r,turn=None,mt=None,wet=True,fine=False):
    """three strands laid around each other"""
    p=np.asarray(path,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];turn=turn or r*7.5;n=int(max(len(p),L[-1]/turn*(30 if fine else 12)));s_=np.linspace(0,L[-1],n);c=np.stack([np.interp(s_,L,p[:,k]) for k in range(3)],1);T=nz(np.gradient(c,axis=0));u=np.zeros_like(c);u[0]=nz(np.cross(T[0],[.3,1,.2]))
    for i in range(1,n):q=u[i-1]-T[i]*(u[i-1]@T[i]);u[i]=q/max(np.linalg.norm(q),1e-9)
    v=np.cross(T,u);m=Mesh();mt=mt or M_('hemp%d'%wet,(.20,.135,.072) if wet else (.44,.34,.20),.30 if wet else .9,20,14./max(r,.2)*.3,(.10,.065,.035),.7,bump=.004*r,f0=.05)
    for k in range(3):
        a=2*np.pi*s_/turn+k*2*np.pi/3;sc=c+(u*np.cos(a)[:,None]+v*np.sin(a)[:,None])*r*.52
        if not fine:m.tube(sc,r*.56,mt,10);continue
        St=nz(np.gradient(sc,axis=0));x=nz(np.cross(St,v*1.+u*.01));y=np.cross(St,x);m.tube(sc,r*.44,mt,8)
        for j in range(11):b=-2*np.pi*s_/(turn*.42)+j*2*np.pi/11;m.tube(sc+(x*np.cos(b)[:,None]+y*np.sin(b)[:,None])*r*.43,r*.145,mt,6)
    if fine:
        g=np.random.default_rng(3);hb=M_('hair_',(.30,.21,.12),.8,20)
        for _ in range(int(L[-1]*9)):
            i=g.integers(0,n-1);q=g.uniform(0,6.28);d=u[i]*np.cos(q)+v[i]*np.sin(q);p0=c[i]+d*r*.95;dd=nz(d*.6+T[i]*g.choice([-1,1])*1.+g.normal(0,.5,3));l=r*g.uniform(.25,.8);m.tube([p0,p0+dd*l*.5,p0+dd*l+g.normal(0,.15*l,3)],r*.012,hb,4)
    return m
def hang(a,b,sag,n=40):
    t=np.linspace(0,1,n)[:,None];return np.asarray(a)*(1-t)+np.asarray(b)*t-np.array([0,1.,0])*sag*4*t*(1-t)
# ------------------------------------------------ weather
def rain(s,c,t,n=650,dist=(4,90),v=82.,wind=(9,0,4),k=1.,seed=1,fr=1/FPS,r=.012):
    """streaks in front of the camera c (13 floats from cam())"""
    g=np.random.default_rng(seed);e=c[:3].astype(float);x,y,z=c[3:6],c[6:9],c[9:12];th=float(c[12]);d=np.exp(g.uniform(np.log(dist[0]),np.log(dist[1]),n));hx=g.uniform(-1.1,1.1,n)*th*.62;ph=g.random(n);w=np.array([wind[0],-v,wind[2]])
    hh=d*th*2.6;yy=((ph*1.-t*v/hh)%1-.5)*hh
    P_=e+z*d[:,None]+x*(hx*d)[:,None]+y*yy[:,None];ln=w*fr*.55
    for p,q,di in zip(P_,P_-ln,d):
        if p[1]>0:s.stk.append([*p,*q,r*(.5+di*.05),.30*k,.36*k,.44*k,.24*k])
def splashes(s,t,cen,R,n=160,k=1.,seed=3,sz=1.,y=.15):
    """raindrops hitting wet ground: little crowns"""
    g=np.random.default_rng(seed)
    for i in range(n):
        per=.38;u=(t/per+g.random());c=int(u);a=u-c;h=np.random.default_rng(i*991+c*17);p=np.array([cen[0]+h.uniform(-R,R),y,cen[2]+h.uniform(-R,R)])
        for j in range(3):q=h.uniform(0,6.28);v=h.uniform(.5,1.2);f=lambda a:p+np.array([np.cos(q)*v*a*1.4,(2.6*a-3.2*a*a)*v,np.sin(q)*v*a*1.4])*sz;s.stk.append([*f(a),*f(max(0,a-.10)),.028*sz,.45*k,.52*k,.62*k,.5*(1-a)*k])
def bolt(a,b,seed,jag=.16,depth=6,br=.45):
    """lightning as a list of (p,q,width)"""
    g=np.random.default_rng(seed);o=[]
    def seg(p,q,w,d,L):
        P_=[p,q]
        for k in range(d):
            R=[P_[0]]
            for x,y in zip(P_[:-1],P_[1:]):l=np.linalg.norm(y-x);R+=[(x+y)/2+g.normal(0,jag*l,3)*[1,.6,1],y]
            P_=R
        for i,(x,y) in enumerate(zip(P_[:-1],P_[1:])):
            o.append((x,y,w))
            if L<2 and d>2 and g.random()<br/2**(d-2):
                e=x+nz(nz(y-x)+g.normal(0,.55,3))*np.linalg.norm(q-p)*g.uniform(.10,.30);seg(x,e,w*.5,d-2,L+1)
    seg(np.asarray(a,float),np.asarray(b,float),1.,depth,0);return o
def drawbolt(s,B,r,col,k=1.,glow=5.):
    for p,q,w in B:
        for m_ in range(3):
            a=p+(q-p)*m_/3;b=p+(q-p)*(m_+1)/3
            s.stk.append([*a,*b,r*w,col[0]*k*w,col[1]*k*w,col[2]*k*w,0.])
            if glow:s.stk.append([*a,*b,r*w*glow,col[0]*k*w*.10,col[1]*k*w*.10,col[2]*k*w*.13,0.])
def arcs(s,a,b,t,n=4,r=.02,col=(6.,9.,16.),jag=.13,seed=0,k=1.,glow=5.,depth=5):
    fr=int(t*24)
    for i in range(n):
        h=np.random.default_rng(fr*31+i*7+seed);
        if h.random()<.80:drawbolt(s,bolt(np.asarray(a)+h.normal(0,.0,3),b,fr*131+i*17+seed,jag,depth,.25),r*h.uniform(.4,1.),col,k*h.uniform(.4,1.),glow)
def L_hid(c,r,col):q=L_sph(c,r,col);q[15]=-1.;return q      # lights, never seen in reflections
def L_fl(c,r,col):q=L_sph(c,r,col);q[15]=-2.;return q       # flame: soft glow in water and metal
# ------------------------------------------------ fire
FC=np.array([1.,.44,.12])
class Burn:
    """when does each point of the hull burn. u0,th0 = ignition, speed in hull lengths per second"""
    def __init__(s,hull,u0=.84,sf=.10,sa=.25,noise=.35,lag=.55):
        s.h=hull;s.u0=u0;s.sf=sf;s.sa=sa;s.lag=lag;c=(hull.ct+np.pi)%(2*np.pi)-np.pi;s.tb=s.at(hull.cu,c)+hull.noise*noise
    def at(s,u,th):
        th=(np.asarray(th)+np.pi)%(2*np.pi)-np.pi;d=np.where(u<s.u0,(s.u0-u)/s.sf,(u-s.u0)/s.sa);return d+np.abs(th)*s.lag
    def skin(s,t,wet=True):
        """material per cell; removes burnt cells"""
        sv=silver(wet);hot=M_('emb1',(1.,.45,.12),.5,27,em=16.);h2=M_('emb2',(1.,.22,.05),.5,27,em=5.);ch=M_('char',(.016,.014,.013),.8,20);sc=M_('scor',(.10,.075,.055),.6,32,1.,(.03,.02,.015),.8);d=t-s.tb;m=np.full(len(d),sv,np.uint8);m[d>-.34]=sc;m[d>-.20]=ch;m[d>-.11]=h2;m[d>-.055]=hot;return d<0,m
    def front(s,t,th=0.):return float(np.clip(s.u0-s.sf*max(0,t-abs(th)*s.lag),.0,1))
def flames(s,t,M,b,n=230,k=1.,seed=2,rise=240.,size=1.,life=1.5,smoke=.35,wind=(40,0,0),hold=7.):
    """flames standing on every burning part of the hull, smoke above"""
    g=np.random.default_rng(seed);w=np.asarray(wind,float)
    for i in range(n):
        q=g.random(6);lf=life*(.7+.7*q[0]);ph=t/lf+q[1];c=int(np.floor(ph));a=ph-c;h=np.random.default_rng(i*7919+c*104729&0x7fffffff);u=h.uniform(.03,.965);th=h.normal(0,1.15);ts=t-a*lf-float(b.at(u,th))
        if ts<-.05:continue
        e=np.exp(-max(0,ts-2.2)/hold)*min(1,(ts+.05)*3+.25);r=float(zr(u));p=(M@np.r_[zpt(u,th,-r*h.uniform(.05,.55)),1])[:3];R=(44+.34*r)*size*(.6+1.1*a)*h.uniform(.7,1.3);p=p+np.array([0,1.,0])*rise*a*lf*(.55+.45*a)*h.uniform(.7,1.3)*size+w*a*lf+h.normal(0,9,3)*a
        T_=(2.5*(1-a)**1.25+.15)*e*h.uniform(.75,1.15)
        s.puf.append(PF(p,R,1.15*(1-a)**.45*min(1,a*7+.25),max(0,T_-.28)*k,(.050,.043,.040),h.uniform(0,90),t*1.25+i,.25+.18*a,.8,.9,1.25))
    for i in range(int(n*smoke)):
        q=g.random(4);lf=3.6*(.7+.6*q[0]);ph=t/lf+q[1];c=int(np.floor(ph));a=ph-c;h=np.random.default_rng(i*6007+c*99991+5&0x7fffffff);u=h.uniform(.05,.95);ts=t-a*lf-float(b.at(u,0))
        if ts<.1:continue
        r=float(zr(u));p=(M@np.r_[0,r*.9,zz_(u),1])[:3]+np.array([h.normal(0,50),(260+380*a)*a*lf*.55+120,h.normal(0,60)])+w*a*lf*1.5;s.puf.append(PF(p,(120+230*a)*size,.85*(1-a)**.6*min(1,a*5),.35*max(0,1-a*2.6),(.055,.048,.046),h.uniform(0,90),t*.5+i,.30,1.))
def sparks(s,t,cen,ext,n=500,seed=5,v=(150,420),r=1.0,k=1.,life=1.8,wind=(40,0,0)):
    g=np.random.default_rng(seed)
    for i in range(n):
        q=g.random(8);lf=life*(.5+q[0]);a=(t/lf+q[1])%1;u=a*lf;p0=np.asarray(cen)+(q[2:5]*2-1)*ext;ve=np.array([(q[5]-.5)*160+wind[0],v[0]+(v[1]-v[0])*q[6],(q[7]-.5)*160+wind[2]]);f=lambda u:p0+ve*u+np.array([18*np.sin(u*5+i),-60*u*u,14*np.sin(u*6.3+i*2)]);p=f(u)
        if p[1]>1:c=(1-a)**.8*k;s.stk.append([*p,*f(u-1/FPS*.7),r*(.5+q[2]),6.*c,2.3*c,.45*c,0.])
def firelight(t,M,b,k=1.,n=6,r=90.):
    o=[]
    for i,u in enumerate(np.linspace(.10,.93,n)):
        e=np.clip((t-float(b.at(u,0)))*1.6,0,1)
        if e>0:p=(M@np.r_[0,zr(u)*.55,zz_(u),1])[:3];o.append(L_fl(p,r+.5*float(zr(u)),FC*17.*k*e*(1+.16*np.sin(t*17+i*2)+.12*np.sin(t*29+i*5))))
    return o
