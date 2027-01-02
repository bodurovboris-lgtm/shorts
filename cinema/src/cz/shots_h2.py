
# ================================================================ 12 the frame is grounded
def charge(s,M,t,paths,n=5,sp=.5,col=(.5,1.05,2.3),r=3.,tail=10,w=1.,dt=.012,sd=0):
    """bright packets running along polylines (local or world points)"""
    for i,P_ in enumerate(paths):
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))];L=L/L[-1];at=lambda u:np.array([np.interp(u,L,P_[:,k]) for k in range(3)])
        for j in range(n):
            u=(t*sp+j/n+i*.37+sd)%1
            for q in range(tail):
                v=u-q*dt
                if v<=0:break
                a=(M@np.r_[at(v),1])[:3];b=(M@np.r_[at(max(0,v-dt)),1])[:3];f=w*(1-q/tail)**1.3;s.stk.append([*a,*b,r*(1-q*.06),col[0]*f,col[1]*f,col[2]*f,0.])
class Ground(Air):
    """x-ray of the moored ship: charge flows out of the frame, down the ropes"""
    ex=1.45;bloom=1.;tint=(.95,1.,1.06)
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.2)
    def build(s):
        ropemesh([(0,0,0),(0,1,0)],1.);s.setup(sky=stormsky(.34,7,hor=(.13,.14,.18)),fld=.95,skel=dict(detail=1.,mt=dural(.14)),mast=(430,-2300),crowd=['sail']*26+['coat']*4);s.M=SHIPM(0,640,0,0,0);c=(s.H.ct+np.pi)%(2*np.pi)-np.pi;s.ang=np.abs((c-(-1.45)+np.pi)%(2*np.pi)-np.pi);s.edg=M_('edgb',(.35,.65,1.),.5,27,em=3.);upmats();W_=lambda p:(s.M@np.r_[p,1])[:3]
        s.g1=np.array([-190.,1.,-1420.]);s.g2=np.array([250.,1.,-1400.]);s.R=[hang(W_([-34,-64,-1175]),s.g1,40,60),hang(W_([34,-64,-1175]),s.g2,40,60)];s.static+=[ropemesh(q,2.2,turn=17).up() for q in s.R]
        us=np.linspace(.93,.018,70);s.PA=[zpt(us,a,-3.) for a in(-.35,-.87,-1.4,-1.92,-2.44,-2.79)]
    def frame(s,t):
        op=1.55*E5((t-.15)/1.1)+.05*s.H.noise-.05;k=s.ang>op;m=np.full(len(k),silver(True),np.uint8);m[s.ang<op+.022]=s.edg;s.H.up(k,m);s.ship(s.M);s.obj.remove(s.go);w=E((t-.55)/.6);charge(s,s.M,t,s.PA,5,.50,r=3.4,tail=12,w=1.1*w);charge(s,np.eye(4),t,s.R,5,.85,r=3.2,tail=10,w=1.5*w,dt=.016)
        h=np.random.default_rng(12);S=[]
        for i in range(30):
            c,a=(s.g1,-.5) if i%2 else (s.g2,.5);q=(i//2)*13+20;d=np.array([np.sin(a),0,-np.cos(a)]);S.append(dict(p=c*[1,0,1]+d*q*.55+np.array([h.uniform(-7,7),0,0]),yaw=np.arctan2(-d[0],-d[2]),mode='pull',ph=t*3+i))
        s.people(S);L=[]
        for g_ in(s.g1,s.g2):
            L.append(L_fl(g_+np.array([0,9,0]),12,np.array([.3,.62,1.])*60*w*(1+.3*np.sin(t*31))))
            for j in range(5):q=np.random.default_rng(int(t*22)*9+j);d=nz(np.array([q.normal(),.05,q.normal()]));arcs(s,g_,g_+d*q.uniform(20,60)*[1,0,1]+[0,1,0],t,1,.32,(1.6,3.,5.6),.15,j,w,4.,4)
        s.dusk([L_hid((-1500,1500,-1500),320,np.array([.45,.62,1.])*7.)]+L,sun=.30,env=1.0,fog=.00010,fogc=(.045,.055,.075));k=E(t/3.2);c=cam((-720+150*k,210-40*k,-2250+40*k)+shake(t,.5,1.5),(30-30*k,470-40*k,-560-120*k),60.,-.03);rain(s,c,t,380,k=.55,dist=(30,600),v=150,r=.016);return c
# ================================================================ 13 the wet skin stays charged
def panel(m,wet=True,gird=True,cut=None):
    """macro: outside of the hull. y up = outwards, girder runs along z under x=0; 1 unit = 10 cm"""
    fb_=M_('fabr',(.50,.51,.52),.20,20,9.,(.36,.36,.36),.35,bump=.0022,f0=.05,metal=.35);al=M_('lal',(.55,.56,.57),.30,21,1.,metal=.85);tp=M_('tape',(.56,.57,.58),.24,20,9.,(.42,.42,.42),.3,bump=.003,metal=.3);n=70;xs=np.linspace(-30,30,121);zs=np.linspace(-90,24,90);X_,Z=np.meshgrid(xs,zs,indexing='ij');sg=.0*X_;Y_=-.0022*X_**2-.55*np.abs(np.sin(np.pi*X_/36.))**1.2-.10*np.abs(np.sin(np.pi*Z/25.))**2;X=np.stack([X_,Y_,Z],-1);x,f=gridmesh(X,False);N=normals(x,f);k=np.sign(N[:,1].sum());f=f if k>0 else f[:,::-1];m.add(x,tris(f),fb_,N*k);m.add(x-[0,.05,0],tris(f)[:,::-1],M_('fabu',(.33,.31,.27),.8,20,9.,(.24,.22,.2),.4,bump=.003),-N*k)
    for x0 in(-36,0,36):
        y0=-.0022*x0**2;S=[]
        for q in(-.9,-.86,.86,.9):S.append(np.c_[np.full(90,x0+q),np.full(90,y0+(.045 if abs(q)<.88 else .0)),zs])
        x,f=gridmesh(np.array(S),False);N=normals(x,f);k=np.sign(N[:,1].sum());m.add(x,tris(f) if k>0 else tris(f)[:,::-1],tp,N*k)
        for zz in np.arange(-88,24,1.05):   # lacing
            for q in(-.62,.62):m.tube([(x0+q,y0+.06,zz),(x0+q,y0+.085,zz+.22),(x0+q,y0+.06,zz+.44)],.035,M_('thr',(.42,.40,.35),.8,20),5)
    return m
def drops(m,n,seed=2,R=(28,(-60,22)),sz=(.08,.42),near=None):
    w=M_('drop2',(.30,.32,.34),.035,20,f0=.09);g=np.random.default_rng(seed);a=np.arange(14)*2*np.pi/14;P0=[]
    for i in range(n):
        x=g.uniform(-R[0],R[0]);z=R[1][1]-(R[1][1]-R[1][0])*g.random()**2.2;r=g.uniform(*sz)*(.5+g.random()**3);y=-.0022*x*x-.55*abs(np.sin(np.pi*x/36.))**1.2-.10*abs(np.sin(np.pi*z/25.))**2+.01;sx,sz_=g.uniform(.8,1.25,2);S=[]
        for s_,h in((1.,0),(.97,.20),(.84,.36),(.6,.47),(.3,.53),(.02,.55)):S.append(np.c_[x+np.cos(a)*r*s_*sx,np.full(14,y+h*r),z+np.sin(a)*r*s_*sz_])
        X,f=gridmesh(np.array(S));f=outward(X,f,np.array([x,y-.1,z]));m.add(X,tris(f),w,normals(X,f))
def skinarcs(s,t,on,n=9,reach=(4,13),seed=0,c0=(0,.0,-6),sp=16.,r=.028,kk=1.):
    hy=lambda x,z:-.0022*x*x-.55*abs(np.sin(np.pi*x/36.))**1.2-.10*abs(np.sin(np.pi*z/25.))**2
    for i in range(n):
        h=np.random.default_rng(int(t*15+i*.37)*53+i*7+seed)
        if h.random()>.55*on+.08*(on>0):continue
        a=np.array([c0[0]+h.uniform(-sp,sp),0,c0[2]+h.uniform(-sp*1.6,sp)]);q=h.uniform(0,6.28);l=h.uniform(*reach);b=a+np.array([np.cos(q)*l,0,np.sin(q)*l]);k=h.uniform(.4,1.)*on*kk
        for p,e,w in bolt(a,b,int(h.integers(1e6)),.13,5,.55):
            p=p.copy();e=e.copy();p[1]=hy(p[0],p[2])+.10;e[1]=hy(e[0],e[2])+.10;s.stk.append([*p,*e,r*w,3.4*k*w,5.8*k*w,10.*k*w,0.]);s.stk.append([*p,*e,r*w*6,.25*k*w,.45*k*w,.95*k*w,0.])
        yield (a+b)/2+[0,1.1,0],k
class Charged(Air):
    ap=.10;ex=1.35;bloom=.95;tint=(.95,1.,1.05);vig=.5
    def build(s):
        m=Mesh();panel(m);drops(m,1500);s.setup(sky=stormsky(.75,9,warm=.9,hor=(.15,.17,.22)),hull=False,gr=False,fld=0,extra=[m])
    def frame(s,t):
        on=.25+.75*E((t-.35)/.9);L=[L_hid(p,.5,np.array([.35,.66,1.])*60*k) for p,k in skinarcs(s,t,on,14,(5,16),r=.04)];k=E(t/2.);s.dusk([L_rect((-16,13,-30),(0,0,-6),22,8,np.array([.60,.74,1.])*4.5),L_rect((22,9,-4),(0,0,-4),8,8,np.array([1.,.62,.36])*4.)]+L,sun=.5,env=1.1,fog=0.);g=np.random.default_rng(7)
        for i in range(70):   # drops landing
            per=g.uniform(.3,.6);u=t/per+g.random();c=int(u);a=u-c;h=np.random.default_rng(i*71+c*13);x,z=h.uniform(-12,12),h.uniform(-34,10);y=-.0022*x*x-.5*abs(np.sin(np.pi*x/36.))**1.2
            for j in range(4):q=h.uniform(0,6.28);f=lambda a:np.array([x+np.cos(q)*a*1.3,y+.05+2.6*a-3.4*a*a,z+np.sin(q)*a*1.3]);s.stk.append([*f(a),*f(max(0,a-.08)),.014,.5,.6,.72,.5*(1-a)])
        e=np.array([-5.+2.5*k,4.6-1.1*k,15.5-3.5*k]);f=np.array([1.2,-.1,1.-1.*k]);s.foc=float(np.linalg.norm(f-e));c=cam(e,f+[0,.3,-3],46.,.10-.04*k);rain(s,c,t,160,k=.6,dist=(4,40),r=.010);return c
# ================================================================ 14 hydrogen leaks by the tail
class Leak(Cells):
    """under the top of the hull: a cell sags, gas streams from a tear"""
    ex=1.5;bloom=.7;tint=(.98,1.,1.);vig=.55
    def build(s):
        m=Mesh();al=dural();R=170.;a=np.arange(NG)*2*np.pi/NG
        for z in(-170,0,170):
            p=[np.array([R*np.sin(x),R*np.cos(x),z]) for x in a];q=[np.array([(R-15)*np.sin(x+np.pi/NG),(R-15)*np.cos(x+np.pi/NG),z]) for x in a]
            for k in range(-9,10):j=k+1;truss(m,p[k],p[j],4.,3,al,.5,(0,0,1));m.tube([q[k],q[j]],.8,al,6);m.tube([p[k],q[k]],.55,al,5);m.tube([q[k],p[j]],.55,al,5)
        for k in range(-9,10):x=a[k];truss(m,(R*np.sin(x),R*np.cos(x),175),(R*np.sin(x),R*np.cos(x),-175),3.6,44,al,.42,(np.sin(x),np.cos(x),0))
        sk=M_('inn',(.30,.29,.26),.8,21,.06,(.2,.19,.17),.5);A=np.linspace(-1.7,1.7,70);X=np.array([np.stack([(R+4)*np.sin(A),(R+4)*np.cos(A),0*A+z],1) for z in(320,-620)]);x,f=gridmesh(X,False);N=-nz(x*[1,1,0]);fl=(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];m.add(x,tris(f),sk,N)
        cm=cellm();w=M_('net',(.10,.085,.06),.9)
        for z0 in(-255,-85,85):
            S=[];n_=130;B=np.linspace(0,2*np.pi,n_,endpoint=False);g=np.random.default_rng(int(z0+300));ph=g.uniform(0,6,4)
            for q in np.linspace(0,1,30):
                e=(1-abs(2*q-1)**7)**.5;rr=(R-24)*(.35+.65*e)*(1-.025*np.abs(np.cos(B*12))**8*e-.02*np.abs(np.cos(q*np.pi*6))**6*e);sag=(-15*np.exp(-((q-.5)/.3)**2)*np.exp(-(np.angle(np.exp(1j*(B-.10)))/.5)**2) if z0==-85 else 0);wr=1.3*np.sin(B*41+ph[0]+4*q)*np.sin(q*13+ph[1])+.8*np.sin(B*67+q*9);S.append(np.stack([(rr+sag+wr)*np.sin(B),(rr+sag+wr)*np.cos(B),np.full(n_,z0+(q-.5)*160)],1))
            X,f=gridmesh(np.array(S));f=outward(X,f,np.repeat(np.array(S).mean(1),n_,0));m.add(X,tris(f),cm,normals(X,f));S=np.array(S)
            for k in range(0,n_,6):m.tube(S[1:-1,k]*[1.006,1.006,1],.3,w,4)
            for j in(4,9,14,19,24):m.tube(np.r_[S[j],S[j][:1]]*[1.006,1.006,1],.3,w,4)
            if z0==-85:s.src=S[15,2]+np.array([0,1.5,0])
        tr=M_('tear',(.02,.015,.01),.9);c=s.src;m.tube([c+np.array([-9,1.2,4]),c+np.array([-3,1.,-1.5]),c+np.array([3,1.,1.]),c+np.array([9,.6,-3.5])],[.2,.75,.85,.15],tr,8);m.tube([c+np.array([-30,24,16]),c+np.array([-15,11,6]),c+np.array([-6,3,0])],.28,al,6);m.tube([c+np.array([6,2,-1]),c+np.array([9,6,-3]),c+np.array([8,9,-6]),c+np.array([12,10,-5])],.28,al,6)
        s.setup(sky=np.zeros((64,128,3),f32)+.004,hull=False,gr=False,fld=0,extra=[m])
    def frame(s,t):
        s.obj=list(s.static);c=s.src;g=np.random.default_rng(4);setlights([L_rect(c+np.array([-70,10,60]),c,26,26,np.array([1.,.74,.44])*15.),L_rect(c+np.array([70,16,-90]),c+[0,10,0],30,30,np.array([.45,.68,1.])*17.),L_hid(c+np.array([6,20,-24]),5,np.array([.5,.8,1.])*13.)],(0,1,0),(0,0,0));s.glob=dict(fog=.0009,fogc=(.030,.034,.040),far=2000.,env=0.,amb=(.016,.017,.020));s.am=(.3,.4,-.8,.55,.80,1.05,.05,.07,.09);s.pl=(0,0,0,0,0,0,1)
        for i in range(190):
            lf=1.7;ph=t/lf+g.random();n_=int(ph);a=ph-n_;h=np.random.default_rng(i*31+n_);d=h.normal(0,1,3);up_=30*(1-np.exp(-3.4*a));sp=a**1.1*52;p=c+np.array([h.uniform(-7,7)+d[0]*sp*.55,1+up_-.10*abs(d[0]*sp*.3),h.uniform(-2.5,2.5)+d[2]*sp*.7]);p[1]=min(p[1],c[1]+23);s.puf.append(PF(p,2.4+13*a,.50*(1-a)**1.1*min(1,a*16),0,(.62,.78,.95),h.uniform(0,90),t*1.1+i,.34,1.1))
        for i in range(150):a=(t*1.5+g.random())%1;d=g.normal(0,1,3);f=lambda a:c+np.array([d[0]*12*a+g_[0],1+26*a,d[2]*8*a+g_[1]]);g_=(g.uniform(-7,7),g.uniform(-2,2));s.stk.append([*f(a),*f(a-.05),.05,.22*(1-a),.36*(1-a),.5*(1-a),0.])
        k=E(t/2.6);e=c+np.array([-36+17*k,17-1.*k,48-13*k]);return cam(e+shake(t,.25,1.2),c+np.array([3,7,-7]),56.,-.05)
# ================================================================ 15 one spark
class Spark(Air):
    ap=.13;ex=1.25;bloom=1.1;tint=(.97,1.,1.04);vig=.55;T0=1.02
    def build(s):
        m=Mesh();al=M_('lal',(.55,.56,.57),.30,21,1.,(.35,.33,.30),.4,metal=.85);fu=M_('fabu',(.33,.31,.27),.8,20,9.,(.24,.22,.2),.5,bump=.004)
        X_,Z=np.meshgrid(np.linspace(-14,14,120),np.linspace(-24,10,140),indexing='ij');Y_=3.1+.10*X_+.16*np.sin(X_*.9+Z*.3)+.05*np.sin(X_*3.1+Z*1.7)+.02*np.sin(X_*9);x,f=gridmesh(np.stack([X_,Y_,Z],-1),False);N=normals(x,f);k=np.sign(N[:,1].sum());m.add(x,tris(f) if k<0 else tris(f)[:,::-1],fu,-N*k)
        # girder below: channel with lightening holes, lattice strips, rivets
        for z in(-1.2,1.2):
            m.tube([(-16,-.55,z),(16,-.55,z)],.16,al,10);m.box((0,-.72,z),(32,.10,.62),al,.03)
            for xx in np.arange(-15,15.1,.62):m.lathe((xx,-.655,z),[(.085,0),(.075,.045),(.04,.07),(0,.075)],al,12)
        for i,xx in enumerate(np.arange(-15,15,2.1)):
            for sg in(0,1):a=np.array([xx+sg*2.1,-.60,-1.2]);b=np.array([xx+(1-sg)*2.1,-.60,1.2]);m.tube([a,b],.10,al,8)
            m.lathe((xx,-.50,1.2),[(.20,0),(.18,.10),(.09,.16),(0,.17)],al,14);m.lathe((xx,-.50,-1.2),[(.20,0),(.18,.10),(.09,.16),(0,.17)],al,14)
        m.lathe((.0,-.42,1.2),[(.26,0),(.24,.22),(.10,.52),(.03,.66),(0,.67)],al,20);s.tip=np.array([0,.25,1.2]);s.top=np.array([.15,3.1+.016,1.2])
        for xx in np.arange(-13,13,1.3):m.tube([(xx,3.02+.10*xx,-24),(xx,3.02+.10*xx,10)],.018,M_('thr',(.42,.40,.35),.8,20),4)
        s.setup(sky=np.zeros((64,128,3),f32)+.006,hull=False,gr=False,fld=0,extra=[m])
    def frame(s,t):
        s.obj=list(s.static);u=t-s.T0;L=[];g=np.random.default_rng(5);col=(7.,10.,16.);mid=(s.tip+s.top)/2
        for h0,w in((.18,.22),(.42,.3),(.58,.25),(.74,.45),(.86,.5)):
            if 0<=t-h0<.05:arcs(s,s.tip,s.tip+(s.top-s.tip)*(.25+.5*w)+np.array([.5-w,0,.2]),t,2,.010,col,.2,int(h0*100),w*1.6,5.,4);L.append(L_hid(s.tip+[0,.5,0],.2,np.array([.5,.75,1.])*240*w))
        if u>=0:
            e=np.exp(-u*4.5);fl=1.+.35*np.sin(u*190);arcs(s,s.tip,s.top,t,3,.011,(2.6,3.8,6.4),.11,3,1.*(.35+e),4.,6);L.append(L_hid(mid+[0,0,.8],.35,np.array([.55,.78,1.])*190*(e*fl+.03)))
            for i in range(130):   # the gas catches
                q=nz(g.normal(0,1,3)*[1.2,.35,1.]);b=g.uniform(0,.22);a=u-.06-b
                if a>0:r=11*(1-np.exp(-2.2*a))*g.uniform(.3,1.);p=mid+q*r;p[1]=np.clip(p[1],-.2,2.8+.1*p[0]);s.puf.append(PF(p,.5+3.4*(1-np.exp(-2.4*a)),1.0,1.75*min(1,a*7),(.1,.1,.12),g.uniform(0,90),t*2.5+i,.28,1.))
            L.append(L_hid(mid+np.array([0,.3,1.]),1.2,FC*(38*E((u-.05)/.35))));s.flash=.16*np.exp(-u*9)+.75*E((u-.60)/.18)
            for i in range(90):q=nz(g.normal(0,1,3));v=g.uniform(6,26);f=lambda a:mid+q*v*a-np.array([0,20*a*a,0]);s.stk.append([*f(u),*f(max(0,u-.02)),.018,4*e,3*e,2.2*e,0.])
        for i in range(26):a=(t*.25+g.random())%1;s.puf.append(PF(np.array([g.uniform(-9,9)+3*a,1.1+1.5*g.random(),g.uniform(-10,3)]),1.3+1.6*a,.16*np.sin(np.pi*a),0,(.55,.68,.82),i*2.,t+i,.36,1.))
        setlights([L_rect((-7,3.,7.5),(0,1,0),2,4,np.array([.55,.72,1.])*6.),L_rect((8,-1.5,5),(0,1,0),3,3,np.array([1.,.66,.36])*5.),L_rect((1,1.4,-16),(0,1.4,0),12,2.4,np.array([.4,.6,1.])*3.)]+L);s.glob=dict(fog=.004,fogc=(.018,.022,.030),far=200.,env=.3,amb=(.010,.011,.014));s.am=(-.3,.5,.8,.30,.38,.5,.03,.04,.05);s.pl=(*mid,*(np.array([.6,.8,1.])*(5*np.exp(-u*5) if u>=0 else .5)),1.5);k=E(t/1.4);e=np.array([-2.5+1.5*k,1.05+.1*k,9.4-2.6*k]);s.foc=float(np.linalg.norm(mid-e));return cam(e+shake(t,.06 if u>0 else .01,14),mid+np.array([.1,-.05,0]),38.,.04)
# ================================================================ 16 ignition
class Ignite(Air):
    """first the skin glows from inside, then the top of the tail opens"""
    ex=1.12;bloom=.95;fogk=.00005
    def build(s):s.setup(sky=stormsky(.50,7),fld=.95,burn=dict(sf=.10,u0=.83,lag=.9),skel=dict(detail=1.,u0=.55),crowd=['sail']*10+['coat']*5+['grey']*3+['lady']*2,cars=((-330,2560,200),(-210,2660,170)));s.N0=s.H.N3.copy()
    def frame(s,t):
        T=(t-.30)*1.15;M=SHIPM(0,640-8*max(0,t-.8)**2,0,0,0)@mtx((0,0,0),0,-1.2*max(0,t-.7)**2);s.ship(M,T);O=(M@np.r_[zpt(.83,0.),1])[:3]
        flames(s,T,M,s.b,300,1.15,rise=330,size=1.05,smoke=.2);g=np.random.default_rng(12);u=t-.32
        if u>0:
            for i in range(170):   # hydrogen mushroom
                b=g.uniform(0,.75);a=u-b;d=nz(np.array([g.normal(0,.55),1.+g.uniform(0,.7),g.normal(0,.55)]));v=g.uniform(300,980);r0=g.uniform(40,90);sd=g.uniform(0,90);q=g.uniform(.5,1.15)
                if a<=0:continue
                p=O+np.array([g.normal(0,40),-30,g.normal(0,70)])+d*v*(1-np.exp(-1.8*a))/1.8+np.array([0,60*a,0]);r=r0+150*(1-np.exp(-2.1*a))*q;s.puf.append(PF(p,r,1.35*np.exp(-a*.2),max(0,2.7*np.exp(-a*1.05)*q-.08),(.070,.060,.054),sd,a*1.5+i,.27+.10*a,.8))
            sparks(s,t,O,np.array([90,40,160]),int(420*min(1,u*2)),r=1.6,v=(300,800))
        fl=np.exp(-max(0,u)*3.2)*(u>0);L=[L_fl(O+np.array([0,120+260*min(1,max(0,u)),0]),150+150*min(1,max(0,u)),FC*(75*fl+26*E(u/.3)))]
        h=np.random.default_rng(7);S=[]
        for i in range(20):
            x,z=h.uniform(-420,40),h.uniform(1750,2330);r=t-h.uniform(.55,1.15);yw=h.uniform(-.5,.2);v=h.uniform(44,58);y0=np.pi+h.uniform(-.3,.3);tu=E(r/.28)   # look, turn round, run
            if r<.28:S.append(dict(p=(x,0,z),yaw=y0+(yw-(y0-2*np.pi*(y0-yw>np.pi))-2*np.pi*0 if False else (yw-y0))*tu,mode='look',lean=-.12+.30*tu,nod=-.4*(1-tu)))
            else:S.append(runner(i,r-.28,x,z,yw,v))
        s.people(S);s.dusk(L+firelight(T,M,s.b,.8),sun=.22,env=1.0-.25*E(u/.5),fogc=(.045,.036,.034));s.flash=.5*np.exp(-max(0,t)*7)+.16*fl;k=E5(t/2.4);return cam(np.array([-430+40*k,21,2660+30*k])+shake(t,2.6*fl+.5*(u>0),11),(-30,560+110*k,900),54.,.02*k)
# ================================================================ 17 thirty-four seconds
class Race(Air):
    """along the side: the front of the fire overtakes the camera"""
    ex=1.05;bloom=.9;fogk=.00005
    def build(s):s.setup(sky=stormsky(.50,7),fld=.95,burn=dict(sf=.20,u0=.84,noise=.16,lag=.28),skel=dict(detail=1.),res=(420,8),mast=(700,-1900),crowd=['sail']*14+['coat']*6+['grey']*3,hang_=(-4200,-2400,20))
    def frame(s,t):
        T=.95+t*1.12;M=SHIPM(0,560-62*t,0,0,0)@mtx((0,0,0),0,-4.-3.9*t);s.ship(M,T);flames(s,T,M,s.b,420,1.1,rise=300,size=.95,smoke=.3,life=1.3);sparks(s,t,(M@np.r_[0,120,zz_(max(.1,s.b.front(T))),1])[:3],np.array([190,110,260]),460,r=1.5);h=np.random.default_rng(4);S=[]
        for i in range(23):S.append(runner(i,t+.3,h.uniform(-820,-330),h.uniform(-1500,-300),h.uniform(-.35,.35)+np.pi-.45,h.uniform(44,62)))
        s.people(S);s.dusk(firelight(T,M,s.b,1.15)+[L_hid((-1700,900,-2100),260,np.array([.5,.66,1.])*9.)],sun=.14,env=.85,fogc=(.050,.034,.028));k=t/2.9;return cam(np.array([-900+60*k,40-6*k,-1950+120*k])+shake(t,1.6,7),(-60,420-120*k,-330-60*k),64.,-.04)
# ================================================================ 18 people jump
class Jump(Air):
    """under the passenger deck, a few metres above the ground"""
    ex=1.1;bloom=.9;fogk=.0002
    def build(s):s.setup(sky=stormsky(.40,7),fld=.95,lit=.7,burn=dict(sf=.14,u0=.84,noise=.35,lag=.30),skel=dict(detail=1.),res=(760,10),crowd=['white','grey','lady','white','white','grey','lady','sail','sail','sail','sail'])
    def frame(s,t):
        T=2.72+.62*t;M=SHIPM(0,246-20*t,0,0,0)@mtx((0,0,0),0,-4.2-.8*t);s.ship(M,T);flames(s,T,M,s.b,360,1.1,rise=260,size=.85);P_=lambda u,th:(M@np.r_[zpt(u,-th,1.),1])[:3];S=[]
        for i,(u,t0,vx) in enumerate(((.318,.02,-26),(.345,.45,-31),(.305,.80,-24),(.330,1.15,-28),(.358,1.42,-30),(.312,-.55,-27),(.338,-.9,-29))):
            a=t-t0;p0=P_(u,2.20);M0=p0+np.array([-3,-5,0])
            if a<0:S.append(dict(p=M0+np.array([5.5,-3.5,0]),yaw=-np.pi/2,mode='look',lean=.35));continue
            fl=np.sqrt(max(.01,2*(M0[1]-.2)/98.));y=M0[1]-49*min(a,fl)**2
            if a<fl:S.append(dict(p=(M0[0]+vx*a,y,M0[2]+4*a),yaw=-np.pi/2+.3*np.sin(i*2),mode='jump',pitch=8*np.sin(a*4+i),ph=i))
            else:b=a-fl;S.append(dict(p=(M0[0]+vx*fl-max(0,b-.18)*52,0,M0[2]+4*fl-9*b),yaw=-np.pi/2-.15,mode='run',ph=b*52/5.6+i,sc=1. if b>.18 else .86))
        h=np.random.default_rng(2)
        for i in range(4):S.append(dict(p=(-250-i*22+30*t,0,-360+i*46),yaw=np.pi/2+.2,mode='run',ph=(30*t)/5.6+i))
        s.people(S);c0=P_(.335,1.9);sparks(s,t,c0+np.array([-30,60,0]),np.array([90,60,260]),200,r=.35,v=(-60,120));s.dusk(firelight(T,M,s.b,.55)+[L_rect(c0+np.array([-190,90,330]),c0+[-30,-60,0],120,120,FC*7.*(1+.2*np.sin(t*21))),L_rect(c0+np.array([-240,120,-330]),c0+[-30,-60,0],120,120,np.array([.5,.66,1.])*3.2),L_rect((-250,70,-330),(-130,60,-400),60,60,np.array([1.,.66,.36])*15.)],sun=.10,env=.75,fogc=(.070,.040,.026));k=E(t/2.);return cam(np.array([-440+26*k,13,-690+36*k])+shake(t,.6,8),(-122,80-16*k,-378),36.,.03)
# ================================================================ 19 the cabin boy
class Soaked(Air):
    ap=.07;ex=1.15;bloom=.8;tint=(1.03,1.,.96);vig=.5
    def build(s):
        m=Mesh();al=dural();fb_=M_('inn2',(.34,.32,.28),.8,21,.3,(.2,.17,.13),.5);fl=M_('gfl',(.20,.19,.17),.5,21,.6,(.1,.1,.1),.5);tk=M_('tnk',(.46,.47,.47),.28,21,.6,(.25,.25,.25),.5,metal=.7);dk=M_('dk',(.07,.075,.07),.45,21)
        m.quad((-9,0,30),(18,0,0),(0,0,-110),fl);m.quad((-9,24,-80),(18,0,0),(0,0,110),fb_)
        for sg in(-1,1):
            m.quad((sg*9,0,30) if sg>0 else (-9,0,-80),(0,0,-110) if sg>0 else (0,0,110),(0,24,0),fb_)
            for z in range(-76,31,12):truss(m,(sg*8.3,0,z),(sg*8.3,24,z),1.5,9,al,.16,(0,0,1))
            m.tube([(sg*7.9,8.6,30),(sg*7.9,8.6,-80)],.16,al,8);m.tube([(sg*7.9,17,30),(sg*7.9,17,-80)],.3,tk,8)
        for z in range(-76,31,12):truss(m,(-8.5,23,z),(8.5,23,z),1.5,9,al,.16,(0,0,1))
        m.cyl((-7,21.2,-12),(7,21.2,-12),2.5,tk,40);[m.torus((x,21.2,-12),2.55,.16,dk,40,8,'x') for x in(-5,0,5)]
        for z,x in((-22,5.5),(-34,-5.6)):m.box((x,3.4,z),(4,6.6,5),dk,.2)
        s.setup(sky=np.zeros((64,128,3),f32)+.01,hull=False,gr=False,fld=0,names='WF',extra=[m])
    def frame(s,t):
        s.obj=list(s.static);a=A_('WF');b=np.array([0,0,-7.5+1.4*t]);yw=-.12;u=t-.35;im=E(u/.16)*(u>0);p=stand(a,b,yw,t,2,1.3,-1.25,1.2,-.6);p.drop=.5+.55*im;p.spine=p.spine+np.array([10+13*im,0,0]);h0=b+np.array([0,a.ec.mean(0)[1]-a.sole,0]);Y=yawm(yw);g=np.random.default_rng(6)
        for d,q in(('L',1),('R',-1)):
            e1_=h0+Y@np.array([q*2.1,-3.2,3.0]);e2_=h0+Y@np.array([q*1.75,-.75-.5*im,2.9]);hand(a,p,d,mix_(e1_,e2_,E((t-.05)/.30)),Y@nz(np.array([-q*.75,.65,.1])),Y@nz(np.array([0,.3,1.])),Y@np.array([q*1.,-.5,.2]),None);p.curl[d]=.8
        p.look=b+Y@np.array([2,9+5*(1-im),40.]);p.ex=mixex((SHOCK,1.15-.35*im),(WORRY,.7),({'eye-left-closure':.35,'eye-right-closure':.35,'mouth-open':.2},im*.9));s.act('WF',p);h=s.I['WF'].headpt()
        if u>0:
            for i in range(1150):   # water sheet from the burst tank
                lf=.42;ph=t/lf+g.random();n_=int(ph);a_=ph-n_;q=np.random.default_rng(i*17+n_);x0,z0=q.normal(0,2.6),q.normal(0,1.2)
                if (n_*lf-g.random()*0)+a_*lf<.35:continue
                v=np.array([x0*1.6+q.normal(0,3),-16+q.normal(0,5),4+q.normal(0,5)]);f=lambda w:np.array([x0,19.6,-9.6+z0])+v*w-np.array([0,49*w*w,0]);w=a_*lf;r=f(w)
                if r[1]<h[1]+1.2 and abs(r[0]-h[0])<1.5 and abs(r[2]-h[2])<1.8:dd=nz(np.array([r[0]-h[0]+q.normal(0,.4),.25,r[2]-h[2]+q.normal(0,.4)+.4]));r=h+dd*(1.7+14*max(0,w-.25));r2=r-dd*.5
                else:r2=f(max(0,w-.022))
                if r[1]>0:s.stk.append([*r,*r2,q.uniform(.008,.030),.66,.68,.70,.5])
            for i in range(70):ph=t*1.9+g.random();a_=ph%1;q=np.random.default_rng(i*19+int(ph));s.puf.append(PF(np.array([q.normal(0,2.2+2*a_),19-17*a_,-9.5+q.normal(1.2,1.6)+4*a_]),1.+2.3*a_,.55*(1-a_)*min(1,u*4),0,(.80,.84,.90),i*1.7,t*3+i,.44,1.))
            for i in range(60):ph=t*2.2+g.random();a_=ph%1;q=np.random.default_rng(i*23+int(ph));x=b+np.array([q.normal(0,3.5),0,q.normal(2,3.)]);o=q.normal(0,1,3);f=lambda w:x+np.array([o[0]*5*w,max(0,9*w-10*w*w),o[2]*5*w]);s.stk.append([*f(a_),*f(max(0,a_-.06)),.05,.55,.58,.62,.5])
        for i in range(70):   # fire at the end of the corridor
            a_=(t*1.3+g.random())%1;s.puf.append(PF((g.uniform(-8,8),2+20*a_,-52-g.uniform(0,20)+10*a_),4+5*a_,1.2*(1-a_)**.5,2.4*(1-a_),(.05,.045,.04),i*1.3,t*2+i,.26,.8))
        for i in range(26):a_=(t*.5+g.random())%1;s.puf.append(PF((g.uniform(-8,8),21+1.5*a_,-45+48*a_),4+4*a_,.5*np.sin(np.pi*a_),.25*(1-a_)**3,(.06,.05,.045),i*2.1,t+i,.3,.8))
        fl=1+.16*np.sin(t*23)+.1*np.sin(t*37);setlights([L_rect((0,12,-46),(0,12,0),16,20,FC*13*fl),L_rect((-7,16,8),h,5,8,np.array([1.,.58,.30])*4.6*fl),L_rect((7.5,19,4),h,5,5,np.array([.50,.66,1.])*4.),L_rect((3,22.8,-22),(0,6,-14),7,5,FC*7*fl)]);s.glob=dict(fog=.004,fogc=(.095,.050,.028),far=300.,env=.0,amb=(.05,.036,.028));s.am=(0,.3,-1,1.1,.62,.34,.16,.17,.2);s.pl=(0,0,0,0,0,0,1);k=E(t/2.3);e=h+np.array([2.4-1.8*k,-1.9+.5*k,15.5-2.5*k]);s.foc=float(np.linalg.norm(h-e))-.8;return cam(e+shake(t,.10+.16*im*np.exp(-max(0,u)*2),9),s.sm(h)+np.array([0,-1.,0]),44.,.03)
class Escape(Air):
    """he runs out, the burning bow comes down behind him"""
    ap=.03;ex=1.1;bloom=.9;fogk=.00016
    def build(s):s.setup(sky=stormsky(.45,7),fld=1.,names='WF',burn=dict(sf=.14,u0=.84,noise=.35,lag=.30),skel=dict(detail=1.),crowd=['coat','grey','sail','sail','lady','white'])
    def frame(s,t):
        T=5.2+t;M=SHIPM(-60,170-22*t,-1250,180-38,0)@mtx((0,0,0),0,-3.5);s.ship(M,T,gearoff=4.);flames(s,T,M,s.b,360,1.1,rise=260,size=.85);a=A_('WF');v=47.;p=walk(a,t,lambda q:(np.array([-26+.20*q,-150+q*.98]),.20),v,12.5,3.,1.,2.,1.);p.look=np.array([10,22,300.]);p.ex=mixex((SHOCK,.75),(WORRY,.6));s.act('WF',p);h=s.I['WF'].headpt();h_=np.random.default_rng(3);S=[]
        for i,(x,z,yw,vv) in enumerate(((60,-250,.1,46),(-95,-290,-.2,44),(120,-330,.3,50),(-60,-350,-.1,48),(20,-380,.0,40),(96,-210,.35,46))):S.append(runner(i,t,x,z,yw,vv))
        s.people(S);g=np.random.default_rng(5)
        for d in'LR':   # splashes at the feet
            q=s.I['WF'].joint(f'foot.{d}')
            if q[1]<2.2:
                for i in range(26):o=g.uniform(0,6.28);w=g.random();y_=.3+4*w*(1-w)*2.2*g.random();s.stk.append([q[0]+np.cos(o)*5*w,y_,q[2]+np.sin(o)*5*w,q[0]+np.cos(o)*4.6*w,y_-.25,q[2]+np.sin(o)*4.6*w,.035,.7,.45,.28,.4])
        sparks(s,t,h+np.array([0,10,-50]),np.array([60,40,40]),150,r=.10,v=(-20,40),life=1.2);fl=1+.14*np.sin(t*21)+.1*np.sin(t*34);s.dusk(firelight(T,M,s.b,.30)+[L_rect(h+np.array([26,12,-34]),h,26,26,FC*5*fl),L_rect(h+np.array([-16,10,22]),h-[0,3,0],12,12,np.array([.55,.68,1.])*2.6),L_rect(h+np.array([18,4,18]),h-[0,3,0],10,10,np.array([1.,.62,.36])*2.2*fl)],sun=.12,env=.8,fogc=(.060,.038,.028));k=t/2.4;e=np.array([-4+6*k,11.5-.5*k,-150+47*t+34-7*k]);s.foc=float(np.linalg.norm(h-e));return cam(e+shake(t,.45,8),s.sm(h)+np.array([-1.5,-2.2,0]),50.,.02*np.sin(t*3))
# ================================================================ 21 the wreck
def wob_(sd=3,k=1.):
    """collapse: the frame sinks and buckles on the ground"""
    g=np.random.default_rng(sd);A=g.normal(0,1,(6,3));b=g.uniform(0,6,6)
    def f(p):
        p=np.asarray(p,float);u=(p[2]+ZL/2)/ZL;R=float(zr(np.clip(u,.01,.99)));h=.52+.10*np.sin(u*9+1)+.06*np.sin(u*23);y=p[1]+R;y=y*h;y=max(y,1.5+.02*abs(p[0]));n=sum(np.sin(p@A[i]*.011+b[i]) for i in range(3));n2=sum(np.sin(p@A[i]*.03+b[i]) for i in range(3,6));return np.array([p[0]*(1.18-.1*h)+9*n*k+4*n2,y+7*n2*k*(y>12)+5*n*(y>12),p[2]+8*n*k])
    return f
class Wreck(Air):
    """what is left. people stand still, hats in hand"""
    ex=1.55;bloom=.8;fogk=.00022;night=True
    def build(s):
        g=np.random.default_rng(8);gone=[(g.uniform(0,1),g.uniform(-3.1,3.1),g.uniform(.01,.03),g.uniform(.2,.5)) for _ in range(34)];kp=lambda u,a:not any(abs(u-x)<w and abs((a-y+np.pi)%(2*np.pi)-np.pi)<h for x,y,w,h in gone);s.setup(sky=stormsky(.40,7,warm=1.25),hull=False,gr=False,fld=.95,crowd=['coat','grey','sail','lady','coat','sail','grey','coat','sail','sail','coat','grey'],mast=(560,-1700));W_=Mesh();skeleton(W_,wob=wob_(),keep=kp,detail=1.,r_=1.5,mt=M_('brnt',(.13,.115,.10),.6,21,.3,(.30,.16,.08),.6,metal=.5));hot=M_('hotb',(1.,.30,.07),.6,27,em=3.5);rb=M_('ash',(.05,.046,.042),.9,20,.2,(.09,.08,.07),.5)
        f=wob_()
        for k in range(150):u=g.uniform(.05,.95);R=float(zr(u));q=f(np.array([g.uniform(-.8,.8)*R,-R,zz_(u)]));W_.push((q[0],0,q[2]),g.uniform(0,360),g.uniform(-20,20),g.uniform(-20,20));l=g.uniform(8,34);W_.box((0,1.5,0),(l,g.uniform(1,4),l*g.uniform(.2,.6)),rb if k%4 else hot);W_.pop()
        for k in range(60):u=g.uniform(.05,.95);R=float(zr(u));q=f(np.array([g.uniform(-1,1)*R,-R+g.uniform(0,40),zz_(u)]));d=g.normal(0,1,3);W_.tube([q,q+nz(d)*g.uniform(20,60)+[0,12,0]],1.3,MB['brnt'],5)
        upmats();s.static.append(W_.up());s.Mw=SHIPM(0,0,0,24);s.put(s.static[-1],s.Mw);s.fw=f;s.lam=[(g.uniform(.06,.92),g.uniform(-.6,.6),g.uniform(.5,1.2)) for _ in range(26)]
    def fires(s,t,k=1.):
        g=np.random.default_rng(4);L=[]
        for j,(u,x,w) in enumerate(s.lam):
            R=float(zr(u));q=(s.Mw@np.r_[s.fw(np.array([x*R,-R,zz_(u)])),1])[:3]
            for i in range(9):a=(t*1.1+g.random())%1;s.puf.append(PF(q+np.array([g.uniform(-16,16)+14*a,4+64*a*w,g.uniform(-16,16)]),(11+15*a)*w,1.1*(1-a)**.5,2.3*(1-a)*k,(.05,.045,.04),j*3+i,t*1.8+i,.27,.8))
            if j%3==0:L.append(L_fl(q+np.array([0,26,0]),30*w,FC*26*k*(1+.25*np.sin(t*15+j*2))))
        for i in range(70):a=(t*.16+g.random())%1;u=g.uniform(.05,.95);q=(s.Mw@np.r_[0,80,zz_(u),1])[:3];s.puf.append(PF(q+np.array([190*a+g.normal(0,30),640*a,g.normal(0,40)]),50+150*a,.62*(1-a)*min(1,a*6),.16*max(0,1-a*4)*k,(.060,.052,.050),i*1.7,t*.35+i,.32,1.))
        return L
    def frame(s,t):
        s.obj=list(s.static);L=s.fires(t);S=[];P_=((-52,-1420,.5),(-36,-1408,.3),(-16,-1432,.15),(8,-1415,.0),(27,-1428,-.1),(44,-1404,-.25),(-82,-1385,.6),(70,-1380,-.3),(96,-1350,-.4),(-120,-1330,.5),(130,-1310,-.4),(-4,-1340,.0))
        for i,(x,z,yw) in enumerate(P_):S.append(dict(p=(x,0,z),yaw=yw+.06*np.sin(t*.5+i),mode='stand',lean=.03+.01*np.sin(t*.8+i),nod=.35 if i%3 else .1))
        s.people(S);sparks(s,t,(0,60,-500),np.array([330,50,700]),150,r=.9,v=(60,180),life=3.);s.dusk(L+[L_hid((0,120,-900),60,FC*14)],sun=.14,env=.85,fogc=(.052,.040,.036));k=t/3.9;return cam((-30+34*k,19+3*k,-1560-26*k),(6,92-6*k,-1000),48.-2*k)
# ================================================================ 22 morning after
class Dawn(Wreck):
    """from above, in the mist"""
    ex=1.;bloom=.5;tint=(1.02,1.,.99);sat=1.0;fogk=.00005
    def build(s):
        Wreck.build(s);s.sd=nz(np.array([.55,.16,.70]));setsky(dsky((.06,.10,.18),(.46,.30,.22),s.sd,(1.,.60,.32),.35,(.30,.25,.27),5,(.12,.12,.13)));m=Mesh();hangar(m,2050,1500,-28,.3);car30(m,-330,-1180,40,on=False);car30(m,-372,-1100,75,on=False);car30(m,390,-900,-50,on=False);upmats();s.static.append(m.up())
    def frame(s,t):
        s.obj=list(s.static);g=np.random.default_rng(6);S=[dict(p=(x,0,z),yaw=yw,mode='stand') for x,z,yw in((-290,-1120,.9),(-276,-1108,.8),(-250,-700,1.2),(330,-620,-1.),(345,-610,-1.1),(300,160,-1.3),(-330,300,1.5),(-318,312,1.5),(60,-1420,.1),(76,-1416,0),(-420,-300,1.4),(410,520,-1.5))];s.people(S)
        for i in range(46):a=(t*.10+g.random())%1;u=g.uniform(.1,.9);q=(s.Mw@np.r_[0,70,zz_(u),1])[:3];s.puf.append(PF(q+np.array([-90*a,420*a,-60*a]),36+110*a,.30*(1-a)*min(1,a*6),0,(.50,.47,.47),i*1.7,t*.25+i,.36,1.))
        for i in range(70):s.puf.append(PF((g.uniform(-2600,2600)+14*t,g.uniform(0,50),g.uniform(-1700,3400)),g.uniform(150,330),.085,0,(.70,.56,.48),i*1.3,t*.08,.20,1.,2.,.35))
        s.dusk(sun=4.2,sd=s.sd,sc=(1.,.60,.32),env=.8,fogc=(.40,.28,.22));s.am=(*s.sd,.75,.55,.40,.20,.21,.25);k=E(t/2.6)*.5+.5*t/2.6;return cam((-640+150*k,430+110*k,-1830+190*k),(30,20,-230+80*k),56.,-.04)
# ================================================================ 23 and a rope
class Loop(Air):
    """rain on a puddle, the rope in it, the fire in the reflection; the last look goes up the rope into the first picture"""
    ap=.075;ex=1.45;bloom=.9;vig=.5
    def build(s):
        m=Mesh();pw=M_('pud2',(.010,.011,.013),.035,21,.8,(.008,.008,.01),.2,bump=.016,f0=.06);a=np.linspace(0,2*np.pi,90,endpoint=False);r=1+.14*np.sin(a*3+1)+.08*np.sin(a*7);X=np.c_[np.cos(a)*r*36,np.full(90,.10),np.sin(a)*r*30-12];m.add(np.r_[X,[[0,.10,-12]]],np.c_[(np.arange(90)+1)%90,np.arange(90),np.full(90,90)],pw,np.tile([0,1.,0],(91,1)));P_=np.r_[[[30,.5,16]],coil((0,0,-3),6.6,2.2,.62),hang((7,.66,-.5),(15,.6,-34),0,24)[1:],hang((15,.6,-34),(-30,.6,-120),0,30)[1:]];P_[:,1]+=.0;P_=np.stack([np.convolve(np.r_[[P_[0,k]]*3,P_[:,k],[P_[-1,k]]*3],np.ones(7)/7,'valid') for k in range(3)],1);s.P=P_
        s.ropemats=lambda:ropemesh([(0,0,0),(0,1,0)],1.,fine=True);W_=Mesh();skeleton(W_,wob=wob_(),detail=.7,r_=2.,mt=M_('brnt',(.13,.115,.10),.6,21,.3,(.30,.16,.08),.6,metal=.5));q=ropemesh(P_,1.02,turn=8.,fine=True);s.setup(sky=stormsky(.45,7,warm=1.2),hull=False,gr=False,fld=1.,extra=[m,q,W_]);s.Mw=SHIPM(60,0,-1750,30);s.put(s.xt[2],s.Mw);s.fw=wob_();g=np.random.default_rng(3);s.lam=[(g.uniform(.06,.92),g.uniform(-.6,.6),g.uniform(.8,1.9)) for _ in range(26)]
        s.rg=[]
    def frame(s,t):
        s.obj=list(s.static);L=Wreck.fires(s,t,1.);s.dusk(L+[L_fl((60,70,-900),90,FC*16*(1+.15*np.sin(t*17))),L_rect((-15,13,-12),(0,0,-2),8,8,np.array([1.,.55,.25])*9.*(1+.1*np.sin(t*19))),L_rect((13,11,9),(0,0,-3),7,7,np.array([.55,.70,1.])*6.)],sun=.2,env=1.,fogc=(.050,.038,.034));g=np.random.default_rng(9)
        for i in range(70):   # rings on the water
            per=.9;ph=t/per+g.random();n_=int(ph);a=ph-n_;h=np.random.default_rng(i*13+n_*7);x,z=h.uniform(-20,20),h.uniform(-34,5);R=3.2*a+.1;w=.5*(1-a)**1.6;th=np.linspace(0,2*np.pi,26)
            for p,q in zip(th[:-1],th[1:]):s.stk.append([x+R*np.cos(p),.14,z+R*np.sin(p),x+R*np.cos(q),.14,z+R*np.sin(q),.016,.62*w,.42*w,.30*w,0.])
            if a<.35:
                for j in range(4):q=h.uniform(0,6.28);f=lambda b:np.array([x+np.cos(q)*b*2.2,.12+8*b-20*b*b,z+np.sin(q)*b*2.2]);s.stk.append([*f(a),*f(max(0,a-.04)),.016,.8,.6,.45,.5])
        k=E(t/3.4);f=np.array([-.5+1.*k,.6,2.5-3.5*k]);e=np.array([-7.5+6.*k,8.6-4.2*k,19.-7.5*k]);s.foc=float(np.linalg.norm(f-e));s.fade=.0;c=cam(e,f+np.array([.5,1.+1.5*k,-5.]),46.-3*k,.05-.05*k);rain(s,c,t,220,k=.7,dist=(4,60),r=.010);return c
