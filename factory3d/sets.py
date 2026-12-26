"""shared sets, lights and helpers; a story's scenes.py does `from sets import *`"""
import math,numpy as np
from core import *
from overlay import CREAM,GOLD,RED,MINT
pop=lambda u,a,dur=.45:cl((u-a)/dur)
def cam(target,dist,yaw=0,pitch=0,shake=0,t=0):
    c=math.cos(pitch);tg=np.array(target,float)+V(wob(t,1,.8),wob(t,2,.7),0)*.015+V(wob(t,3,19),wob(t,4,23),0)*shake
    return dict(target=tg,eye=tg+dist*V(math.sin(yaw)*c,math.sin(pitch),math.cos(yaw)*c))
def E(**k):
    base=dict(sky=((.06,.09,.24),(.34,.18,.42),(.99,.58,.36)),horizon=.66,keydir=(-.55,.55,.62),key=(2.3,1.72,1.25),fill=(.16,.23,.5),rim=(1.7,.65,.22),
        amb=(.24,.23,.4),gnd=(.22,.12,.09),fog=(.55,.3,.42),fog0=24,fog1=90,fogmax=.7,ap=15)
    base.update(k);return base
GY=-5.3
def ground(F,kind,y=GY,p='base',z=0):F.add('g_'+kind,T(0,y,z),p,cast=False)
def prop(F,mesh,pos,s=1,ry=0,rx=0,rz=0,p='base',**k):
    sc=S(*s) if isinstance(s,(tuple,list)) else S(s)
    F.add(mesh,T(*pos)@Ry(ry)@Rx(rx)@Rz(rz)@sc,p,**k)
pal('house_white',HOUSE=(.95,.88,.74),HOUSE2=(.9,.8,.66),HOUSE3=(.98,.9,.8),ROOF=(.85,.35,.2),STONE=(.95,.9,.8),WINDOW=(.35,.5,.62),FRAME=(.95,.95,.9))
pal('dead',LEAF=(.09,.26,.15),LEAF2=(.06,.2,.13),TRUNK=(.3,.22,.15),GRASS=(.16,.24,.11),MOUNT=(.16,.24,.2),ROCK=(.3,.3,.28),SAND=(.6,.52,.38))
pal('lush',LEAF=(.22,.62,.2),LEAF2=(.13,.48,.2),GRASS=(.36,.6,.18),MOUNT=(.28,.52,.4),SEA=(.02,.42,.5),SAND=(.95,.8,.5))
# ---------------- sets ----------------
def london(F,t,lamps=True,office=False):
    ground(F,'cobble')
    for k in range(5):
        for side in(-1,1):
            i=k*2+(side>0);z=-11-k*8.6;x=side*(9.3-k*.35+hsh(i)*1.2)
            prop(F,f'house{(i*2+k)%3}',(x,GY,z),1.55+hsh(i+9)*.3,ry=-side*(.62+hsh(i+3)*.15),prm=(0,.38,0,0))
    for i,(x,z,s) in enumerate(((-5.2,-47,1.7),(6.5,-52,1.9),(-13,-55,2.0),(13,-44,1.6))):prop(F,f'house{i%3}',(x,GY,z),s,prm=(0,.3,0,0),cast=False)
    prop(F,'dome',(.6,GY,-64),2.6,cast=False,prm=(0,.2,0,0))
    pts=[]
    if lamps:
        for x,z in((-4.3,-4.5),(5.0,-12),(-5.6,-22),(5.6,-31)):
            prop(F,'lamppost',(x,GY,z),1.35,prm=(0,0,0,0))
            pts.append(((x,GY+4.3*1.35,z+.6),(1.6,.95,.4),3.0))
    for x,z,s in((-4.9,1.0,.8),(-5.8,-1.6,1.1)):prop(F,'barrel',(x,GY+.8*s,z),s,ry=x)
    prop(F,'crate',(5.4,GY+.72,-1.2),1.0,ry=.4);prop(F,'crate',(5.2,GY+1.95,-1.3),.72,ry=-.2)
    return pts
def london_env(t,pts,**k):
    return E(points=pts,stars=.8,moon=(850,330,66),clouds=.5,drift=.012,**k)
def mapsheet(F,C,w,h,tex='map',rollers=True,p='base',curl=1.0):
    F.add('scroll',C@S(w,h,curl),p,tex=tex)
    if rollers:
        for s_ in(-1,1):F.add('roller',C@T(s_*(w/2+.02),0,.02)@S(1.15,h*.98,1.15),p)
def hold_sides(half,y,z):
    """two hands holding the left and right edges of a sheet"""
    return {k:dict(at=(s_*(half+.34),y,z-.14),hand='grip',f=(-s_,.12,.06),palm=(0,0,1),thumb=(0,1,.35),pole=(s_,-.7,-.4)) for k,s_ in(('L',-1),('R',1))}
def harbor(F,t,dim=1):
    F.add('sea',T(0,GY-1.0,0),'base',deform=2,cast=False,prm=(1.0,0,0,0))
    prop(F,'plank',(0,GY-.3,1.0),(15,.6,9))
    for x,z in((-6.6,-3.4),(6.8,-3.4),(-3.4,-3.6),(3.6,-3.6)):prop(F,'barrel',(x*1.0,GY-.7,z),(.45,1.7,.45),p='base')
    prop(F,'ship',(-13,GY-.4,-44),2.2,ry=.5,cast=False);prop(F,'ship',(19,GY-.4,-66),2.0,ry=-.3,cast=False)
    for x,z,sx in((-13,-44,.5),(19,-66,-.3)):
        for mx_,my_,w in((-.9,4.55,2.9),(1.3,3.95,2.6)):
            F.add('sail',T(x,GY-.4,z)@Ry(sx)@S(2.2)@T(mx_,my_,0)@S(1,1,w/2.6),'base',deform=4,cast=False)
    prop(F,'crate',(-5.3,GY+.75,-.8),1.1,ry=.5);prop(F,'crate',(5.6,GY+.6,-1.0),.85,ry=-.3);prop(F,'barrel',(4.6,GY+.75,-2.0),.9)
def sunset_env(t,**k):
    base=dict(sky=((.19,.17,.45),(.92,.43,.4),(1,.8,.4)),horizon=.5,sun=1,moon=(850,860,100),clouds=.65,drift=.015,keydir=(-.5,.45,.74),key=(2.3,1.6,1.05),
        fill=(.26,.22,.5),rim=(2.2,.95,.3),amb=(.3,.22,.36),fog=(.95,.55,.4),fog0=25,fog1=110,fogmax=.75)
    base.update(k);return E(**base)
def court(F,t):
    ground(F,'marble')
    F.add('w_curtain',T(0,GY,-8.5),'base',cast=False)
    for s_ in(-1,1):
        prop(F,'column',(s_*5.4,GY,-6.4),1.75)
        prop(F,'roller',(s_*3.15,GY+4.6,-5.6),(1.5,9.2,1.5))
        F.add('flag',T(s_*3.15,GY+8.2,-5.6)@S(s_*2.5,2.4,1.0),'base',tex='flag',deform=1)
def paradise(F,t,fall=0.0,rise=1.0,p='lush'):
    ground(F,'grass',p=p)
    F.add('sea',T(0,GY+.02,-20),p,deform=2,cast=False,prm=(.32,0,0,0))
    f=fall
    prop(F,'hill_green',(-19,GY-f*9,-70),(24,19,12),p=p,cast=False)
    prop(F,'hill_rock',(12,GY-f*12,-92),(34,27,14),p=p,cast=False)
    prop(F,'hill_green',(24,GY-f*7,-58),(18,11,10),p=p,cast=False)
    # the capital city on its own island
    bx,bz=-3.2,-42
    prop(F,'hill_green',(bx,GY-.4,bz),(13,3.2,7),p=p,cast=False)
    lift=lambda i:(1-back(cl(rise*1.6-i*.12),1.4))*-9
    drop=lambda i:cl(f*1.7-i*.1)**2
    def city(mesh,x,y,z,s,i,side):
        k=drop(i);F.add(mesh,T(bx+x,GY+y+lift(i)-k*4,bz+z)@Rx(-k*1.55)@Rz(side*k*.3)@S(s),'house_white',cast=False,prm=(0,.95,0,0))
    city('dome',0,2.2,-1.5,1.35,0,1)
    for i,(x,z,s) in enumerate(((-6.2,.5,.62),(-3.9,1.6,.55),(3.8,1.4,.6),(6.3,.4,.66),(-8.4,1.6,.45),(8.6,1.8,.45))):city(f'house{i%3}',x,1.5 if abs(x)<7 else .6,z,s,i+1,1 if x>0 else -1)
    for i,x in enumerate((-2.5,-1.5,1.5,2.5)):city('column',x,2.2,1.9,.62,i+2,1 if x>0 else -1)
    for i,(x,z,s) in enumerate(((-4.6,-3.2,1.35),(5.2,-7,1.6),(-7.2,-13,1.5),(8.2,-17,1.55),(-5.5,-30,.9),(5.2,-31,1.0))):
        side=-1 if x<0 else 1;k=cl(f*1.8-i*.08)**2
        M=T(x,GY,z)@Rz(-side*k*1.45)@Ry(0 if x<0 else math.pi)@S(s)
        F.add('palm',M,p)
        for j in range(8):
            a=j*.785+i;sag=.0 if not f else f*.7
            F.add('frond',M@T(.95,6.95,0)@Ry(a)@Rz(.18-sag+.12*(j%2)),p,deform=3,prm=(a,0,0,0))
    for i,(x,y,z,ry,s) in enumerate(((-4.2,GY+.2,2.0,.5,1.5),(-4.6,GY+.1,3.0,-.2,1.3),(4.5,GY+.2,1.8,2.6,1.5),(4.9,GY,3.0,3.4,1.25),(-3.6,GY,1.2,1.3,1.1),(3.9,GY,.9,2.0,1.1))):
        for j in range(3):
            F.add('broad',T(x,y,z)@Ry(ry+j*2.1)@Rz(.75-j*.12-fall*.5)@S(s),p,deform=3,prm=(i+j,0,0,0))
    if fall<.5:
        r=np.random.default_rng(5)
        for i in range(26):
            x=r.uniform(-9,9);z=r.uniform(-24,-9);
            prop(F,'rock',(x,GY+.05,z),r.uniform(.25,.8),ry=r.uniform(0,6),p=p,cast=False)
def day_env(t,**k):
    base=dict(sky=((.14,.42,.86),(.44,.74,.98),(1,.93,.74)),horizon=.5,sun=1,moon=(905,640,70),clouds=.8,drift=.02,keydir=(-.45,.66,.6),key=(2.4,2.0,1.45),
        fill=(.3,.42,.66),rim=(1.6,1.0,.45),amb=(.34,.46,.62),gnd=(.22,.24,.08),fog=(.72,.86,.95),fog0=30,fog1=140,fogmax=.66,shadow_size=10)
    base.update(k);return E(**base)
def bankhall(F,t,sign=True,poster='poyais'):
    ground(F,'marble')
    F.add('w_stone',T(0,GY,-17),'base',cast=False)
    for z in(-3.5,-9,-14.5):
        for s_ in(-1,1):prop(F,'column',(s_*5.3,GY,z),1.75)
    if sign:
        F.add('quad',T(0,GY+10.3,-16.8)@S(5.6,1.46,1),'base',tex='bank')
        prop(F,'plank',(0,GY+10.3,-17),(5.9,1.7,.2),p='base')
    for x in(-2.6,2.6):prop(F,'pframe',(x,GY+7.4,-16.8),(2.2,2.8,2),p='base');F.add('quad',T(x,GY+7.4,-16.86)@S(2.2,2.8,1),'base',tex=poster)
def bank_env(t,**k):
    base=dict(sky=((.1,.06,.08),(.2,.12,.12),(.3,.18,.14)),keydir=(-.5,.7,.52),key=(2.0,1.6,1.15),fill=(.28,.22,.36),rim=(1.5,1.0,.45),amb=(.42,.32,.3),gnd=(.26,.18,.12),
        fog=(.42,.26,.22),fog0=18,fog1=45,fogmax=.55,points=[((-4.0,2.6,2.0),(1.6,1.05,.5),3.4),((4.2,3.4,-5),(1.5,1.0,.45),3.6),((-4,3.4,-11),(1.5,1.0,.45),3.6)],shadow_size=10)
    base.update(k);return E(**base)
def waver(F,who,pos,yaw,t,ph,side,e,note=True,scale=1.0,turn=0,note_tex='bond'):
    s_=1 if side=='R' else -1
    w=math.sin(t*8+ph)
    root=T(*pos)@Ry(yaw)@T(0,abs(math.sin(t*4+ph))*.14,0)@S(scale)
    hand=(s_*(1.55+w*.14),.55+math.cos(t*8+ph)*.14,.75)
    arms={side:dict(at=hand,hand='grip',f=(-s_*.25+w*.15,1,0),palm=(0,0,1),thumb=(-s_,0,.4),pole=(s_,-.8,-.2))}
    character(F,who,root,t,e,turn=turn+w*.04,nod=-.05,tilt=w*.04,arms=arms,legs=True,seed=ph*.37%1,look=(s_*.12,-.12))
    if note:
        F.add('bill',root@T(hand[0]-s_*.12,hand[1]+.55,hand[2]+.2)@Rz(w*.22)@S(1.3,1.3,1.3),'base',tex=note_tex,deform=5,prm=(ph,.02,0,0))
def money(F,t,n,tex='bill',top=8,zr=(-8,3),xr=(-4.5,4.5),seed=4):
    r=np.random.default_rng(seed)
    for i in range(n):
        x=r.uniform(*xr);z=r.uniform(*zr);ph=r.uniform(0,9);sp=r.uniform(1.2,2.4)
        y=GY+((top-GY+ph*1.7-t*sp)%(top-GY))
        F.add('bill',T(x+math.sin(t*1.7+i)*.35,y,z)@Ry(t*1.5+i)@Rx(math.sin(t*2.6+i)*1.1)@Rz(math.sin(t*1.9+i*2)*.6)@S(.82),'base',tex=tex,deform=5,prm=(ph,.04,0,0),cast=False)
def seawave(x,z,t,amp):
    s=math.sin;return amp*(.28*s(x*.55+t*1.5+z*.22)+.2*s(z*.9+t*2.1-x*.2)+.09*s(x*1.7-t*2.6+z*1.1)+.04*s(x*3.9+z*3.1+t*4))
def jungle(F,t,p='base',dense=1.0,ring=True):
    ground(F,'sand' if ring else 'grass',p=p)
    r=np.random.default_rng(21)
    for i,(x,y,z,sx,sy) in enumerate(((-16,0,-52,18,13),(14,0,-60,22,17),(0,0,-80,30,24),(-30,0,-40,16,11),(30,0,-44,16,10))):
        prop(F,'hill_green',(x,GY-.6,z),(sx,sy,10),p=p,cast=False)
    palms=[(-6.0,-6,1.35),(6.4,-7.5,1.5),(-3.4,-12,1.2),(3.0,-15,1.35),(-9,-14,1.55),(9.5,-17,1.5),(0,-21,1.3),(-6.5,-22,1.4),(6,-24,1.45),(-12,-27,1.5),(12,-29,1.4),(-2.5,-31,1.3),(3.5,-34,1.35),(-8,-36,1.3),(9,-38,1.3)]
    for i,(x,z,s_) in enumerate(palms):
        M=T(x,GY,z)@Ry(hsh(i)*6.28)@S(s_);F.add('palm',M,p,cast=i<4)
        for j in range(8):
            a=j*.785+i;F.add('frond',M@T(.95,6.95,0)@Ry(a)@Rz(.15+.12*(j%2)),p,deform=3,prm=(a,0,0,0),cast=i<4)
    for i in range(int(110*dense)):
        x=r.uniform(-13,13);z=r.uniform(-30,-5);s_=r.uniform(1.0,2.4)
        if abs(x)<2.5 and z>-9:continue
        for j in range(4):
            F.add('broad',T(x,GY+.1,z)@Ry(j*1.57+i)@Rz(.55+.45*hsh(i*7+j))@S(s_),p,deform=3,prm=(i+j,0,0,0),cast=False)
    for i,(x,z,s_) in enumerate(((-4.2,1.2,.9),(4.6,.2,1.2),(-7,-3,1.6),(7.5,-3.5,1.4))):prop(F,'rock',(x,GY+.2,z),s_,ry=i*2,p=p)
    for i,(x,z,ry,s_) in enumerate(((-4.8,3.2,.3,1.6),(5.0,3.0,2.9,1.6),(-5.4,.6,.9,1.9),(5.6,-.2,2.2,2.0))):
        for j in range(4):F.add('broad',T(x,GY,z)@Ry(ry+j*1.57)@Rz(.9-j*.1)@S(s_),p,deform=3,prm=(i+j*2,0,0,0))
pal('jungle',LEAF=(.13,.4,.19),LEAF2=(.08,.29,.19),TRUNK=(.34,.24,.15),MOUNT=(.2,.32,.3),SAND=(.72,.6,.4),ROCK=(.34,.36,.32),GRASS=(.14,.26,.1))
def haze_env(t,**k):
    base=dict(sky=((.3,.45,.52),(.58,.72,.68),(.86,.86,.66)),horizon=.5,sun=1,moon=(830,620,60),clouds=.75,drift=.02,keydir=(-.45,.68,.58),key=(2.1,1.85,1.3),
        fill=(.22,.36,.4),rim=(1.3,1.1,.55),amb=(.3,.42,.4),gnd=(.24,.2,.1),fog=(.55,.69,.62),fog0=18,fog1=78,fogmax=.84,shadow_size=10)
    base.update(k);return E(**base)
pal('night',LEAF=(.08,.22,.2),LEAF2=(.05,.17,.18),TRUNK=(.2,.15,.14),MOUNT=(.1,.16,.2),SAND=(.4,.33,.28),GRASS=(.1,.18,.12),CANVAS=(.66,.6,.46))
