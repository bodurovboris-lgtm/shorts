CUT=[0,2.1,5.2,9.2,11.3,14.2,15.9,18.0,20.9,23.0,26.5,28.4,31.4,34.6,36.6,39.2,41.0,43.4,46.3,48.3,50.7,53.1,57.0,59.4,62.8]
exec(compile('\n'.join(open('/home/claude/cz/chern.py').read().split('\n')[1:]).split('\nSHOTS=')[0],'chern','exec'))
_sh=open('/home/claude/cz/shots_titanic.py').read();exec(compile(open('/home/claude/cz/sea.py').read(),'sea','exec'));exec(compile(_sh[_sh.index('SERIF='):_sh.index('# 0 ---')],'shT','exec'))
exec(compile(open('/home/claude/cz/zep.py').read(),'zep','exec'))
STORM=dict(top=(.030,.038,.058),hor=(.17,.15,.15),sd=(-.55,.12,-.80),sc=(1.,.55,.30),cl=.80,cc=(.095,.105,.130))
def stormsky(k=1.,seed=5,warm=1.,**o):
    d={**STORM,**o};return dsky(tuple(np.array(d['top'])*k),tuple(np.array(d['hor'])*k*[1+.35*(warm-1),1,1]),nz(np.array(d['sd'],float)),tuple(np.array(d['sc'])*k*warm),d['cl'],tuple(np.array(d['cc'])*k),seed,(.03*k,.03*k,.03*k))
class Air(Shot):
    ex=1.25;tint=(1.,1.,1.02);sat=1.08;ap=.0;bloom=.6;vig=.38;fogk=.00007;crowd=None
    def setup(s,sky=None,hull=True,gr=True,lit=1.,burn=None,skel=None,fld=.9,mast=None,hang_=None,cars=(),crowd=None,extra=(),names='',caps='',wet=True,finsk=True,atl=None,res=(300,6)):
        (atl or atlas2)();setsky(stormsky() if sky is None else sky);O=[];s.pv={};s.shipo=[];s.wet=wet
        silver(wet);silver()
        if fld:
            m=Mesh();field(m,wet=fld)
            if mast:mastm(m,*mast)
            if hang_:hangar(m,*hang_)
            for c in cars:car30(m,*c)
            O.append(m)
        s.H=Hull(*res) if hull else None;s.b=Burn(s.H,**burn) if burn is not None else None;G=F=FF=K=None
        if gr:G=Mesh();gear(G,lit)
        if hull and finsk:F=Mesh();fins(F,silver(wet));FF=Mesh();fins(FF,frame=True)
        if skel is not None:K=Mesh();skeleton(K,**skel)
        if s.b:s.b.skin(0.,wet)
        s.cr=Crowd(crowd) if crowd else None
        if names and not hasattr(s,'I'):s.I={n:Inst(A_(n),i*24+24) for i,n in enumerate(names.split())}
        s.I=getattr(s,'I',{});s.cast=list(s.I.values());cp={n:offcap() for n in caps.split()};X=list(extra);RO=getattr(s,'ropemats',lambda:None);RO();upmats()
        s.obj=[m.up() for m in O];s.caps={n:m.up() for n,m in cp.items()};s.obj+=list(s.caps.values());s.xt=[e.up() for e in X];s.obj+=s.xt
        s.go,s.fo,s.ffo,s.ko=[m.up() if m is not None else None for m in(G,F,FF,K)];s.ho=s.H.up(base=silver(wet)) if s.H else None;s.static=list(s.obj)
        s.garr=None
        if s.b is not None and G is not None:
            X,N,A,F,Mi=G.arr;c=X[F].mean(1);u=np.clip((c[:,2]+ZL/2)/ZL,.002,.985);r=np.hypot(c[:,0],c[:,1]);tg=s.b.at(u,np.arctan2(c[:,0],c[:,1]))+.02;tg=np.where(r>zr(u)+7,1e9,tg);s.garr=(X,N,A,F,Mi,tg)
        for o in(s.go,s.fo,s.ffo,s.ko,s.ho):
            if o is not None:s.put(o,np.eye(4))
    def put(s,o,M):Rt.xform(o,P(xfm(M)),P(xfm(s.pv.get(o,M))));s.pv[o]=np.array(M)
    def act(s,n,p,face=True):
        s.I[n].set(p,face)
        if n in s.caps:s.put(s.caps[n],s.I[n].Hm)
    def ship(s,M,tb=None,skin=True,gearoff=None,skel=None):
        """place the airship; tb = seconds since ignition"""
        o=list(s.static)
        if s.ho is not None and skin:
            if s.b is not None and tb is not None:k,m=s.b.skin(tb,s.wet);s.H.up(k,m)
            s.put(s.ho,M);o.append(s.ho)
        if s.go is not None and not(gearoff and tb is not None and tb>gearoff):
            if s.b is not None and tb is not None and tb>0 and getattr(s,'garr',None) is not None:   # name, windows and seams burn with the skin under them; engines and car stay
                X,N,A,F,Mi,tg=s.garr;k=tb<tg
                if not k.any():k[:1]=True
                Rt.mesh(s.go,P(C(X)),P(C(N)),P(C(A)),len(X),P(C(F[k],np.int32)),P(C(Mi[k],np.uint8)),int(k.sum()),BASE,None)
            s.put(s.go,M);o.append(s.go)
        fb=s.b is not None and tb is not None and tb>float(s.b.at(.90,0.))+.5
        q=s.ffo if fb else s.fo
        if q is not None:s.put(q,M);o.append(q)
        if s.ko is not None:s.put(s.ko,M);o.append(s.ko)
        s.obj=o+([s.cr.o] if s.cr is not None and s.cr.o is not None else [])
    def people(s,sts):
        o=s.cr.put(sts)
        if o not in s.obj:s.obj.append(o)
    def dusk(s,L=(),sun=.55,sd=(-.55,.20,-.80),sc=(1.,.62,.40),fog=None,fogc=(.060,.062,.075),amb=(0,0,0),env=1.15,far=60000.):
        setlights(list(L),nz(np.array(sd,float)),np.array(sc)*sun,.06);s.glob=dict(fog=s.fogk if fog is None else fog,fogc=fogc,amb=amb,far=far,env=env,sclamp=5.);s.am=(*nz(np.array(sd,float)),*(np.array(sc)*sun*.9),.05,.055,.07);s.pl=(0,0,0,0,0,0,1.)
SHIPM=lambda x,y,z,ry=0.,rx=0.,rz=0.:mtx((x,y,z),ry)@mtx((0,0,0),0,rx,rz)
def shake(t,a,f=9,s_=1):return np.array([n1(t,s_,f),n1(t,s_+1,f*1.13),n1(t,s_+2,f*.9)])*a
def runner(i,t,x,z,yaw,v,g0=0.):ph=t*v/5.6+i*1.7;p=np.array([x,0.,z])+np.array([np.sin(yaw),0,np.cos(yaw)])*v*t;return dict(p=p,yaw=yaw,mode='run',ph=ph)
# ================================================================ 0 the rope
class RopeDrop(Air):
    ex=1.5;ap=.0;bloom=.5
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.2)
    def build(s):s.setup(sky=stormsky(.62,7,hor=(.16,.17,.20)),fld=.95);s.ro=Rt.newobj()
    def path(s,A,t,T0=1.62):
        """end of the rope falls from A, it lands at T0"""
        y=max(.9,A[1]-(A[1]-1)*(max(0,t+.75)/(T0+.75))**2);n=90;q=np.linspace(0,1,n);Y_=A[1]+(y-A[1])*q;k=np.sin(q*np.pi)**.7;w=(1-.55*t/2.1);X=np.stack([A[0]+(s.E[0]-A[0])*q+w*34*np.sin(q*11+t*5)*k*q,Y_,A[2]+(s.E[2]-A[2])*q+w*22*np.cos(q*9+t*4.2)*k*q],1);u=t-T0
        if u>0:
            a=np.linspace(0,1,40)[1:,None];c=min(1,u*3.4);X=np.r_[X,X[-1]+np.c_[a[:,0]*c*13*np.cos(a[:,0]*7),.0*a[:,0]+.1,a[:,0]*c*11*np.sin(a[:,0]*7)]]
        return X
    def frame(s,t):
        s.E=np.array([4.,0,-46.])
        M=SHIPM(-60,500-10*t,-1570,176,2);A=(M@np.r_[0,-26,-1216,1])[:3];s.ship(M);P_=s.path(A,t);ropemesh(P_,2.3,turn=17).up(s.ro);s.obj.append(s.ro);u=t-1.62
        fl=sum(np.exp(-max(0,t-h)*9)*(t>=h) for h in(.42,.60));s.dusk([L_hid((46,70,46),9,np.array([.75,.85,1.])*34),L_hid((900,2600,-1500),300,np.array([.6,.75,1.])*60*fl+.01)],sun=.5,env=1.9+2.*fl);s.ex=1.5+.5*fl;e=np.array([10.,6.,26.]);c=cam(e+shake(t,.25*np.exp(-max(0,u)*6)*(u>0)),(18-14*E((t-.7)/.8),330-303*E5((t-.62)/1.0),-260+150*E5((t-.62)/1.0)),64.);rain(s,c,t,420,k=.55,dist=(10,160))
        if u>0:
            g=np.random.default_rng(2)
            for i in range(340):
                q=g.uniform(0,6.28);v=g.uniform(14,64);w=g.uniform(20,92);f=lambda u:s.E+np.array([np.cos(q)*v*u,w*u-98*u*u,np.sin(q)*v*u]);a=f(u)
                if a[1]>0:s.stk.append([*a,*f(max(0,u-.02)),g.uniform(.05,.16),.5,.56,.66,.45])
            for i in range(16):q=g.uniform(0,6.28);s.puf.append(PF(s.E+np.array([np.cos(q)*26*u,3+22*u*g.random(),np.sin(q)*26*u]),5+30*u,.5*np.exp(-u*3.5),0,(.7,.8,.95),i,t*2,.4))
        splashes(s,t,(4,0,-20),34,150,1.2,sz=1.6);return c
# ================================================================ 1 on fire
class Inferno(Air):
    ex=1.05;bloom=.9;fogk=.00005
    def build(s):s.setup(sky=stormsky(.55,7),fld=.95,burn=dict(sf=.10),skel=dict(detail=1.),mast=(-560,-2300),cars=((330,-2950,20),(470,-2890,-14)),crowd=['sail']*16+['coat']*5+['grey']*4)
    def frame(s,t):
        T=5.1+t;M=SHIPM(0,470-34*t,-420,16,0)@mtx((0,0,0),0,-15.5-2.6*t);s.ship(M,T,gearoff=6.6);flames(s,T,M,s.b,300,1.1,rise=300);s.dusk(firelight(T,M,s.b,1.)+[L_hid((500,500,-2600),120,FC*9.)],sun=.10,env=.8,fogc=(.050,.034,.028))
        # torch out of the nose
        g=np.random.default_rng(8);B=(M@np.r_[0,0,-1215,1])[:3];d=nz(M[:3,:3]@np.array([0,.55,-1.]))
        for i in range(int(64*E((t-.9)/.6))):a=(t*1.9+g.random())%1;s.puf.append(PF(B+d*(420*a)+np.array([0,150*a*a,0])+g.normal(0,20,3)*a,30+85*a,1.2*(1-a)**.5,2.5*(1-a)**1.2,(.06,.05,.045),i*1.7,t*2+i,.22+.2*a,.8))
        sparks(s,t,(M@np.r_[0,100,-300,1])[:3],np.array([260,120,900]),420,r=1.5)
        h=np.random.default_rng(4);S=[]
        for i in range(25):S.append(runner(i,t+.5,h.uniform(-260,260),-2200+h.uniform(-330,120),h.uniform(-.25,.35)+np.pi,h.uniform(40,58)))
        s.people(S);k=E(t/3.1);return cam(np.array([150-30*k,15+3*k,-2560-30*k])+shake(t,.9,6),(-10,420-40*k,-1200),68.-4*k)
# ================================================================ 2 over the clouds
class Cruise(Air):
    ex=.86;bloom=.55;tint=(1.02,1.,.98);sat=1.12;vig=.3
    def build(s):
        s.sd=nz(np.array([-.80,.20,.42]));s.setup(sky=dsky((.035,.075,.19),(.46,.30,.24),s.sd,(1.,.62,.30),.08,(.42,.33,.34),11,(.20,.19,.25)),fld=0,wet=False);g=np.random.default_rng(3);s.cl=[(g.uniform(-4200,4200),g.uniform(-5400,3200),g.uniform(260,620),g.uniform(0,90),g.uniform(-120,70)) for _ in range(230)]
    def frame(s,t):
        M=SHIPM(0,0,-125*t,-4,-1.2+.5*np.sin(t*.7),.8*np.sin(t*.9));s.ship(M);s.dusk(sun=4.6,sd=s.sd,sc=(1.,.62,.33),env=.75,fog=.00004,fogc=(.40,.29,.27));s.am=(*s.sd,1.25,.74,.42,.09,.11,.19)
        for x,z,r,sd,y in s.cl:s.puf.append(PF((x,-640+y,z),r*1.25,1.5,0,(.86,.84,.86),sd,t*.10,.16,1.,1.7,.62))
        k=E5(t/4.)*.55+.45*t/4;e=np.array([-1250+560*k,150-130*k,-2250+360*k-125*t]);return cam(e,(20,-30+20*k,-500-125*t),54.-4*k,.03)
# ================================================================ 3 passengers
def lounge():
    m=Mesh();cr=M_('lwl',(.56,.50,.40),.85,20,1.,(.4,.35,.28),.25);al=M_('lal',(.55,.56,.57),.30,21,1.,metal=.85);rd=M_('lrd',(.36,.06,.035),.8,20,4.,(.2,.03,.02),.3,bump=.004);fl=M_('lfl',(.10,.055,.04),.7,20,2.,(.06,.03,.02),.4);wd=M_('lwd',(.30,.17,.08),.35,20,1.,(.16,.08,.03),.5);lp=M_('llp',(1.,.80,.50),.5,27,em=3.)
    # window wall leans out at the top over x = 0, window side is -x
    sl=lambda y:-3.+ (y-8.)*.42*-1
    m.quad((-14,0,70),(60,0,0),(0,0,-140),fl);m.quad((-20,24.5,-70),(66,0,0),(0,0,140),cr);m.quad((26,0,-70),(0,0,140),(0,25,0),cr)
    def wl(y0,y1,z0,z1,mt,th=.3):
        a=np.array([[sl(y0),y0,z0],[sl(y1),y1,z0],[sl(y1),y1,z1],[sl(y0),y0,z1]]);b=a-[th,0,0];X=np.r_[a,b];m.add(X,[[0,1,2],[0,2,3],[4,6,5],[4,7,6],[0,4,5],[0,5,1],[3,2,6],[3,6,7],[1,5,6],[1,6,2],[0,3,7],[0,7,4]],mt)
    wl(0,8.4,-70,70,cr);wl(19.5,25,-70,70,cr)
    for k in range(-7,8):z=k*9.;wl(8.,20,z-.55,z+.55,al,.5)
    for y in(8.4,19.4):wl(y-.35,y+.35,-70,70,al,.6)
    m.tube([(sl(10.)+2.6,10.0,-70),(sl(10.)+2.6,10.0,70)],.24,al,12)
    for k in range(-7,8):m.tube([(sl(10.)+2.6,10.0,k*9+4.5),(sl(8.)+.2,8.6,k*9+4.5)],.14,al,8);m.tube([(sl(10)+2.6,10,k*9+4.5),(sl(10)+2.6,0,k*9+4.5)],.16,al,8)
    for z in(-22,22,40):m.box((20,4.4,z),(7,1.2,13),rd,.4);m.box((23.2,8,z),(1.3,7.,13),rd,.5);m.box((10,24.2,z*.6),(3.4,.4,3.4),lp,.1)
    return m
class Window(Air):
    ap=.07;ex=.95;bloom=.5;tint=(1.03,1.,.96)
    def build(s):s.sd=nz(np.array([-.80,.20,-.35]));s.setup(sky=dsky((.10,.17,.33),(.85,.52,.34),s.sd,(1.,.62,.30),.28,(.75,.55,.46),11,(.55,.45,.42)),hull=False,gr=False,fld=0,names='PW PM',extra=[lounge()],wet=False)
    def frame(s,t):
        xr=-3-(10-8)*.42+2.6;out=np.array([-400,-120,-260.]);far=np.array([-60,4,-22.])
        for n,z,sd,yw in(('PW',-1.2,2,-np.pi/2-.10),('PM',5.6,5,-np.pi/2+.06)):
            a=A_(n);p=stand(a,np.array([xr+2.5,0,z]),yw,t,sd);p.look=far+[0,4*np.sin(t*.8+sd),8*np.sin(t*.5+sd)];p.spine[0]+=7
            for d,g in(('L',1),('R',-1)):hand(a,p,d,np.array([xr+.15,10.35,z-g*1.5]),nz(np.array([-1,-.12,0])),np.array([0,-1.,0]),np.array([.5,-.7,-g*.8]),None);p.curl[d]=1.9
            p.ex=mixex(({'mouth-corner-puller':.35} if 'mouth-corner-puller' in MORPH else {},1.),({'eyebrows-left-up':.18,'eyebrows-right-up':.18},1.));s.act(n,p)
        g=np.random.default_rng(3)
        for i in range(130):s.puf.append(PF((g.uniform(-4200,-600),-420+g.uniform(-60,60),g.uniform(-900,6500)-90*t),g.uniform(200,420),1.5,0,(.86,.84,.86),i*1.3,t*.1,.16,1.,1.7,.62))
        h=(s.I['PW'].headpt()+s.I['PM'].headpt())/2;s.dusk([L_rect((-9,16,-6),(6,13,2),16,11,np.array([1.,.72,.46])*3.2),L_rect((8,23,-16),h,8,8,np.array([1.,.82,.58])*2.6)],sun=3.4,sd=s.sd,sc=(1.,.66,.38),env=.9,fog=.0,amb=(.09,.08,.07));s.am=(*s.sd,1.35,.86,.55,.30,.30,.38);k=E(t/2.1);h0=s.I['PW'].headpt();s.foc=float(np.linalg.norm(h0-np.array([1.2,14.6,-14.])))-.2;return cam((2.2-1.0*k,15.0,-14.2+.9*k),(-1.4,14.4-.2*k,4.),44.)
# ================================================================ 4 inside: the gas cells
def truss(m,a,b,w,n,mt,r=.5,up_=(0,1,0)):
    """triangular lattice girder"""
    a=np.asarray(a,float);b=np.asarray(b,float);d=nz(b-a);x=nz(np.cross(d,up_));y=np.cross(x,d);o=[x*w*.5,-x*w*.5,y*w*.85]
    for q in o:m.tube([a+q,b+q],r,mt,6)
    for i in range(n):
        p=a+(b-a)*i/n;q=a+(b-a)*(i+1)/n
        for j in range(3):m.tube([p+o[j],q+o[(j+1)%3]],r*.55,mt,5);m.tube([p+o[(j+1)%3],q+o[j]],r*.55,mt,5)
class Cells(Air):
    """along the keel, under the cells"""
    ex=1.25;bloom=.6;tint=(1.02,1.,.96);vig=.5;em=0.;nc=7
    def build(s):
        m=Mesh();al=dural();wd=M_('kwd',(.20,.12,.06),.7,20,.6,(.1,.06,.03),.6);lp=M_('klp',(1.,.78,.48),.5,27,em=14.);R=196.;a=np.arange(NG)*2*np.pi/NG
        for z in range(-1300,301,150):
            p=[np.array([R*np.sin(x),R*np.cos(x),z]) for x in a];q=[np.array([(R-15)*np.sin(x+np.pi/NG),(R-15)*np.cos(x+np.pi/NG),z]) for x in a]
            for k in range(NG):j=(k+1)%NG;truss(m,p[k],p[j],4.,3,al,.55,(0,0,1));m.tube([q[k],q[j]],.9,al,6);m.tube([p[k],q[k]],.6,al,5);m.tube([q[k],p[j]],.6,al,5)
            m.lathe((-20,-R+62,z+75),[(0,-1.6),(1.6,-.8),(1.6,.8),(0,1.6)],lp,14)
            m.tube([(-20,-R+63,z+75),(-20,-R+74,z+75)],.25,al,5)
        for k in range(NG):
            x=a[k]
            if abs((x+np.pi)%(2*np.pi)-np.pi)>.9:truss(m,(R*np.sin(x),R*np.cos(x),300),(R*np.sin(x),R*np.cos(x),-1300),4.2,90 if np.cos(x)<-.4 else 40,al,.5,(np.sin(x),np.cos(x),0))
        sk=M_('inn',(.30,.29,.26),.8,21,.02,(.2,.19,.17),.4);A=np.linspace(0,2*np.pi,NG*2+1);X=np.array([np.stack([(R+6)*np.sin(A),(R+6)*np.cos(A),0*A+z],1) for z in(320,-1320)]);x,f=gridmesh(X,False);N=-nz(x*[1,1,0]);fl=(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]])*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];m.add(x,tris(f),sk,N);m.cyl((0,0,-1318),(0,0,-1322),205,sk,40)
        m.box((0,-R+16,-500),(9,.8,1640),wd,.1)   # walkway
        for sg in(-1,1):
            truss(m,(sg*9,-R+15,310),(sg*9,-R+15,-1310),4,150,al,.45);m.tube([(sg*6,-R+26,310),(sg*6,-R+26,-1310)],.3,al,6)
            for z in range(-1290,310,40):m.tube([(sg*6,-R+16,z),(sg*6,-R+26,z)],.28,al,5);m.tube([(sg*9,-R+15,z),(sg*58,-R+22,z)],.5,al,5)
        s.setup(sky=np.zeros((64,128,3),f32)+.004,hull=False,gr=False,fld=0,extra=[m],crowd=['crew','crew'],atl=atlasH);s.cells=[]
        cm=cellm(s.em);cellm()
        for z in range(-1225,301,150):
            c=Mesh();S=[];A=np.linspace(0,2*np.pi,96,endpoint=False)
            for q in np.linspace(0,1,15):
                e=(1-abs(2*q-1)**7)**.5;y0=14;rr=(R-22)*(.34+.66*e)*(1-.02*np.abs(np.cos(A*12))**8*e-.016*np.abs(np.cos(q*np.pi*6))**6*e);yy=rr*np.cos(A);yy=np.where(yy<-118,-118+(yy+118)*.16,yy);S.append(np.stack([rr*np.sin(A),yy+y0,np.full(96,(q-.5)*141)],1))
            X,f=gridmesh(np.array(S));f=outward(X,f,np.repeat(np.array(S).mean(1),96,0));c.add(X,tris(f),cellm(),normals(X,f));w=M_('net',(.10,.085,.06),.9)
            for k in range(0,96,8):c.tube(np.array(S)[1:-1,k]*[1.004,1.004,1],.35,w,4)
            for j in(3,5,7,9,11):c.tube(np.r_[S[j],S[j][:1]]*[1.004,1.004,1],.35,w,4)
            s.cells.append((z,c))
        upmats();s.cells=[(z,c.up()) for z,c in s.cells];s.static+=[o for _,o in s.cells];s.obj=list(s.static)
        for z,o in s.cells:s.put(o,mtx((0,0,z)))
    def frame(s,t):
        k=t/2.9;g=np.random.default_rng(3);R=196.
        for j,(z,o) in enumerate(s.cells):s.put(o,mtx((0,.35*np.sin(t*1.5+j),z)))
        s.obj=list(s.static);s.people([dict(p=(2.2,-R+16.4,-120-36*t),yaw=np.pi,mode='walk',st=.55*np.sin(t*5.2)),dict(p=(-2.6,-R+16.4,-330),yaw=.2,mode='look',lean=-.12)])
        L=[L_hid((-20,-R+60,z+75),5.,np.array([1.,.74,.42])*64.) for z in range(-1300,301,150)]+[L_rect((90,-150,150),(0,-60,-250),60,60,np.array([.6,.75,1.])*3.)]
        setlights(L,(0,1,0),(0,0,0));s.glob=dict(fog=.00042,fogc=(.055,.046,.034),far=4000.,env=.0,amb=(.014,.013,.012));s.am=(0,-1,0,.5,.38,.22,.03,.03,.03);s.pl=(0,0,0,0,0,0,1)
        for i in range(90):x,y,z=g.uniform(-60,60),g.uniform(-185,-110),g.uniform(-400,200);s.stk.append([x,y+2*np.sin(t+i),z,x+.03,y+.05,z,.10,.5,.42,.28,.14])
        e=np.array([-3.+6*k,-R+33-2*k,150-170*k]);return cam(e,(4-6*k,-R+64+26*k,-420-170*k),64.,.015)
# ================================================================ 5 no helium
def atlasH():
    q=Image.new('RGB',(AT,AT),(120,120,120));d=ImageDraw.Draw(q)
    d.rectangle((0,0,1024,1400),(222,212,188));d.rectangle((40,40,984,1360),None,(50,44,36),5)
    d.text((512,130),'UNITED STATES OF AMERICA',(36,32,28),font=sf(44),anchor='mm');d.text((512,230),'EXPORT LICENSE',(36,32,28),font=sf(78),anchor='mm');d.line((110,310,914,310),(50,44,36),4)
    for i,(a,b) in enumerate((('GOODS','HELIUM GAS'),('TO','GERMANY'),('USE','AIRSHIPS'))):y=420+i*120;d.text((120,y),a,(90,80,66),font=sf(48),anchor='lm');d.text((400,y),b,(24,22,22),font=sf(70),anchor='lm');d.line((390,y+46,900,y+46),(120,108,90),2)
    for k in range(7):d.line((120,830+k*52,900-(k*97)%260,830+k*52),(150,138,118),5)
    d.line((560,1270,900,1270),(50,44,36),3);X=1024;d.rectangle((X,0,X+1024,512),(58,92,70));d.text((X+512,256),'HELIUM',(232,226,206),font=fnt(250,900,90),anchor='mm')
    d.rectangle((X,512,X+1024,1024),(214,210,196));d.text((X+512,690),'U.S. GOVERNMENT',(40,36,32),font=fnt(104,800,86),anchor='mm');d.text((X+512,840),'NON-FLAMMABLE',(30,90,50),font=fnt(116,900,86),anchor='mm')
    a=np.asarray(q).astype(f32);g=np.random.default_rng(3);n_=cv2.resize(g.normal(0,1,(512,512)).astype(f32),(AT,AT),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(g.normal(0,1,(64,64)).astype(f32),(AT,AT),interpolation=cv2.INTER_CUBIC);a*=(1+.03*n_+.05*n2)[...,None];Rt.atlas(P(np.ascontiguousarray(np.clip(a,0,255).astype(np.uint8))),AT,AT)
def flat_text(m,txt,c,ux,uy,h,mt,rows=60,font=None,frame=False,jitter=None):
    """text made of thin strips on a plane"""
    f=font or fnt(90,900,84);bb=f.getbbox(txt);w=bb[2]-bb[0]+(60 if frame else 0);hh=bb[3]-bb[1]+(60 if frame else 0);im=Image.new('L',(w,hh));d=ImageDraw.Draw(im);o=30 if frame else 0;d.text((-bb[0]+o,-bb[1]+o),txt,255,font=f)
    if frame:d.rectangle((4,4,w-5,hh-5),None,255,9)
    a=cv2.resize(np.asarray(im),(int(rows*w/hh),rows),interpolation=cv2.INTER_AREA)>120
    if jitter:g=np.random.default_rng(jitter);a&=cv2.GaussianBlur(g.normal(0,1,a.shape).astype(f32),(0,0),1.3)>-.42
    W_=a.shape[1];ux=np.asarray(ux,float);uy=np.asarray(uy,float);n=nz(np.cross(ux,uy));s_=h/rows;c=np.asarray(c,float)
    for j in range(rows):
        d_=np.diff(np.r_[0,a[j].astype(int),0])
        for p,q in zip(np.where(d_==1)[0],np.where(d_==-1)[0]):X=np.array([c+ux*(x-W_/2)*s_-uy*(y-rows/2)*s_ for x,y in((p,j+1),(q,j+1),(q,j),(p,j))]);m.add(X,[[0,1,2],[0,2,3]],mt,np.tile(n,(4,1)))
class Denied(Air):
    ap=.13;ex=1.2;bloom=.45;vig=.5;tint=(1.03,1.,.95)
    def build(s):
        m=Mesh();wd=M_('dsk',(.16,.075,.035),.30,20,1.2,(.08,.035,.015),.6);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);gn=M_('hecy',(.045,.10,.065),.28,21,1.,(.02,.05,.03),.5);st=M_('hest',(.5,.5,.5),.25,21,metal=.9);bk=M_('hebk',(.07,.05,.035),.8,20,.3)
        m.quad((-60,0,40),(120,0,0),(0,0,-90),wd);m.quad((-90,-40,-44),(180,0,0),(0,90,0),bk);m.quad((-1.55,.02,2.12),(3.1,0,0),(0,0,-4.24),TXM('pap',.8),(0,1400/AT,1024/AT,0)) if False else m.quad((-1.55,.02,2.12),(3.1,0,0),(0,0,-4.24),TXM('pap',.8),(0,0,1024/AT,1400/AT))
        for i in range(7):
            x=-13.5+i*4.5;m.lathe((x,-3,-15-(i%2)*3.6),[(0,0),(2.,0),(2.05,.3),(2.05,13.),(1.8,14.3),(1.,15.1),(.55,15.5),(.55,16.1),(0,16.1)],gn,40);m.lathe((x,13,-15-(i%2)*3.6),[(.7,0),(.7,1.1),(.35,1.3),(0,1.3)],st,20);m.cyl((x,13.6,-15-(i%2)*3.6),(x+1.1,13.6,-14.7-(i%2)*3.6),.22,st,10)
            a=np.linspace(-.95,.95,24);z0=-15-(i%2)*3.6;X=np.array([np.stack([x+2.07*np.sin(a),0*a+y,z0+2.07*np.cos(a)],1) for y in(4.2,6.4)]);q,f=gridmesh(X,False);N=nz(np.c_[q[:,0]-x,0*q[:,0],q[:,2]-z0]);uv=np.c_[(1024+np.tile((a+.95)/1.9,2)*1024)/AT,np.repeat([508.,4.],24)/AT];fl=(np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]])*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];m.add(q,tris(f),TXM('hel',.35),N,uv)
        m.cyl((2.5,.14,1.0),(2.55,.14,-1.9),.09,M_('pen',(.02,.02,.025),.15,20),14)
        k=Mesh();rb=M_('rub_',(.14,.02,.015),.7,20);k.box((0,.10,0),(2.5,.20,.95),rb,.03);k.box((0,.36,0),(2.6,.34,1.05),wd,.08);k.lathe((0,.5,0),[(0,0),(.30,0),(.24,.3),(.22,.6),(.36,.95),(.42,1.25),(.30,1.55),(0,1.62)],wd,32)
        tx=Mesh();flat_text(tx,'DENIED',(0,0,0),(1,0,0),(0,0,-1),.82,M_('ink',(.50,.018,.014),.55,20),80,frame=True,jitter=4);s.setup(sky=np.zeros((64,128,3),f32)+.02,hull=False,gr=False,fld=0,extra=[m,k,tx],atl=atlasH)
    def frame(s,t):
        h=key(t,[(0,2.6),(.18,2.9),(.42,.03),(.56,.03),(1.0,2.2),(1.7,2.9)],E);sx=key(t,[(0,.3),(.42,0),(.56,0),(1.1,1.4),(1.7,2.2)]);c=np.array([.05,.03,.55]);s.put(s.xt[1],mtx(c+np.array([sx,h,-.25*sx]),12)@mtx((0,0,0),0,0,-9*min(1,h/2)))
        s.put(s.xt[2],mtx(c+np.array([0,.0 if t>.42 else -5,0]),12));s.obj=list(s.static);k=E(t/1.7);j=np.exp(-max(0,t-.42)*14)*(t>=.42);e=np.array([-2.0+.7*k,5.3-.9*k,5.6-.9*k]);L_=[L_rect((-5,7.5,3),(0,0,0),3,3,np.array([1.,.80,.54])*10.),L_rect((7,7,-7),(0,2,-12),5,5,np.array([.6,.8,1.])*6.),L_rect((-9,12,-8),(0,6,-15),5,5,np.array([1.,.82,.6])*5.)];setlights(L_);s.glob=dict(fog=0.,fogc=(0,0,0),far=400.,env=.4,amb=(.012,.012,.013));s.am=(0,1,0,1,1,1,.1,.1,.1);s.pl=(0,0,0,0,0,0,1);s.foc=float(np.linalg.norm(c-e));return cam(e+shake(t,.035*j,30),(-.12,.10+.55*(1-k),1.15-.9*(1-k)),45.)
# ================================================================ 6 hydrogen instead
class Fill(Air):
    """x-ray: the skin opens, sixteen cells swell with gas"""
    ex=1.15;bloom=.8;vig=.45
    def build(s):
        s.setup(sky=dsky((.006,.009,.018),(.030,.045,.080),(.6,.2,.7),(.1,.14,.25),.55,(.03,.045,.075),3,(.004,.005,.008)),fld=0,skel=dict(detail=1.),wet=False);c=(s.H.ct+np.pi)%(2*np.pi)-np.pi;s.ang=np.abs((c-(-1.75)+np.pi)%(2*np.pi)-np.pi);s.cc=[]
        for k in range(16):m,z=cell_mesh(k,mt=cellm(1.1),pad=.86);s.cc.append((m,z))
        ember=M_('edg',(1.,.5,.2),.5,27,em=3.);s.edg=ember;upmats();s.cc=[(m.up(),z) for m,z in s.cc];s.static+=[o for o,_ in s.cc]
    def frame(s,t):
        M=SHIPM(0,0,0,0);op=1.45*E5((t+.15)/.9)+.06*s.H.noise-.05;k=s.ang>op;m=np.full(len(k),silver(),np.uint8);m[s.ang<op+.028]=s.edg;s.H.up(k,m);s.ship(M);s.obj.remove(s.go)
        for i,(o,z) in enumerate(s.cc):
            j=15-i;f=E5((t-.30-j*.060)/.55);M_2=mtx((0,0,z));M_2[:3,:3]=np.diag([.30+.70*f,.30+.70*f,1.])*1.;s.put(o,M_2)
        k=E(t/2.1);s.dusk([L_hid((-900,500,-1500),220,np.array([.55,.72,1.])*16.),L_hid((-700,-500,800),200,np.array([1.,.55,.25])*7.),L_hid((700,800,-400),200,np.array([.6,.75,1.])*10.)],sun=0.,env=.5,fog=0.);return cam((-760+120*k,200-50*k,-1790+150*k),(-30,-30,-420+70*k),62.,-.05)

# ================================================================ 7 held back by storms
class Storm(Air):
    ex=1.45;bloom=.75;tint=(.95,1.,1.07)
    def build(s):
        s.setup(sky=stormsky(.55,9,warm=.6),fld=.95,lit=1.3);g=np.random.default_rng(6);s.cl=[(g.uniform(-2600,2600),g.uniform(-2400,2600),g.uniform(260,560),g.uniform(0,90),g.uniform(-90,90)) for _ in range(110)]
        s.B=[bolt((900,1900,1500),(520,0,1100),3,.17,7),bolt((-1500,1900,2300),(-900,0,1900),11,.17,7),bolt((300,1900,2500),(-60,0,2100),21,.2,7)]
    def frame(s,t):
        y=E(t/2.9);M=SHIPM(-160*t,1150+14*np.sin(t*1.3),-300,-52-5*t,2.2*np.sin(t*1.1),5*np.sin(t*.8)+4);s.ship(M)
        H=((.50,.62,.70),(1.28,1.34),(1.95,2.03,2.16,2.22));f=[sum(np.exp(-(t-h)*13)*(t>=h) for h in hs) for hs in H];F_=sum(f);P0=((700,1500,1200),(-1200,1300,2000),(100,1500,2300))
        s.dusk([L_hid((-1500,1900,-2400),300,np.array([.5,.62,.85])*16.)]+[L_hid(p,260,np.array([.62,.76,1.])*120*q+.001) for p,q in zip(P0,f)],sun=.25,sc=(.55,.62,.8),env=1.1+1.7*F_,fog=.00016,fogc=tuple(np.array([.040,.048,.066])*(1+2.2*F_)))
        for x,z,r,sd,dy in s.cl:s.puf.append(PF((x+60*t,1560+dy,z),r,1.2,0,tuple(np.array([.11,.12,.15])*(1+5*F_)),sd,t*.3,.14,1.2,1.6,.65))
        for b,q in zip(s.B,f):
            if q>.10:drawbolt(s,b,4.2,(7.,9.,14.),min(1.,q*1.3),6.)
        c=cam(np.array([-560+40*y,90,-2300+60*y])+shake(t,1.2,3),(-120-150*t,960,-300),62.,-.02);rain(s,c,t,650,k=.8+1.5*F_,dist=(25,700),v=150,r=.016);return c
# ================================================================ 8 the captain
def cabin():
    m=Mesh();al=M_('lal',(.55,.56,.57),.30,21,1.,metal=.85);pn=M_('cpn2',(.20,.215,.22),.55,21,.6,(.12,.12,.12),.4);bk=M_('ckb',(.03,.03,.032),.35,21);fl=M_('cfl2',(.07,.065,.06),.7,20,1.);wd=M_('lwd',(.30,.17,.08),.35,20,1.,(.16,.08,.03),.5);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);dl=M_('dial2',(.75,.72,.60),.4,20);gw=M_('dglow',(.55,.95,.55),.5,27,em=.5);rd=M_('hnr',(.5,.03,.02),.4,20)
    m.quad((-14,0,40),(28,0,0),(0,0,-64),fl);m.quad((-14,24,-24),(28,0,0),(0,0,64),pn);W_=12.
    for sg in(-1,1):
        m.box((sg*W_,4.3,8),(.4,8.6,64),pn);m.box((sg*W_,22.6,8),(.4,3.4,64),pn)
        for z in range(-22,41,7):m.box((sg*W_,14.6,z),(.55,13,.6),al,.1)
        for y in(8.7,20.9):m.box((sg*W_,y,8),(.7,.5,64),al,.1)
    m.box((0,4.3,-23),(24,8.6,.4),pn);m.box((0,22.6,-23),(24,3.4,.4),pn)
    for x in(-11.8,-5.8,0,5.8,11.8):m.box((x,14.6,-23),(.55,13,.6),al,.1)
    for y in(8.7,20.9):m.box((0,y,-23),(24,.5,.8),al,.1)
    m.cyl((0,0,-13),(0,9.2,-13),1.05,al,20);m.box((0,9.6,-13.2),(3.6,1.6,2.4),bk,.3);m.lathe((0,10.6,-13.1),[(0,0),(1.5,0),(1.6,.5),(1.3,.9),(0,.95)],br,30)
    for x,y in((-8.6,11.6),(-8.6,9.2),(8.6,11.4),(8.4,9.0)):
        m.box((x,y,-21.6),(2.5,2.3,1.6),bk,.2);m.lathe((x,y,-20.8),[(0,.05),(.85,.05),(.95,.12),(1.,0)],br,28,'z');m.lathe((x,y,-20.76),[(0,.03),(.82,.03)],dl,28,'z')
        with m.push((x,y,-20.66),rz=x*9+y*30):m.box((0,.32,0),(.07,.72,.03),rd)
    for y in(13.2,15.2,17.2):pass
    m.tube([(-11,22,-16),(11,22,-16)],.16,al,8);m.tube([(-11,21.4,-15),(11,21.4,-15)],.12,al,8)
    return m
def wheelm():
    m=Mesh();al=M_('lal',(.55,.56,.57),.30,21,1.,metal=.85);wd=M_('lwd',(.30,.17,.08),.35,20,1.,(.16,.08,.03),.5);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);m.torus((0,0,0),2.5,.20,wd,60,12);m.torus((0,0,0),2.05,.07,al,50,8);m.lathe((0,0,0),[(0,-.5),(.45,-.4),(.5,0),(.45,.4),(0,.5)],br,24,'z')
    for k in range(8):a=k*np.pi/4;d=np.array([np.cos(a),np.sin(a),0]);m.tube([d*.4,d*2.5],.10,wd,8);m.tube([d*2.6,d*3.15],[.10,.15] if False else .12,wd,8)
    return m
class Captain(Air):
    ap=.06;ex=1.35;bloom=.6;tint=(.97,1.,1.04);vig=.45
    def build(s):
        gq=Mesh()
        with gq.push((0,-1100,0)):field(gq,wet=.95);[gq.box((x,8,z),(26,16,14),M_('wl_',(1.,.75,.45),.5,27,em=7.)) for x,z in((900,1400),(1500,2100),(700,2600),(2300,2500),(1200,3600))]
        s.setup(sky=stormsky(.60,9,warm=.7),hull=False,gr=False,fld=0,names='CP LO',caps='CP LO',extra=[cabin(),wheelm(),gq]);s.B=[bolt((500,900,-2600),(260,-500,-2400),5,.17,7),bolt((-700,900,-2600),(-420,-500,-2500),17,.18,7)]
    def frame(s,t):
        H=((.42,.52,.60),(1.35,1.42,1.55));f=[sum(np.exp(-(t-h)*12)*(t>=h) for h in hs) for hs in H];F_=sum(f);an=10*np.sin(t*1.5)+6*t;wc=np.array([0,10.6,-10.9]);s.put(s.xt[1],mtx(wc,0)@mtx((0,0,0),0,0,an))
        a=A_('CP');yw=np.pi;p=stand(a,np.array([0,0,-7.1]),yw,t,3);p.spine[0]+=4
        for d,g in(('L',-1),('R',1)):
            th=np.radians(an+(90-g*62));tip=wc+np.array([np.cos(th)*2.5,np.sin(th)*2.5,.10]);hand(a,p,d,tip+np.array([g*.1,-.15,.55]),nz(np.array([-g*.25,.55,-.6])),nz(np.array([-g*.8,0,-.5])),np.array([g*.9,-.6,.2]),None);p.curl[d]=3.
        lk=key(t,[(0,(-60,20,-200)),(.40,(-60,20,-200)),(.66,(90,30,-200)),(1.35,(90,30,-200)),(1.7,(-110,45,-160)),(3,(-110,45,-160))]);p.look=lk;p.ex=mixex((TENSE,1.),(WORRY,.35+.3*min(1,F_)));s.act('CP',p)
        q=stand(A_('LO'),np.array([-7.3,0,-12.5]),np.pi+.5,t,6);q.look=lk;q.ex=TENSE;s.act('LO',q)
        h=s.I['CP'].headpt();k=E(t/2.1);e=np.array([6.4-1.2*k,16.3,-21.6+.5*k]) if False else np.array([5.6-1.*k,15.9,-20.4+.3*k]);s.dusk([L_rect((-3,20,-22),(0,14,-8),22,9,np.array([.45,.58,.85])*(1.9+20*F_)),L_rect((11.5,16,-4),h,16,9,np.array([.42,.55,.85])*(1.5+13*F_)),L_rect((-4,23.5,10),h+[0,0,2],8,8,np.array([1.,.66,.36])*4.5),L_hid((0,11.8,-12.6),.5,np.array([1.,.75,.4])*9.)],sun=0.,env=.5+1.5*F_,fog=.00012,fogc=(.05,.06,.08),amb=(.03,.034,.045));s.am=(0,1,0,.1,.1,.14,.03,.035,.05)
        for b,q_ in zip(s.B,f):
            if q_>.12:drawbolt(s,b,3.2,(7.,9.,14.),min(1.,q_*1.3),6.)
        g=np.random.default_rng(4)
        for i in range(340):   # rain outside, clouds going by
            u=(g.random()+t*g.uniform(2.6,3.6))%1;x=13.5+g.uniform(0,1)**2*60;z=g.uniform(-30,120)
            for sg in((1,) if i%4 else (-1,)):y=40-52*u;s.stk.append([sg*x,y,z,sg*x+.3,y+1.9+.03*x,z-.5,.022+.0006*x,.34*(1+2*F_),.40*(1+2*F_),.50*(1+2*F_),.30])
        for i in range(26):s.puf.append(PF((g.uniform(500,2600)*(1 if i%4 else -1),-380+g.uniform(-160,260),g.uniform(-600,3600)-60*t),g.uniform(220,460),.9,0,tuple(np.array([.10,.115,.15])*(1+5*F_)),i*2.1,t*.2,.16,1.,1.7,.6))
        s.foc=float(np.linalg.norm(h-e))-.8;return cam(e+shake(t,.05,4),s.sm(h)+np.array([-.55,-.9,0]),47.)
# ================================================================ 9 ropes out
class Ropes(Air):
    """from the bow, looking down the falling rope to the field"""
    ex=1.5;bloom=.5;ap=.0
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.2)
    def build(s):s.setup(sky=stormsky(.62,7,hor=(.16,.17,.20)),fld=.95,mast=(150,-1750),hang_=(2600,2600,-35),cars=((420,-1500,40),(470,-1440,25),(520,-1370,60)),crowd=['sail']*34+['coat']*10);s.r1=Rt.newobj();s.r2=Rt.newobj()
    def rope(s,o,A,E_,t,T0,sd):
        q=np.linspace(0,1,100);f=min(1.,(max(0,t)/T0)**2);y=A[1]-(A[1]-.9)*f;w=np.exp(-max(0,t-T0)*2.);c=np.clip(1-f,0,1)
        X=np.stack([A[0]+(E_[0]-A[0])*q*f+(26*w*min(1,f*7)*np.sin(q*9+t*4+sd)+30*c*min(1,f*7)*np.sin(q*26+sd)*q)*np.sin(q*np.pi)**.6,A[1]+(y-A[1])*q,A[2]+(E_[2]-A[2])*q*f+(20*w*np.cos(q*8+t*3.4+sd)+30*c*min(1,f*7)*np.cos(q*26+sd)*q)*np.sin(q*np.pi)**.6],1);ropemesh(X,2.0,turn=17).up(o);s.obj.append(o);return X[-1]
    def frame(s,t):
        M=SHIPM(0,560,0,0,-1+.4*np.sin(t));s.ship(M);A=(M@np.r_[34,-64,-1175,1])[:3];B=(M@np.r_[-34,-64,-1175,1])[:3];e1=np.array([118.,0,-1370.]);e2=np.array([-92.,0,-1400.]);T1,T2=2.05,2.75;s.rope(s.r1,A,e1,t-.25,T1-.25,1.);s.rope(s.r2,B,e2,t-.95,T2-.95,4.) if t>.95 else None
        h=np.random.default_rng(9);S=[]
        for i in range(44):
            c=e1 if i%2 else e2;r=h.uniform(25,190);an=h.uniform(0,6.28);p0=c+np.array([np.cos(an)*r,0,np.sin(an)*r*.8]);tt=max(0,t-(T1 if i%2 else T2)+.5);go=min(tt*44,max(0,r-h.uniform(12,38)));d=nz(c-p0);p=p0+d*go;run=0<go<r-39
            S.append(dict(p=p,yaw=np.arctan2(d[0],d[2]),mode='run' if run else 'look',ph=go/5.6+i,lean=-.16,nod=-.5))
        s.people(S);s.dusk([L_hid((-420,260,-1900),60,np.array([.62,.76,1.])*34),L_hid((420,60,-1480),30,np.array([1.,.8,.5])*30)],sun=.8,env=1.9,fog=.00018,fogc=(.10,.11,.13));k=E(t/3.4);ld=np.array([60-40*k,0,-1330.])
        c=cam(np.array([-150+60*k,30-6*k,-1850+60*k])+shake(t,.4,2),(20,395-215*E5((t-.5)/1.9),-1230),66.-4*k,.02);rain(s,c,t,380,k=.6,dist=(14,420),v=150,r=.016)
        for E0,T0 in((e1,T1),(e2,T2)):
            u=t-T0
            if 0<u<.9:
                g=np.random.default_rng(3)
                for i in range(150):q=g.uniform(0,6.28);v,w=g.uniform(14,60),g.uniform(20,80);fn=lambda u:E0+np.array([np.cos(q)*v*u,max(0,w*u-98*u*u),np.sin(q)*v*u]);s.stk.append([*fn(u),*fn(u-.02),g.uniform(.3,.8),.5,.56,.66,.4*(1-u)])
                for i in range(8):q=g.uniform(0,6.28);s.puf.append(PF(E0+np.array([np.cos(q)*34*u,4,np.sin(q)*34*u]),8+36*u,.5*(1-u),0,(.5,.56,.66),i,t,.4))
        return c
# ================================================================ 10 wet ground
def coil(c,r0,n=2.6,y=.55,k=90,seed=3):
    a=np.linspace(0,n*2*np.pi,k);g=np.random.default_rng(seed);r=r0*(.55+.45*a/a[-1])+.35*np.sin(a*3+1);return np.stack([c[0]+np.cos(a)*r*1.25,y+.0*a+.25*(np.sin(a*1.3)>.6),c[2]+np.sin(a)*r],1)
class Puddle(Air):
    """the rope lies in the water; sailors come running"""
    ap=.05;ex=1.55;bloom=.55
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.2)
    def build(s):
        ropemesh([(0,0,0),(0,1,0)],1.);s.setup(sky=stormsky(.62,7,hor=(.16,.17,.20)),fld=1.,mast=(-420,-1500),crowd=['sail']*9+['coat']*2,extra=[]);pw=M_('pud',(.012,.014,.016),.05,21,.9,(.01,.01,.01),.2,bump=.030,f0=.05);m=Mesh();a=np.linspace(0,2*np.pi,90,endpoint=False);r=1+.16*np.sin(a*3+1)+.09*np.sin(a*7);X=np.c_[np.cos(a)*r*46,np.full(90,.10),np.sin(a)*r*34-10];m.add(np.r_[X,[[0,.10,-10]]],np.c_[(np.arange(90)+1)%90,np.arange(90),np.full(90,90)],pw,np.tile([0,1.,0],(91,1)))
        P_=np.r_[coil((0,0,-6),9.,2.4),hang((11,.6,-3),(26,60,-95),14,40)[1:],hang((26,60,-95),(60,520,-420),30,40)[1:]];s.rp=P_;q=ropemesh(P_,1.05,turn=8.5,fine=True);upmats();s.static+=[m.up(),q.up()]
    def frame(s,t):
        M=SHIPM(40,600,800,4,-2);s.ship(M);s.obj+=[];h=np.random.default_rng(12);S=[]
        for i in range(11):
            x=-58+i*12+h.uniform(-4,4);z0=-240-h.uniform(0,120);v=h.uniform(62,74);z=z0+v*t;st=-62-h.uniform(0,26);r=z<st;S.append(dict(p=(x*(1-.35*E(t/2)),0,min(z,st)),yaw=-.1+.02*i,mode='run' if r else 'pull',ph=z/5.6+i*1.9))
        s.people(S);s.dusk([L_rect((-40,50,20),(0,0,-20),40,40,np.array([.55,.68,.95])*1.6)],sun=.9,env=1.9,fog=.00016,fogc=(.10,.11,.13));k=E(t/1.9);c=cam((-12+5*k,13.5-1.*k,25-3*k),(2,3.5+2.*k,-20),58.,.02);s.foc=29.;rain(s,c,t,420,k=.8,dist=(6,160),r=.014);splashes(s,t,(0,0,-8),38,190,1.1,sz=1.5,y=.2)
        for i in range(11):
            p=S[i]
            if p['mode']=='run':
                g=np.random.default_rng(i*31+int(abs(p['ph'])/np.pi))
                for _ in range(7):a=(p['ph']/np.pi)%1;q=g.uniform(0,6.28);b=np.array(p['p'])+np.array([np.cos(q)*5*a,9*a-10*a*a,np.sin(q)*5*a]);s.stk.append([*b,*(b-[0,.8,0]),.07,.45,.5,.6,.4])
        return c
# ================================================================ 11 a rope like a wire
class Wire(Air):
    """macro: water runs along the strands, charge moves up inside"""
    ap=.20;ex=1.4;bloom=.9;tint=(.96,1.,1.05);vig=.5
    def ropemats(s):ropemesh([(0,0,0),(0,1,0)],1.2)
    def build(s):
        ropemesh([(0,0,0),(0,1,0)],1.);s.setup(sky=stormsky(.45,7,hor=(.14,.16,.20)),fld=1.)
        s.a=np.array([-20.,10.,4.]);s.e=np.array([62.,120.,-46.]);P_=hang(s.a,s.e,6,80);s.P=P_;q=ropemesh(P_,1.05,turn=8.,fine=True);d=Mesh();w=M_('drop',(.03,.035,.04),.04,20,f0=.06);g=np.random.default_rng(4);T=nz(np.gradient(P_,axis=0));s.dr=[]
        sp_=Mesh();sp_.lathe((0,0,0),[(0,-.62),(.16,-.56),(.27,-.36),(.29,-.15),(.22,.10),(.10,.34),(0,.50)],w,14)
        for i in range(150):
            u=g.random()**1.6*.62;c=np.array([np.interp(u,np.linspace(0,1,80),P_[:,k]) for k in range(3)]);a=g.uniform(-2.6,-.5);tt=T[int(u*79)];x=nz(np.cross(tt,[0,1,0]));y=np.cross(x,tt);d.inst(sp_,c+(x*np.cos(a)+y*np.sin(a))*1.06,0,g.uniform(.35,.95))
        upmats();s.static+=[q.up(),d.up()];s.sp_=[Rt.newobj() for _ in range(5)];s.spm=sp_
        for o in s.sp_:sp_.up(o)
    def at(s,u):return np.array([np.interp(u,np.linspace(0,1,80),s.P[:,k]) for k in range(3)])
    def frame(s,t):
        M=SHIPM(330,560,-1500,160,3);s.ship(M);L=[];on=E((t-1.05)/.5)
        for j in range(7):   # charge pulses climb the rope
            u=((t*.52+j/7.)%1);p=s.at(u);w=on*(1-u)**.3
            if w>.02:
                L.append(L_hid(p+np.array([-.6,1.4,1.2]),.5,np.array([.30,.62,1.])*95*w))
                for q in range(9):
                    v=u-q*.006
                    if v>0:a,b=s.at(v),s.at(v-.006);s.stk.append([*a,*b,1.05*(1-q*.09),.55*w*(1-q/9),1.1*w*(1-q/9),2.3*w*(1-q/9),0.])
                n_=int(t*26);h=np.random.default_rng(n_*7+j);d=nz(h.normal(0,1,3));arcs(s,p+d*.9,s.at(min(1,u+.018))+nz(h.normal(0,1,3))*1.05,t,2,.022,(3.,5.5,10.),.22,j*13,w,4.,4)
        g=np.random.default_rng(8)
        for i in range(46):   # drips
            u=g.random()*.7;per=g.uniform(.5,1.1);a=(t/per+g.random())%1;p=s.at(u)-np.array([0,1.2+.5*98*(a*per)**2*.6,0]);s.stk.append([*p,*(p+np.array([0,.3+1.6*a,0])),.03,.42,.5,.62,.4]) if i%2 else None
        for i,o in enumerate(s.sp_):   # running drops
            u=.50-((t*.16+i*.11)%.5);p=s.at(u);s.put(o,mtx(p+np.array([.1,-1.25,.25])));s.obj.append(o)
        k=E(t/3.);s.dusk([L_rect((-20,30,24),(0,26,0),9,9,np.array([.75,.86,1.])*9.),L_rect((16,8,16),(0,24,0),8,8,np.array([1.,.72,.46])*4.)]+L,sun=.5,env=1.2+.3*on);f=s.at(.16+.09*k);e=f+np.array([-3.-1.2*k,-3.2-1.4*k,13.5-1.5*k]);s.foc=float(np.linalg.norm(f-e))-.4;c=cam(e,f+np.array([1.2,2.1+1.3*k,-3.]),46.,-.10);rain(s,c,t,200,k=.5,dist=(5,60),r=.012);return c
