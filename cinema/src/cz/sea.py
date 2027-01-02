# RMS Titanic, open sea, ice. Units 1 = 10 cm, water level y=0, bow towards -z, port = -x ... (ship faces -z so starboard is +x)
Zb,Zs=-1345.,1345.
def wsea(rough=.045,amp=.30,sc=.035,c=(.003,.007,.011)):return M_('sea%d'%int(amp*1000+sc*1e5),c,rough,21,sc,(.002,.005,.008),.3,bump=amp,f0=.03)
def sheer(u):return 165+26*np.clip((.30-u)/.30,0,1)**1.7+17*np.clip((u-.72)/.28,0,1)**1.7
def hw(u,y):
    """half width of the hull at station u (0 bow .. 1 stern) and height y"""
    u=np.asarray(u,float);d=140*np.where(u<.27,np.sin(np.pi/2*np.clip(u/.27,0,1))**.80,np.where(u>.74,np.sqrt(np.clip(1-(np.clip((u-.74)/.262,0,1))**2.6,0,1)),1.))
    wl=140*np.where(u<.34,np.sin(np.pi/2*np.clip((u-.004)/.336,0,1))**1.05,np.where(u>.66,np.clip((.975-u)/.315,0,1)**.62,1.));t=np.clip(y/165.,0,1)**1.25;w=wl*(1-t)+d*t
    return np.where(y<0,wl*np.clip(1-(np.clip(-y/106.,0,1))**5,0,1)**.5,w)
def ship(lit=1.,far=False,open_rip=False):
    m=Mesh();blk=M_('hblk',(.018,.019,.021),.38,21,.03,(.05,.035,.028),.35);red=M_('hred',(.16,.028,.018),.6,21,.03,(.10,.03,.02),.5);wh=M_('hwht',(.62,.61,.57),.5,21,.05,(.40,.36,.30),.25);gold=M_('hgld',(.55,.36,.08),.45,21);dk=M_('hdek',(.34,.25,.15),.75,20,.3,(.18,.13,.08),.5);buff=M_('hbuf',(.60,.36,.12),.55,21,.05,(.35,.20,.08),.35);fb_=M_('hfbk',(.02,.02,.02),.6,21);wd=M_('hwod',(.25,.12,.05),.5,20,.5,(.14,.07,.03),.5);st=M_('hstl',(.30,.30,.29),.5,21);wl=M_('hwin%d'%int(lit*100),(1.,.66,.30),.5,27,em=5.*lit) if lit>0 else M_('hwin0',(.03,.035,.045),.15,21);bt=M_('hbot',(.70,.69,.65),.55,21)
    U=np.r_[np.linspace(0,.06,10),np.linspace(.07,.30,26),np.linspace(.32,.70,20),np.linspace(.715,.95,26),np.linspace(.955,1.,16)];Z=Zb+U*(Zs-Zb);sh=sheer(U)
    for lv,mt in(([-106,-104,-96,-80,-50,-20,0.],red),([0,20,50,80,105,128.],blk),([128,130.],gold),([130,148,165.],wh)):
        for sg in(-1,1):
            X=[]
            for y in lv:
                yy=np.where(y>0,y*sh/165.,y)*np.ones(len(U));X.append(np.stack([sg*hw(U,np.full(len(U),y)),yy,Z],1))
            X=np.array(X);P_,f=gridmesh(X,False);P_=P_.reshape(-1,3);ct=P_.copy();ct[:,0]=0;f=outward(P_,f,ct);N=normals(P_,f);m.add(P_,tris(f),mt,N)
    w=hw(U,165.);n=len(U);X=np.r_[np.c_[-w,sh-3,Z],np.c_[w,sh-3,Z]];i=np.arange(n-1);F=np.r_[np.c_[i,i+1,i+1+n],np.c_[i,i+1+n,i+n]];N=np.tile([0,1.,0],(2*n,1));m.add(X,F,dk,N)
    for sg in(-1,1):m.tube(np.c_[sg*w,sh+.5,Z],1.6,wh,6)
    def side(u,y):   # point on hull and outward normal
        z=Zb+u*(Zs-Zb);f=lambda a:float(hw(np.array(a),y));x=f(u);d=(f(u+.002)-f(u-.002))/(.004*(Zs-Zb));return x,y*float(sheer(np.array(u)))/165.,z,nz(np.array([1,0,-d]))
    a8=np.arange(8)*np.pi/4;ring=np.c_[np.cos(a8),np.sin(a8)]
    for r_ow,(y,r,du,u0,u1) in enumerate(((62,1.9,.0095,.06,.93),(84,1.9,.0095,.05,.95),(106,1.9,.0078,.035,.965))):
        for k,u in enumerate(np.arange(u0,u1,du)):
            if (k*7+r_ow*3)%11==0:continue
            x,yy,z,nn=side(u,y)
            for sg in(-1,1):
                n_=nn*[sg,1,1];t=np.cross([0,1,0],n_);c=np.array([sg*x,yy,z])+n_*.35;X=c+ring[:,:1]*t*r+ring[:,1:]*np.array([0,1,0])*r
                f=np.c_[np.zeros(6,int),np.arange(1,7),np.arange(2,8)];f=f if np.cross(X[1]-X[0],X[2]-X[0])@n_>0 else f[:,::-1];m.add(X,f,wl,np.tile(n_,(8,1)))
    for k,u in enumerate(np.arange(.20,.90,.0062)):   # B deck windows in the white strake
        if k%9==0:continue
        x,yy,z,nn=side(u,149)
        for sg in(-1,1):
            n_=nn*[sg,1,1];t=np.cross([0,1,0],n_);c=np.array([sg*x,yy,z])+n_*.35;X=np.array([c-t*4.2-[0,5,0],c+t*4.2-[0,5,0],c+t*4.2+[0,5,0],c-t*4.2+[0,5,0]]);f=np.array([[0,1,2],[0,2,3]]);f=f if np.cross(X[1]-X[0],X[2]-X[0])@n_>0 else f[:,::-1];m.add(X,f,wl,np.tile(n_,(4,1)))
    def house(z0,z1,y0,y1,w_,step=17.,wy=.55,wh_=10.,ww=8.,front=True,skip=7):
        m.box((0,(y0+y1)/2,(z0+z1)/2),(w_,y1-y0,z1-z0),wh);m.box((0,y1+.8,(z0+z1)/2),(w_+7,1.8,z1-z0+7),dk);m.box((0,y1+.2,(z0+z1)/2),(w_+7.6,1.6,z1-z0+7.6),wh);yc=y0+(y1-y0)*wy
        for k,z in enumerate(np.arange(z0+12,z1-8,step)):
            if k%skip==skip-1:continue
            for sg in(-1,1):m.box((sg*w_/2,yc,z),(.9,wh_,ww),wl)
        if front:
            for x in np.arange(-w_/2+10,w_/2-6,15.):m.box((x,yc,z0),(8.,wh_,.9),wl)
    house(-640,560,166,193,246,14.5);house(-655,-500,195,222,150,13,wh_=11,ww=9);house(-440,-290,195,216,96);house(-230,-60,195,217,110);house(20,190,195,214,90);house(280,450,195,215,96);house(640,900,166,188,170,18)
    m.box((0,207,-650),(286,4,26),wh);m.box((0,222,-655),(286,2.5,30),wh)   # bridge wings
    for x in np.arange(-128,129,13.5):m.box((x,214,-663),(9.5,9,1.),wl)
    for z in np.r_[np.arange(-600,-180,92),np.arange(240,545,80)]:            # lifeboats on davits
        for sg in(-1,1):
            with m.push((sg*117,206,z)):
                S=[]
                for q in np.linspace(-1,1,13):r=max(.04,1-abs(q)**2.6);S.append((q*41,np.array([[np.cos(a)*11*r,(-np.sin(a)*10*(.55+.45*r))+2*q*q] for a in np.linspace(0,np.pi,11)])))
                loft(m,S,bt);m.box((0,2.4,0),(19,1.2,74),wd)
                for q in(-34,34):m.tube([(-sg*9,-12,q),(-sg*9,13,q),(-sg*5,19,q),(sg*1,19.5,q)],1.1,wh,6);m.tube([(sg*1,19.5,q),(sg*1,3,q*.92)],.3,st,4)
    for z in(-400,-140,130,390):                                        # funnels, raked
        rk=np.tan(np.radians(8));pr=[(0,195),(38,195),(38,345),(39,346),(39,347)];a=np.arange(40)*2*np.pi/40
        for (y0,y1,mt,e) in((195,338,buff,0),(338,392,fb_,0)):
            X=np.array([np.c_[np.cos(a)*31,np.full(40,y),np.sin(a)*41+z+(y-195)*rk] for y in(y0,y1)]);P_,f=gridmesh(X);f=outward(P_,f,np.repeat([[0,y0,z+(y0-195)*rk],[0,y1,z+(y1-195)*rk]],40,0));m.add(P_,tris(f),mt,normals(P_,f))
        X=np.c_[np.cos(a)*30,np.full(40,386),np.sin(a)*40+z+191*rk];m.add(np.r_[X,X.mean(0)[None]],np.c_[np.arange(40),(np.arange(40)+1)%40,np.full(40,40)][:,::-1],fb_,np.tile([0,1.,0],(41,1)))
        for y in(215,338,391):m.tube([(np.cos(q)*31.6,y,np.sin(q)*41.6+z+(y-195)*rk) for q in np.linspace(0,2*np.pi,41)],1.0,st if y!=338 else fb_,5)
        m.tube([(0,200,z-42),(0,385,z-43+185*rk)],2.2,buff,8);m.tube([(0,385,z-43+185*rk),(0,398,z-41+190*rk)],3,M_('brs',(.5,.34,.12),.35,21,metal=.5),8)
        for sg in(-1,1):
            for q in(-50,0,50):m.tube([(sg*28,335,z+q*.3+140*rk),(sg*116,197,z+q*2)],.35,st,4)
    m.cyl((0,176,-905),(0,590,-850),5.2,buff,16,2.6);m.cyl((0,176,800),(0,570,855),5,buff,16,2.5)   # masts
    for x in(-3.2,3.2):m.tube([(x,586,-850),(x,566,855)],.32,st,4)
    for z0,zt,ys in((-905,-852,570),(800,853,555)):
        for sg in(-1,1):
            for q in(20,60,105):m.tube([(0,ys,zt),(sg*(118 if z0>0 else 112),sheer(np.array((z0+q-Zb)/(Zs-Zb)))+1,z0+q)],.45,st,4)
    m.tube([(0,575,-852),(0,196,-1335)],.5,st,4);m.tube([(0,560,855),(0,186,1310)],.5,st,4)
    for x in(-34,34):m.box((x,178.5,-1080),(10,7,20),st,1.);m.cyl((x,174,-1140),(x,187,-1140),6,st,14)
    for z in(-1180,-980,-790):m.box((0,178.5 if z<-900 else 168,z),(56,9,62),wh,1.5);m.box((0,183.5 if z<-900 else 173,z),(54,1.5,60),wd)
    for x in(-45,45):m.cyl((x,176,-760),(x,192,-760),7,wh,14);m.cyl((x,176,-700),(x,196,-700),6,wh,14)
    for u in np.r_[np.arange(.004,.235,.006),np.arange(.84,.998,.006)]:       # open rails bow and stern
        z=Zb+u*(Zs-Zb);x=float(hw(np.array(u),165.))-1;y=float(sheer(np.array(u)))
        for sg in(-1,1):m.cyl((sg*x,y,z),(sg*x,y+10,z),.45,wh,5)
    for a_,b_ in((.004,.235),(.84,.998)):
        u=np.linspace(a_,b_,40);x=hw(u,165.)-1;y=sheer(u);z=Zb+u*(Zs-Zb)
        for sg in(-1,1):
            for h in(3.5,7,10.3):m.tube(np.c_[sg*x,y+h,z],.38,wh,5)
    for sg in(-1,1):                                                    # anchors, name
        x,yy,z,nn=side(.032,120);n_=nn*[sg,1,1];m.box((sg*x+n_[0]*1.,yy,z),(3,20,9),st,1.)
    if not far:                                                          # propellers, rudder
        br=M_('prop',(.42,.28,.10),.35,21,metal=.55)
        for x,r,z in((-62,35,1205),(62,35,1205),(0,26,1262)):
            m.lathe((x,-62,z),[(0,-16),(5,-14),(7,0),(6,10),(0,18)],br,20,'z')
        m.extrude([(1276,-98),(1332,-94),(1340,-60),(1326,-10),(1300,18),(1282,18)],-3.5,3.5,red)
    return m
def prop(r,nb=3):
    m=Mesh();br=M_('prop',(.42,.28,.10),.35,21,metal=.55);m.lathe((0,0,0),[(0,-14),(5,-12),(7,0),(6,10),(0,16)],br,20,'z')
    for k in range(nb):
        with m.push((0,0,0),rz=360/nb*k):
            S=[]
            for q in np.linspace(.12,1,12):w=r*.42*np.sin(np.pi*min(1,q*.93+.06))**.7;tw=np.radians(62-38*q);c,s_=np.cos(tw),np.sin(tw);S.append([(x*c,q*r,x*s_) for x in np.linspace(-w,w,7)])
            X,f=gridmesh(np.array(S));N=normals(X,f);m.add(np.r_[X,X-N*1.2],np.r_[tris(f),tris(f)[:,::-1]+len(X)],br,np.r_[N,-N])
    return m
def berg(seed=4,W=260,H=210,dep=170,n=260):
    """ice: cut planes + fractal faces. centre at water level"""
    g=np.random.default_rng(seed);th=np.linspace(0,np.pi,n//2);ph=np.linspace(0,2*np.pi,n,endpoint=False);T_,Ph=np.meshgrid(th,ph,indexing='ij');D=np.stack([np.sin(T_)*np.cos(Ph),np.cos(T_),np.sin(T_)*np.sin(Ph)],-1);R=np.zeros(D.shape[:2])
    for cx,cz,hh,ww in((0,0,1.,1.),(.45,.1,.62,.62),(-.5,-.12,.45,.60)):
        r=np.full(D.shape[:2],9.)
        for _ in range(26):
            k=nz(g.normal(0,1,3)*[1,.55,1]);r=np.minimum(r,g.uniform(.80,1.05)/np.maximum(D@k,1e-3))
        r=np.minimum(r,1.25);c=np.array([cx,0,cz]);P_=D*r[...,None]*[ww,hh,ww]+c;q=np.linalg.norm(P_,axis=-1);R_=np.zeros_like(R);d2=P_/q[...,None]
        # resample by direction (nearest on the sphere)
        from scipy.spatial import cKDTree
        R_=q.ravel()[cKDTree(d2.reshape(-1,3)).query(D.reshape(-1,3))[1]].reshape(R.shape);R=np.maximum(R,R_)
    R=cv2.GaussianBlur(np.pad(R,((0,0),(6,6)),mode='wrap').astype(f32),(0,0),.9)[:,6:-6];P_=D*R[...,None]*[W,1,W];P_[...,1]*=np.where(P_[...,1]>0,H,dep)
    def fbm(p,o=5):
        s_=0;a=1.
        for k in range(o):
            f=2**k;A=g.normal(0,1,(5,3));b=g.uniform(0,6,5);s_=s_+a*np.abs(sum(np.sin((p@A[i])*f+b[i]) for i in range(5)))/2.5;a*=.52
        return s_
    n_=fbm(P_/95.);P_=P_*(1-.085*(n_-1))[...,None];P_[...,1]+=6*np.sin(P_[...,0]*.06+P_[...,2]*.04);X,f=gridmesh(np.transpose(P_,(0,1,2)));X=X.reshape(-1,3)
    m=Mesh();ice=M_('ice',(.66,.76,.82),.42,20,.06,(.40,.58,.68),.75,bump=.03,f0=.03);f=outward(X,f,np.zeros_like(X));F=tris(f);N=normals(X,f);V=X[F];fn=nz(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])+1e-9);N2=nz(N[F]*.55+fn[:,None]*.45)
    m.add(V.reshape(-1,3),np.arange(len(F)*3).reshape(-1,3),ice,N2.reshape(-1,3));return m
def ocean(m,mt,S=40000.,y=0.):m.quad((-S,y,S),(2*S,0,0),(0,0,-2*S),mt)
def nsea(t,d=1.):return np.array([0,np.sin(t*.8)*d,0])
