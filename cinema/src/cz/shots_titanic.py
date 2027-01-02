CUT=[0,2.7,5.6,7.85,9.15,11.9,15.5,18.9,22.0,25.0,26.6,28.9,30.7,32.6,34.4,36.6,38.5,41.7,44.9,48.1,53.1,56.2,63.0]
exec(compile('\n'.join(open('/home/claude/cz/chern.py').read().split('\n')[1:]).split('\nSHOTS=')[0],'chern','exec'))
exec(compile(open('/home/claude/cz/sea.py').read(),'sea','exec'))
# ---------------------------------------------------------------- printed things
SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
def sf(sz):
    try:f=ImageFont.truetype(SERIF,sz)
    except Exception:return fnt(sz,800,90)
    try:f.set_variation_by_axes([800])
    except Exception:pass
    return f
def atlas2():
    q=Image.new('RGB',(AT,AT),(120,120,120));d=ImageDraw.Draw(q)
    d.rectangle((0,0,1024,1024),(176,128,52));d.ellipse((70,290,954,734),None,(70,44,12),12)          # brass tag
    d.text((512,430),'CROWS NEST',(44,26,8),font=sf(118),anchor='mm');d.text((512,590),'R.M.S. TITANIC',(44,26,8),font=sf(88),anchor='mm')
    X=1024;d.rectangle((X,0,X+1024,1024),(236,230,212));c=(X+512,512)                                    # clock dial
    for r in(486,478):d.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),None,(20,18,16),4)
    for k in range(60):
        a=np.radians(k*6);l=54 if k%5==0 else 24;d.line((c[0]+np.sin(a)*466,c[1]-np.cos(a)*466,c[0]+np.sin(a)*(466-l),c[1]-np.cos(a)*(466-l)),(20,18,16),12 if k%5==0 else 5)
    for k,t in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')):a=np.radians(k*30);d.text((c[0]+np.sin(a)*340,c[1]-np.cos(a)*340),t,(20,18,16),font=sf(92),anchor='mm')
    d.text((c[0],c[1]+150),'SHIP\'S TIME',(60,54,46),font=sf(38),anchor='mm')
    X=2048;d.rectangle((X,0,X+1024,1024),(238,234,224));d.text((X+512,330),'KEY TO THE',(30,28,26),font=sf(110),anchor='mm');d.text((X+512,470),'CROW\'S NEST',(30,28,26),font=sf(120),anchor='mm');d.text((X+512,690),'TITANIC  1912',(90,30,24),font=sf(92),anchor='mm')
    a=np.asarray(q).astype(f32);g=np.random.default_rng(3);n_=cv2.resize(g.normal(0,1,(512,512)).astype(f32),(AT,AT),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(g.normal(0,1,(64,64)).astype(f32),(AT,AT),interpolation=cv2.INTER_CUBIC);a*=(1+.05*n_+.08*n2)[...,None];a=np.ascontiguousarray(np.clip(a,0,255).astype(np.uint8));Rt.atlas(P(a),AT,AT)
TXM=lambda n,ro=.5,met=0.:M_('tx_'+n,(1,1,1),ro,28,1.,(9.,0,0),.85,em=0.,metal=met)
# ---------------------------------------------------------------- props
def keymesh(tag=True,k=1.,ch=False):
    """iron key, 1 unit = 10 cm; hangs from y=0 down, tag beside it"""
    m=Mesh();ir=M_('iron',(.34,.32,.30),.34,21,6.,(.20,.11,.06),.55,bump=.004,metal=.75);br=M_('tagb',(.60,.40,.13),.32,21,4.,(.30,.18,.06),.5,metal=.7)
    m.torus((0,-.20,0),.155,.036,ir,46,12,'z',0,2*np.pi+.35);m.cyl((0,-.33,0),(0,-.98,0),.040,ir,16);[m.lathe((0,y,0),[(.040,-.03),(.072,-.018),(.072,.018),(.040,.03)],ir,20) for y in(-.37,-.45,-.80)];m.lathe((0,-.98,0),[(.04,0),(.048,-.03),(.0,-.05)],ir,16)
    m.box((.13,-.90,0),(.20,.11,.045),ir,.008);m.box((.19,-.82,0),(.075,.07,.045),ir,.006);m.box((.10,-.965,0),(.05,.05,.045),ir,.005);m.box((.20,-.965,0),(.05,.05,.045),ir,.005)
    m.torus((0,-.02,0),.065,.014,br,24,8,'x')
    if ch:[m.torus((0,.085+.078*i,0),.045,.0125,br,20,8,'z' if i%2 else 'x',0,2*np.pi+.4) for i in range(34)]
    if tag:
        with m.push((-.43,-.15,-.06),rz=10,sc=.90):
            a=np.linspace(0,2*np.pi,48,endpoint=False);R=np.c_[np.cos(a)*.37,np.sin(a)*.205-.42];n=len(a)
            X=np.r_[np.c_[R,np.full(n,.016)],[[0,-.42,.016]]];uv=np.c_[.5+np.cos(a)*.435,.5-np.sin(a)*.24]*1024/AT;uv=np.r_[uv,[[512/AT,512/AT]]];m.add(X,np.c_[np.arange(n),(np.arange(n)+1)%n,np.full(n,n)],TXM('tag',.30,.55),np.tile([0,0,1.],(n+1,1)),uv)
            m.add(X*[1,1,-1],np.c_[(np.arange(n)+1)%n,np.arange(n),np.full(n,n)],br,np.tile([0,0,-1.],(n+1,1)));m.torus((0,0,0),1.,.055,br,64,10) if False else s_rim(m,br);m.torus((0,-.205,0),.03,.010,br,16,6,'z')
            m.tube([(0,-.20,0),(.12,-.12,.03),(.26,-.085,.07),(.315,-.10,.03)],.010,br,6)
    return m
def s_rim(m,br):
    n,k=72,10;a=np.arange(n)*2*np.pi/n;b=np.arange(k)*2*np.pi/k;c=np.c_[np.cos(a)*.37,np.sin(a)*.205-.42,0*a];nr=nz(np.c_[np.cos(a)/.37,np.sin(a)/.205,0*a]);X=c[:,None]+.021*(nr[:,None]*np.cos(b)[None,:,None]+np.array([0,0,1.])*np.sin(b)[None,:,None]);N=nr[:,None]*np.cos(b)[None,:,None]+np.array([0,0,1.])*np.sin(b)[None,:,None];I=np.arange(n*k).reshape(n,k);f=np.stack([I,np.roll(I,-1,1),np.roll(np.roll(I,-1,1),-1,0),np.roll(I,-1,0)],-1).reshape(-1,4);X=X.reshape(-1,3);N=N.reshape(-1,3);fn=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,3]]-X[f[:,0]]);fl=(fn*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];m.add(X,tris(f),br,N)
def offcap():
    """peaked officer's cap in head rest coordinates"""
    m=Mesh();nv=M_('cpn',(.013,.016,.028),.8,25,2.,(.008,.008,.012));bd=M_('cpb',(.006,.006,.007),.6,21);vz=M_('cpv',(.008,.008,.009),.10,21);gd=M_('cpg',(.62,.44,.14),.32,21,metal=.7);c=np.array([.03,0,.57]);a=np.linspace(0,2*np.pi,56,endpoint=False)
    def ring(y,rx,rz,t=0.):return np.c_[c[0]+np.cos(a)*rx,np.full(56,y)+t*np.sin(a),c[2]+np.sin(a)*rz]
    for S,mt in(([ring(8.42,.99,1.19,-.02),ring(8.78,1.01,1.21,.02)],bd),([ring(8.76,1.02,1.22,.02),ring(8.95,1.11,1.32,.08),ring(9.12,1.15,1.36,.10),ring(9.21,1.10,1.31,.11),ring(9.27,.8,.98,.09),ring(9.29,.05,.05)],nv)):
        X,f=gridmesh(np.array(S));f=outward(X,f,np.tile([c[0],8.8,c[2]],(len(X),1)));m.add(X,tris(f),mt,normals(X,f))
    b=np.radians(np.linspace(28,152,30));S=[]
    for q in np.linspace(0,1,7):S.append(np.c_[c[0]+np.cos(b)*(1.01+.10*q),8.50-.20*q*np.sin(b)**1.3-.03*q,c[2]+np.sin(b)*1.21+q*.62*np.sin(b)**1.2])
    X,f=gridmesh(np.array(S),False);N=normals(X,f);N*=np.sign(N[:,1].sum());m.add(np.r_[X,X-[0,.035,0]],np.r_[tris(f),tris(f)[:,::-1]+len(X)],vz,np.r_[N,-N])
    m.tube(np.c_[c[0]+np.cos(b)*1.045,8.55+0*b,c[2]+np.sin(b)*1.245],.035,gd,8);m.lathe((c[0],8.77,c[2]+1.235),[(0,-.03),(.15,-.02),(.17,.01),(.10,.05),(0,.07)],gd,20,'z')
    return m
def nestset(m):
    """foremast crow's nest: floor, half-drum, bell bracket"""
    wh=M_('nsw',(.50,.49,.46),.55,21,.4,(.30,.27,.22),.4,bump=.004);wd=M_('nsd',(.20,.11,.05),.6,20,1.,(.10,.05,.02),.5);st=M_('hstl',(.30,.30,.29),.5,21);z0=NZ;a=np.linspace(np.pi*.98,2.02*np.pi,40)
    for r,s_ in((8.6,1),(8.35,-1)):
        S=np.array([np.c_[np.cos(a)*r,np.full(40,y),z0+np.sin(a)*r] for y in(NY,NY+11.2)]);X,f=gridmesh(S,False);N=normals(X,f);c=np.c_[np.cos(a),0*a,np.sin(a)];c=np.r_[c,c]*s_;k=np.sign((N*c).sum());F=tris(f) if k>0 else tris(f)[:,::-1];m.add(X,F,wh,c)
    m.tube(np.c_[np.cos(a)*8.5,np.full(40,NY+11.3),z0+np.sin(a)*8.5],.42,wd,10);m.lathe((0,NY-.4,z0),[(0,-.4),(8.8,-.4),(8.8,.4),(0,.4)],wd,44)
    for k in(4,12,20,28,36):m.cyl((np.cos(a[k])*8.25,NY,z0+np.sin(a[k])*8.25),(np.cos(a[k])*8.25,NY+11,z0+np.sin(a[k])*8.25),.22,wh,8)
    m.cyl((0,NY-40,z0+9.6),(0,NY+70,z0+19),3.6,M_('hbuf',(.60,.36,.12),.55,21,.05,(.35,.20,.08),.35),24,3.2)
    m.tube([(0,NY+25.5,z0+12.3),(0,NY+25.8,z0+5.5),(0,NY+24.6,z0+4.0)],.35,st,10)
NY,NZ=296.,-899.
def bellmesh():
    m=Mesh();br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);m.lathe((0,0,0),[(0,0),(.55,0),(.9,-.15),(1.12,-.6),(1.22,-1.5),(1.45,-2.3),(1.95,-2.9),(2.05,-3.05),(1.9,-3.08),(1.35,-2.4),(1.1,-1.5),(0,-.5)],br,44);m.torus((0,.25,0),.35,.12,br,20,8,'x');m.cyl((0,-.5,0),(0,-3.0,0),.14,M_('iron2',(.12,.11,.10),.4,21),8);m.lathe((0,-3.1,0),[(0,-.35),(.3,-.2),(.38,0),(.3,.2),(0,.3)],M_('iron2',(.12,.11,.10),.4,21),16);m.tube([(0,-3.4,0),(0,-5.,.0),(0,-7.,0)],.10,M_('ropeb',(.55,.47,.32),.9,20,8.),8);m.lathe((0,-7.1,0),[(0,-.3),(.22,-.15),(.22,.15),(0,.3)],M_('ropeb',(.55,.47,.32),.9,20,8.),12);return m
def boatmesh():
    m=Mesh();bt=M_('bot2',(.60,.59,.55),.55,21,1.,(.35,.33,.28),.4);wd=M_('btw',(.28,.16,.08),.6,20,1.5,(.15,.08,.04),.5);S=[];S2=[]
    for q in np.linspace(-1,1,25):
        r=max(.03,1-abs(q)**2.6);a=np.linspace(0,np.pi,15);S.append((q*44,np.array([[np.cos(b)*12.5*r,-np.sin(b)*9*(.5+.5*r)+3.5*q*q+3] for b in a])));S2.append((q*43,np.array([[np.cos(b)*11.9*r,-np.sin(b)*8.3*(.5+.5*r)+3.5*q*q+3] for b in a])))
    P0=np.stack([np.c_[q,np.full(len(q),z)] for z,q in S]);X,f=gridmesh(P0,False);N=normals(X,f);c=X-np.array([0,20,0]);k=np.sign((N*c).sum());m.add(X,tris(f) if k>0 else tris(f)[:,::-1],bt,N*k)
    P_=np.stack([np.c_[q,np.full(len(q),z)] for z,q in S2]);X,f=gridmesh(P_,False);N=normals(X,f);c=np.array([0,20,0])-X;k=np.sign((N*c).sum());m.add(X,tris(f) if k>0 else tris(f)[:,::-1],wd,N*k)
    for z in(-27,-13,1,15,28):w=11.6*(1-abs(z/44)**2.6);m.box((0,.3,z),(2*w,.7,3.4),wd,.1)
    for sg in(-1,1):m.tube([(sg*12.5*max(.03,1-abs(q)**2.6),3.3+3.5*q*q,q*44) for q in np.linspace(-1,1,25)],.5,wd,8)
    return m
SKY=dict(top=(.010,.016,.034),hor=(.030,.042,.070))
class Sea(Shot):
    """night sea with the ship as one moving object"""
    ex=1.45;tint=(.97,1.,1.05);sat=1.08;ap=.0;bloom=.55;vig=.36;lit=1.;amp=.22;wsc=.05;rough=.05;fogk=.00006;far=True
    def setup(s,ships=True,berg_=None,extra=None,seed=3,names='',caps='',sky=None):
        atlas2();setsky(nsky(seed=seed,**SKY) if sky is None else sky);o=Mesh();ocean(o,wsea(s.rough,s.amp,s.wsc));sh=ship(s.lit,s.far) if ships else None;bg=berg(**berg_) if berg_ is not None else None;xt=extra or []
        if names and not hasattr(s,'I'):s.I={n:Inst(A_(n),i*24+24) for i,n in enumerate(names.split())}
        s.I=getattr(s,'I',{});s.cast=list(s.I.values());s.caps={n:offcap() for n in caps.split()};upmats();s.obj=[o.up()];s.sea=s.obj[0];s.pv={};s.caps={n:m.up() for n,m in s.caps.items()};s.obj+=list(s.caps.values())
        s.sh=sh.up() if sh else None;s.bg=bg.up() if bg else None;s.xt=[e.up() for e in xt];s.obj+=[q for q in(s.sh,s.bg) if q is not None]+s.xt
        if s.sh is not None:s.put(s.sh,np.eye(4))
    def put(s,o,M):Rt.xform(o,P(xfm(M)),P(xfm(s.pv.get(o,M))));s.pv[o]=M.copy()
    def act(s,n,p,face=True):
        s.I[n].set(p,face)
        if n in s.caps:s.put(s.caps[n],s.I[n].Hm)
    def night(s,L=(),moon=.05,fog=None,amb=(.006,.009,.016)):
        setlights(list(L),nz(np.array([-.55,.50,.60])),np.array([.55,.72,1.])*moon,.02);s.glob=dict(fog=s.fogk if fog is None else fog,fogc=(.022,.031,.052),amb=amb,far=60000.,env=1.,sclamp=3.);s.am=(-.5,.62,.55,.05,.07,.11,.012,.016,.026);s.pl=(0,0,0,0,0,0,1.)
    def smoke(s,t,M,k=1.,n=26,col=(.045,.045,.05)):
        g=np.random.default_rng(7)
        for z in(-400,-140,130):
            for i in range(n):a=(t*.16+i/n)%1;p=(M@np.r_[0,396,z+27,1])[:3]+M[:3,:3]@np.array([14*np.sin(i*2.1)*a,70*a**.6+60*a,900*a]);s.puf.append(PF(p,26+150*a,.55*k*(1-a)**1.3*min(1,a*12),0,col,i*1.9+z,t*.5+i,.34,1.))
    def foam(s,t,M,v=1.,n=90,z0=-1340.,seed=2,ln=900.):
        """bow wave along both sides and spray"""
        g=np.random.default_rng(seed)
        for i in range(n):
            a=(t*.42*v+g.random())%1;sg=1 if i%2 else -1;u=.004+.30*a;x=float(hw(np.array(min(.5,u)),8.))+10+120*a**1.2*g.uniform(.45,1.15)+g.uniform(-4,10);p=(M@np.r_[sg*x,6*(1-a)+g.uniform(0,7)*(1-a),z0+ln*a,1])[:3];s.puf.append(PF(p,12+34*a,1.1*(1-a)**1.2*min(1,a*14),0,(2.0,2.3,2.6),i*2.3,t*1.5+i,.42,1.3,1.5,.55))
        for i in range(n*2):
            a=(t*1.25*v+g.random())%1;sg=1 if i%2 else -1;vx,vy=g.uniform(20,90),g.uniform(30,110);f=lambda a:(M@np.r_[sg*(6+vx*a),4+vy*a-120*a*a,z0+10+230*a*v+g.uniform(0,1),1])[:3]
            if 4+vy*a-120*a*a>0:p,q=f(a),f(a-.02);s.stk.append([*p,*q,g.uniform(.18,.5),.20,.25,.30,.30*(1-a)])
LK=np.array([1.,.66,.34])
def L_key(c,to,w,h,col):q=L_rect(c,to,w,h,col);q[13]=1.;return q   # lights the set but never shows in the water
def lamps(M,k=1.):return [L_sph((M@np.r_[x,y,z,1])[:3],6.,LK*k*150.) for x,y,z in((0,236,-560),(0,232,-270),(0,232,0),(0,232,255),(0,232,520),(0,205,-760))]
# 0 ---------------------------------------------------------------- the key
class Key0(Sea):
    ap=.30;ex=1.5;bloom=.65
    def build(s):s.setup(extra=[keymesh(ch=True)])
    def frame(s,t):
        M=mtx((520,-62,-500),62,0)@mtx((0,0,0),0,-11.5-1.2*t,0);s.put(s.sh,M);e=np.array([0.,70.,3600.]);k=E(t/2.7);f=nz(np.array([.03,.045+.02*k,-1.]));r=nz(np.cross(f,[0,1,0]));u=np.cross(r,f);d=4.9+.4*k
        kp=e+f*d+u*(.80)+r*(.20);sw=13*np.cos(t*3.1+.3)*np.exp(-t*.35);s.put(s.xt[0],mtx(kp,8*np.sin(t*1.7)-4,0,sw));s.stk.append([*kp,*(kp+np.array([0,.0,0])),.01,0,0,0,0])
        s.night([L_rect(kp+np.array([-2.2,1.6,2.0]),kp-[0,.5,0],1.3,1.3,np.array([1.,.74,.44])*11.),L_rect(kp+np.array([2.6,.6,-.8]),kp-[0,.5,0],1.,2.2,np.array([.45,.66,1.])*9.),*lamps(M,1.3)],.08);s.smoke(t,M,.6,30)
        s.foc=float(key(t,[(0,d),(1.55,d),(2.25,3000.),(3,3000.)]));return cam(e,e+f*100,25.)
# 1 ---------------------------------------------------------------- Southampton
def quay(m):
    cb=M_('cobb',(.17,.16,.15),.75,25,.35,(.08,.075,.07),.5,bump=.012);ed=M_('edge',(.40,.38,.35),.8,20,.2,(.2,.18,.16),.5,bump=.01);wd=M_('qwd',(.17,.10,.055),.8,20,.5,(.09,.05,.03),.6);br=M_('brick',(.30,.115,.07),.8,24,.1,(.14,.06,.04),.5,em=0.);rf=M_('qrf',(.10,.10,.11),.7,20,.1);ir=M_('qir',(.05,.05,.055),.5,21)
    m.box((680,-50,-400),(1000,124,4200),cb);m.box((184,-50,-400),(14,125,4200),ed,.6)
    wallbox(m,(900,70,-300),(360,116,2400),br,44,40,rf);m.extrude([(-1500,128),(900,128)],0,1,rf) if False else None
    for z in range(-1700,900,170):m.lathe((214,12,z),[(0,13),(5,13),(7.5,10),(5,7),(4.5,1.5),(7,0)],ir,24)
    g=np.random.default_rng(5)
    for k in range(38):
        x,z=g.uniform(300,640),g.uniform(-1500,500);q=g.uniform(6,12)
        if k%3==0:m.lathe((x,12,z),[(0,13),(4.6,13),(5.6,7),(4.6,0),(0,0)],wd,20)
        else:m.box((x,12+q/2,z),(q*1.3,q,q),wd,.3,g.uniform(0,90))
    for z in(-1150,-350,420):                     # cranes
        for sx in(-1,1):
            for sz in(-1,1):m.tube([(430+sx*34,12,z+sz*34),(430+sx*14,170,z+sz*14)],2.6,ir,8)
        m.box((430,182,z),(46,26,56),wd,1);m.tube([(430,190,z),(250,360,z-60)],2.6,ir,8);m.tube([(430,205,z),(250,360,z-60)],.8,ir,6);m.tube([(250,360,z-60),(250,210,z-60)],.5,ir,6)
    for z in(-1290,-900,-200,700):m.tube([(205,20,z+60),(160,70,z+20),(120,150,z)],1.1,M_('ropeb',(.55,.47,.32),.9,20,8.),8)
class Day(Sea):
    lit=.0;ex=1.0;tint=(1.02,1.,.97);sat=1.05;bloom=.35;amp=.5;wsc=.06;rough=.10;vig=.3
    def port(s,names,caps,extra=()):
        s.sd=nz(np.array([.62,.52,-.42]));q=Mesh();quay(q);s.setup(names=names,caps=caps,extra=[q]+list(extra),sky=dsky((.20,.32,.52),(.66,.68,.68),s.sd,(1.,.88,.68),.55,(.84,.82,.78),9,(.14,.15,.15)))
    def sun(s,L=(),k=4.0):setlights(list(L),s.sd,np.array([1.,.88,.70])*k,.01);s.glob=dict(fog=.00012,fogc=(.60,.63,.66),far=60000.,env=.95,amb=(0,0,0));s.am=(*s.sd,1.,.9,.75,.35,.38,.42);s.pl=(0,0,0,0,0,0,1)
class Dock(Day):
    def build(s):s.port('LO SN RL BL','LO BL')
    def frame(s,t):
        s.sun();s.smoke(t,np.eye(4),.7,14,(.10,.095,.09));ks=list(s.I)
        for n,(x,z,d,v,of) in zip(ks,((262,-1480,1,7.5,1.),(286,-1400,1,7.,4.),(250,-1330,-1,7.6,2.),(300,-1560,1,7.8,0.))):
            p=walk(s.I[n].a,t,lambda q,x=x,z=z,d=d:(np.array([x,z+d*q]),0. if d>0 else np.pi),v,6.6,of,seed=of,arms=.8);p.pos[1]=12.;[p.foot[e].__setitem__('p',p.foot[e]['p']+np.array([0,12.,0])) for e in'LR'];s.act(n,p,False)
        k=E(t/2.9)*.6+.4*t/2.9;return cam((330-16*k,26+16*k,-1830+70*k),(70,205+30*k,-900),57.)
# 2,3,4 ------------------------------------------------------------ Blair
class Blair(Day):
    ap=.16;ex=1.05
    def build(s):s.port('BL LO','BL LO')
    def frame(s,t):
        pos=np.array([262.,12.,-1060.]);yw=np.pi-.30;ac=A_('BL');p=stand(ac,pos,yw,t,2);lk0=pos+[-10,15.5,-24];lk1=pos+[-40,30,-80];p.look=key(t,[(0,lk0),(.85,lk0),(1.4,lk1),(2.3,lk1)]);p.lookw=.62;p.neck[0]-=4;p.ex=mixex((TENSE,.30),(WORRY,.45),({'mouth-depression':-.22},1));p.arm['R']=(20,0,20);s.act('BL',p)
        q=stand(A_('LO'),pos+np.array([-9,0,22.]),np.pi-.1,t,5);q.look=pos+[0,17,0];s.act('LO',q,False)
        h=s.I['BL'].headpt();Y=yawm(yw);k=E(t/2.25);e=pos+Y@np.array([2.4-1.2*k,15.4,15.5-1.6*k]);s.sun([L_rect(h+Y@np.array([7,3,10]),h,8,8,np.array([1.,.93,.82])*7.)]);s.foc=np.linalg.norm(h-e)-.8;return cam(e,s.sm(h)+Y@np.array([-.35,-.45,0]),30.)
def case_(m):Town.suit(None,m,(0,0,0),0,0)
class Leave(Day):
    ap=.04
    def build(s):c=Mesh();case_(c);s.port('BL LO','BL LO',[c])
    def frame(s,t):
        s.sun();ac=A_('BL');p=walk(ac,t,lambda q:(np.array([252+.25*q,-1075+q]),.24),11.5,7.4,2.,seed=1,arms=.9);p.pos[1]=12.;[p.foot[e].__setitem__('p',p.foot[e]['p']+np.array([0,12.,0])) for e in'LR'];p.arm['R']=(12,0,-20);p.curl['R']=3.;s.act('BL',p,False);h=s.I['BL'].joint('finger3-1.R');s.put(s.xt[1],mtx(h+np.array([-.15,-.45,0]),9,1.5*np.sin(t*6)))
        q=stand(A_('LO'),np.array([232,12,-960.]),np.pi-.2,t,3);q.look=p.pos+[0,16,0];s.act('LO',q,False);k=t/1.3;e=np.array([262,24,-1116+7*k]);s.foc=42.;return cam(e,(236,34+3*k,-900),42.)
class Pocket(Day):
    ap=.22;ex=1.05
    def build(s):s.port('BL','BL',[keymesh()])
    def frame(s,t):
        ac=A_('BL');v=8.4;p=walk(ac,t,lambda q:(np.array([250.,-900-q]),np.pi),v,6.8,1.,seed=3,arms=.75);p.pos[1]=12.;[p.foot[e].__setitem__('p',p.foot[e]['p']+np.array([0,12.,0])) for e in'LR'];p.arm['L']=(34,-6,16);p.look=np.array([250,26,-1400.]);s.act('BL',p,False)
        K=s.I['BL'].K[ac.ix['spine05']];c=K[:3,:3]@np.array([1.30,1.05,1.72])+K[:3,3];M=np.eye(4);M[:3,:3]=K[:3,:3]@yawm(.45)@r_(ZA,10*np.sin(t*v/6.8*np.pi)+4)@r_(XA,-4);M[:3,3]=c;s.put(s.xt[1],M)
        hp=(np.array([250.,12.,-900-v*t])+np.array([-.9,8.6,0]));k=E(t/2.75);e=hp+np.array([-2.6+1.0*k,1.2-.5*k,-11.5+3.3*k]);s.sun([L_rect(hp+np.array([7,5,-9]),hp,5,5,np.array([1.,.9,.75])*16.)]);s.foc=float(np.linalg.norm(c-e));T=.9*(c+np.array([-.02,-.55,0]))+.1*(hp+np.array([-.9*k-.1,-.25-.35*k,0]));return cam(e+[.5*(T-hp)[0],0,0],T,30.)
# 5 ---------------------------------------------------------------- "there are none"
class Ask(Day):
    ap=.07;ex=1.05
    def build(s):s.port('FL RL LO','LO')
    def frame(s,t):
        y=12.;c=np.array([250.,y,-700.]);a=A_('FL');yf=np.pi/2+.55;p=stand(a,c+[-2.9,0,0],yf,t,1);g=E5((t-.3)/.45)*(1-E5((t-1.7)/.5));lp=c+[3.0,16.2,.9];p.look=lp;p.lookw=.7;h0=c+[-2.9,16.2,0];Y=yawm(yf);r0=p.pos+Y@np.array([-2.3,8.9,1.0]);r1=p.pos+Y@np.array([-1.5,11.4,3.9]);hand(a,p,'R',mix_(r0,r1,g)+[0,.2*np.sin(t*8)*g,0],Y@nz(mix_([.05,-1,.2],[.25,.35,1],g)),Y@nz(mix_([1,0,0],[.6,.7,-.2],g)),None,None);p.curl['R']=1.
        p.ex=mixex((WORRY,.6),(SPK(t,1.),E(t/.2)*(1-E((t-1.6)/.2))));s.act('FL',p)
        b=A_('RL');q=stand(b,c+[-6.6,0,5.2],yf-.1,t,6);q.look=lp;q.ex=TENSE;s.act('RL',q)
        o=A_('LO');r=stand(o,c+[3.0,0,.9],-np.pi/2-.62,t,4);r.look=h0;r.lookw=.6;sh=E((t-1.95)/.25)*(1-E((t-3.2)/.3));r.neck[1]+=14*np.sin((t-1.95)*8.5)*sh;r.ex=mixex((TENSE,1.),(SPK(t,1.),E((t-1.9)/.2)*(1-E((t-3.)/.2))));s.act('LO',r)
        k=E(t/3.6);e=c+np.array([1.4-1.6*k,15.8,-21.+1.6*k]);h=(s.I['LO'].headpt()+s.I['FL'].headpt())/2;s.sun([L_rect(h+np.array([1,7,-14]),h,9,9,np.array([1.,.92,.8])*6.)]);s.foc=float(np.linalg.norm(h-e))-.2;return cam(e,s.sm(h)+np.array([-.35,.5,0]),36.)
# 6 ---------------------------------------------------------------- no moon, no wind
class Calm(Sea):
    def build(s):s.setup()
    def frame(s,t):
        M=mtx((0,0,-34*t),0);s.put(s.sh,M);s.night(lamps(M),.06);s.smoke(t,M);s.foam(t,M,.6,50);k=E(t/3.4);return cam((-1750+110*k,70+30*k,-2950+120*k),(-240,520-40*k,-700),46.)
# 7 ---------------------------------------------------------------- the ice in the dark
class Ice(Sea):
    ex=1.7;amp=.12
    def build(s):s.setup(berg_=dict(seed=4,W=300,H=215))
    def frame(s,t):
        s.put(s.bg,mtx((0,0,0),20));M=mtx((-4200,0,-9500+90*t),180+8);s.put(s.sh,M);k=t/3.1;s.night([L_key((900,700,-1200),(0,90,0),700,700,np.array([.45,.66,1.])*7.),L_key((-1500,500,900),(0,90,0),600,600,np.array([.35,.5,.9])*.5)],.05,.00003);return cam((230-70*k,11+3*k,980-50*k),(-150,175,0),54.)
# 8 ---------------------------------------------------------------- racing on
class Race(Sea):
    amp=.45;wsc=.045;ex=1.5
    def build(s):s.setup()
    def frame(s,t):
        M=mtx((0,0,-150*t),0);s.put(s.sh,M);s.foam(t,M,1.9,300);s.smoke(t,M,1.);b=np.array([0,0,-1345-150*t]);k=E(t/3.);e=b+np.array([-250+70*k,34+10*k,-430+40*k])+np.array([n1(t,1,5),n1(t,2,6),0])*1.5;s.night([L_key(b+[-900,500,-800],b+[0,90,200],600,600,np.array([.5,.7,1.])*1.5),*lamps(M)],.06);return cam(e,b+np.array([40,150,420]),56.)
# 9 ---------------------------------------------------------------- 11:40
class Clock(Sea):
    ap=.10;ex=1.15;bloom=.4
    def build(s):
        m=Mesh();wd=M_('pnl',(.16,.075,.032),.28,20,.9,(.08,.035,.015),.6);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);hn=M_('hnd',(.02,.02,.022),.35,21)
        m.box((0,0,-1.),(40,40,1.4),wd);[m.box((x,0,-.2),(.5,40,.5),wd,.1) for x in(-7,7)];[m.box((0,y,-.2),(40,.5,.5),wd,.1) for y in(-7.5,7.5)];m.lathe((0,0,0),[(2.05,.02),(2.05,.42),(2.2,.62),(2.5,.62),(2.75,.3),(2.8,-.3),(0,-.3)],br,72,'z');a=np.linspace(0,2*np.pi,72,endpoint=False)
        X=np.r_[np.c_[np.cos(a)*2.08,np.sin(a)*2.08,np.full(72,.05)],[[0,0,.05]]];uv=np.r_[np.c_[1536+np.cos(a)*506,512-np.sin(a)*506],[[1536,512]]]/AT;m.add(X,np.c_[np.arange(72),(np.arange(72)+1)%72,np.full(72,72)],TXM('dial',.35),np.tile([0,0,1.],(73,1)),uv)
        def hd(l,w,z,an):
            with m.push((0,0,z),rz=-an):m.extrude([(-w,-.25),(w,-.25),(w*.9,l*.7),(0,l),(-w*.9,l*.7)],0,.05,hn,'z')
        hd(1.08,.085,.12,350.);hd(1.66,.055,.20,240.);m.lathe((0,0,.2),[(0,.16),(.12,.12),(.14,0)],br,20,'z');q=Mesh();q.extrude([(-.018,-.45),(.018,-.45),(.012,1.72),(-.012,1.72)],0,.03,M_('sec',(.45,.03,.02),.4,21),'z');s.setup(False,extra=[m,q]);s.obj.remove(s.sea)
    def frame(s,t):
        n=np.floor(t*1.+.25);u=(t+.25)-n;a=6*(n+min(1,u/.07)+.5*np.exp(-u*18)*np.sin(u*90)*(u<.3));s.put(s.xt[1],mtx((0,0,.30),0,0,-a-30));k=t/1.6;s.night([L_rect((-5,6,7),(0,0,0),3,3,np.array([1.,.74,.44])*12),L_rect((7,-1,5),(0,0,0),2,5,np.array([.4,.6,1.])*2.)],0.);s.foc=7.6-.9*k;return cam((1.5-.5*k,.5,7.9-.9*k),(0,-.05,0),44.,.02)
# 10,11,12 --------------------------------------------------------- crow's nest
class Nest(Sea):
    """the ship stands, the world moves"""
    names='FL RL';ap=.1;v=113.
    def build(s):n=Mesh();nestset(n);s.setup(berg_=dict(seed=4,W=300,H=215),extra=[n,bellmesh()],names=s.names)
    def men(s,t,lk,ex=({},0),fx=-3.1,rx=3.6):
        a=A_('FL');p=stand(a,np.array([fx,NY,NZ-1.2]),np.pi+.06,t,2);p.look=lk;p.spine[0]+=7;r=A_('RL');q=stand(r,np.array([rx,NY,NZ-.2]),np.pi-.1,t,5);q.look=lk;q.spine[0]+=5
        for ac,o,x in((a,p,fx),(r,q,rx)):
            for d,g in(('L',-1),('R',1)):
                xx=x+g*2.0;zz=NZ-np.sqrt(max(4.,8.5**2-xx*xx));hand(ac,o,d,np.array([xx,NY+11.95,zz+1.0]),nz(np.array([0,-.12,-1.])),np.array([0,-1.,0]),np.array([g*.8,-.7,.4]),None);o.curl[d]=1.9
        return p,q
    def bell(s,t,hits=()):
        an=sum(20*np.exp(-(t-h)*2.6)*np.sin((t-h)*11) for h in hits if t>h);M=mtx((0,NY+24.3,NZ+4.0),0)@mtx((0,0,0),0,an);s.put(s.xt[1],M);return M
class Fleet(Nest):
    ap=.07;ex=1.55
    def frame(s,t):
        s.put(s.bg,mtx((60,0,-9000+113*t),20));far=np.array([30,110,-6000.]);p,q=s.men(t,far);w=E((t-1.0)/.35);p.ex=mixex((TENSE,1.1*(1-w)),(SHOCK,1.0*w),(WORRY,.45*w));p.gaze=far;s.act('FL',p);s.act('RL',q);s.bell(t);h=s.I['FL'].headpt();k=E(t/2.3);e=h+np.array([-2.6+1.3*k,-.25,-11.+2.6*k])
        s.night([L_rect(h+np.array([-8,6,-9]),h,6,6,np.array([.55,.74,1.])*5.),L_rect(h+np.array([9,2,6]),h,4,8,np.array([1.,.62,.32])*6.),L_rect(h+np.array([7,-5,-8]),h,5,5,np.array([.5,.66,1.])*1.6)],.03)
        s.foc=float(np.linalg.norm(h-e))-.8;return cam(e,s.sm(h)+np.array([.1,-.45,0]),30.)
class Bell(Nest):
    ap=.12;ex=1.5;H=(.10,.42,.74)
    def frame(s,t):
        s.put(s.bg,mtx((60,0,-8300+113*t),20));B=s.bell(t,s.H);far=np.array([30,110,-6000.]);p,q=s.men(t,far);tip=(B@np.r_[0,-6.3,0,1])[:3];pl=sum(np.exp(-((t-h)/.07)**2) for h in s.H);a=A_('FL');hand(a,p,'R',tip+np.array([-.05,-.45,.25]),nz(np.array([-.12,1.,-.12])),nz(np.array([-1.,0,-.15])),np.array([1.,-.4,.2]),None);p.curl['R']=3.2;p.look=far;p.ex=mixex((SHOCK,.8),(WORRY,.5));s.act('FL',p);s.act('RL',q)
        c=(B@np.r_[0,-1.6,0,1])[:3];c0=np.array([0,NY+22.6,NZ+4.]);k=E(t/1.8);e=c0+np.array([-7.5+1.5*k,-3.6,-11.5+1.*k]);s.night([L_rect(c0+np.array([-9,4,-8]),c0,5,5,np.array([1.,.74,.46])*7.),L_rect(c0+np.array([8,1,-7]),c0,3,8,np.array([.5,.72,1.])*5.),L_rect(c0+np.array([3,-6,12]),c0,5,5,np.array([1.,.6,.3])*4.)],.03);s.foc=float(np.linalg.norm(c0-e));return cam(e,c0+np.array([-.2,-2.3,0]),38.)
class Ahead(Nest):
    ap=.02;ex=1.75;amp=.16
    def frame(s,t):
        z=-4300+430*t;s.put(s.bg,mtx((150,0,z),20));lk=np.array([120,130,z]);p,q=s.men(t,lk);s.act('FL',p,False);s.act('RL',q,False);s.bell(t)
        k=E(t/1.9);b=np.array([150,100,z]);s.night([L_key(b+np.array([-900,900,1500]),b,900,900,np.array([.5,.72,1.])*1.7),L_key((-14,NY+30,NZ+16),(0,NY+14,NZ),6,6,np.array([1.,.64,.34])*5.)],.05,.00005);s.foc=900.;return cam((-8.2+.6*k,NY+20.2-.4*k,NZ+25-3.*k),(60,NY-75+10*k,NZ-700),46.-4*k)
# 13 ---------------------------------------------------------------- rudder
def under(top=(.05,.20,.24),hor=(.016,.075,.10),gd=(.002,.012,.020)):q=skygrad(top,hor,gd,512);return cv2.GaussianBlur(q,(0,0),26)
class Rudder(Sea):
    ex=1.5;tint=(.92,1.02,1.04);bloom=.5;vig=.45
    def build(s):
        r=Mesh();red=M_('rud',(.62,.13,.07),.5,21,.05,(.30,.08,.05),.6,bump=.01);r.extrude([(0,-98),(56,-94),(64,-60),(50,-10),(24,18),(6,18)],-3.5,3.5,red);M_('hred',(.16,.028,.018));s.setup(True,extra=[r,prop(37),prop(37),prop(27,4)],sky=under());Rt.mats(P(C(np.stack([envm((.13,.040,.034),.6,21,.03,(.07,.03,.025),.6)]))),BASE+MB['hred'],1);Rt.mats(P(C(np.stack([envm((.95,.50,.16),.28,21,.5,(.5,.25,.08),.4,metal=.35)]))),BASE+MB['prop'],1);s.obj.remove(s.sea)
    def frame(s,t):
        a=key(t,[(0,0),(.25,0),(1.5,32),(2,32)]);s.put(s.xt[0],mtx((0,0,1276),float(a)));w=t*200
        for o,(x,z,d) in zip(s.xt[1:],((-62,1205,1),(62,1205,-1),(0,1262,1))):s.put(o,mtx((x,-62,z),0,0,w*d*1.6))
        g=np.random.default_rng(4);setlights([L_rect((-420,90,1750),(0,-50,1250),260,260,np.array([.45,.9,1.])*13.),L_rect((500,-20,1500),(0,-50,1250),160,260,np.array([.2,.6,.8])*2.4),L_rect((-170,-150,1380),(-30,-60,1250),90,90,np.array([1.,.80,.55])*9.)],nz(np.array([-.3,1.,.3])),np.array([.3,.75,.85])*.7,.05);s.glob=dict(fog=.0011,fogc=(.012,.060,.080),amb=(.010,.030,.038),far=6000.,env=1.);s.am=(-.3,1.,.3,.35,.75,.85,.03,.10,.12)
        for x,z in((-62,1216),(62,1216),(0,1275)):
            for i in range(80):
                b=(t*.95+g.random())%1;q=g.uniform(0,6.28)+w*.06;r_=g.uniform(6,36)*(1-.3*b);s.puf.append(PF((x+np.cos(q)*r_,-62+np.sin(q)*r_+16*b,z+20+520*b),6+22*b,.05*(1-b)*min(1,b*8),0,(.9,1.2,1.25),i*1.7+x,t*2+i,.30,1.2))
        for i in range(420):
            b=(t*1.1+g.random())%1;x,z=((-62,1216),(62,1216),(0,1275))[i%3];q=g.uniform(0,6.28);r_=g.uniform(4,36);f=lambda b:np.array([x+np.cos(q+5*b)*r_,-62+np.sin(q+5*b)*r_+30*b*b,z+10+480*b]);s.stk.append([*f(b),*f(b-.003),g.uniform(.3,1.1),.42,.66,.70,.6*(1-b)])
        k=E(t/1.8);s.foc=300.;return cam((-205+25*k,-112+14*k,1500-35*k),(-8,-48,1262),52.)
class HeadOn(Sea):  # 13 seen from the ice: the bow begins to swing
    amp=.40;wsc=.045;ex=1.6
    def build(s):s.setup()
    def frame(s,t):
        y=key(t,[(0,0),(.25,0),(1.9,11)],E);M=mtx((30-70*E(t/1.9),0,-330*t),float(y),0,-2.2*E(t/1.2));s.put(s.sh,M);s.foam(t,M,1.9,320);s.smoke(t,M,.9,18);b=(M@np.r_[0,0,-1345,1])[:3];s.night([L_key(b+np.array([700,520,-900]),b+[0,90,200],600,600,np.array([.5,.7,1.])*2.6),*lamps(M,1.4)],.08,.0);k=E(t/1.9);return cam(np.array([95,24+6*k,-2560])+np.array([n1(t,1,6),n1(t,2,7),0])*1.2,np.array([-8-30*k,190+40*k,-1345-330*t]),50.,.03*k)
# 14 ---------------------------------------------------------------- from above
class Turn(Sea):
    amp=.30;ex=1.7
    def build(s):s.setup(berg_=dict(seed=4,W=300,H=215))
    def frame(s,t):
        y=key(t,[(0,0),(2.2,13)],E);p=np.array([-60*E(t/2.2),0,-420*t]);M=mtx(p,float(y));s.put(s.sh,M);s.put(s.bg,mtx((250,0,-2950),20));s.foam(t,M,1.5,520);s.smoke(t,M,.7,16);b=np.array([250,120,-2950]);s.night([L_key(b+np.array([-700,1500,700]),b,900,900,np.array([.5,.72,1.])*3.),*lamps(M,1.3)],.10,.00003)
        k=E(t/2.2);return cam((900-120*k,1750-150*k,700-500*k),(70,0,-1650-250*k),52.,-.05)
# 15 ---------------------------------------------------------------- not enough
class Slide(Sea):
    amp=.3;ex=1.75;ap=.02
    def build(s):
        g=np.random.default_rng(4);X=[]
        for k in range(26):
            q=Mesh();v=g.normal(0,1,(14,3));v=v/np.linalg.norm(v,axis=1,keepdims=True)*g.uniform(.7,1.1,(14,1));from scipy.spatial import ConvexHull as CH;H_=CH(v);F=H_.simplices.copy();c=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);fl=(c*H_.equations[:,:3]).sum(1)<0;F[fl]=F[fl][:,::-1];q.add(v*g.uniform(2.,7.5),F,M_('ice2',(.72,.82,.88),.22,20,.5,(.45,.62,.72),.6,bump=.02));X.append(q)
        s.setup(berg_=dict(seed=9,W=330,H=430),extra=X);s.g=[(g.uniform(.35,1.45),np.array([g.uniform(70,175),g.uniform(260,420),g.uniform(-1290,-1010)]),np.array([g.uniform(-75,-10),0,g.uniform(50,190)]),g.uniform(-300,300,3)) for _ in X]
    def frame(s,t):
        z=-1980+560*t;s.put(s.bg,mtx((462-45*E(t/1.9),0,z),200));sh=max(0,t-.8)*1.5;k=t/1.9;s.night([L_key((-60,620,-1000),(300,190,-1350),300,300,np.array([.55,.76,1.])*6.),L_key((-150,330,-800),(300,200,-1150),90,90,LK*7.)],.06,.00006)
        for o,(b,p,v,w) in zip(s.xt,s.g):
            u=max(0,t-b);fl=180.;tf=np.sqrt((p[1]-fl)/300.);q=p+v*min(u,tf)-np.array([0,300*min(u,tf)**2,0])
            if u>tf:e=u-tf;q=q+v*(1-np.exp(-3*e))/3*.9;q[1]=fl+abs(22*e*np.exp(-5*e)*np.sin(e*16));w=w*.35
            s.put(o,mtx(q if t>=b else p+[0,900,0],w[0]*u,w[1]*u,w[2]*u))
        for i in range(26):
            g_=np.random.default_rng(i);a=(t*.9+g_.random())%1;s.puf.append(PF((g_.uniform(120,215),330-170*a,g_.uniform(-1330,-980)),16+40*a,.28*(1-a)*min(1,t),0,(1.2,1.5,1.7),i*2.,t+i,.40,1.))
        e=np.array([-72,248,-900])+np.array([n1(t,1,11),n1(t,2,13),0])*2.2*sh;return cam(e,(215-20*k,222,-1260),62.,-.03)
# 16 ---------------------------------------------------------------- under water
class Tear(Sea):
    ex=1.6;tint=(.92,1.02,1.04);bloom=.6;vig=.45;ap=.02
    def build(s):
        s.setup(True,berg_=dict(seed=9,W=330,H=260,dep=260),sky=under((.03,.13,.17),(.010,.050,.070),(.001,.008,.014)));s.obj.remove(s.sea);X=berg(9,330,260,260).done().arr[0]@yawm(np.radians(200)).T;k=np.abs(X[:,1]+25)<30;Y=X[k];s.zc=Y[np.argmin(Y[:,0]),2];k=np.abs(Y[:,2]-s.zc)<25;s.xc=Y[k][:,0].min()
    def frame(s,t):
        cz=-1090+80*t;cx=float(hw(np.array((cz-Zb)/(Zs-Zb)),-45.));s.put(s.bg,mtx((cx-s.xc-3,-20,cz-s.zc),200));g=np.random.default_rng(8);c=np.array([cx,-45,cz]);sh=1.+.6*np.sin(t*23);setlights([L_rect((420,160,-700),(130,-50,-1000),200,200,np.array([.35,.85,1.])*9.),L_rect((240,-20,-620),(120,-60,-1000),110,110,np.array([.5,.9,1.])*5.),L_rect((cx+260,-260,cz-420),c,160,160,np.array([.40,.85,1.])*7.),L_sph(c,16,np.array([1.,.50,.18])*14*sh)],nz(np.array([.4,1.,.2])),np.array([.3,.75,.85])*.5,.05);s.glob=dict(fog=.0013,fogc=(.010,.050,.068),amb=(.010,.028,.036),far=6000.,env=1.);s.am=(.3,1.,.3,.30,.66,.78,.03,.09,.11);s.pl=(*c,*(np.array([1.,.5,.2])*9000*sh),900.)
        for i in range(150):
            b=(t*.9+g.random())%1;s.puf.append(PF(c+np.array([g.uniform(-14,30),g.uniform(-26,26)+120*b,g.uniform(-60,60)+150*b]),5+26*b,.5*(1-b)*min(1,b*8),0,(.5,.78,.84),i*1.7,t*2+i,.47,1.2))
        for i in range(240):
            b=(t*1.5+g.random())%1;v=np.array([g.uniform(10,170),g.uniform(-70,150),g.uniform(40,360)]);p=c+np.array([g.uniform(-10,10),g.uniform(-30,30),g.uniform(-50,50)]);q=lambda b:p+v*b*.8-np.array([0,60*b*b,0]);s.stk.append([*q(b),*q(b-.03),g.uniform(.5,1.9),.42,.62,.70,.9*(1-b)]) if i%4 else s.stk.append([*q(b),*q(b-.03),g.uniform(.4,1.),3.4*(1-b)**2,1.5*(1-b)**2,.5*(1-b)**2,0.])
        k=t/3.2;e=np.array([cx+34-8*k,-178+8*k,cz-285+20*k])+np.array([n1(t,1,13),n1(t,2,15),n1(t,3,11)])*2.6;return cam(e,np.array([cx+12,-38,cz])+np.array([n1(t,4,12),n1(t,5,14),0])*3.,56.,.04*n1(t,6,7))
# 17,18 ------------------------------------------------------------ the end
def rower(s,n,pos,yw,t,sd,lk):
    a=A_(n);p=Pose(pos,yw);p.drop=a.legh-3.2;p.spine=np.array([9.,0,0]);feet(a,p,.9,-.9,4.6,4.2,6,-6)
    for d in'LR':p.foot[d]['p'][1]=pos[1]+.9
    life(p,t,sd);p.look=lk
    for d,g in(('L',1),('R',-1)):hand(a,p,d,np.asarray(pos)+yawm(yw)@np.array([g*.95,5.2,4.0]),yawm(yw)@nz(np.array([-g*.3,-.2,1.])),np.array([0,-1.,0]),None,None)
    return p
class Sink(Sea):
    ex=1.6;amp=.14
    def build(s):s.setup(extra=[boatmesh(),boatmesh(),boatmesh()])
    def frame(s,t):
        M=mtx((0,-150-6*t,300),0)@mtx((0,0,0),0,-13.-1.1*t,3.);s.put(s.sh,M)
        for o,(x,z,r,v) in zip(s.xt,((-1180,-1180,60,9),(-1420,-1420,80,7),(-820,-700,95,8))):s.put(o,mtx((x-v*t,1.5+.6*np.sin(t*1.3+x),z),r,0,1.5*np.sin(t*1.1+z)))
        s.night([*lamps(M,1.3),L_key((-2200,1500,-2200),(0,100,300),1200,1200,np.array([.45,.64,1.])*.8)],.08);s.smoke(t,M,.5,10);k=E(t/3.2);return cam((-1850+90*k,60+20*k,-2150+120*k),(0,255,430),41.)
class Gone(Sea):
    ex=1.75;amp=.14;ap=.05
    def build(s):s.setup(extra=[boatmesh()],names='RL FL SN LO')
    def frame(s,t):
        f=1. if t<.45 or .62<t<.70 or .84<t<.90 else 0.;u=max(0,t-.6);M=mtx((0,-250-95*u-16*u*u,-2300),24)@mtx((0,0,0),0,-38-5*u,2.)
        Rt.mats(P(C(np.stack([envm((1.,.66,.30),.5,27,em=5.*f)]))),BASE+MB['hwin100'],1);s.put(s.sh,M);br=.25*np.sin(t*1.3);s.put(s.xt[0],mtx((-6,1.5+br,-62),68,0,1.2*np.sin(t*1.1)));st=np.array([120,420,-2300.]);Yb=yawm(np.radians(68))
        for n,z,x,sd in(('RL',-13,-4.5,1),('FL',1,3.5,2),('SN',15,-3.5,3),('LO',28,2.8,4)):s.act(n,rower(s,n,np.array([-6,1.5+br-3.6,-62])+Yb@np.array([x,0,z]),np.pi-.1+.15*np.sin(sd*2.),t,sd,st),False)
        g=np.random.default_rng(6)
        for i in range(60):a=(t*.35+g.random())%1;s.puf.append(PF((g.uniform(-190,230),8+50*a,-2150+g.uniform(-90,90)),60+90*a,.34*(1-a)*min(1,a*6)*min(1,t),0,(.42,.50,.60),i*1.7,t+i,.42,1.))
        s.night([L_key((1500,1300,-900),(0,200,-2300),900,900,np.array([.45,.66,1.])*2.2),L_key((-70,80,-10),(-6,6,-62),30,30,np.array([.5,.72,1.])*14.),*[q for q in lamps(M,f+.001)]],.07);k=E(t/3.2);s.foc=900.;return cam((-4,24+3*k,20-5*k),(14,92-10*k,-600),47.)
# 19,20 ------------------------------------------------------------ the inquiry
def courtroom():
    m=Mesh();wd=M_('pnc',(.20,.095,.042),.52,20,.9,(.10,.045,.02),.6);wl=M_('cwl',(.30,.33,.27),.85,20,.3,(.2,.22,.18),.2);fl=M_('cfl',(.22,.12,.06),.35,20,1.,(.12,.06,.03),.5);ce=M_('cce',(.55,.52,.46),.85,20,.3);gl=M_('cgl',(.95,.97,1.),.5,27,em=2.4);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);gr=M_('lmp',(.02,.16,.07),.15,21);pp=M_('ppr',(.68,.65,.56),.8,20)
    m.quad((-80,0,60),(160,0,0),(0,0,-140),fl);m.quad((-80,0,-60),(160,0,0),(0,60,0),wl);m.quad((-80,0,60),(0,0,-120),(0,60,0),wl);m.quad((80,0,-60),(0,0,120),(0,60,0),wl);m.quad((-80,60,-60),(160,0,0),(0,0,140),ce);m.quad((80,0,60),(-160,0,0),(0,60,0),wl);m.quad((80,0,59.6),(-160,0,0),(0,17,0),wd)
    for x in range(-75,80,15):m.box((x,8,-59.4),(13.4,15,1.),wd,.25);m.box((x,8,-58.8),(10.,11,.6),wd,.2)
    m.box((0,16.4,-59),(160,1.2,2),wd,.2)
    for x in(-45,0,45):
        m.box((x,36,-59.6),(20,30,.6),gl);[m.box((x+q,36,-59),(1.,31,1.),wd,.1) for q in(-10.3,-3.4,3.4,10.3)];[m.box((x,y,-59),(21.5,1.,1.),wd,.1) for y in(20.6,31,41,51.4)]
    m.box((6,7.6,-9),(44,1.1,13),wd,.25);m.box((6,3.6,-9),(40,7.,10),wd,.2);m.box((-17,5.5,16),(11,11,1.2),wd,.2);m.box((-17,11.3,16),(12.5,.9,2.2),wd,.2)
    for x,r in((-2,8),(4,-12),(15,5),(21,20)):m.box((x,8.3,-8),(3.,.12,4.2),pp,0,r);m.box((x+.2,8.45,-7.7),(2.9,.1,4.1),pp,0,r+7)
    m.cyl((10,8.1,-12),(10,8.5,-12),1.3,br,20);m.cyl((10,8.4,-12),(10,13,-12),.16,br,10);m.extrude([(-1.1,12.6),(-1.,13.5),(0,14.),(1.,13.5),(1.1,12.6)],7.2,12.8,gr) if False else m.lathe((10,13,-12),[(2.5,-.5),(1.6,.7),(.5,1.2),(.3,1.3)],gr,28)
    for x in(-24,-10,18,32):
        m.box((x,4.6,30),(6,.7,6),wd,.15);[m.cyl((x+a*2.5,0,30+b*2.5),(x+a*2.5,11 if b>0 else 4.5,30+b*2.5),.28,wd,8) for a in(-1,1) for b in(-1,1)];m.box((x,9.5,32.6),(5.4,2.6,.5),wd,.1)
    return m
class Court(Sea):
    ap=.08;ex=1.55;tint=(1.03,1.,.94);sat=.95;bloom=.55;vig=.45;names='FS SN LO RL'
    def build(s):s.setup(False,extra=[courtroom()],names=s.names);s.obj.remove(s.sea)
    def room(s,L=()):
        setlights([L_rect((x,36,-58),(x*.5,4,10),20,30,np.array([.86,.94,1.])*4.6) for x in(-45,0,45)]+[L_sph((10,12.3,-12),.8,LK*26.),L_rect((0,58,10),(0,0,10.01),70,50,np.array([1.,.9,.75])*.9),L_rect((-30,30,48),(0,12,0),26,26,np.array([1.,.90,.76])*2.2)]+list(L),(0,1,0),(0,0,0),.01);s.glob=dict(fog=.0012,fogc=(.22,.21,.18),far=900.,env=.0,amb=(.035,.034,.030));s.am=(0,.4,-1,.5,.52,.55,.1,.1,.09);s.pl=(0,0,0,0,0,0,1)
        g=np.random.default_rng(5)
        for i in range(60):x,y,z=g.uniform(-30,30),g.uniform(4,40),g.uniform(-40,20);s.stk.append([x,y,z,x+.02,y+.02,z,.05,.5,.48,.4,.10])
    def cast_(s,t,ask,ans):
        f=A_('FS');fp=np.array([-17.,0,20.2]);p=stand(f,fp,np.pi-.55,t,2);sn=np.array([8.,0,-16.5]);hs=sn+[0,16.4,0];p.look=hs;p.lookw=.75
        for d,g in(('L',-1),('R',1)):hand(f,p,d,np.array([-17+g*2.2,12.55,17.6]),nz(np.array([-g*.15,-.25,-1.])),np.array([0,-1.,0]),np.array([g*.8,-.7,.5]),None);p.curl[d]=2.0
        q=stand(A_('SN'),sn,-.62,t,4);q.spine[0]+=10;q.look=fp+[0,16.3,0]
        for d,g in(('L',1),('R',-1)):hand(A_('SN'),q,d,sn+yawm(-.62)@np.array([g*2.3,0,0])+np.array([0,8.75,5.2]),nz(np.array([-g*.1,-.35,1.])),np.array([0,-1.,0]),np.array([g*.9,-.4,-.4]),None);q.curl[d]=.7
        q.ex=mixex((TENSE,1.),(SPK(t,1.2),ask));p.ex=mixex((WORRY,.8),(TENSE,.3),(SPK(t,1.),ans));s.act('FS',p);s.act('SN',q);r=stand(A_('LO'),np.array([27.,0,-19.]),-.95,t,6);r.look=fp+[0,16,0];s.act('LO',r);return p,q
class Inq(Court):
    def frame(s,t):
        u=t-1.4;s.cast_(t,E(u/.15)*(1-E((t-4.7)/.2)),0);z=stand(A_('RL'),np.array([34,0,8.]),-2.1,t,7);z.look=(-17,16,20);s.act('RL',z);s.room();k=E(t/5.);s.foc=38.;return cam((-37+5*k,20.2-1.*k,36-5*k),(-1,14.8,-8),38.)
class Answer(Court):
    ap=.09;names='FS SN LO'
    def frame(s,t):
        s.cast_(t,0,E((t-1.15)/.12)*(1-E((t-2.3)/.2)));h=s.I['FS'].headpt();k=E(t/3.1);Y=yawm(np.pi-.55);e=h+Y@np.array([-2.6+.8*k,-.1,11.4-2.6*k]);s.room([L_rect(h+Y@np.array([-8,5,7]),h,6,6,np.array([1.,.93,.82])*1.2)]);s.foc=float(np.linalg.norm(h-e))-.8;return cam(e,s.sm(h)+np.array([0,-.55,0]),29.)
# 21 ---------------------------------------------------------------- the key survived
class Lot(Sea):
    ap=.10;ex=1.15;bloom=.5;vig=.5
    def build(s):
        m=Mesh();vl=M_('vel',(.010,.018,.060),.9,25,5.,(.02,.03,.10),.5,bump=.01);br=M_('bell',(.66,.44,.15),.20,21,2.,(.32,.20,.07),.5,metal=.8);dk=M_('stg',(.012,.012,.014),.35,21);m.box((0,-.5,0),(4.6,.6,3.4),vl,.18);m.box((0,-1.1,0),(5.2,.7,4.0),dk,.06);m.box((0,-.82,0),(5.3,.06,4.1),br,.02);m.quad((-60,-1.45,40),(120,0,0),(0,0,-100),dk)
        with m.push((.40,.14,-.98),ry=-6,rx=-16,sc=.86):m.box((0,0,0),(1.14,.80,.03),M_('crd',(.6,.58,.52),.7,21));m.quad((-.55,-.38,.02),(1.1,0,0),(0,.76,0),TXM('lot',.7),(2048/AT,160/AT,3072/AT,868/AT))
        s.setup(False,extra=[m,keymesh()]);s.obj.remove(s.sea)
    def frame(s,t):
        s.put(s.xt[1],mtx((-.10,-.085,-.42),0)@mtx((0,0,0),6,-90,0)@mtx((0,0,0),0,0,-16));dim=1-.92*E((t-6.05)/.6);k=E(t/6.8);a=np.radians(-34+40*k);d=5.2-1.15*k;e=np.array([np.sin(a)*d*.62,2.9-.7*k,np.cos(a)*d*.86]);c=np.array([-.12,-.14,.06]);g=np.random.default_rng(2)
        setlights([L_rect((-2.6,5.2,1.2),(0,0,0),1.1,1.1,np.array([1.,.88,.68])*95.*dim),L_rect((3.6,2.2,-2.6),(0,0,0),.8,2.,np.array([.45,.66,1.])*40.*dim),L_rect((.5,3.4,4.5),(0,0,0),2.,.7,np.array([1.,.9,.75])*16.*dim)],(0,1,0),(0,0,0),.01);s.glob=dict(fog=.0,fogc=(0,0,0),far=200.,env=.25,amb=(.006,.007,.010));fl=sum(np.exp(-max(0,t-q)*14)*(t>=q) for q in(4.45,4.75,5.5));s.flash=.16*fl
        for i in range(40):x,y,z=g.uniform(-2.5,2.5),(g.random()*3+t*.05)%3,g.uniform(-2,2);s.stk.append([x,y,z,x+.004,y+.004,z,.007,.6,.55,.45,.25*dim])
        s.foc=float(np.linalg.norm(c-e));return cam(e,c+np.array([.1,.12,-.1]),34.)
C_=[Key0,Dock,Blair,Leave,Pocket,Ask,Calm,Ice,Race,Clock,Fleet,Bell,Ahead,HeadOn,Turn,Slide,Tear,Sink,Gone,Inq,Answer,Lot]
SHOTS=[(CUT[i],CUT[i+1],C_[i]) for i in range(22)]
