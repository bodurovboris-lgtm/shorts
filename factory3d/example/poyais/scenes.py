"""the twelve scenes of the Poyais story. scene(u,d,t) -> (Frame, overlays)
u = seconds into the scene, d = scene length, t = seconds into the video"""
from sets import *
# ---------------- 0: the hook ----------------
def s0(u,d,t):
    F=Frame(None,t)
    pts=london(F,t)
    push=eio(u/1.5)
    c=cam((0,lerp(2.3,1.42,push),0),lerp(25,15.2,push)-.5*prog(u,1.5,d-1.5),yaw=lerp(.34,0,push)+.03*math.sin(u*.7),pitch=lerp(.02,.035,push),t=t)
    F.env=london_env(t,pts,**c,horizon=.62)
    un=eio(prog(u,1.02,.62));w=lerp(.16,2.35,un)
    e=mix(u,[(0,'smirk'),(.45,'sly'),(1.2,'pitch'),(1.95,'grin')])
    tip=kf(u,[(0,0),(.22,0),(.55,1),(.8,1),(1.05,0)])
    look=kf(u,[(0,(0,0)),(1.0,(0,0)),(1.25,(0,-.3)),(1.9,(0,-.3)),(2.2,(0,0))])
    mz=1.48;my=-.86
    if u<.98:
        arms=dict(R=dict(at=tuple(kf(u,[(0,(1.45,-2.3,.3)),(.22,(1.7,-.6,1.0)),(.52,(.98,2.0,1.02)),(.8,(.98,2.0,1.02))])),hand='grip',f=tuple(kf(u,[(0,(0,-1,0)),(.52,(-.8,.55,-.25))])),palm=(0,-.3,-1),thumb=(-.3,-1,0),pole=(1,-.3,.2)),
                  L=dict(at=(-1.5,-2.2,.4)))
    else:
        k=eio(prog(u,.98,.3));a=hold_sides(w/2,my,mz)
        for key,fr in(('R',(.98,2.0,1.02)),('L',(-1.5,-2.2,.4))):a[key]['at']=tuple(V(*fr)*(1-k)+V(*a[key]['at'])*k)
        arms=a
    out=character(F,'gent',np.eye(4),t,e,turn=kf(u,[(0,-.28),(.9,.05),(1.7,.16),(2.6,-.1),(d,.06)]),nod=.1*tip-.03,tilt=kf(u,[(0,.05),(2,-.06)]),
        look=look,arms=arms,legs=True,hat_off=(.05*tip,.34*tip,.1*tip),hat_rot=-.16*tip)
    if u>1.0:mapsheet(F,T(0,my,mz)@Rz(.015*math.sin(t*2.3)),w,1.56,'map')
    ov=[('title','HE SOLD',185,190,CREAM,pop(u,.05),-.02),('title','PARADISE',385,205,GOLD,pop(u,.32),-.02),('stamp','LONDON, 1822',790,580,70,pop(u,1.75),.08),('motes',t,22)]
    return F,ov
def s1(u,d,t):
    F=Frame(None,t);harbor(F,t)
    c=cam((0,1.1,0),lerp(14.2,11.8,eio(u/d)),yaw=lerp(-.22,.12,ease(u/d)),pitch=.04,t=t)
    F.env=sunset_env(t,**c)
    e=mix(u,[(0,'smirk'),(.7,'pitch'),(1.55,'grin'),(2.55,'sly'),(3.15,'grin')])
    wv=math.sin(t*9)*.22*ease((u-.5)/.3)*(1-ease((u-1.9)/.3))
    chest=ease((u-2.1)/.4)
    rat=V(*kf(u,[(0,(1.45,-1.9,.6)),(.55,(1.45,.35,1.0)),(2.05,(1.45,.35,1.0)),(2.55,(.55,-1.25,1.05))]))+V(wv,0,0)*(1-chest)
    rf=V(wv*1.4,1,0)*(1-chest)+V(-1,.35,0)*chest
    mc=(-1.02,-.72+.04*math.sin(t*2),1.45)
    arms=dict(L=dict(at=(mc[0]+.05,mc[1]-.66,1.33),hand='grip',f=(.1,1,0),palm=(0,0,1),thumb=(1,0,.3),pole=(-1,-.8,-.2)),
              R=dict(at=tuple(rat),hand='open' if chest<.5 else 'relax',f=tuple(rf),palm=tuple(V(0,0,1)*(1-chest)+V(0,0,-1)*chest),thumb=(-1,0,0),pole=(1,-.7,-.1)))
    out=character(F,'gent',np.eye(4),t,e,turn=kf(u,[(0,.34),(.8,-.16),(1.7,0),(2.8,.14)]),nod=kf(u,[(0,0),(1.5,0),(1.7,.1),(2.0,0)]),tilt=kf(u,[(0,-.05),(1.6,.08),(3,-.03)]),
        arms=arms,legs=True,wink=ease((u-2.62)/.07)*(1-ease((u-2.98)/.12)),hat_rot=-.05)
    mapsheet(F,T(*mc)@Rz(.1+.02*math.sin(t*2))@Ry(.18),1.15,.84,'poyais')
    ov=[('title','POYAIS',240,250,GOLD,pop(u,.45),-.02),('stamp','GREGOR MacGREGOR',540,1300,82,pop(u,1.75),-.035,(31,53,102)),('motes',t,30,(255,214,140))]
    return F,ov
def s2(u,d,t):
    F=Frame(None,t);court(F,t)
    c=cam((0,1.0,0),lerp(14.8,13.0,eio(u/d)),yaw=lerp(.14,-.1,ease(u/d)),pitch=-.07,t=t)
    F.env=E(**c,sky=((.1,0,.05),(.2,.02,.08),(.3,.05,.1)),keydir=(-.45,.65,.62),key=(2.3,1.8,1.3),fill=(.3,.16,.34),rim=(2.0,1.25,.35),amb=(.3,.18,.24),
        points=[((-4.5,3.5,1.0),(1.6,1.0,.45),3.5),((4.5,2.0,-3),(1.5,.5,.3),3.0)],ap=20,fog0=30,fog1=60,fogmax=.2,vignette=.55)
    drop=prog(u,.02,.42);bounce=(1-min(1,drop*1.6))**2*2.3+(math.sin(prog(u,.3,.35)*math.pi)*.16 if u>.3 else 0)
    e=mix(u,[(0,'neutral'),(.4,'smirk'),(1.0,'sly'),(1.5,'grin')])
    wv=math.sin(t*7.5)*.18
    lift=back(prog(u,.12,.5),1.2)
    hx,hy,hz=-1.55,lerp(-1.7,-.75,lift),1.15
    arms=dict(L=dict(at=(hx,hy,hz),hand='grip',f=(1,0,-.15),palm=(0,0,1),thumb=(0,1,0),pole=(-1,-.8,-.2)),
              R=dict(at=(1.55+wv,lerp(-1.6,.45,lift),.95),hand='open',f=(wv*1.7,1,0),palm=(-.35,0,1),thumb=(-1,0,0),pole=(1,-.6,-.1)))
    out=character(F,'prince',np.eye(4),t,e,turn=math.sin(t*1.5)*.2,nod=-.09+.08*(1-drop),tilt=kf(u,[(0,0),(1.2,.07)]),arms=arms,legs=True,hat_off=(0,bounce,0),look=(0,-.05))
    F.add('scepter',T(hx+.27,hy+.22,hz+.1)@Rz(.1+.03*math.sin(t*2))@S(1.05),'prince')
    ov=[('title','THE “PRINCE”',185,165,CREAM,pop(u,.1),-.02),('title','OF POYAIS',370,190,GOLD,pop(u,.35),-.02),('motes',t,26,(255,226,140),.8)]
    for i,(x,y,s_,a) in enumerate(((180,640,44,.3),(900,760,56,.6),(130,1150,36,.95),(960,1250,40,1.2),(760,520,30,1.45))):
        ov.append(('sparkle',x,y,s_,math.sin(prog(u,a,.55)*math.pi)))
    return F,ov
def s3(u,d,t):
    F=Frame(None,t);z=[.05,d*.27,d*.52]
    paradise(F,t,rise=prog(u,z[2]-.25,1.1))
    c=cam((lerp(.5,-.1,ease(u/d)),.9,0),lerp(19.8,17.8,eio(u/d)),yaw=lerp(.14,-.06,ease(u/d)),pitch=.05,t=t)
    F.env=day_env(t,**c,focus=c['eye'][2],ap=9)
    e=mix(u,[(0,'pitch'),(z[1],'grin'),(z[2],'pitch'),(d-.5,'grin')])
    hand=V(*kf(u,[(0,(-.2,-1.5,1.4)),(.45,(-2.4,-.4,.9)),(z[1],(-2.5,-1.0,1.0)),(z[1]+.5,(-2.6,-1.35,.9)),(z[2],(-2.6,-1.0,.9)),(z[2]+.45,(-2.45,.45,.5))]))
    arms=dict(L=dict(at=tuple(hand),hand='open',f=tuple(nz(hand-V(-1,-.6,0))),palm=(0,.55,1),thumb=(0,1,0),pole=(-.4,-1,-.4)),
              R=dict(at=(1.55,-1.5,.7),hand='relax',pole=(1,-.3,-.7)))
    root=T(1.2,-1.45,.6)@Ry(-.22)@S(.74)
    character(F,'gent',root,t,e,turn=kf(u,[(0,0),(.5,-.45),(z[1],.05),(z[2],-.1),(z[2]+.5,-.4)]),nod=-.02,arms=arms,legs=True,talk=(u<d-.45 and int(u*3)%4!=3))
    ov=[]
    if u>z[1]:
        r=np.random.default_rng(11)
        for i in range(46):
            x=r.uniform(-6,5.5);zz=r.uniform(-5,2.5);ph=r.uniform(0,1);sp=r.uniform(5,8)
            y=9-((u-z[1])*sp+ph*5)
            if y>GY:prop(F,'coin',(x,y,zz),r.uniform(1.0,1.6),ry=t*5+i,rx=t*3+i*2,cast=False)
        for i,(x,y) in enumerate(((230,1180),(820,1100),(420,1320),(660,980),(140,860))):
            ov.append(('sparkle',x,y,40,math.sin(prog(u,z[1]+i*.13,.6)*math.pi)))
    ov+=[('title','RICH SOIL',190,175,(190,255,140),pop(u,z[0]),-.04),('title','GOLD RIVERS',375,165,GOLD,pop(u,z[1]),.03),('title','A CAPITAL CITY',550,128,CREAM,pop(u,z[2]),-.02)]
    return F,ov
def s4(u,d,t):
    F=Frame(None,t);f=eio(prog(u,.22,1.25))
    mixc=lambda a,b:tuple(np.array(a)*(1-f)+np.array(b)*f)
    paradise(F,t,fall=f,p='lush' if u<.55 else 'dead')
    shake=.06*(1-prog(u,.9,.6))*prog(u,.1,.2)
    c=cam((lerp(-.1,.45,f),.9,0),lerp(17.8,15,eio(u/d)),yaw=-.08,pitch=.05,t=t,shake=shake)
    F.env=day_env(t,**c,sky=(mixc((.14,.42,.86),(.09,.1,.14)),mixc((.44,.74,.98),(.22,.24,.28)),mixc((1,.93,.74),(.46,.45,.42))),
        key=mixc((2.4,2.0,1.45),(.9,.95,1.1)),fill=mixc((.3,.42,.66),(.14,.18,.26)),rim=mixc((1.6,1.0,.45),(.6,.7,.9)),amb=mixc((.34,.46,.62),(.18,.21,.28)),
        fog=mixc((.72,.86,.95),(.42,.44,.45)),fog0=lerp(30,16,f),fog1=lerp(140,80,f),clouds=.8+.2*f,sun=0 if f>.5 else 1,moon=(905,640,70*(1-f)),
        sat=lerp(1.08,.62,f),focus=c['eye'][2],ap=9,flash=.5*(1-prog(u,0,.14)))
    e=mix(u,[(0,'grin'),(.3,'o'),(.75,'sly')])
    character(F,'gent',T(1.2,-1.45,.6)@Ry(-.22)@S(.74),t,e,turn=kf(u,[(0,-.3),(.4,-.6),(1.0,.2)]),nod=.04*f,
        look=tuple(kf(u,[(0,(0,0)),(.4,(-.25,0)),(1.0,(0,0))])),legs=True,arms=dict(
        L=dict(at=tuple(kf(u,[(0,(-2.45,.45,.5)),(.6,(-.35,-1.4,1.1))])),hand='relax',f=(1,0,0),palm=(0,0,-1),pole=(-1,-.5,-.2)),
        R=dict(at=tuple(kf(u,[(0,(1.55,-1.5,.7)),(.6,(.3,-1.55,1.15))])),hand='relax',f=(-1,0,0),palm=(0,0,-1),pole=(1,-.5,-.2))))
    ov=[('title','NONE OF IT',300,215,CREAM,pop(u,.45),-.03),('title','EXISTED.',555,285,RED,pop(u,.8),-.03),('motes',t,int(30*f)+1,(190,190,190),.5,-60)]
    return F,ov
def s5(u,d,t):
    F=Frame(None,t);bankhall(F,t)
    k=eio(u/d)
    c=cam((lerp(-.2,.15,k),lerp(.75,.95,k),-1.6),lerp(17.6,15.6,k),yaw=lerp(.4,-.12,k),pitch=lerp(.1,.045,k),t=t)
    F.env=bank_env(t,**c,focus_at=(0,0,.4),ap=12)
    waver(F,'banker',(-.98,0,1.0),.22,t,.3,'L',mix(u,[(0,'happy'),(2.2,'grin')]))
    waver(F,'lady',(1.12,0,-.9),-.25,t,2.1,'R',mix(u,[(0,'grin'),(1.6,'happy')]),turn=-.1)
    waver(F,'old',(-1.45,0,-3.6),.2,t,4.0,'L',mix(u,[(0,'happy'),(2.8,'o'),(3.4,'happy')]))
    waver(F,'settler',(1.55,0,-6.2),-.2,t,5.2,'R',expr('happy'))
    waver(F,'woman',(-.9,0,-8.8),.12,t,1.4,'L',expr('grin'))
    waver(F,'gent',(1.0,0,-11.6),-.1,t,3.1,'R',expr('grin'),note=False)
    money(F,t,34)
    ov=[('title','THEY LINED UP',250,160,CREAM,pop(u,.1) if u<d*.44 else 0),('title','£200,000',250,250,GOLD,pop(u,d*.45),-.02),('title','IN BONDS',470,170,CREAM,pop(u,d*.62),-.02),('motes',t,24,(255,214,140))]
    return F,ov
# ---------------- 6: savings for paper ----------------
def s6(u,d,t):
    F=Frame(None,t);bankhall(F,t,sign=False)
    k=eio(prog(u,.55,1.25))
    c=cam((0,lerp(.35,.25,u/d),.5),lerp(16.8,15.2,eio(u/d)),yaw=lerp(-.2,.14,ease(u/d)),pitch=.06,t=t)
    F.env=bank_env(t,**c,ap=13)
    prop(F,'counter',(0,GY,1.15),(1.0,2.05,1.0))
    for i,(x,h) in enumerate(((1.75,5),(2.1,3),(-2.3,2))):
        for j in range(h):prop(F,'coin',(x,GY+2.72+j*.075,1.35),.95,rx=math.pi/2,rz=i+j)
    prop(F,'candle',(2.45,GY+3.45,.85),.9)
    pouch_from,pouch_to=V(-.62,-1.05,1.75),V(.72,-1.2,1.75)
    deed_from,deed_to=V(.55,-.15,1.6),V(-.75,-.55,1.85)
    pp=pouch_from*(1-k)+pouch_to*k+V(0,math.sin(k*math.pi)*.5,0)
    dp=deed_from*(1-k)+deed_to*k+V(0,math.sin(k*math.pi)*.35,.25*math.sin(k*math.pi))
    wroot=T(-1.28,0,.1)@Ry(.42)
    wt=np.linalg.inv(wroot)@np.array([*(pp if k<.5 else dp),1])
    arms=dict(R=dict(at=(wt[0]-.28,wt[1]-.38,wt[2]-.1),hand='grip',f=(1,.45,0),palm=(0,0,1),thumb=(0,1,.3),pole=(.4,-1,-.4)))
    character(F,'woman',wroot,t,mix(u,[(0,'smile'),(1.3,'happy'),(d*.66,'worry')]),turn=kf(u,[(0,.28),(1.2,.34),(2.3,.05),(3.0,-.22)]),nod=kf(u,[(0,0),(2.2,0),(2.6,.12)]),arms=arms,legs=True,look=(.25,-.15))
    groot=T(1.32,.15,-.25)@Ry(-.4)
    gt=np.linalg.inv(groot)@np.array([*(dp if k<.5 else pp),1])
    garms=dict(L=dict(at=(gt[0]+.3,gt[1]-(.62 if k<.5 else .45),gt[2]-.12),hand='grip',f=(-1,.5,0),palm=(0,0,1),thumb=(0,1,.3),pole=(-.4,-1,-.4)),
               R=dict(at=tuple(kf(u,[(0,(1.45,-2.2,.3)),(1.8,(1.45,-2.2,.3)),(2.3,(.9,-1.0,1.0))])),hand='relax',pole=(1,-.6,-.3)))
    character(F,'gent',groot,t,mix(u,[(0,'pitch'),(1.0,'smirk'),(1.9,'grin'),(2.8,'sly')]),turn=kf(u,[(0,-.3),(1.6,-.3),(2.6,.05)]),arms=garms,legs=True,talk=u<1.0,look=(-.22,-.1))
    character(F,'child',T(-.3,-2.15,2.75)@Ry(.25)@S(.56),t,mix(u,[(0,'happy'),(2.6,'o')]),turn=kf(u,[(0,-.2),(.7,.4),(1.9,.45),(2.3,-.15)]),nod=-.12,legs=True,look=(.1,.3))
    prop(F,'pouch',tuple(pp),.6,rz=math.sin(k*math.pi)*-.5)
    F.add('scroll',T(*dp)@Rz(.08-.14*k)@Ry(.12)@S(.88,1.15,1),'base',tex='deed')
    ov=[('title','LIFE SAVINGS',210,180,CREAM,pop(u,.15),-.02),('title','FOR PAPER',400,200,GOLD,pop(u,d*.52),-.02),('motes',t,18,(255,214,140))]
    if .9<u<1.9:
        for i,(x,y) in enumerate(((560,1290),(700,1180),(440,1210))):ov.append(('sparkle',x,y,30,math.sin(prog(u,1.0+i*.18,.5)*math.pi)))
    return F,ov
def s7(u,d,t):
    F=Frame(None,t);SY=-3.0;amp=1.55
    F.add('sea',T(0,SY,0),'base',deform=2,cast=False,prm=(amp,0,0,0))
    x=lerp(-1.5,.7,u/d);y=SY+seawave(x,0,t,amp)*.55+.55
    rz=(seawave(x+1.5,0,t,amp)-seawave(x-1.5,0,t,amp))*.11;rx=math.sin(t*1.9)*.07
    M=T(x,y,0)@Ry(-.5)@Rz(rz)@Rx(rx)@S(1.12)
    F.add('ship',M,'base')
    for mx_,my_,w,h in((-.9,4.55,2.9,1.25),(-.9,2.6,3.4,.82),(1.3,3.95,2.6,1.1),(1.3,2.25,3.0,.72)):
        F.add('sail',M@T(mx_,my_,0)@Ry(.15)@S(1,h,w/2.6),'base',deform=4,prm=(mx_+my_,0,0,0))
    for mx_,my_ in((-.9,5.55),(1.3,4.95)):F.add('flag',M@T(mx_,my_-.1,0)@Ry(math.pi)@S(.75,.55,1),'base',tex='flag',deform=1)
    for i,(who,px,pz) in enumerate((('settler',-1.9,.55),('woman',-.25,.7),('child',.45,.75),('banker',2.0,.55),('lady',2.75,.4))):
        sc=.2 if who!='child' else .15
        root=M@T(px,.12+px*px*.045+5.2*sc+abs(math.sin(t*3+i))*.04,pz)@Ry(.4)@S(sc)
        character(F,who,root,t,expr('worry' if i%2==0 else 'smile' if u<1.5 else 'o'),turn=math.sin(t*1.4+i)*.4,arms=dict(R=dict(at=(1.6,.6+math.sin(t*6+i)*.3,.6),hand='open',f=(0,1,0),palm=(0,0,1))) if i in(2,) else None,legs=True,seed=i*.21)
    c=cam((.2,y+2.0,0),lerp(23,20,eio(u/d)),yaw=lerp(-.22,.16,ease(u/d)),pitch=.1,t=t)
    c['roll']=math.sin(t*1.3)*.03
    flash=max(0,1-abs(u-.95)/.09)*.3+max(0,1-abs(u-1.12)/.06)*.2+max(0,1-abs(u-2.55)/.09)*.3
    F.env=E(**c,sky=((.04,.05,.12),(.12,.13,.25),(.3,.3,.42)),horizon=.47,clouds=1.0,drift=.09,keydir=(-.55,.5,.66),key=(1.5,1.55,1.8),fill=(.14,.22,.42),rim=(1.1,1.25,1.7),
        amb=(.26,.3,.46),gnd=(.08,.1,.16),fog=(.17,.19,.31),fog0=28,fog1=75,fogmax=.85,ap=8,flash=flash,points=[((x-2.6,y+1.6,1.6),(2.2,1.3,.5),1.8),((x+2.9,y+1.2,1.6),(2.0,1.2,.5),1.6)],shadow_at=(x,y+1.5,0),shadow_size=8)
    ov=[('rain',t,330,.36),('title','≈ '+str(round(250*ease((u-.2)/1.6))),280,280,GOLD,pop(u,.1)),('title','SETTLERS',515,185,CREAM,pop(u,.35))]
    return F,ov
def s8(u,d,t):
    F=Frame(None,t);jungle(F,t,p='jungle')
    pull=eio(prog(u,d*.6,d*.32))
    c=cam((0,lerp(.35,1.2,pull),lerp(0,-2,pull)),lerp(19.6,28,pull)-.6*prog(u,0,d*.6),yaw=lerp(-.14,.08,ease(u/d)),pitch=lerp(.03,.2,pull),t=t)
    F.env=haze_env(t,**c,focus_at=(0,.5,.5),ap=lerp(15,6,pull))
    sh=ease((u-.55)/.2);jump=math.sin(prog(u,.55,.45)*math.pi)*.4*sh
    for who,x,yaw,side,ph,t0 in(('settler',-1.35,.2,-1,0,.55),('woman',1.4,-.2,1,2,.75)):
        sh=ease((u-t0)/.22);jump=math.sin(prog(u,t0,.45)*math.pi)*.38
        tremble=math.sin(t*34+ph)*.025*sh
        look_t=math.sin((u-1.4)*2.1+ph)*ease((u-1.4)/.4)
        lo=(side*1.42,-2.45,.2);up=(side*(1.12+tremble),-.05,1.0)
        hand=tuple(V(*lo)*(1-sh)+V(*up)*sh)
        arms={k:dict(at=(sg*abs(hand[0]),hand[1],hand[2]),hand='open' if sh>.5 else 'relax',f=tuple(V(0,-1,0)*(1-sh)+V(sg*.15,1,0)*sh),palm=tuple(V(-sg,0,0)*(1-sh)+V(0,0,1)*sh),thumb=(-sg,0,.3),pole=(sg,-.7,-.3)) for k,sg in(('L',-1),('R',1))}
        character(F,who,T(x*.93,jump-.15,.4)@Ry(yaw)@S(.95),t,mix(u,[(0,'neutral'),(t0,'shock'),(d*.7,'worry')]),turn=-yaw+look_t*.6,nod=-.02,look=(look_t*.25,-.1*sh),arms=arms,legs=True,seed=ph*.17)
    prop(F,'suitcase',(-2.2,GY+.68,2.2),1.15,ry=.35);prop(F,'suitcase',(2.35,GY+.62,2.0),1.05,ry=-.45,p='dead');prop(F,'suitcase',(2.3,GY+1.65,1.95),.75,ry=-.2)
    # the sign that promised a port
    prop(F,'plank',(.15,GY+.9,2.3),(.2,2.2,.2),rz=.22)
    F.add('quad',T(-.1,GY+2.0,2.46)@Rz(.3+.03*math.sin(t*3))@S(1.7,.66,1),'base',tex='port')
    only=d*.7
    ov=[('motes',t,30,(230,255,170),.5,14)]
    if u<only:
        ov+=[('stamp','NO PORT',310,235,112,pop(u,d*.13),-.08),('stamp','NO ROADS',735,405,112,pop(u,d*.33),.07),('stamp','NO CITY',430,575,112,pop(u,d*.5),-.04)]
    ov+=[('title','ONLY',250,200,CREAM,pop(u,only)),('title','JUNGLE.',480,280,(125,255,176),pop(u,only+.15))]
    return F,ov
def s9(u,d,t):
    F=Frame(None,t);jungle(F,t,p='night',dense=.7,ring=False)
    k=eio(u/d)
    dim=1-.72*ease((u-1.7)/1.7);fl=(.86+.09*math.sin(t*13)+.05*math.sin(t*29))*dim
    lx,ly,lz=.75,GY+2.12,1.8
    c=cam((lerp(.1,.45,k),GY+2.4,0),lerp(19,15,k),yaw=lerp(.2,-.08,k),pitch=lerp(.2,.14,k),t=t)
    F.env=E(**c,sky=((.015,.03,.09),(.05,.09,.2),(.12,.2,.3)),horizon=.3,stars=1.0,moon=(190,330,56),clouds=.55,drift=.02,keydir=(-.55,.6,.45),key=(.42,.55,.95),
        fill=(.05,.09,.2),rim=(.45,.65,1.2),amb=(.09,.13,.26),gnd=(.03,.04,.06),fog=(.07,.12,.2),fog0=20,fog1=55,fogmax=.8,ap=12,focus_at=(0,GY+1.5,1),
        points=[((lx,ly+.25,lz+.45),(4.6*fl,2.4*fl,.85*fl),2.3*(.6+.4*dim))],shadow_at=(0,GY+1,0),shadow_size=8,exposure=1.08-.22*ease((u-1.7)/1.7))
    prop(F,'tent',(-1.7,GY,-1.6),1.55,ry=.42,p='night')
    prop(F,'crate',(lx,GY+.6,lz),.85,ry=.5);prop(F,'lantern',(lx,ly-.35,lz),1.1,cast=False)
    prop(F,'suitcase',(2.35,GY+.6,.7),1.0,ry=-.4);prop(F,'suitcase',(2.5,GY+1.55,.65),.7,ry=-.1,rz=.05,p='dead')
    prop(F,'barrel',(3.0,GY+.78,-1.1),1.0)
    # an empty savings pouch and a land deed left on the ground
    prop(F,'pouch',(-1.3,GY+.3,2.9),.62,rz=1.25,ry=.4)
    F.add('scroll',T(.05,GY+.07,3.7)@Ry(.45)@Rx(-math.pi/2)@S(1.25,1.6,.6),'base',tex='deed')
    ov=[('rain',t,210,.26),('motes',t,22,(190,255,120),.7,8,9),('title','MORE THAN HALF',300,160,CREAM,pop(u,d*.48),-.02),('title','DIED.',540,260,RED,pop(u,d*.62),-.02)]
    return F,ov
# ---------------- 10: open again ----------------
def s10(u,d,t):
    F=Frame(None,t);pts=london(F,t,lamps=False)
    prop(F,'house1',(.9,GY,-6.2),2.1,prm=(0,.12,0,0))
    k=eio(u/d)
    c=cam((lerp(-.15,.1,k),1.3,0),lerp(17.5,15.6,k),yaw=lerp(-.18,.06,k),pitch=.02,t=t)
    F.env=london_env(t,[((-3.5,1.5,2.5),(2.0,1.2,.5),2.6),((1.0,-2,-3.8),(2.6,1.6,.6),2.6)],**c,focus_at=(0,0,.5),ap=11)
    prop(F,'plank',(0,4.55,-3.4),(5.5,1.62,.25));F.add('quad',T(0,4.55,-3.24)@S(5.2,1.36,1),'base',tex='office')
    sw=math.sin(t*5.5)*.22*math.exp(-u*.9)+math.sin(t*2)*.02
    H=T(-1.55,3.05,.35)@Rz(sw)
    for s_ in(-.75,.75):F.add('roller',H@T(s_,-.27,0)@S(.5,.5,.5),'base')
    F.add('plank',H@T(0,-1.02,0)@S(2.08,1.0,.14),'base');F.add('quad',H@T(0,-1.02,.09)@S(1.94,.86,1),'base',tex='open')
    pt=back(prog(u,.55,.42),1.3)
    hand=tuple(V(1.45,-2.3,.3)*(1-pt)+V(1.5,.95+math.sin(t*6)*.08,.9)*pt)
    character(F,'gent',T(.45,-.2,0)@Ry(-.08),t,mix(u,[(0,'pitch'),(.7,'grin'),(2.3,'sly')]),turn=kf(u,[(0,0),(.55,0),(.85,.32),(1.9,.32),(2.3,-.04)]),nod=kf(u,[(0,0),(.9,-.1),(2,-.1),(2.3,.03)]),
        look=tuple(kf(u,[(0,(0,0)),(.6,(0,0)),(.9,(.25,.2)),(1.9,(.25,.2)),(2.2,(0,0))])),talk=u<.75,legs=True,wink=ease((u-2.45)/.07)*(1-ease((u-2.8)/.1)),
        arms=dict(R=dict(at=hand,hand='point' if pt>.5 else 'relax',f=tuple(V(0,-1,0)*(1-pt)+V(-.1,1,-.15)*pt),palm=(0,0,1),thumb=(-1,0,0),pole=(1,-.6,-.1)),
                  L=dict(at=(-.55,-1.55,1.15),hand='relax',f=(1,.3,0),palm=(0,0,-1),pole=(-1,-.5,-.1))))
    ov=[('title','HE TRIED',1385,190,CREAM,pop(u,.2)),('title','AGAIN.',1580,235,RED,pop(u,.8)),('motes',t,16)]
    return F,ov
# ---------------- 11: the end ----------------
def s11(u,d,t):
    q=d*.64
    F=Frame(None,t)
    if u<q:
        harbor_y=GY
        ground(F,'sand')
        F.add('sea',T(0,GY+.45,-16),'base',deform=2,cast=False,prm=(.6,0,0,0))
        for i,(x,z,s_) in enumerate(((-4.3,-3,1.25),(4.7,-6,1.45),(-8,-12,1.3))):
            M=T(x,GY,z)@Ry(0 if x<0 else math.pi)@S(s_);F.add('palm',M,'jungle')
            for j in range(8):
                a=j*.785+i;F.add('frond',M@T(.95,6.95,0)@Ry(a)@Rz(.15+.12*(j%2)),'jungle',deform=3,prm=(a,0,0,0))
        prop(F,'hill_rock',(24,GY-.5,-85),(30,14,10),cast=False,p='jungle');prop(F,'ship',(-10,GY+.2,-45),1.4,ry=2.7,cast=False)
        for x,z in((-5,1),(5,.4)):prop(F,'rock',(x,GY+.2,z),1.0,ry=x,p='jungle')
        k=eio(u/q)
        c=cam((0,.9,0),lerp(15.5,13.2,k),yaw=lerp(.18,-.14,k),pitch=.04,t=t)
        F.env=sunset_env(t,**c,sky=((.25,.14,.4),(.96,.38,.3),(1,.7,.3)),moon=(850,880,120),key=(2.4,1.45,.85))
        out=character(F,'gent',np.eye(4),t,mix(u,[(0,'smirk'),(1.2,'sly'),(2.9,'neutral')]),turn=kf(u,[(0,-.3),(1.4,.16),(3.0,-.06)]),nod=kf(u,[(0,-.08),(2.8,-.08),(3.4,.1)]),tilt=kf(u,[(0,.07),(2,-.05)]),legs=True,
            arms=dict(R=dict(at=(-.3,-1.35,1.15),hand='relax',f=(-1,.1,0),palm=(0,0,-1),pole=(1,-.7,-.1)),L=dict(at=(.35,-1.6,1.05),hand='relax',f=(1,.2,0),palm=(0,0,-1),pole=(-1,-.7,-.1))),
            look=tuple(kf(u,[(0,(.2,0)),(1.2,(0,0))])))
        ov=[('stamp','NEVER CONVICTED',540,270,112,pop(u,.25),-.06),('stamp','† VENEZUELA, 1845',540,465,84,pop(u,d*.33),.045,(31,53,102)),('motes',t,26,(255,200,120))]
    else:
        v=u-q;pts=london(F,t)
        k=eio(v/(d-q))
        c=cam((0,1.3,0),lerp(14.8,12.8,k),yaw=lerp(-.14,.06,k),pitch=.02,t=t)
        F.env=london_env(t,pts,**c,focus_at=(0,1,1),ap=19,key=(2.6,1.8,1.15))
        give=back(prog(v,.25,.55),1.1);tip=kf(v,[(0,0),(1.15,0),(1.45,1),(1.85,1),(2.2,0)])
        dp=V(-.2,-2.0,1.3)*(1-give)+V(.62,-.55,2.35)*give+V(0,math.sin(t*2.2)*.03,0)
        lt=tuple(kf(v,[(0,(-1.42,-2.3,.3)),(1.0,(-1.42,-2.3,.3)),(1.35,(-.95,1.75,.95)),(1.9,(-.95,1.75,.95)),(2.3,(-1.4,-2.2,.4))]))
        lf=tuple(kf(v,[(0,(0,-1,0)),(1.0,(0,-1,0)),(1.35,(.75,.6,-.2)),(1.9,(.75,.6,-.2)),(2.3,(0,-1,0))]))
        character(F,'old',np.eye(4),t,mix(v,[(0,'smirk'),(.5,'pitch'),(1.1,'grin')]),turn=kf(v,[(0,.3),(.4,-.08),(1.3,0)]),nod=kf(v,[(0,0),(1.3,.08),(1.9,0)]),tilt=kf(v,[(0,0),(.9,.08),(2,.04)]),
            talk=.35<v<1.0,legs=True,wink=ease((v-1.65)/.08)*(1-ease((v-2.05)/.14)),hat_off=(-.04*tip,.17*tip,.14*tip),hat_rot=.14*tip,
            arms=dict(R=dict(at=(dp[0]+.62,dp[1]-.62,dp[2]-.2),hand='grip',f=(-.8,.7,0),palm=(0,0,1),thumb=(-.3,1,.3),pole=(1,-.8,-.3)),
                      L=dict(at=lt,hand='grip' if 1.0<v<2.1 else 'relax',f=lf,palm=(0,-.3,-1) if 1.0<v<2.1 else (1,0,0),thumb=(.3,-1,0) if 1.0<v<2.1 else (0,0,1),pole=(-1,-.3,.2))))
        F.add('scroll',T(*dp)@Rz(-.08)@Ry(-.1)@S(lerp(.6,1.15,give),lerp(.8,1.5,give),.8),'base',tex='deed')
        ov=[('title','WOULD YOU',210,200,CREAM,pop(v,.1),-.02),('title','BUY IT?',440,265,GOLD,pop(v,.35),-.02),('motes',t,20)]
        F.env['flash']=.45*(1-prog(v,0,.12))
    return F,ov

SCENES=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11]
def sound(A):
    """effects cued to the picture; A is the factory3d audio module"""
    pop,ding,boom,stamp,rip,thunder,coins,sea,rain,crickets,birds,whoosh=A.pop,A.ding,A.boom,A.stamp,A.rip,A.thunder,A.coins,A.sea,A.rain,A.crickets,A.birds,A.whoosh
    add,sfx,at,S,D,noise,swell,kick=A.add,A.sfx,A.at,A.S,A.D,A.noise,A.swell,A.kick
    # 0 London: titles, hat tip, map unrolls, place stamp
    pop(at(0,.05));pop(at(0,.32));ding(at(0,.55),.16);add(sfx,at(0,1.02),swell(noise(.6,4),1),.22);stamp(at(0,1.75))
    # 1 harbour: title, name stamp, wink
    sea(*S[1],.8);boom(at(1,.45),.7);stamp(at(1,1.75));ding(at(1,2.64),.16,1975)
    # 2 prince: crown lands, sparkles
    ding(at(2,.34),.3);boom(at(2,.36),.45)
    for u in(.3,.6,.95,1.2):ding(at(2,u),.07,2637)
    # 3 promise: three words, falling coins, the city rises
    pop(at(3,.05));birds(S[3][0],D[3],6,.06);ding(at(3,D[3]*.27),.3);coins(at(3,D[3]*.27),1.6,22);pop(at(3,D[3]*.52))
    add(sfx,at(3,D[3]*.52-.25),swell(noise(1.2,40),1),1.6)
    # 4 collapse
    rip(at(4,.2),.45);boom(at(4,.25),.8);add(sfx,at(4,.3),swell(noise(1.3,90),1),3.0);boom(at(4,.8),1.0)
    # 5 bank: title, sum, paper money
    pop(at(5,.1));boom(at(5,D[5]*.45),.7);coins(at(5,D[5]*.45),.8,14);pop(at(5,D[5]*.62))
    for u in np.arange(.3,D[5],.42):add(sfx,at(5,u),swell(noise(.18,3),1),.06)
    # 6 trade
    pop(at(6,.15));add(sfx,at(6,.6),whoosh(),.5);coins(at(6,1.0),.6,10,.07);pop(at(6,D[6]*.52))
    # 7 storm
    sea(S[7][0],D[7],2.2,.6);rain(*S[7],.07);thunder(at(7,1.0),.8);thunder(at(7,2.58),.55)
    for j in range(14):ding(at(7,.2+j*.11),.035,880+j*60)
    # 8 jungle
    birds(S[8][0],D[8],14);crickets(*S[8],.018);stamp(at(8,D[8]*.13));stamp(at(8,D[8]*.33));stamp(at(8,D[8]*.5));add(sfx,at(8,D[8]*.6),swell(noise(1.0,20),1),.9);boom(at(8,D[8]*.7),.8)
    # 9 fever: night, rain, the last heartbeats of the lamp
    crickets(*S[9]);rain(*S[9],.04);pop(at(9,D[9]*.48),.18);boom(at(9,D[9]*.62),.9)
    for j,u in enumerate((.5,1.35,2.2,3.05)):
        add(sfx,at(9,u),kick(),.5-.08*j);add(sfx,at(9,u+.22),kick(),.32-.05*j)
    # 10 again
    pop(at(10,.2));boom(at(10,.8),.6);ding(at(10,.9),.2);ding(at(10,2.47),.14,1975)
    # 11 end
    q=D[11]*.64
    sea(S[11][0],q,.7);stamp(at(11,.25));stamp(at(11,D[11]*.33));add(sfx,at(11,q-.2),whoosh(),1.1);boom(at(11,q+.1),.6);ding(at(11,q+.35),.3);ding(at(11,q+1.68),.16,1975)
def thumb():
    t=.6;F=Frame(None,t);ground(F,'marble');F.add('w_curtain',T(0,GY,-8.5),'base',cast=False)
    c=cam((0,1.12,0),14.6,yaw=.06,pitch=-.04,t=0)
    F.env=E(**c,sky=((.1,0,.05),(.2,.02,.08),(.3,.05,.1)),keydir=(-.45,.6,.66),key=(2.15,1.72,1.28),fill=(.3,.19,.38),rim=(1.8,1.1,.35),amb=(.34,.22,.28),
        points=[((-4.5,3.5,1.0),(2.0,1.2,.5),3.8),((4.5,2.0,-3),(1.8,.6,.35),3.2)],ap=24,fog0=30,fog1=60,fogmax=.2,vignette=.6,sat=1.1,grain=.012,exposure=.9)
    my,mz=-.95,1.5
    character(F,'prince',np.eye(4),t,expr('grin'),turn=.04,nod=-.02,tilt=.07,arms=hold_sides(1.12,my,mz),legs=True,wink=1.0,seed=.3)
    mapsheet(F,T(0,my,mz)@Rz(-.025),2.24,1.5,'poyais')
    ov=[('title','HE SOLD A',175,185,CREAM,1,-.025),('title','FAKE COUNTRY',405,235,GOLD,1,-.025),('stamp','IT NEVER EXISTED',540,1715,112,1,-.06),
        ('sparkle',150,760,46,1),('sparkle',935,690,58,1),('sparkle',880,1180,34,1),('motes',2.0,24,(255,226,140),.8)]
    return F,ov
