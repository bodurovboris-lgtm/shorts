CUT=[0,2.30,4.10,9.30,12.85,15.13,19.08,20.42,23.0,26.33,28.62,33.65,35.70,37.15,39.06,41.12,45.95,50.18,53.82,56.87,60.0]
_st={}
def stat(k,f):
    if k not in _st:_st[k]=f()
    return _st[k]
AT_,AA_,AS_=-.56,-.245,.62      # desk angles of the three operators
def yaw_out(a):return np.pi-a
def sit(ac,a,r=28.9,lean=9.,t=0,s=0):
    p=Pose(arc(a,r),yaw_out(a));p.drop=ac.legh-5.75;p.spine=np.array([lean,0,0.]);p.pel=np.array([4,0,0.]);feet(ac,p,1.15,-1.1,4.1,3.5,8,-4);life(p,t,s,.7);return p
def stand(ac,pos,yaw,t=0,s=0,l=.95,r=-.95,zl=.35,zr=-.25):
    p=Pose(pos,yaw);p.drop=.06;feet(ac,p,l,r,zl,zr,6,-6);life(p,t,s);p.hipoff[0]+=.12;return p
def dpt(a,v,up_=0.):c,n,r=console_pt(a,v);return c+n*up_
def dn(a):c,n,rad=console_pt(a,.3);return nz(rad*7.4+np.array([0,2.,0])),n,rad   # up-slope direction, normal, outward
def _sm(s,h):
    s._h=np.array(h,float) if getattr(s,'_h',None) is None else s._h+(np.asarray(h)-s._h)*.10;return s._h.copy()
Shot.sm=_sm
class Room(Shot):
    glob=dict(amb=(.34,.34,.32),fog=.0006,fogc=(.10,.105,.10),far=900.);ex=.80;names='';alarm=False;ap=.0;vig=.42;tint=(1.,1.,.965)
    def build(s):
        setsky(skygrad((.02,.02,.02),(.02,.02,.02),(.02,.02,.02)));m=control_room(s.alarm);b,k=az5_mesh();s.M5=az5(None,-.475,.34)
        upmats();s.obj=[m.up()];o=b.up();Rt.xform(o,P(xfm(s.M5)),P(xfm(s.M5)));s.obj.append(o);s.cap5=k.up();s.obj.append(s.cap5);s.c5p=None;s.press=0.
        s.I={n:Inst(A_(n),i*24+24) for i,n in enumerate(s.names.split())};s.cast=list(s.I.values())
    def lights(s,t,k=1.,red=0.):
        L_=[]
        for x in(-54,-27,0,27,54):
            for z in(-14,8,30,52,74):L_.append(L_rect((x,36.9,z),(x,0,z+.01),12.8,3.2,np.array([1.,.965,.875])*22.*k))
        L_+=getattr(s,'keyl',[])+[L_rect((0,24,20),(0,40,20.01),150,120,np.array([1.,.97,.9])*.30*k)]
        if red>0:
            for x,z in((-46,-24),(40,-26),(0,-34)):L_.append(L_sph((x,31,z),1.6,np.array([1.,.06,.02])*900*red))
        setlights(L_)
    def cap(s,pr):
        M=s.M5.copy();M=M@mtx((0,.37-.17*pr,.25));p=s.c5p if s.c5p is not None else M;Rt.xform(s.cap5,P(xfm(M)),P(xfm(p)));s.c5p=M
    def top5(s,pr=0):return (s.M5@np.array([0,.37+.462-.17*pr,.25,1]))[:3]
def three(e,h,side=1,kp=17.,fp=2.6,rp=16.,up_=6.,kc=(1.,.945,.85),rc=(.80,.90,1.)):
    e=np.asarray(e,float);h=np.asarray(h,float);d=nz((h-e)*[1,0,1]);r=np.cross(d,[0,1,0])*side;return [L_rect(h-d*9+r*9+[0,up_,0],h,5.,5.,np.array(kc)*kp),L_rect(h-d*12-r*9+[0,2.5,0],h,8.,8.,np.array([.92,.96,1.])*fp),L_rect(h+d*9-r*8+[0,7.,0],h,4.,6.,np.array(rc)*rp)]
class Btn(Room):   # 0 the button
    names='TO';alarm=True;ap=.11;spp=3
    def frame(s,t):
        s.fov=20.;up5,n5,rad=dn(-.475);pr=key(t,[(.66,0),(.82,1),(1.85,1),(2.2,.9)]);al=.5+.5*np.sin(t*9.5);s.lights(t,.42,(.35+.65*al) if t>.78 else .25*al);s.cap(pr);ac=A_('TO');p=sit(ac,AT_,29.2,15.,t,2);d=key(t,[(0,1.9),(.12,1.7),(.60,.30),(.66,0),(2.2,0)]);tip=s.top5(pr)+n5*(d*.92+.17)-up5*(d*.35+.10)+np.array([.02*np.sin(t*31),0,.02*np.cos(t*27)])*(t<1.)
        di=nz(up5*.62-n5*.72+np.cross(n5,up5)*-.10);hand(ac,p,'R',tip,di,nz(-n5*.72-up5*.62),(-1.1,-.55,-.1));p.point['R']=1;p.curl['R']=.9;p.look=s.top5();p.curl['L']=1.2;hand(ac,p,'L',dpt(-.70,.02,.15),up5,-n5,part='finger3-3');s.I['TO'].set(p)
        c=s.top5();sd=np.cross(n5,up5);k=E5(t/2.3);e=c+n5*(5.4-1.2*k)-up5*(4.6-.8*k)-sd*(6.0-1.3*k);s.foc=np.linalg.norm(e-c);return cam(e,c+n5*(.55-.35*k)+up5*(.30-.2*k)-sd*.30,24-2.5*k)
class Wide(Room):  # 2 the night shift
    names='TO AK DY ST';ap=.05
    def frame(s,t):
        s.fov=52.;s.lights(t,.9);s.cap(0);I=s.I
        ac=A_('TO');p=sit(ac,AT_,29,11,t,1);u_,n_,_=dn(AT_);hand(ac,p,'R',dpt(-.50+.02*np.sin(t*.9),.25+.14*E(np.sin(t*1.5)*.5+.5),.22),u_,-n_,part='finger3-3');hand(ac,p,'L',dpt(-.66,.10,.2),u_,-n_,part='finger3-3');p.look=dpt(-.52,.5) if t<2.2 else arc(-.62,78,15);p.lookw=.6+.1*E(t-2.2);I['TO'].set(p)
        ac=A_('AK');k=E5((t-.3)/1.4);p=stand(ac,arc(AA_,29.3),yaw_out(AA_)+.10,t,3);p.spine[0]+=13;u_,n_,_=dn(AA_);hand(ac,p,'L',dpt(AA_-.085,.16,.2),u_,-n_,part='finger3-3');hand(ac,p,'R',dpt(AA_+.05+.02*k,.18+.15*k,.2+.3*np.sin(np.pi*k)),u_,-n_,part='finger3-3');p.look=mix_(dpt(AA_,.5),arc(AT_,29)+[0,11.5,0],E((t-2.6)/.7)*(1-E((t-4.3)/.6)));p.lookw=.7;I['AK'].set(p)
        ac=A_('DY');x0,z0,ya=21.5,47.5,-np.pi+.60;path=lambda q:(np.array([x0+np.sin(ya)*q,z0+np.cos(ya)*q]),ya);v=5.4;tw=4.0;p=walk(ac,min(t,tw),path,v,6.4,0.,seed=2);b=E5((t-tw+.5)/.7)
        q=stand(ac,np.array([x0+np.sin(ya)*v*tw,0,z0+np.cos(ya)*v*tw]),ya,t,5)
        if t>tw-.0:p=q
        p.look=arc(-.5,31)+[0,8,0];p.lookw=.7;I['DY'].set(p)
        ac=A_('ST');p=sit(ac,AS_,29,7,t,7);u_,n_,_=dn(AS_);hand(ac,p,'R',dpt(AS_+.07,.2+.1*np.sin(t),.2),u_,-n_,part='finger3-3');hand(ac,p,'L',dpt(AS_-.07,.1,.2),u_,-n_,part='finger3-3');p.look=dpt(AS_+.05,.6);I['ST'].set(p)
        k=E(t/5.2)*.6+.4*t/5.2;e=mix_([25,19.5,66],[17,16.5,54],k);tg=mix_([-7,13.5,0],[-9.5,12.3,0],k);s.foc=mix_(38.,32.,k);return cam(e,tg,s.fov)
class Dyat(Room):  # 3 Dyatlov
    names='DY AK TO';ap=.13
    def frame(s,t):
        s.fov=25.;s.cap(0);I=s.I;ac=A_('DY');pos=np.array([-4.5,0,24.]);yw=np.pi+.16;p=stand(ac,pos,yw,t,5);Y=yawm(yw);g=E5((t-1.75)/.55)*(1-E5((t-3.0)/.6));r0=pos+Y@np.array([-2.3,8.9,1.1]);r1=pos+Y@np.array([-1.9,12.1,4.6]);rp=mix_(r0,r1,g)+Y@np.array([0,.25*np.sin(t*9)*g,0]);hand(ac,p,'R',rp,Y@nz(mix_([.1,-1,.2],[.05,.25,1.],g)),Y@nz(mix_([1,0,0],[.3,-1,.1],g)),None,None);p.point['R']=g;p.curl['R']=1.1;p.arm['L']=(22,0,22)
        tk=arc(AT_,29)+np.array([0,10,0]);tc=arc(AA_,30)+np.array([0,14,0]);p.look=key(t,[(0,tk),(1.1,tk),(1.7,tc),(3.6,tc)]);p.lookw=.62;p.neck[0]-=2;p.ex=mixex((TENSE,1.15),(SPK(t,1.),E((t-1.7)/.2)*(1-E((t-3.0)/.3))));p.gaze=None;I['DY'].set(p,True)
        ac=A_('AK');p=stand(ac,arc(AA_,29.3),yaw_out(AA_)+.1,t,3);p.spine[0]+=12;u_,n_,_=dn(AA_);hand(ac,p,'L',dpt(AA_-.085,.16,.2),u_,-n_,part='finger3-3');hand(ac,p,'R',dpt(AA_+.06,.2,.2),u_,-n_,part='finger3-3');p.look=dpt(AA_,.6);I['AK'].set(p)
        ac=A_('TO');p=sit(ac,AT_,29,11,t,1);u_,n_,_=dn(AT_);hand(ac,p,'R',dpt(-.50,.3,.2),u_,-n_,part='finger3-3');hand(ac,p,'L',dpt(-.66,.1,.2),u_,-n_,part='finger3-3');p.look=dpt(-.52,.5);I['TO'].set(p)
        h=I['DY'].headpt();k=E(t/3.6);e=pos+np.array([4.6-1.9*k,16.5-.2*k,-13.6+1.6*k]);s.keyl=three(e,h,1);s.lights(t,.5);s.foc=np.linalg.norm(h-e)-.8;return cam(e,s.sm(h)*[.6,0,.6]+np.array([(pos[0]-.1)*.4,15.85,pos[2]*.4]),s.fov+1)
class Akim(Room):  # 4 Akimov
    names='AK DY';ap=.14
    def frame(s,t):
        s.fov=24.;s.cap(0);I=s.I;ac=A_('AK');yw=yaw_out(AA_)+.05;pos=arc(AA_,29.4);p=stand(ac,pos,yw,t,3);p.spine[0]+=11;u_,n_,rad=dn(AA_);k=E5((t-.25)/.8);g=E5((t-1.25)/.5);hand(ac,p,'L',dpt(AA_-.085,.14,.2),u_,-n_,part='finger3-3');hand(ac,p,'R',mix_(dpt(AA_+.07,.2,.2),dpt(AA_+.03,.42,.25),k)+np.array([0,.6*np.sin(np.pi*k),0]),u_,-n_,part='finger2-3');p.point['R']=.8*k;p.look=key(t,[(0,dpt(AA_-.03,.5)),(1.15,dpt(AA_-.03,.5)),(1.6,arc(-.42,78,17)),(3,arc(-.42,78,17))]);p.lookw=.72;p.ex=mixex((TENSE,.9),(WORRY,.25*g));I['AK'].set(p,True)
        ac=A_('DY');q=stand(ac,np.array([-7.5,0,27.]),np.pi+.1,t,5);q.look=I['AK'].headpt();I['DY'].set(q)
        h=I['AK'].headpt();e=arc(-.06-.05*E(t/2.3),43.6,13.6);s.keyl=three(e,h,-1);s.lights(t,.5);s.foc=np.linalg.norm(h-e)-.7;return cam(e,s.sm(h)+np.array([.15,.02,0]),s.fov+1.6)
class Topt(Room):  # 5 Toptunov
    names='TO AK';ap=.12
    def frame(s,t):
        s.fov=26.;s.cap(0);I=s.I;ac=A_('TO');p=sit(ac,AT_,28.9,10,t,1);u_,n_,rad=dn(AT_);ks=[(0,(-.50,.30)),(.7,(-.50,.30)),(1.1,(-.455,.5)),(1.9,(-.455,.5)),(2.35,(-.53,.18)),(4,(-.53,.18))];v=key(t,ks);lift=sum(np.sin(np.pi*np.clip((t-a)/.42,0,1)) for a in(.7,1.92));tap=.10*np.sin(np.pi*np.clip((t-1.35)/.3,0,1));hand(ac,p,'R',dpt(v[0],v[1],.2+.45*lift-tap),u_,-n_,part='finger2-3');p.point['R']=.55;hand(ac,p,'L',dpt(-.66,.12,.2),u_,-n_,part='finger3-3')
        a0=dpt(-.47,.45);a1=arc(-.60,78,16);p.look=key(t,[(0,a0),(1.55,a0),(2.0,a1),(3.2,a1),(3.6,dpt(-.5,.3)),(4,dpt(-.5,.3))]);p.lookw=.7;w=E((t-1.7)/.6);p.ex=mixex((TENSE,.45),(WORRY,.75*w),({'mouth-open':.10},w));I['TO'].set(p,True)
        ac=A_('AK');q=stand(ac,arc(AA_,28.4),yaw_out(AA_)+.35,t,3);q.spine[0]+=9;q.look=dpt(-.5,.5);hand(ac,q,'L',dpt(AA_-.07,.08,.2),u_,-n_,part='finger3-3');hand(ac,q,'R',dpt(AA_+.05,.08,.2),u_,-n_,part='finger3-3');I['AK'].set(q)
        h=I['TO'].headpt();k=E(t/4);e=mix_(arc(-.80,46.0,14.6),arc(-.74,43.8,13.8),k);s.keyl=three(e,h,-1);s.lights(t,.5);s.foc=np.linalg.norm(h-e)-.7;return cam(e,s.sm(h)+np.array([.35,-.55,0]),s.fov-1)

# ------------------------------------------------ gauge
class Power(Room):  # 6 power collapses
    names='';ap=.05;spp=3
    def build(s):
        super().build();m=Mesh();dk=M_('dk',(.07,.075,.07),.45);ch=M_('chrome',(.6,.6,.6),.18,21,metal=.95);tm=M_('meter',(1,1,1),.35,28,340.,(9,0,0),.8,em=0);m.quad((-1.5,-1.5,.10),(3,0,0),(0,3,0),tm,UV(2048,2048,1024,1024));m.box((0,0,-.3),(3.5,3.5,.7),dk,.12)
        for q in(-1,1):m.box((q*1.62,0,.2),(.26,3.5,.45),dk,.08);m.box((0,q*1.62,.2),(3.5,.26,.45),dk,.08);[m.lathe((q*1.62,p*1.62,.42),[(.07,0),(.07,.02),(.0,.05)],ch,14,'z') for p in(-1,1)]
        n=Mesh();rd=M_('ndl',(.55,.02,.012),.3,20);n.add([[-.035,-.25,0],[.035,-.25,0],[.012,1.28,0],[-.012,1.28,0],[-.035,-.25,.03],[.035,-.25,.03],[.012,1.28,.03],[-.012,1.28,.03]],[(4,5,6),(4,6,7),(0,2,1),(0,3,2),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(3,0,4),(3,4,7)],rd);n.lathe((0,0,.0),[(.16,0),(.16,.06),(.10,.09),(0,.09)],M_('blk',(.03,.03,.032),.4),30,'z');s.M0=mtx(arc(-.56,77.,15.5),np.degrees(.56));upmats();o=m.up();Rt.xform(o,P(xfm(s.M0)),P(xfm(s.M0)));s.nd=n.up();s.obj+=[o,s.nd];s.np=None
    def frame(s,t):
        s.fov=24.;s.lights(t,.9);s.cap(0);v=key(t,[(0,.5),(.18,.5),(1.05,.012),(2,.012)],lambda u:np.clip(u,0,1)**1.7)+.008*np.sin(t*47)*(t>.2);a=200-v*220;M=s.M0@mtx((0,-.375,.16),0,0,a-90);Rt.xform(s.nd,P(xfm(M)),P(xfm(s.np if s.np is not None else M)));s.np=M
        f=lambda x,y,z:(s.M0@np.array([x,y,z,1.]))[:3];k=E(t/1.4);e=f(1.7-.5*k,-.6+.3*k,12.-2.1*k);s.foc=np.linalg.norm(e-f(0,0,.1));return cam(e,f(.0,-.05,0),s.fov)
class Unst(Room):  # 7 they drag it back up
    names='TO AK DY';ap=.09
    def frame(s,t):
        s.fov=40.;fl=.86+.14*np.sign(np.sin(t*23))*(np.sin(t*5.1)>.55);s.lights(t,.62*fl,.10*(.5+.5*np.sin(t*6.5))*E((t-1.2)/.4));s.cap(0);I=s.I
        ac=A_('TO');p=sit(ac,AT_,29,14,t,1);u_,n_,_=dn(AT_);v=key(t,[(0,(-.535,.14)),(.5,(-.528,.34)),(1.0,(-.545,.18)),(1.5,(-.53,.36)),(2.6,(-.53,.36))]);hand(ac,p,'R',dpt(v[0],v[1],.22+.12*abs(np.sin(t*6.2))),u_,-n_,part='finger2-3');p.point['R']=.5;w=key(t,[(0,(-.60,.10)),(.8,(-.58,.28)),(1.6,(-.61,.12)),(2.6,(-.585,.28))]);hand(ac,p,'L',dpt(w[0],w[1],.22),u_,-n_,part='finger3-3');p.look=mix_(dpt(-.5,.5),arc(-.5,78,16),E((t-1.3)/.4));p.ex=mixex((WORRY,.9),(TENSE,.4),({'mouth-depression':.55},1));I['TO'].set(p,True)
        ac=A_('AK');p=stand(ac,arc(AA_-.05,29.2),yaw_out(AA_)+.25,t,3);p.spine[0]+=17;u_,n_,_=dn(AA_);hand(ac,p,'L',dpt(AA_-.11,.10,.2),u_,-n_,part='finger3-3');hand(ac,p,'R',dpt(AA_+.05,.35+.1*np.sin(t*3),.2),u_,-n_,part='finger3-3');p.look=mix_(dpt(-.4,.5),arc(-.3,78,15),E((t-.9)/.45));p.ex=mixex((TENSE,1.1),(WORRY,.55),({'mouth-depression':.5,'mouth-open':.05},1));I['AK'].set(p,True)
        ac=A_('DY');p=stand(ac,np.array([-8.2,0,21.5]),np.pi+.35,t,5);p.spine[0]+=5;p.look=arc(-.5,40)+[0,8,0];p.ex=TENSE;I['DY'].set(p)
        k=E(t/2.6);e=mix_(arc(-.20,50.,17.6),arc(-.27,47.5,16.2),k);h=(I['TO'].headpt()+I['AK'].headpt())/2;s.keyl=three(e,h,-1,19,2.6,16);s.lights(t,.55*fl,.10*(.5+.5*np.sin(t*6.5))*E((t-1.2)/.4));s.foc=np.linalg.norm(I['TO'].headpt()-e);return cam(e,s.sm(h)+np.array([.85,-1.2,0]),s.fov+8.5)
class Order(Room):  # 8 Akimov gives the order
    names='AK TO';ap=.12;alarm=True
    def frame(s,t):
        s.fov=30.;al=.5+.5*np.sin(t*7.5);I=s.I;s.cap(0);ac=A_('AK');yw=yaw_out(AA_)+.15;yw=key(t,[(0,yw),(.95,yw),(1.5,yw+.42),(4,yw+.42)]);p=stand(ac,arc(AA_,29.0),float(yw),t,3);p.spine[0]+=key(t,[(0,13),(.9,13),(1.5,7),(4,8)]);u_,n_,_=dn(AA_);lp=dpt(AA_-.085,.10,.2);hand(ac,p,'L',lp,u_,-n_,part='finger3-3');g=E5((t-1.25)/.5)*(1-E5((t-2.75)/.4));Y=yawm(float(yw));r0=dpt(AA_+.06,.10,.2);r1=p.pos+Y@np.array([.55,11.6,4.9]);hand(ac,p,'R',mix_(r0,r1,g)+[0,.6*np.sin(np.pi*g),0],mix_(u_,nz(arc(AT_,31)+[0,8.4,0]-r1),g),mix_(-n_,[.2,-1,.2],g),part='finger2-3');p.point['R']=g
        tk=arc(-.3,78,17);to=arc(AT_,29)+np.array([0,10.6,0]);p.look=key(t,[(0,tk),(.85,tk),(1.25,to),(4,to)]);p.lookw=.68;p.ex=mixex((TENSE,1.1),(SHOCK,.25),(SPK(t,1.3),E((t-1.35)/.15)*(1-E((t-2.9)/.2))));I['AK'].set(p,True)
        ac=A_('TO');p=sit(ac,AT_,29,10,t,1);hand(ac,p,'R',dpt(-.53,.22,.2),u_,-n_,part='finger3-3');hand(ac,p,'L',dpt(-.66,.12,.2),u_,-n_,part='finger3-3');p.look=mix_(dpt(-.5,.5),I['AK'].headpt(),E((t-2.0)/.4));p.ex=WORRY;I['TO'].set(p)
        h=I['AK'].headpt();k=E(t/3.4);e=mix_(arc(-.43,49,15.2),arc(-.40,46.5,14.8),k);s.keyl=three(e,h,1,21,5.,16,up_=2.5);s.lights(t,.36,.07+.12*al);s.foc=np.linalg.norm(h-e)-.7;return cam(e,s.sm(h)+np.array([.35,-1.25,.3]),s.fov+5)
class Hit_(Room):  # 9 Toptunov hits AZ-5
    names='TO AK';ap=.10;alarm=True
    def frame(s,t):
        s.fov=33.;al=.5+.5*np.sin(t*9.5);I=s.I;pr=key(t,[(.92,0),(1.02,1),(1.7,1),(2.3,1)]);s.cap(pr);ac=A_('TO');up5,n5,rad=dn(-.475);p=sit(ac,AT_,29.1,key(t,[(0,9),(.9,16),(2.5,14)]),t,2);tp=s.top5(pr);r0=dpt(-.53,.2,.2);r1=tp+n5*1.0-up5*.35;tip=key(t,[(0,r0),(.1,r0),(.55,r1),(.92,tp),(3,tp)],E);di=nz(up5*.62-n5*.72+np.cross(n5,up5)*-.10);b=E((t-.25)/.55);hand(ac,p,'R',tip,mix_(up5,di,b),mix_(-n5,nz(-n5*.72-up5*.62),b),(-.6,-1.,-.3));p.point['R']=b;hand(ac,p,'L',dpt(-.68,.06,.2),up5,-n5,part='finger3-3');tw=arc(-.35,78,18);p.look=key(t,[(0,s.top5()),(1.15,s.top5()),(1.55,tw),(3,tw)]);p.ex=mixex((TENSE,.9*(1-E((t-1.3)/.3))),(SHOCK,E((t-1.3)/.35)));I['TO'].set(p,True)
        ac=A_('AK');q=stand(ac,arc(AA_,28.6),yaw_out(AA_)+.5,t,3);q.spine[0]+=9;q.look=mix_(s.top5(),tw,E((t-1.25)/.4));q.ex=mixex((TENSE,.6),(SHOCK,.5*E((t-1.3)/.35)));hand(ac,q,'L',dpt(AA_-.07,.06,.2),up5,-n5,part='finger3-3');I['AK'].set(q,True)
        h=I['TO'].headpt();k=E(t/2.4);e=mix_(arc(-.70,49.5,16.6),arc(-.66,46.,15.4),k);s.keyl=three(e,h,-1,15,2.2,14);s.lights(t,.34,(.30+.38*al) if t>1.0 else .14*al);s.foc=np.linalg.norm(h-e);return cam(e,s.sm(h)+np.array([2.7,-1.9,0]),s.fov+2)
# ------------------------------------------------ outside, night
def nsky(glow=(0,0,0),gd=(0,0,-1),seed=3,top=(.006,.010,.022),hor=(.022,.028,.045),W_=4096):
    g=np.random.default_rng(seed);H_=W_//2;s=skygrad(top,hor,(.004,.004,.005),W_).copy();st=np.zeros((H_,W_),f32);n=5200;st[(g.random(n)*H_*.46).astype(int),g.integers(0,W_,n)]=g.random(n)**5*.9;s+=cv2.GaussianBlur(st,(0,0),.42)[...,None]*np.float32([1,.95,.9]);c=sum(cv2.resize(g.normal(0,1,(6*2**k,12*2**k)).astype(f32),(W_,H_),interpolation=cv2.INTER_CUBIC)*.55**k for k in range(6));q_=W_//8;w_=np.linspace(0,1,q_,dtype=f32)**2;c[:,-q_:]=c[:,-q_:]*(1-w_)+c[:,:q_][:,::-1]*w_;c=np.clip((c-.25)*.5,0,1)*np.clip(np.linspace(0,2.,H_),.15,1)[:,None];s=s*(1-.8*c[...,None])+c[...,None]*np.float32([.020,.022,.030]);y,x=np.mgrid[0:H_,0:W_];th=y/H_*np.pi;ph=(x/W_-.5)*2*np.pi;D=np.stack([np.sin(th)*np.sin(ph),np.cos(th),-np.sin(th)*np.cos(ph)],-1);a=np.clip(D@nz(np.array(gd,float)),0,1)
    if max(glow)>0:s+=(a**14)[...,None]*np.float32(glow)*(.5+1.1*c[...,None])
    s[H_//2+6:]=np.float32([.006,.006,.008]);return s.astype(f32)
def PF(p,r,dens=1.,temp=0.,col=(.3,.3,.3),seed=0.,t=0.,ero=.35,lit=1.,sx=1.,sy=1.):return [*p,r,dens,temp,*col,seed,t,ero,lit,sx,sy,0]
R4=np.array([420.,640.,-150.])
def blast(s,t,sc=1.,n=150,hold=1.):
    """fireball with rising column, falling embers; t seconds after ignition"""
    if t<0:return
    g=np.random.default_rng(12)
    for i in range(n):
        b=g.uniform(0,.55)**1.3*1.6;u=t-b*.5;d=nz(np.array([g.normal(0,.42),1.+g.uniform(0,.6),g.normal(0,.42)]));v=g.uniform(260,900);sd=g.uniform(0,90);r0=g.uniform(50,120);gr=g.uniform(50,150)
        if u<=0:continue
        q=R4*[1,1,1]+[g.normal(0,70),-60,g.normal(0,60)]+d*v*(1-np.exp(-1.7*u))/1.7*sc+np.array([0,30*u,0]);r=(r0+gr*(1-np.exp(-2.2*u))*1.3+30*u)*sc;T_=2.35*np.exp(-u*1.55)*hold*g.uniform(.45,1.15);s.puf.append(PF(q,r,1.5*np.exp(-u*.15),max(0,T_-.10),(.075,.068,.062),sd,u*1.4,.30+.10*u))
def embers(s,t,n=420,dt=1/FPS,o=R4,sp=1.,seed=5,size=2.2):
    g=np.random.default_rng(seed);v=np.c_[g.normal(0,230,n),g.uniform(250,1050,n),g.normal(0,230,n)]*sp;b=g.uniform(0,.5,n);r=g.uniform(.35,1.,n)*size;ht=g.uniform(.6,2.4,n);k=.55;gr=420.
    def pos(u):u=np.maximum(u,0)[:,None];w=(1-np.exp(-k*u))/k;return o+v*w-np.array([0,gr,0])*(u-w)/k
    u=t-b;p=pos(u);q=pos(u-dt);ok=(u>0)&(p[:,1]>4);c=np.exp(-np.maximum(u,0)/ht)
    for i in np.where(ok)[0]:
        if g.random()<.0:continue
        if i%3==0:s.stk.append([*p[i],*q[i],r[i]*2.4,.02+.5*c[i],.018+.16*c[i],.016+.03*c[i],1.])
        else:s.stk.append([*p[i],*q[i],r[i],11*c[i],4.2*c[i]**1.3,1.1*c[i]**1.8,0.])
class Night(Shot):
    ex=1.15;tint=(1.,.985,.96);sat=1.1
    def floods(s,k=1.):return [L_sph((x,96,925),5.,np.array([1.,.80,.52])*900*k,(0,-.35,-1),.0,.5) for x in(-700,-300,100,500,900,1300)]
class Expl(Night):  # 1
    bloom=.42;it=5
    def build(s):
        s.cast=[];setsky(nsky());a=plant(False,.34);b=plant(True,.30,False);upmats();s.a=a.up();s.b=b.up();s.obj=[s.a]
    def frame(s,t):
        s.fov=45.;B_=.78;u=t-B_;s.obj=[s.a] if u<.06 else [s.b];fl=0 if u<0 else 7.5*np.exp(-u*2.6)+1.6*np.exp(-u*.5)*(1+.15*np.sin(t*31));L_=s.floods(1.)
        if u>=0:q=R4+[0,120+300*min(1,u),60];L_.append(L_sph(q,60+50*min(1,u),np.array([1.,.42,.12])*17*fl))
        setlights(L_,nz(np.array([-.5,.62,.55])),(.030,.040,.065),.02);s.glob=dict(fog=.00011,fogc=np.array([.012,.016,.026])+np.array([.05,.02,.006])*min(1,fl*.25),amb=(.004,.005,.008),far=30000.,sclamp=3.)
        s.am=(-.5,.62,.55,.05,.06,.09,.012,.014,.02);s.pl=(*(R4+[0,60,0]),*(np.array([1.,.40,.11])*1.3e5*fl*.5),9e4);blast(s,u);embers(s,u);s.flash=.9*np.exp(-u*17) if u>=0 else 0
        k=E(t/1.9);sh=0 if u<.1 else 9*np.exp(-(u-.1)*3.2);e=np.array([-780+130*k,260,1950-230*k])+np.array([n1(t,1,13),n1(t,2,15),0])*sh;return cam(e,np.array([250,660+80*E(u/.8),-150])+np.array([n1(t,3,12),n1(t,4,14),0])*sh*.7,s.fov)
class LidOut(Night):  # 12 the shield in the air
    bloom=.6
    def build(s):
        s.cast=[];setsky(nsky((.16,.05,.012),(0,.25,-1)));b=plant(True,.25,False);l=Mesh();c=M_('lidm',(.34,.33,.31),.55,21,.12,(.12,.10,.09),.8);st=M_('lids',(.40,.39,.37),.35,21,.2,metal=.7);l.lathe((0,0,0),[(0,-15),(84,-15),(86,-13),(86,13),(84,15),(0,15)],c,72)
        for x in np.arange(-76,77,7.6):
            for z in np.arange(-76,77,7.6):
                if x*x+z*z<78**2:l.cyl((x,15,z),(x+rg.normal()*1.2,15+rg.uniform(6,24),z+rg.normal()*1.2),1.9,st,8);l.cyl((x,-15,z),(x+rg.normal()*1.5,-15-rg.uniform(3,20),z+rg.normal()*1.5),1.9,st,8)
        l.torus((0,13,0),86,2.,st,60,8,'y');upmats();s.obj=[b.up()];s.l=l.done().up();s.obj.append(s.l);s.lp=None
    def frame(s,t):
        s.fov=38.;u=t+.45;M=mtx(R4+[30*u,90+330*u-140*u*u,20+95*u],0,-26-46*u,14+40*u);Rt.xform(s.l,P(xfm(M)),P(xfm(s.lp if s.lp is not None else M)));s.lp=M;f=1+.13*np.sin(t*29)+.08*np.sin(t*47);setlights([L_sph(R4+[0,-90,0],70,np.array([1.,.42,.12])*48*f),L_sph(R4+[-40,110,-60],50,np.array([1.,.45,.14])*20*f),L_rect(R4+[-650,500,900],R4+[0,250,0],300,300,np.array([.35,.5,.9])*.5)]+s.floods(.6),nz(np.array([-.5,.62,.55])),(.03,.04,.065),.02)
        s.glob=dict(fog=.00022,fogc=(.055,.024,.012),amb=(.006,.006,.009),far=30000.,sclamp=3.);s.am=(-.5,.6,.5,.05,.06,.09,.012,.013,.02);s.pl=(*(R4+[0,-40,0]),*(np.array([1.,.40,.11])*1.7e5*f),6e4);g=np.random.default_rng(31)
        for i in range(120):
            b=(i/120*2.4);a=(u*1.0+b)%2.4;q=R4+[g.normal(0,75)*(1+.5*a),-70+330*a+20*np.sin(i),g.normal(0,46)*(1+.4*a)-95];s.puf.append(PF(q,60+70*a,1.25,max(0,2.0*np.exp(-a*1.5)-.12),(.085,.075,.068),i*1.7,a*1.3+i,.34+.05*a))
        embers(s,u+.15,520,size=1.7,sp=.9);k=E(t/1.5);e=np.array([120-60*k,520,760-80*k])+np.array([n1(t,1,11),n1(t,2,12),0])*3;return cam(e,np.array([425,800+40*k,-150]),s.fov)
# ------------------------------------------------ reactor hall
class Hall(Shot):  # 11
    ex=1.05;ap=.035;bloom=.6;tint=(1.,.99,.95)
    def build(s):
        s.cast=[];setsky(skygrad((.01,.01,.01),(.01,.01,.01),(.01,.01,.01)));m=Mesh();fl=M_('hfl',(.34,.33,.28),.3,22,12.,(.10,.10,.09),.6);wl=M_('hwl',(.42,.44,.40),.7,22,40.,(.24,.25,.23),.5);st=M_('hst',(.50,.34,.05),.45,21,.2,(.2,.14,.06),.5);gr=M_('hgr',(.28,.31,.32),.45,21,.2,(.14,.13,.12),.5);ste=M_('steel',(.55,.56,.56),.28,21,metal=.9);la=M_('lamp',(1.,.97,.88),.5,27,em=8.)
        R=84.;a=np.linspace(0,2*np.pi,97);n=96
        for r0,r1 in((R,118),(118,175),(175,420)):
            X=np.r_[np.c_[np.sin(a)*r0,0*a,np.cos(a)*r0],np.c_[np.sin(a)*r1,0*a,np.cos(a)*r1]];i=np.arange(n);m.add(X,np.r_[np.c_[i,i+98,i+97],np.c_[i,i+1,i+98]],fl,np.tile([0,1.,0],(len(X),1)))
        m.lathe((0,0,0),[(R+.2,-30),(R+.2,.6),(R+2.5,.6),(R+2.5,0)],ste,96)
        for sg,ax in((-1,0),(1,0),(-1,1),(1,1)):m.box((sg*185,150,0) if ax==0 else (0,150,sg*260),(4,300,520) if ax==0 else (370,300,4),wl)
        for z in range(-240,241,60):[m.box((sg*180,150,z),(9,300,10),gr) for sg in(-1,1)];m.box((0,292,z),(370,8,6),gr)
        m.box((0,300,0),(380,4,530),gr);[m.box((sg*172,232,0),(12,14,520),st) for sg in(-1,1)];[m.box((0,238,z),(350,20,9),st,.6) for z in(-52,-22)];m.box((30,250,-37),(50,16,44),st,1.);m.tube([(30,238,-37),(30,150,-37)],1.1,gr,8);m.box((30,146,-37),(12,10,8),st,1.)
        m.box((-84,118,-150),(44,236,44),gr,1.);m.box((-84,55,-126),(28,90,10),st,1.);m.cyl((-84,0,-150),(-84,118,-150),17,ste,32);[m.torus((-84,y,-150),17.6,1.,st,40,8,'y') for y in(20,50,80,110)]
        for x in(-110,-37,37,110):
            for z in(-210,-110,0,110):m.box((x,284,z),(26,3,9),la)
        for k in range(40):q=k/40*2*np.pi;m.tube([(np.sin(q)*172,0,np.cos(q)*172),(np.sin(q)*172,11,np.cos(q)*172)],.5,st,6)
        m.torus((0,11,0),172,.5,st,120,6,'y');m.torus((0,6,0),172,.35,st,120,6,'y')
        # channel caps, 2.5 dm pitch
        g=np.random.default_rng(2);s.caps=[];cm=[M_('cp0',(.38,.37,.33),.38,21,2.,(.2,.19,.17),.4),M_('cp1',(.42,.07,.045),.38,21,2.,(.2,.05,.04),.4),M_('cp2',(.06,.17,.28),.38,21,2.,(.05,.1,.15),.4),M_('cp3',(.46,.36,.07),.38,21,2.,(.2,.16,.05),.4)];P_=5.1;K=[]
        for i in range(-17,18):
            for j in range(-17,18):
                x,z=i*P_,j*P_
                if x*x+z*z<80**2:K.append((x,z,0 if (i+j*3)%7 else (1 if (i*j)%3==0 else 2 if (i+j)%2 else 3)))
        s.K=np.array(K);c=Mesh();s.cn=[]
        for x,z,k in K:n0=c.n;c.box((x,1.3,z),(4.7,2.6,4.7),cm[int(k)],.3);c.lathe((x,2.6,z),[(1.5,0),(1.5,.45),(1.1,.7),(0,.7)],ste,10);s.cn.append((n0,c.n))
        c.done();X,N,A,F,Mi=c.arr;s.X0=X.copy();s.own=np.concatenate([np.full(b-a_,i) for i,(a_,b) in enumerate(s.cn)]);s.arr=c.arr;l=Mesh();l.cyl((0,-34,0),(0,-.2,0),R-.8,M_('lidm',(.34,.33,.31),.55,21,.12,(.12,.10,.09),.8),90);[l.tube([(x,-34,z),(x*1.02,-34-rg.uniform(12,40),z*1.02)],1.2,ste,6) for x,z in rg.uniform(-70,70,(150,2)) if x*x+z*z<4900]
        hot=Mesh();hot.lathe((0,-62,0),[(0,0),(R,0)],M_('hotc',(1.,.42,.12),.5,27,em=4.5),48);upmats();s.o1=m.up();s.co=c.up();s.lo=l.done().up();s.ho=hot.done().up();s.obj=[s.o1,s.co,s.lo,s.ho];s.pv=None;s.pm=None
    def frame(s,t):
        s.fov=44.;g=np.random.default_rng(7);n=len(s.K);ph=g.uniform(0,6.28,n);fr=g.uniform(8,15,n);L0=.95;u=max(0,t-L0);h=150*u**1.75;sh=E(t/.5)*(1-.0*u);d=np.hypot(s.K[:,0],s.K[:,1]);j=np.maximum(0,np.sin(t*fr*2+ph))*(.9+2.9*E((t-.2)/.7))*(1-d/130)*sh;ti=.30*u**1.5;c,q=np.cos(ti),np.sin(ti)
        fly=(g.random(n)<.30)*u;jj=j+h+fly*g.uniform(40,260,n)*np.minimum(1,u*2);o=s.X0;Y=o[:,1]+jj[s.own];X=o[:,0];hh=h;X2=X*c-(Y-hh)*q*1.;Y2=(Y-hh)*c+X*q+hh;P_=np.c_[X2,Y2,o[:,2]].astype(f32);N=s.arr[1];Rt.deform(s.co,P(C(P_)),P(C(N)),P(C(s.pv if s.pv is not None else P_)),None);s.pv=P_
        M=mtx((0,h,0),0,0,np.degrees(ti));Rt.xform(s.lo,P(xfm(M)),P(xfm(s.pm if s.pm is not None else M)));s.pm=M
        f=E(u/.25)*(1+.15*np.sin(t*37));L_=[L_rect((x,281,z),(x,0,z+.1),26,9,np.array([1.,.95,.84])*85*(1-.85*E(u*3))*(1 if t<.35 else .55+.45*np.sign(np.sin(t*41+x)))) for x in(-110,-37,37,110) for z in(-210,-110,0,110)]
        if u>0:L_+=[L_sph((84*np.sin(a),-3+min(h*.5,20),84*np.cos(a)),5.,np.array([1.,.42,.12])*330*f) for a in(.3,1.5,2.8,4.1,5.3)]+[L_sph((0,-25,0),30,np.array([1.,.45,.14])*50*f)]
        setlights(L_);s.glob=dict(amb=(.05,.05,.05),fog=.0006+.0012*f,fogc=np.array([.05,.05,.046])+np.array([.25,.10,.03])*f*.5,far=1500.,bem=.2,sclamp=3.)
        s.am=(0,1,.2,.9,.86,.78,.10,.10,.095);s.pl=(0,-10,0,*(np.array([1.,.42,.13])*3600*f),900.);gg=np.random.default_rng(9)
        for i in range(46):   # steam jets round the rim
            a=gg.uniform(0,6.28);b=(t*1.5+gg.random())%1.;s0=E((t-.25-gg.random()*.4)/.4)
            if s0>0:r=86+b*26*(1+u);s.puf.append(PF((np.sin(a)*r,2+b*58*(1+1.2*u),np.cos(a)*r),7+24*b,.75*s0*(1-b)**.7,.9*f*(1-b) if u>0 else 0,(.62,.62,.60),i*2.1,t*2+i,.36))
        if u>0:
            for i in range(50):a=gg.uniform(0,6.28);b=(t*1.9+gg.random())%1.;r=gg.uniform(30,86);s.puf.append(PF((np.sin(a)*r*(1+.5*b),-26+b*(h+40),np.cos(a)*r*(1+.5*b)),14+20*b,1.1*(1-b)**.5*min(1,u*5),1.7*(1-b)*f,(.14,.11,.09),i*3.3,t*2+i,.34))
            embers(s,u,240,o=np.array([0,0,0]),sp=.45,size=.28)
        s.flash=max(0,(t-1.86)/.18)**2*.8;k=E(t/2.);sh_=(.25+2.6*E(t/1.))*.55;e=np.array([70-16*k,74-10*k,178-24*k])+np.array([n1(t,1,17),n1(t,2,19),n1(t,3,14)])*sh_;s.foc=130.;return cam(e,np.array([-4,22+62*E(u/.9),-16])+np.array([n1(t,4,16),n1(t,5,18),0])*sh_,s.fov)
# ------------------------------------------------ inside the core
class Rods(Shot):  # 10
    ap=.10;bloom=.7;ex=1.05;tint=(.97,1.,1.04);spp=3
    def build(s):
        s.cast=[];setsky(skygrad((.0,.0,.0),(.0,.0,.0),(.0,.0,.0)));m=Mesh();gb=M_('grb',(.065,.068,.075),.38,20,3.,(.03,.03,.032),.5,bump=.03);zr=M_('zr',(.36,.38,.40),.3,21,1.,(.2,.2,.2),.4,metal=.85);rim=M_('rim',(.5,.52,.55),.22,21,metal=.95);s.P_=2.5;P_=s.P_
        for i in range(-9,10):
            for j in range(-15,4):
                x,z=i*P_,j*P_;ctl=(i%4==0 and j%4==0);y=-.0+((i*7+j*5)%3)*.05
                # square block with a round bore
                a=np.linspace(0,2*np.pi,25)[:-1]+np.pi/24;ri=.62 if ctl else .5;c_=np.c_[np.cos(a),np.sin(a)];sq=c_/np.abs(c_).max(1)[:,None]*(P_/2-.03);X=np.r_[np.c_[x+c_[:,0]*ri,np.full(24,y),z+c_[:,1]*ri],np.c_[x+sq[:,0],np.full(24,y),z+sq[:,1]],np.c_[x+sq[:,0],np.full(24,y-9),z+sq[:,1]],np.c_[x+c_[:,0]*ri,np.full(24,y-9),z+c_[:,1]*ri]];i_=np.arange(24);j_=(i_+1)%24;m.add(X,np.r_[np.c_[i_,j_+24,i_+24],np.c_[i_,j_,j_+24],np.c_[i_+24,j_+48,i_+48],np.c_[i_+24,j_+24,j_+48],np.c_[i_,i_+72,j_+72],np.c_[i_,j_+72,j_]],gb)
                m.torus((x,y+.02,z),ri+.03,.045,rim,24,6,'y')
                if not ctl:
                    if (i*3+j)%5!=0 and not(abs(i)<=1 and j>=-2):m.cyl((x,y-3,z),(x,46,z),.36,zr,14);[m.cyl((x,q,z),(x,q+.35,z),.44,rim,14) for q in(3.2,11,19,27,35)]
        s.hot=[];h=Mesh();hm=M_('coreg',(1.,.50,.16),.5,27,em=5.)
        for i in range(-9,10):
            for j in range(-15,4):h.cyl((i*P_,-8.8,j*P_),(i*P_,-8.7,j*P_),.66,hm,12)
        r=Mesh();ab=M_('boron',(.30,.33,.36),.26,21,1.5,(.14,.15,.16),.4,metal=.9);gt=M_('gtip',(.045,.046,.05),.42,20,5.,(.02,.02,.02),.4,bump=.02);cp=M_('rim',(.5,.52,.55),.22)
        r.lathe((0,0,0),[(0,-.02),(.38,0),(.46,.12),(.46,6.9),(.40,7.05)],gt,36);[r.lathe((0,q,0),[(.46,0),(.485,.04),(.485,.16),(.46,.2)],gt,36) for q in(1.1,2.3,3.5,4.7,5.9)];r.lathe((0,7.0,0),[(.40,0),(.52,.1),(.52,.55),(.40,.65)],cp,36);r.cyl((0,7.6,0),(0,8.5,0),.16,cp,16);r.lathe((0,8.4,0),[(.3,0),(.50,.12),(.50,40)],ab,36);[r.lathe((0,8.9+q*1.5,0),[(.50,0),(.535,.05),(.535,.14),(.50,.2)],cp,36) for q in range(14)]
        upmats();s.o0=m.up();s.h=h.done().up();r.done();s.rods=[(x*P_,z*P_) for x in(-8,-4,0,4,8) for z in(-12,-8,-4,0)];s.ro=[r.up() for _ in s.rods];s.obj=[s.o0,s.h]+s.ro;s.pm=[None]*len(s.ro)
    def frame(s,t):
        s.fov=33.;T=5.03;dr=9.4-key(t,[(0,0),(1.9,6.2),(3.0,9.4),(5.1,14.8)],lambda u:np.clip(u,0,1));
        for i,((x,z),o) in enumerate(zip(s.rods,s.ro)):M=mtx((x+.015*np.sin(t*23+i),dr+.0+((i*37)%11)*.02*(x!=0 or z!=0),z));Rt.xform(o,P(xfm(M)),P(xfm(s.pm[i] if s.pm[i] is not None else M)));s.pm[i]=M
        f=E((t-2.45)/1.1);f2=E((t-3.9)/1.0);fl=1+.10*np.sin(t*31)*f+.08*np.sin(t*53)*f;hc=mix_([.10,.34,1.],[1.,.42,.11],f);po=(1.+2.6*f+7*f2)*fl;q=np.zeros(16,f32);q[:]=ML[MB['coreg']-1];q[:3]=hc;q[14]=2.2*po;Rt.mats(P(q),BASE+MB['coreg'],1)
        L_=[L_sph((x*2.5,-2.4,z*2.5),.55,hc*70*po) for x in(-4,-2,0,2,4) for z in(-8,-5,-2,0,2)]+[L_rect((-16,30,14),(0,4,-4),10,16,np.array([.55,.72,1.])*6.5),L_rect((18,22,-26),(0,8,-4),8,18,np.array([.5,.7,1.])*9*(1-.5*f))];setlights(L_);s.glob=dict(fog=.011,fogc=np.array([.012,.022,.045])*(1-f)+np.array([.16,.055,.014])*f*(1+1.5*f2),amb=np.array([.010,.016,.028])*(1-.5*f),far=300.,bem=.05,sclamp=4.)
        s.am=(0,-1,0,*(hc*.35*po),.01,.015,.03);g=np.random.default_rng(3)
        for i in range(150):    # bubbles / sparks in the coolant
            a=(t*g.uniform(.25,.7)+g.random())%1;x,z=g.uniform(-9,9),g.uniform(-14,5);y=-1+a*16;d=.35+1.6*f;s.stk.append([x+.2*np.sin(t*3+i),y,z,x+.2*np.sin(t*3+i),y-.15-.6*f2,z,.012+.02*g.random(),*(hc*(1.6+5*f)*min(1,a*6)*(1-a)),0.])
        if f>0:
            for i in range(26):a=(t*.9+g.random())%1;s.puf.append(PF((g.uniform(-7,7),-1+a*11,g.uniform(-9,2)),1.2+2.4*a,.33*f*(1-a),1.2*f2*(1-a),(.5,.45,.42),i*1.9,t*1.6+i,.33,.9))
        s.flash=max(0,(t-4.72)/.31)**2*.55;k=E(t/T)*.5+.5*t/T;e=np.array([4.6-3.1*k,7.6-2.6*k,13.2-3.6*k])+np.array([n1(t,1,15),n1(t,2,17),0])*.10*f2;s.foc=float(np.linalg.norm(e-np.array([0,4.,0])))-.4;return cam(e,np.array([0,4.9-2.3*k,-1.2])+np.array([n1(t,4,16),n1(t,5,18),0])*.08*f2,s.fov)

# ------------------------------------------------ fire crews
class Fire(Night):  # 13 firefighters run in
    bloom=.5;ap=.05;ex=1.2
    def build(s):
        setsky(nsky((.42,.13,.03),(.15,.28,-1)));b=plant(True,.16);m=Mesh();wet=M_('wet',(.045,.045,.047),.55,25,.6,(.03,.03,.03),.9,bump=.006);gr_=M_('rub',(.17,.16,.15),.9);gp=M_('grfb',(.035,.035,.038),.6,20,.5,(.02,.02,.02),.4);la=M_('lat',(.3,.3,.3),.5);hz=M_('hose',(.42,.37,.28),.8,20,2.,(.2,.17,.12),.5);s.b=b
        m.quad((-500,.2,1900),(1800,0,0),(0,0,-900),wet);g=np.random.default_rng(4)
        for k in range(420):
            x,z=g.uniform(-60,900),g.uniform(1010,1560);q=g.random()**3*11+.8
            if abs(x-(330+ (1500-z)*.05))<26 and z>1200:continue
            with m.push((x,q*.2,z),g.uniform(0,360),g.uniform(-25,25),g.uniform(-25,25)):m.box((0,0,0),(q*1.6,q*.7,q),gp if g.random()<.6 else gr_,q*.06)
        for k in range(3):
            x0=322+k*16;m.tube([(x0+9*np.sin(z*.035+k*2)+(1560-z)*.03*k,.55,z) for z in np.linspace(1660,1080,60)],.42,hz,8)
        tr=fire_truck();m.inst(tr,(299,0,1415),24);m.inst(tr,(383,0,1372),-30);m.inst(tr,(470,0,1250),-70)
        upmats();s.obj=[b.up(),m.up()];s.r=[];s.I=[];s.cast=[]
        for i,n in enumerate(('FF','F2','FF','F2')):I=Inst(A_(n),i*24+24);s.I.append(I);s.cast.append(I)
    def frame(s,t):
        s.fov=50.;f=1+.10*np.sin(t*17)+.07*np.sin(t*29+1);bl=lambda q:max(0,np.sin(t*9+q))**3;L_=s.floods(.15)+[L_sph(R4+[0,-60,60],75,np.array([1.,.36,.09])*58*f),L_rect((560,380,900),(330,0,1400),200,140,np.array([1.,.38,.10])*5.5*f)]+[L_sph((301,27,1420),1.2,np.array([.08,.22,1.])*2600*bl(0))]+[L_sph((380,27,1377),1.2,np.array([.08,.22,1.])*2600*bl(2))]+[L_sph((313,10.5,1450),1.6,np.array([1.,.9,.7])*420,(.35,-.06,1),.55,.9),L_sph((366,10.5,1404),1.6,np.array([1.,.9,.7])*380,(-.4,-.05,1),.55,.9),L_rect((300,60,1640),(335,8,1480),50,30,np.array([.55,.66,.95])*30.)];setlights(L_,nz(np.array([-.5,.62,.55])),(.02,.027,.045),.02)
        s.glob=dict(fog=.00042,fogc=(.085,.032,.012),amb=(.02,.012,.010),far=30000.,sclamp=3.);ya=np.pi
        for i,(x,z0,v,of) in enumerate(((333,1512,33.,0.),(345,1503,31.5,6.),(322,1492,32.3,11.),(356,1486,32.,3.))):
            path=lambda q,x=x,z0=z0:(np.array([x+1.5*np.sin(q*.03),z0-q]),ya+.045*np.cos(q*.03));ac=s.I[i].a;p=walk(ac,t,path,v,12.5,of,run=1.,seed=i*2.1);p.look=R4*[1,0,1]+[0,330,0];p.lookw=.55;s.I[i].set(p)
        s.am=(0,1,0,.05,.03,.02,.02,.014,.014);s.pl=(*(R4+[0,-60,40]),*(np.array([1.,.34,.08])*1.1e5*f),9e4);g=np.random.default_rng(31)
        for i in range(120):
            b=i/120*4.;a=(t*.62+b)%4.;q=R4+[g.normal(0,70)+48*a,-120+210*a,g.normal(0,60)-30*a];s.puf.append(PF(q,64+62*a,.95*min(1,a*3)*min(1,(4-a)),max(0,1.9*np.exp(-a*1.7)-.06),(.10,.085,.075),i*1.7,a*1.1+i,.35))
        for i in range(26):b=(t*.16+g.random())%1;s.puf.append(PF((g.uniform(60,700),8+22*b,g.uniform(1080,1400)),30+34*b,.16*np.sin(np.pi*b),0,(.5,.42,.38),i*2.3,t*.4+i,.33,1.,1.5,.8))
        embers(s,(t*.8)%2.2+.5,160,sp=.55,size=1.3);g=np.random.default_rng(8)
        for i in range(90):a=(t*.35+g.random())%1;x,y,z=g.uniform(270,400),50*a,g.uniform(1300,1560);d=.25;s.stk.append([x+6*np.sin(t+i),y,z,x+6*np.sin(t+i-.02),y-d,z,.06+.05*g.random(),5*(1-a),1.9*(1-a),.45*(1-a),0.])
        k=t/1.91;s.foc=46.;return cam(np.array([332-4*k,13+3*k,1563-52*k])+np.array([n1(t,1,5),n1(t,2,6),0])*.35,np.array([342,38+5*k,1400-40*k])+np.array([n1(t,3,5),n1(t,4,6),0])*.5,s.fov)
class Crew(Night):  # 14 on the roof, in the glow
    bloom=.5;ap=.15;ex=1.25
    def build(s):
        setsky(nsky((.30,.10,.03),(.4,.1,-1)));b=plant(True,.16);m=Mesh();hz=M_('hose',(.42,.37,.28),.8,20,2.,(.2,.17,.12),.5);br=M_('brassN',(.62,.43,.15),.42,20,1.,metal=.12);tar=M_('tar',(.06,.06,.062),.8,25,.5,(.03,.03,.03),.5,bump=.01);hot=M_('hotg',(1.,.26,.05),.6,27,em=5.);gp=M_('grfb',(.035,.035,.038),.6,20,.5);s.y0=437.;g=np.random.default_rng(5);y=s.y0
        m.quad((-300,y,260),(1200,0,0),(0,0,-96),tar)
        for k in range(150):
            x,z=g.uniform(150,520),g.uniform(166,246);q=g.random()**2*3.4+.5
            if abs(x-300)<9 and z>215:continue
            with m.push((x,y+q*.2,z),g.uniform(0,360),g.uniform(-25,25),g.uniform(-25,25)):m.box((0,0,0),(q*1.7,q*.8,q),hot if k%9==0 else gp,q*.07)
        upmats();s.obj=[b.up(),m.up()];n=Mesh();n.lathe((0,0,0),[(0,-2.2),(.52,-2.2),(.52,-1.2),(.42,-.9),(.34,1.8),(.40,1.9),(.40,2.3),(.24,2.3),(0,2.25)],br,26,'z');n.tube([(0,0,-1.9),(-.35,.02,-2.35),(-1.05,-.25,-2.75),(-1.75,-1.1,-2.9),(-2.15,-2.5,-2.8),(-2.2,-4.5,-2.6),(-1.9,-8.,-2.4),(-.9,-10.9,-1.5)],.46,hz,18);upmats();s.nz=n.done().up();s.obj.append(s.nz);s.pn=None;s.I=[Inst(A_(q),i*24+24) for i,q in enumerate(('F2','FF'))];s.cast=s.I
    def frame(s,t):
        s.fov=39.;f=1+.10*np.sin(t*17)+.07*np.sin(t*29+1);y=s.y0;src=np.array([345.,y+10,150.]);P0=np.array([300.,y,232.]);yw=2.55;Y=yawm(yw);rc=.10*np.sin(t*37);ac=s.I[0].a;p=stand(ac,P0,yw,t,2,1.15,-1.1,1.6,-1.5);p.drop=.45;p.spine=p.spine+[12+1.2*np.sin(t*1.7),-10,0];nd=nz(Y@np.array([.06+.07*np.sin(t*1.3),.10+.05*np.sin(t*1.9),1.]));nc=P0+Y@np.array([-.15,10.6,3.7])+np.array([0,rc*.4,0]);M=np.eye(4);zx=nd;xx=nz(np.cross([0,1,0],zx));M[:3,:3]=np.stack([xx,np.cross(zx,xx),zx],1);M[:3,3]=nc;Rt.xform(s.nz,P(xfm(M)),P(xfm(s.pn if s.pn is not None else M)));s.pn=M
        hand(ac,p,'R',nc-nd*1.3+np.array([0,-.10,0])-xx*.25,nz(nd+np.array([0,-.3,0])),nz(xx*.9+[0,.5,0]),None,None);hand(ac,p,'L',nc+nd*1.1+xx*.3+np.array([0,-.35,0]),nz(nd*.8-xx*.45+np.array([0,.2,0])),nz(-xx*.5+np.array([0,.9,0])),None,None);p.curl={'L':3.1,'R':3.1};p.look=src+[0,8,0];p.lookw=.7;p.ex=mixex((TENSE,1.25),({'mouth-open':.12+.05*np.sin(t*6),'nose-left-elevation':.3,'nose-right-elevation':.3},1));s.I[0].set(p,True)
        ac=s.I[1].a;q=stand(ac,P0+Y@np.array([4.3,0,-3.2]),yw+.15,t,6,1.1,-1.,1.2,-1.);q.spine=q.spine+[10,8,0];q.look=src+[0,20,0];q.ex=mixex((WORRY,.7),(TENSE,.4));hand(ac,q,'R',q.pos+Y@np.array([-.9,8.6+.1*np.sin(t*2),3.0]),nz(Y@np.array([.3,-.2,1.])),Y@np.array([.9,.5,0.]),None,None);q.curl['R']=2.8;s.I[1].set(q,True)
        setlights([L_sph(src+[0,0,-30],14,np.array([1.,.46,.17])*85*f),L_rect(src+[90,90,-30],P0+[0,10,0],70,70,np.array([1.,.52,.22])*3.6*f),L_rect(P0+[-34,36,-34],P0+[0,13,0],20,26,np.array([1.,.42,.14])*16*f),L_rect(P0+[-40,30,46],P0+[0,13,0],22,22,np.array([.45,.62,1.])*8.)],nz(np.array([-.5,.62,.55])),(.03,.04,.065),.02);s.glob=dict(fog=.0004,fogc=(.09,.036,.016),amb=(.03,.014,.010),far=30000.,sclamp=3.)
        s.am=(0,1,0,.05,.03,.02,.02,.014,.014);s.pl=(*(src+[0,0,-30]),*(np.array([1.,.36,.09])*9000*f),700.);g=np.random.default_rng(3)
        for i in range(70):a=(t*.55+g.random())%1.;s.puf.append(PF(src+[g.normal(0,26)-34*a,-16+78*a,-30+g.normal(0,16)],10+26*a,.85*np.sin(np.pi*min(1,a*1.2+.1))**.6*(1-a),max(0,2.1*(1-a)**2-.15),(.11,.085,.07),i*1.7,t*1.3+i,.35))
        bk=-(Y@np.array([0,0,1.]))
        for i in range(46):a=(t*.22+g.random())%1.;s.puf.append(PF(P0+bk*g.uniform(26,90)+(Y@np.array([1.,0,0]))*g.uniform(-46,46)+np.array([0,-4+46*a,0]),13+20*a,.42*np.sin(np.pi*a),.10*(i%4==0)*(1-a),(.17,.11,.08),i*2.7,t*.7+i,.35))
        for i in range(16):a=(t*.3+g.random())%1.;s.puf.append(PF(P0+[g.uniform(-30,40),2+20*a,g.uniform(-40,6)],9+10*a,.07*np.sin(np.pi*a),0,(.55,.42,.34),i*3.1,t*.6+i,.34))
        for i in range(130):  # water jet
            u=(t*2.2+i/130)%1.;v=u*150;q=nc+nd*(4.2+v)-np.array([0,v*v*.0011,0])+g.normal(0,.05+.012*v,3);s.stk.append([*q,*(q-nd*3.2),.035+.0022*v,.75*f,.50*f,.36*f,.30])
        for i in range(150):
            a=(t*.5+g.random())%1;q=src+np.array([g.normal(0,40)-60*a,-10+60*a,g.uniform(-20,95)]);r1_=.05+.07*g.random()
            if np.linalg.norm(q-P0-[0,13,0]-Y@np.array([-7,0,12.]))<17:continue
            s.stk.append([*q,*(q-np.array([-.5,.8,0])),r1_,7*(1-a),2.6*(1-a),.6*(1-a),0.])
        h=s.I[0].headpt();k=t/2.;e=h+Y@np.array([-7.0+1.2*k,-1.4,13.8-1.2*k])+np.array([n1(t,1,5),n1(t,2,6),0])*.10;s.foc=float(np.linalg.norm(h-e))-.6;return cam(e,s.sm(h)+Y@np.array([.3,-2.1,0]),s.fov)
# ------------------------------------------------ the commission
def dsky(top,hor,sd,sc,cl=.5,cc=(1,1,1),seed=5,gnd=(.10,.10,.09),W_=2048,sun=1.):
    g=np.random.default_rng(seed);H_=W_//2;s=skygrad(top,hor,gnd,W_).copy();y,x=np.mgrid[0:H_,0:W_];th=(y+.5)/H_*np.pi;ph=(x/W_-.5)*2*np.pi;D=np.stack([np.sin(th)*np.sin(ph),np.cos(th),-np.sin(th)*np.cos(ph)],-1);z=np.maximum(D[...,1],.02);u=D[...,0]/(z+.10)*1.3;v=D[...,2]/(z+.10)*1.3;N_=[cv2.GaussianBlur(np.pad(g.normal(0,1,(256,256)).astype(f32),12,mode='wrap'),(0,0),1.3)[12:-12,12:-12] for _ in range(5)];c=0
    for k in range(5):q=N_[k]/N_[k].std();f=6*2**k;c=c+.55**k*cv2.remap(q,((u*f+k*31)%256).astype(f32),((v*f+k*57)%256).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    c=np.clip((c+ (cl-.5)*3)*.55,0,1)*sst(.0,.16,D[...,1]);c=cv2.GaussianBlur(c.astype(f32),(0,0),1.5);mu=np.clip(D@nz(np.array(sd,float)),0,1);s=s*(1-.85*c[...,None])+c[...,None]*np.float32(cc)*(.75+.5*(mu**3)[...,None]);s+=((mu**6)*.22+(mu**60)*.6)[...,None]*np.float32(sc)*sun;return s.astype(f32)
class Comm(Shot):  # 15 Shcherbina and Legasov
    ap=.12;bloom=.4;ex=1.05;sat=1.08
    def build(s):
        s.sd=nz(np.array([-.85,.26,.10]));setsky(dsky((.10,.14,.24),(.62,.36,.22),s.sd,(1.,.55,.25),.42,(.42,.30,.27),5));m=Mesh();rf=M_('deck',(.17,.165,.155),.8,25,.5,(.08,.08,.07),.25,bump=.008);pr=M_('para',(.42,.41,.37),.75,20,.5,(.2,.19,.17),.7,bump=.01);la=M_('lat',(.3,.3,.3),.5);gd=M_('fld',(.07,.085,.035),.9,26,.02,(.13,.11,.06));wd=M_('wood2',(.05,.07,.03),.9,20,.05,(.03,.04,.02),.5)
        m.box((0,-3,10),(420,6,150),rf);m.box((0,5.0,-62),(420,10,3.4),pr,.25);m.box((0,10.2,-62),(421,1.,4.6),pr,.2);m.quad((-26000,-270,6000),(52000,0,0),(0,0,-52000),gd)
        for x in range(-180,181,20):m.tube([(x,10.5,-62),(x,15.5,-62)],.25,la,6)
        m.tube([(-200,15.5,-62),(200,15.5,-62)],.3,la,6);g=np.random.default_rng(2);T=[leaf_tree(q,120,1.,500) for q in(1,)]
        for k in range(260):   # forest belt
            a=g.uniform(-9000,9000);z=-g.uniform(3000,11000);w=g.uniform(300,900);m.lathe((a,-270,z),[(w,0),(w*.96,g.uniform(60,110)),(w*.7,g.uniform(110,150)),(0,g.uniform(120,160))],wd,14)
        pl=plant(True,.05);
        bl=block(720,9,(.44,.43,.40),(.20,.30,.36));[m.inst(bl,(x,-270,z),ry) for x,z,ry in((-1500,-1100,20),(1350,-1300,-15),(-2500,-2100,0),(2300,-2500,90))]
        upmats();s.pl_=pl.up();s.PM=mtx((560,-270,-17500),12);Rt.xform(s.pl_,P(xfm(s.PM)),P(xfm(s.PM)));s.obj=[m.up(),s.pl_];s.I={n:Inst(A_(n),i*24+24) for i,n in enumerate(('SH','LE'))};s.cast=list(s.I.values())
    def frame(s,t):
        s.fov=29.;sm=s.PM[:3,:3]@(R4)+s.PM[:3,3];ac=A_('SH');p=stand(ac,np.array([-2.45,0,0.]),.42,t,1,1.05,-1.05);I=s.I;ltk=key(t,[(0,0),(1.9,0),(2.35,1),(4.9,1)]);p.arm['R']=(21,-5,26);p.arm['L']=(23,4,22);far=np.array([40.,26,70]);tl=np.array([3.2,16.6,.6]);p.look=mix_(far,tl,float(ltk));p.lookw=.72;p.ex=mixex((TENSE,.95),(SPK(t,.9),E((t-.35)/.2)*(1-E((t-1.9)/.2))));g1=E5((t-.3)/.5)*(1-E5((t-1.7)/.5));Y=yawm(.42)
        r0=p.pos+Y@np.array([-2.35,8.9,1.0]);r1=p.pos+Y@np.array([-1.7,11.6,4.2]);hand(ac,p,'R',mix_(r0,r1,g1)+[0,.22*np.sin(t*8)*g1,0],Y@nz(mix_([.05,-1,.2],[.25,.35,1],g1)),Y@nz(mix_([1,0,0],[1,.1,-.2],g1)),None,None);p.curl['R']=1.1;I['SH'].set(p,True)
        ac=A_('LE');p=stand(ac,np.array([2.55,0,.5]),-.36,t,4,1.0,-1.);ga=E5((t-2.9)/.5);p.look=key(t,[(0,(-3,16.5,0)),(1.6,(-3,16.5,0)),(2.2,(10,17,60)),(5,(6,17,60))]);p.lookw=.7;p.ex=mixex((WORRY,.75),(TENSE,.35),(SPK(t,1.),E((t-2.5)/.2)*(1-E((t-4.3)/.2))));Y=yawm(-.36);g2=E5((t-2.35)/.45)*(1-E5((t-3.25)/.5))
        gl=I['LE'];r0=p.pos+Y@np.array([-2.25,8.8,1.0]);hp=(gl.headpt((-.47,.02,.34)) if hasattr(gl,'Hm') else np.array([2.4,16.4,1.9]));hand(ac,p,'R',mix_(r0,hp+Y@np.array([-.30,-1.15,.60]),g2),nz(mix_(Y@np.array([.05,-1,.2]),Y@np.array([.25,1,-.15]),g2)),nz(mix_(Y@np.array([1,0,0]),Y@np.array([.5,.1,-.9]),g2)),None,None);p.curl['R']=1.+.9*g2;p.point['R']=.7*g2;fo=p.pos+Y@np.array([1.5,10.2,2.4]);p.arm['L']=(22,2,24);I['LE'].set(p,True)
        setlights([L_rect((-34,26,30),(0,15,0),22,18,np.array([1.,.72,.46])*6.2),L_rect((26,20,34),(0,14,0),30,24,np.array([.55,.68,1.])*1.5),L_rect((18,26,-30),(0,15,0),16,20,np.array([1.,.55,.3])*5.)],s.sd,np.array([1.,.58,.32])*3.2,.012);s.glob=dict(fog=.000045,fogc=(.50,.33,.25),far=60000.,env=1.);s.am=(*s.sd,.55,.36,.24,.10,.11,.14);g=np.random.default_rng(4);s.pl=(*sm,2e5,6e4,1e4,5e5)
        for i in range(60):b=i/60*5.;a=(t*.05+b)%5.;s.puf.append(PF(sm+[g.normal(0,60)*(1+a*.5)+900*a*.55,-40+560*a**.85,g.normal(0,80)],130+190*a,.9*min(1,a*2+.3)*(1-a/5.2),1.2*max(0,1-a*2.4),(.16,.14,.14),i*1.7,t*.12+i,.34,1.))
        k=t/4.85;h=(I['SH'].headpt()+I['LE'].headpt())/2;e=np.array([1.4-1.9*k,16.2-.3*k,31.0-3.0*k]);s.foc=float(np.linalg.norm(e-h))-.6;return cam(e,s.sm(h)+np.array([.15,-.75,0]),s.fov-2)
class Heli(Shot):  # 16
    bloom=.4;ex=1.05;sat=1.06
    def build(s):
        s.cast=[];s.sd=nz(np.array([-.55,.55,.62]));setsky(dsky((.16,.27,.46),(.50,.54,.56),s.sd,(1.,.86,.66),.5,(.72,.70,.68),7,(.12,.13,.10)));m=plant(True,0.);x=Mesh();gd=M_('fld',(.07,.085,.035),.9,26,.02,(.13,.11,.06));rv=M_('river',(.03,.045,.055),.08,20);wd=M_('wood2',(.05,.07,.03),.9,20,.05,(.03,.04,.02),.5);x.quad((-30000,-.6,-700),(60000,0,0),(0,0,-50000),gd);x.quad((-6000,.1,-1500),(14000,0,0),(600,0,-2600),rv);g=np.random.default_rng(2)
        for k in range(420):a=g.uniform(-9000,9000);z=-g.uniform(4300,12000);w=g.uniform(160,420);x.lathe((a,0,z),[(w,0),(w*.96,g.uniform(60,110)),(w*.7,g.uniform(110,160)),(0,g.uniform(130,175))],wd,12)
        bo,ro,tr=mi8();rp=Mesh();rp.tube([(0,0,0),(0,-62,0)],.35,M_('blk',(.03,.03,.032),.4),6);sl=Mesh();sl.lathe((0,-78,0),[(0,-10),(7,-9),(10,-4),(10,5),(6,12),(1,17),(0,17)],M_('sack',(.36,.30,.20),.9,20,1.,(.2,.16,.10),.5,bump=.03),26);upmats();s.obj=[m.up(),x.up()];s.hs=[]
        bo=bo.up();s.rp=rp.done().up();s.obj.append(s.rp);s.hs.append((bo,ro.up(),tr.up(),sl.done().up()));b2,r2,t2=mi8();s.hs.append((b2.up(),r2.up(),t2.up(),None))
        for h in s.hs:s.obj+=[q for q in h if q is not None]
        s.pv={}
    def put(s,o,M):
        if o is None:return
        Rt.xform(o,P(xfm(M)),P(xfm(s.pv.get(o,M))));s.pv[o]=M
    def frame(s,t):
        s.fov=42.;D=4.23;rel=1.55;tgt=R4+[-10,0,0]
        x=key(t,[(0,-330),(1.5,-40),(2.7,20),(4.3,150)],lambda u:u);hx=float(np.interp(t,[0,.6,1.2,1.8,2.6,3.4,4.3],[-250,-150,-75,-28,0,35,110]));pit=float(np.interp(t,[0,.8,1.6,2.6,3.4,4.3],[7,2,-7,-3,4,9]));hp=np.array([tgt[0]+hx,905+5*np.sin(t*1.3),tgt[2]+70])
        for i,(b,r,tr,sl) in enumerate(s.hs):
            if i==0:M=mtx(hp,90-4*np.sin(t*.7),pit,2.2*np.sin(t*1.1))
            else:M=mtx(np.array([-900+150*t,1120+6*np.sin(t),-1500.]),80,6,-3)
            s.put(b,M);s.put(r,M@mtx((0,28,-4),(t*192*6/1.)%360*1.0,3));s.put(tr,M@mtx((2.2,31,-136),0,(t*1900)%360))
            if i==0:s.put(s.rp,M@mtx((0,-12,0),0,-pit-(4 if t<rel else 16)*np.sin(t*2.+(t>rel)*.6),0))
            if sl is not None:
                if t<rel:s.put(sl,M@mtx((0,-12,0),0,-pit-4*np.sin(t*2.),0))
                else:s.put(sl,mtx((0,-9999,0)))
        setlights([],s.sd,np.array([1.,.90,.74])*3.7,.008);s.glob=dict(fog=.00006,fogc=(.50,.54,.56),far=60000.,env=1.);s.am=(*s.sd,1.5,1.35,1.12,.20,.22,.26);s.pl=(*(R4+[0,-150,0]),*(np.array([1.,.36,.09])*5e4),6e4);g=np.random.default_rng(3)
        if t>=rel:   # the load falls and bursts
            u=t-rel;b0=np.array([tgt[0]-45+45*min(u,1.),815,hp[2]]);yy=max(470,815-25*u-240*u*u);q=np.array([b0[0]+20*u,yy,hp[2]-60*min(u/1.2,1)]);s.put(s.hs[0][3],mtx(q+[0,78,0],0,24*u,40*u)) if yy>480 else None
            for i in range(60):a=g.random();yy2=815-25*u*(.5+a*.5)-240*u*u*(.25+.75*a);v=max(470,yy2);s.puf.append(PF((b0[0]+20*u+g.normal(0,3+9*u),v+g.normal(0,5),q[2]+g.normal(0,4+7*u)),5+14*u*(1.2-a),.60*np.exp(-u*1.1),0,(.40,.34,.25),i*1.3,t*.8+i,.36))
            if u>1.15:
                for i in range(40):w=u-1.15;an=g.uniform(0,6.28);rr=(20+120*(1-np.exp(-1.6*w)))*g.random()**.5;s.puf.append(PF((tgt[0]+np.cos(an)*rr,455+70*w*g.random()+20,-150+np.sin(an)*rr*.7),22+40*w,.8*np.exp(-w*.5),0,(.36,.31,.25),i*2.3,t*.7+i,.35))
        for i in range(110):b=i/110*4.;a=(t*.42+b)%4.;s.puf.append(PF(R4+[g.normal(0,60)+150*a,-190+215*a,g.normal(0,50)-70*a],44+58*a,.95*min(1,a*2.5)*(1-a/4.2),1.1*max(0,1-a*2.2),(.15,.145,.15),i*1.7,a*.9+i,.35))
        k=t/D;s.foc=900.;return cam(np.array([-330+90*k,790+35*k,830-50*k]),np.array([330+40*k,735+10*k,-120]),s.fov)
# ------------------------------------------------ Pripyat
class Town(Shot):
    bloom=.35;ex=1.0;sat=1.10
    def street(s,empty=False):
        m=Mesh();a=M_('asph',(.13,.13,.132),.85,25,.5,(.06,.06,.06),.08,bump=.006);pv=M_('pave',(.34,.33,.31),.8,22,5.,(.17,.16,.15),.5);kb=M_('kerb',(.46,.45,.42),.75,20,.8,(.25,.24,.21),.5);gr=M_('lawn',(.07,.115,.025),.9,26,.25,(.10,.14,.035));wl=M_('wline',(.58,.57,.53),.7,20,.5,(.3,.3,.28),.6);la=M_('lat',(.3,.3,.3),.5);lp=M_('lampg',(.70,.70,.66),.3,20)
        m.quad((-1500,0,900),(3000,0,0),(0,0,-3600),gr);m.quad((-52,.10,900),(104,0,0),(0,0,-3600),a);[m.quad((-1.,.16,z),(2.,0,0),(0,0,-26),wl) for z in range(820,-2500,-60)]
        for sg in(-1,1):
            m.box((sg*53,.7,-900),(2.2,1.7,3600),kb,.15);x0=54 if sg>0 else -96;m.quad((x0,1.5,900),(42,0,0),(0,0,-3600),pv);m.box((sg*97,1.1,-900),(1.4,1.4,3600),kb,.1)
            for z in range(700,-2400,-230):m.tube([(sg*58,1,z),(sg*58,70,z),(sg*55,76,z),(sg*44,78,z)],.7,la,8);m.box((sg*41,77.6,z),(9,1.4,3.4),lp,.4)
        bl=block(720,9,(.56,.55,.51),(.22,.36,.44),.25);b2=block(540,9,(.58,.54,.46),(.50,.30,.14),.25)
        for z,k in((120,0),(-720,1),(-1500,0)):m.inst(bl if k==0 else b2,(-245,0,z),90);m.inst(b2 if k==0 else bl,(255,0,z-90),-90)
        m.inst(block(900,16,(.60,.59,.55),(.30,.40,.44),.2),(40,0,-2420),0)
        T=[leaf_tree(q,h,1.,6500) for q,h in((1,78),(2,66),(3,88))];g=np.random.default_rng(3)
        for sg in(-1,1):
            for z in range(560 if sg<0 else 55,-2200,-135):m.inst(T[g.integers(3)],(sg*(122+g.uniform(-9,9)),0,z+g.uniform(-30,30)),g.uniform(0,360),g.uniform(.85,1.1))
        for z in(300,-130,-560):
            for sg in(-1,1):
                with m.push((sg*88,1.5,z),90):wd=M_('wood',(.20,.11,.05),.5);[m.box((0,4.4,q),(17,.4,1.),wd,.08) for q in(-1.4,0,1.4)];[m.box((0,y,2.3),(17,1.,.35),wd,.08) for y in(6.4,7.9)];[m.box((q,2.2,0),(.6,4.4,3.6),kb,.1) for q in(-6.5,6.5)]
        return m
    def suit(s,m,p,ry=0,c=0):
        cm=[M_('sc0',(.16,.07,.035),.4,20,2.,(.08,.03,.02),.4),M_('sc1',(.05,.07,.10),.45,20,2.,(.03,.03,.05),.3),M_('sc2',(.30,.22,.11),.5,20,2.,(.15,.1,.05),.3)][c];me=M_('clasp',(.30,.24,.13),.45,21,metal=.5)
        with m.push(p,ry):m.box((0,-2.7,0),(1.5,3.7,5.2),cm,.25);m.tube([(0,-.9,-.9),(0,-.35,-.7),(0,-.35,.7),(0,-.9,.9)],.12,M_('blk',(.03,.03,.032),.4),8);[m.box((0,-2.7,z),(1.56,3.74,.22),cm,.05) for z in(-1.7,1.7)];[m.box((.0,-1.05,z),(1.6,.5,.4),me,.05) for z in(-1.7,1.7)]
class Street(Town):  # 17
    ap=.03
    def build(s):
        s.sd=nz(np.array([.55,.62,.55]));setsky(dsky((.13,.26,.52),(.52,.60,.66),s.sd,(1.,.9,.72),.46,(.88,.87,.85),9,(.14,.15,.11)));m=s.street();ye=bus();re=bus((.42,.05,.035),(.62,.60,.54));wh=bus((.20,.30,.42),(.62,.61,.57))
        for i,z in enumerate(range(-420,-2300,-132)):m.inst([ye,re,ye,wh,ye][i%5],(37,0,z),0)
        for i,z in enumerate(range(-900,-2200,-150)):m.inst([ye,wh,re][i%3],(-36,0,z),180)
        upmats();s.obj=[m.up()];s.bus=[ye.up(),re.up(),ye.up(),wh.up()];s.obj+=s.bus;s.pb=[None]*4;s.S=[]
        who=['FA','MO','KI','OL','W2','FA','ST2','MO','W2','OL','KI'];cols=[{},{},{},{},{},{2:(.10,.14,.08),4:(.06,.06,.07)},{},{2:(.10,.12,.28),4:(.12,.09,.06)},{2:(.42,.34,.20)},{2:(.30,.28,.26)},{2:(.10,.22,.38)}]
        s.I=[];s.cast=[]
        for i,(n,c) in enumerate(zip(who,cols)):
            n='FA' if n=='ST2' else n
            if n=='FA' and i==6:c={2:(.45,.42,.36),4:(.05,.055,.08)}
            I=Inst(A_(n),(i+1)*24,c);s.I.append(I);s.cast.append(I)
        for c in(0,1,2,1):q=Mesh();s.suit(q,(0,0,0),0,c);upmats();o=q.done().up();s.S.append(o);s.obj.append(o)
        s.ps=[None]*len(s.S)
    def frame(s,t):
        s.fov=48.;setlights([],s.sd,np.array([1.,.92,.78])*4.4,.007);s.glob=dict(fog=.00022,fogc=(.55,.61,.66),far=30000.,env=1.);D=3.64
        for i,(o,z0) in enumerate(zip(s.bus,(-30,-168,-306,120))):
            x=37 if i<3 else -36;d=float(np.interp(t,[0,1.6,3.0,4],[0,62,78,78])) if i<3 else t*75.;j=.10*np.sin(t*21+i);M=mtx((x,j,(z0-78+d) if i<3 else z0-400+d*1.0),0 if 1 else 180);M=mtx((x,j,-240-i*0+t*0-d),180) if i==3 else M;Rt.xform(o,P(xfm(M)),P(xfm(s.pb[i] if s.pb[i] is not None else M)));s.pb[i]=M
        W_=[(70,92,9.5,0,0),(77,86,9.2,0,5),(81.5,84.5,9.2,0,2),(66,40,8.,0,9),(86,30,7.6,0,3),(64,-24,9.3,0,7),(78,-48,9.0,0,12),(89,-90,8.8,0,4),(70,-120,8.0,0,1),(62,-170,7.8,0,8),(75,-176,8.5,0,6)];si=0
        for i,(x,z,v,ya,of) in enumerate(W_):
            dx=-.10 if i in(3,5,8,9) else .02;ang=np.pi+np.arctan2(-dx,-1)*0+ (np.arctan2(dx,-1)-np.pi)*1. ;yw=float(np.arctan2(dx,-1.));path=lambda q,x=x,z=z,yw=yw:(np.array([x+np.sin(yw)*q,z+np.cos(yw)*q]),yw);ac=s.I[i].a;L_=6.6;p=walk(ac,t,path,v,L_,of*1.0,seed=i*1.3,arms=.75);p.pos[1]=1.5
            for d in'LR':p.foot[d]['p']=p.foot[d]['p']+np.array([0,1.5,0])
            p.look=np.array([37,20,z-90]) if i%3==0 else None
            if i==1:p.look=np.array([81,11.5,z-v*t-6])
            if i in(0,3,5,6):
                p.arm['R']=(17,2+4*np.sin(t*5+i),8);p.curl['R']=3.
            if i==1:p.arm['L']=(30,10,18)
            if i==2:p.arm['R']=(38,20,40)
            s.I[i].set(p)
            if i in(0,3,5,6):
                G=s.I[i];w=G.joint('finger3-1.R');M=mtx(w+np.array([0,-.5,0]),np.degrees(yw),6*np.sin(t*5+i));Rt.xform(s.S[si],P(xfm(M)),P(xfm(s.ps[si] if s.ps[si] is not None else M)));s.ps[si]=M;si+=1
        s.am=(*s.sd,1.2,1.1,.95,.3,.32,.36);g=np.random.default_rng(6)
        for i in range(16):a=(t*.5+g.random())%1;s.puf.append(PF((28+g.normal(0,3),3+8*a,-142-138*(i%3)+20*a),3+8*a,.14*(1-a),0,(.35,.35,.36),i*1.9,t+i,.36))
        k=t/D;s.foc=95.;return cam(np.array([88-9*k,23-4*k,172-22*k]),np.array([51,35+1*k,-60]),s.fov)
class Board(Town):  # 18 mother and child
    ap=.13
    def build(s):
        s.sd=nz(np.array([.62,.48,.62]));setsky(dsky((.13,.26,.52),(.52,.60,.66),s.sd,(1.,.9,.72),.46,(.88,.87,.85),9,(.14,.15,.11)));m=s.street();ye=bus();re=bus((.42,.05,.035),(.62,.60,.54));[m.inst([ye,re,ye][i%3],(37,0,-58-i*132),0) for i in range(9)];b=Mesh()   # teddy bear
        br=M_('bear',(.34,.20,.08),.95,20,6.,(.22,.12,.05),.7,bump=.05);dk=M_('blk',(.03,.03,.032),.4);sp=lambda c,r,mt=br,sq=(1,1,1):b.add(*(lambda X,f:(X*np.array(sq)*r+np.array(c),tris(outward(X,f,np.zeros(3))),mt,nz(X)))(*gridmesh(np.array([[[np.sin(u)*np.cos(v),np.cos(u),np.sin(u)*np.sin(v)] for v in np.arange(20)*np.pi/10] for u in np.linspace(.02,np.pi-.02,14)]))))
        sp((0,0,0),.78,br,(1,1.12,.9));sp((0,1.18,.05),.62);[sp((q*.48,1.66,0),.22) for q in(-1,1)];sp((0,1.05,.55),.28,M_('bear2',(.50,.36,.18),.95,20,6.,(.3,.2,.1),.5));sp((0,1.12,.81),.085,dk);[sp((q*.24,1.32,.56),.065,dk) for q in(-1,1)];[sp((q*.78,.28,.25),.30,br,(1.3,.8,.8)) for q in(-1,1)];[sp((q*.45,-.82,.42),.34,br,(.9,.9,1.4)) for q in(-1,1)]
        q=Mesh();s.suit(q,(0,0,0),0,0);upmats();s.obj=[m.up()];s.bear=b.done().up();s.case=q.done().up();s.obj+=[s.bear,s.case];s.pp={};s.I=[Inst(A_('MO'),24),Inst(A_('KI'),48),Inst(A_('OL'),72),Inst(A_('FA'),96,{2:(.10,.14,.08)}),Inst(A_('W2'),120)];s.cast=s.I
    def xf(s,o,M):Rt.xform(o,P(xfm(M)),P(xfm(s.pp.get(o,M))));s.pp[o]=M
    def frame(s,t):
        s.fov=33.;setlights([L_rect((62,26,40),(68,10,0),14,14,np.array([1.,.95,.88])*2.6)],s.sd,np.array([1.,.90,.74])*4.0,.007);s.glob=dict(fog=.00022,fogc=(.55,.61,.66),far=30000.,env=1.);mo,ki=s.I[0],s.I[1];g=np.array([0,1.5,0]);yw=.10+np.pi*.0
        ac=ki.a;tb=E5((t-1.25)/.8);pk=stand(ac,np.array([69.6,1.5,-.2]),.05,t,2,.7,-.7);Y=yawm(.05);bc=pk.pos+Y@np.array([.55,7.0+.05*np.sin(t*2),1.75]);hand(ac,pk,'L',bc+Y@np.array([.72,-.15,.42]),Y@nz([-.95,.20,.30]),Y@nz([-.1,0,-1]),(.8,-.6,-.2),None);pk.curl['L']=1.6;tip=None
        cp=np.array([60.,13,40]);far=np.array([95.,34,60]);pk.look=key(t,[(0,(66,13,20)),(1.1,(66,13,20)),(1.75,far),(4,far)]);pk.lookw=.72;pk.ex=mixex((WORRY,.95),({'mouth-open':.06},1))
        ac=mo.a;pm=stand(ac,np.array([65.9,1.5,-.9]),.22,t,5,.85,-.85);Ym=yawm(.22);pm.spine[0]+=4;pm.spine[2]-=3;wp=np.array([68.15,1.5+6.55,.75]);hand(ac,pm,'L',wp+[0,.35,0],nz(np.array([.25,-1,.12])),nz(np.array([-.9,-.1,-.2])),None,None);pm.curl['L']=2.3;hand(ki.a,pk,'R',wp+np.array([-.10,-.18,.22]),nz(np.array([-.30,1.,.02])),nz(np.array([.75,.3,-.3])),(-.8,-.5,-.3),None);pk.curl['R']=2.2
        hk=np.array([69.6,12.6,1.]);pm.look=key(t,[(0,hk),(1.5,hk),(2.1,(52,18,60)),(4,(52,18,60))]);pm.lookw=.72;pm.ex=mixex((WORRY,1.0),({'mouth-open':.05,'mouth-corner-puller':.10*(1-E((t-1.4)/.5))},1));pm.arm['R']=(16,0,6);pm.curl['R']=3.;ki.set(pk,True);mo.set(pm,True);s.xf(s.bear,mtx(bc,4,-6,5));s.xf(s.case,mtx(mo.joint('finger3-1.R')+np.array([0,-.5,0]),10,1.2*np.sin(t*1.7)))
        for i,(x,z,v,of) in enumerate(((84,46,8.,3),(60,-44,7.5,0),(88,-70,8.,5))):I=s.I[2+i];p=walk(I.a,t,lambda q,x=x,z=z:(np.array([x,z-q]),np.pi),v,6.6,of,seed=i,arms=.8);p.pos[1]=1.5;[p.foot[d].__setitem__('p',p.foot[d]['p']+np.array([0,1.5,0])) for d in'LR'];I.set(p)
        s.I[2].on=False;k=t/3.05;e=np.array([66.6+1.0*k,12.6-.3*k,29.0-3.6*k]);h=(mo.headpt()*.45+ki.headpt()*.55);s.foc=float(np.linalg.norm(e-h))-.5;return cam(e,np.array([68.05,14.0,0]),s.fov-5)
class Empty(Town):  # 19
    bloom=.35;ex=.95;sat=1.14;ap=.03;tint=(1.,1.,1.)
    def build(s):
        s.cast=[];s.sd=nz(np.array([-.62,.30,-.30]));setsky(dsky((.17,.25,.36),(.58,.52,.45),s.sd,(1.,.72,.42),.62,(.66,.58,.50),12,(.10,.10,.07)));m=Mesh();sq=M_('sq',(.22,.215,.20),.85,22,20.,(.07,.085,.035),.8);gr=M_('dry',(.13,.12,.05),.95,26,.3,(.08,.10,.03));m.quad((-3000,-.3,2000),(6000,0,0),(0,0,-6000),gr);m.quad((-260,.05,460),(520,0,0),(0,0,-620),sq);f,w,c,R,Y=ferris();m.inst(f,(0,0,-60));s.Y=Y;s.R=R
        bl=block(720,9,(.34,.33,.30),(.17,.22,.22),1.);b2=block(540,9,(.35,.32,.27),(.26,.17,.10),1.);m.inst(bl,(-560,0,-760),12);m.inst(b2,(260,0,-900),-6);m.inst(bl,(1020,0,-640),-35);m.inst(block(600,16,(.35,.34,.31),(.2,.24,.24),1.),(-60,0,-1500),0)
        T=[leaf_tree(q,h,b_,n) for q,h,b_,n in((11,105,.5,5200),(12,84,.5,4300),(13,125,1.,6800),(14,60,.5,2600))];g=np.random.default_rng(5)
        for k in range(150):
            x,z=g.uniform(-800,800),g.uniform(-720,160)
            if abs(x)<135 and z>-300 or abs(x)<60:continue
            m.inst(T[g.integers(4)],(x,0,z),g.uniform(0,360),g.uniform(.6,1.25))
        for x,z,q in((-96,215,.8),(104,190,.95),(-150,60,1.1),(150,20,1.15),(-62,330,.35),(70,345,.42)):m.inst(T[int(abs(x))%4],(x,0,z),x,q)
        # a doll-sized clue of the people who left
        q=M_('sc0',(.16,.07,.035),.4);s.suit(m,(13,4.2,372),58,0);s.nf=m;up0=m.n;grass(m,52000,-170,170,-40,425,5.5,3,.8,lambda x,z:((np.minimum((x%20),(z%20))<(1.2+5*np.maximum(0,np.sin(x*.05)*np.sin(z*.043+1))))|(np.abs(x)>95+20*np.sin(z*.03)))&(np.hypot(x-24,z-440)>30));m.grat=up0;m.done();grassfix(m);upmats();s.obj=[m.up()];s.w=w.up();s.cb=[c.up() for _ in range(20)];s.obj+=[s.w]+s.cb;s.pv={}
    def frame(s,t):
        s.fov=53.;a=np.radians(7+1.3*np.sin(t*.6));C=np.array([0,s.Y,-60.])
        def put(o,M):Rt.xform(o,P(xfm(M)),P(xfm(s.pv.get(o,M))));s.pv[o]=M
        put(s.w,mtx(C,0,0,np.degrees(a)))
        for k,o in enumerate(s.cb):q=a+k*np.pi/10;put(o,mtx(C+[np.cos(q)*s.R,np.sin(q)*s.R,0],9*k,0,3.5*np.sin(t*1.1+k*1.7)))
        setlights([],s.sd,np.array([1.,.66,.38])*3.6,.012);s.glob=dict(fog=.00030,fogc=(.46,.44,.41),far=30000.,env=1.);s.am=(*s.sd,1.,.72,.48,.28,.26,.24);g=np.random.default_rng(6)
        for i in range(34):a_=(t*.07+g.random())%1;s.puf.append(PF((g.uniform(-420,420)+40*a_,10+14*g.random(),g.uniform(-420,200)),60+40*g.random(),.08*np.sin(np.pi*a_),0,(.66,.56,.44),i*2.1,t*.12+i,.30,1.,2.0,.55))
        for i in range(90):  # leaves and seeds adrift
            u=(t*.12+g.random())%1;x=g.uniform(-60,50)+45*u+3*np.sin(t*2+i);y=(1-u)*34+1.2*np.sin(t*3+i*2);z=g.uniform(250,420);s.stk.append([x,y,z,x-.8,y+.35,z,.10+.10*g.random(),.42,.30,.12,.8])
        k=E(t/3.2)*.5+.5*t/3.2;s.foc=300.;return cam(np.array([26-10*k,11+17*k,452-24*k]),np.array([-2,98+6*k,-60]),s.fov)

SHOTS=[(CUT[0],CUT[1],Btn),(CUT[1],CUT[2],Expl),(CUT[2],CUT[3],Wide),(CUT[3],CUT[4],Dyat),(CUT[4],CUT[5],Akim),(CUT[5],CUT[6],Topt),(CUT[6],CUT[7],Power),(CUT[7],CUT[8],Unst),(CUT[8],CUT[9],Order),(CUT[9],CUT[10],Hit_),(CUT[10],CUT[11],Rods),(CUT[11],CUT[12],Hall),(CUT[12],CUT[13],LidOut),(CUT[13],CUT[14],Fire),(CUT[14],CUT[15],Crew),(CUT[15],CUT[16],Comm),(CUT[16],CUT[17],Heli),(CUT[17],CUT[18],Street),(CUT[18],CUT[19],Board),(CUT[19],CUT[20],Empty)]
