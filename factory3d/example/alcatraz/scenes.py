"""Escape from Alcatraz, June 1962"""
from sets import *
import art,struct
PI=math.pi
TEXTURES=art.textures()
# ================= palettes =================
pal('rockp',ROCK=(.34,.29,.27),GRASS=(.15,.21,.1))
pal('jail',STONE=(.72,.66,.54),WINDOW=(1,.74,.34),IRON=(.07,.07,.09),ROOF=(.3,.2,.17))
pal('light_h',WHITE=(.9,.87,.8),IRON=(.06,.06,.08),ROOF=(.45,.1,.07),LAMP=(1,.9,.55),WINDOW=(.9,.7,.35))
pal('tower_w',WOOD=(.36,.22,.14),IRON=(.08,.07,.08),ROOF=(.18,.11,.09))
pal('chim',HOUSE=(.42,.18,.12),STONE=(.55,.45,.4))
pal('bridge_o',ROOF=(.78,.2,.07),STONE=(.4,.3,.26))
pal('cellwall',STONE=(.27,.32,.31),WOOD=(.2,.16,.12),WOOD2=(.16,.13,.1))
pal('cellfloor',STONE=(.2,.2,.23),COBBLE=(.15,.15,.18))
pal('bars_p',IRON=(.2,.22,.26))
pal('metal',IRON=(.5,.52,.58),STONE=(.7,.66,.5),GOLD=(.85,.62,.25))
pal('vent_p',IRON=(.17,.18,.2),STONE=(.5,.48,.44))
pal('black',CLOTH=(.02,.018,.022),WOOD=(.02,.018,.022),WOOD2=(.014,.012,.016),IRON=(.02,.018,.022))
pal('wood_t',WOOD=(.34,.18,.08),WOOD2=(.22,.11,.05))
pal('blanket',CLOTH=(.3,.32,.22),CLOTH2=(.25,.28,.2),WOOD=(.34,.36,.26),WHITE=(.86,.82,.74),IRON=(.08,.08,.1),STONE=(.3,.33,.24),CANVAS=(.86,.82,.72))
pal('soap',WOOD=(.74,.8,.5),WOOD2=(.6,.66,.4))
pal('paste_p',WHITE=(.9,.9,.93),BAND=(.75,.08,.07))
pal('roll_p',PAPER=(.93,.9,.84),LEATHER=(.4,.26,.13))
pal('conc',CLOTH=(.55,.06,.05),CLOTH2=(.12,.1,.12),WOOD=(.3,.13,.05),GOLD=(.9,.65,.25),WHITE=(.93,.9,.82))
pal('hose',IRON=(.04,.04,.05))
pal('raft_p',CLOTH=(.3,.31,.2),CANVAS=(.37,.37,.25),CLOTH2=(.2,.2,.14),ROPE=(.75,.62,.36))
pal('paddle_p',WOOD=(.5,.3,.13),WOOD2=(.62,.4,.18))
pal('vest_p',CANVAS=(.82,.5,.12),ROPE=(.2,.16,.1))
for i,c in enumerate(((.28,.31,.2),(.2,.24,.3),(.34,.27,.17),(.16,.2,.15),(.3,.29,.28),(.12,.14,.22))):
    pal(f'coat{i}',CLOTH=c,CLOTH2=tuple(v*.7 for v in c),IRON=(.04,.035,.04))
pal('pipe',IRON=(.45,.2,.1))
pal('pipe_g',IRON=(.33,.36,.4))
pal('rubber',WOOD=(.05,.05,.06),WOOD2=(.04,.04,.05),CLOTH=(.06,.06,.07),CLOTH2=(.1,.09,.09),CANVAS=(.09,.09,.1),ROPE=(.5,.38,.2))
pal('paperp',PAPER=(.93,.88,.72),WOOD=(.9,.84,.66),WOOD2=(.8,.72,.55))
pal('gold_b',LAMP=(1,.68,.16),WOOD=(1,.7,.2),WOOD2=(.9,.6,.15))
pal('foam',CLOTH=(.55,.64,.78))
pal('ripple',LAMP=(.2,.13,.12),GOLD=(.2,.13,.12),WOOD=(.3,.22,.2),IRON=(.3,.22,.2))
pal('red_b',LAMP=(1,.08,.04))
pal('lampw',LAMP=(1,.86,.55))
pal('sunb',LAMP=(1,.55,.18))
pal('boat_p',WOOD=(.3,.3,.34),WOOD2=(.6,.1,.08))
pal('beach',SAND=(.62,.5,.34),ROCK=(.3,.26,.25))
pal('hills',ROCK=(.08,.09,.13),GRASS=(.07,.1,.11),SAND=(.1,.1,.13))
pal('city',HOUSE=(.16,.14,.24),HOUSE2=(.13,.13,.22),HOUSE3=(.2,.15,.22),ROOF=(.08,.07,.12),WINDOW=(1,.72,.34),FRAME=(.3,.28,.34),STONE=(.2,.18,.24))
# ================= people =================
_base=dict(SKIN=(.86,.6,.45),HAIR=(.05,.03,.022),EYE=(.18,.12,.07),PANTS=(.1,.12,.18),BOOT=(.06,.04,.03),GOLD=(.9,.66,.24),LIP=(.6,.3,.26))
def person(n,hair='hair6',hat=None,face=None,torso='torso_man',upper='upper',fore='fore',brow='brow_thick',sh='m',**p):
    d=dict(_base);d.update(p);pal(n,**d);WHO[n]=dict(sh=sh,pal=n,hair=hair,hat=hat,face=face,torso=torso,upper=upper,fore=fore,brow=brow)
_blue=dict(COAT=(.23,.36,.5),VEST=(.17,.27,.4),LAPEL=(.16,.27,.4),CUFF=(.23,.36,.5),CLOTH=(.23,.36,.5),WHITE=(.82,.8,.74),BAND=(.12,.14,.2),LEATHER=(.1,.07,.05))
person('frank',hair='hair6',fore='fore_shirt',HAIR=(.035,.025,.02),**_blue)
person('john',hair='hair0',fore='fore_shirt',brow='brow',HAIR=(.34,.2,.09),EYE=(.24,.4,.55),SKIN=(.9,.66,.52),**_blue)
person('clar',hair='hair5',fore='fore_shirt',brow='brow',HAIR=(.45,.2,.08),EYE=(.3,.36,.26),SKIN=(.88,.62,.48),**_blue)
person('west',hair='hair2',fore='fore_shirt',HAIR=(.12,.09,.07),SKIN=(.8,.56,.42),**_blue)
person('guard',hair='hair0',hat='kepi',face='mus1',torso='torso_police',HAIR=(.2,.14,.08),COAT=(.07,.1,.17),CUFF=(.05,.07,.12),BAND=(.6,.45,.14),HAT=(.05,.07,.13),CLOTH=(.07,.1,.17),PANTS=(.05,.07,.12),IRON=(.02,.018,.022))
pal('dummy',SKIN=(.82,.61,.47),HAIR=(.035,.025,.02),EYE=(.18,.12,.07),LIP=(.62,.36,.3),MOUTH=(.3,.16,.12),TEETH=(.8,.7,.55),TONGUE=(.6,.3,.28))
pal('dummy_raw',SKIN=(.78,.76,.68),HAIR=(.035,.025,.02),LIP=(.74,.72,.64),MOUTH=(.55,.52,.46),TEETH=(.74,.72,.64),TONGUE=(.6,.56,.5))
pal('crack',WOOD=(.12,.06,.04),WOOD2=(.1,.05,.03))
pal('shadow',**{m:(.022,.018,.028) for m in MAT})
WHO['shadow']=dict(sh='m',pal='shadow',hair='hair0',hat=None,face=None,torso='torso_man',upper='upper',fore='fore',brow=None)
# ================= helpers =================
def _env(base,k):base.update(k);return E(**base)
def cellE(t,**k):
    return _env(dict(sky=((.01,.012,.022),(.02,.025,.04),(.05,.06,.09)),keydir=(-.45,.62,.64),key=(1.6,1.42,1.2),fill=(.16,.22,.4),rim=(.6,.8,1.5),amb=(.26,.27,.36),gnd=(.11,.09,.08),
        fog=(.04,.05,.08),fog0=34,fog1=90,fogmax=.5,vignette=.66,grain=.012,ap=8,shadow_size=11,sat=1.04),k)
def nightE(t,**k):
    return _env(dict(sky=((.006,.01,.04),(.025,.05,.14),(.13,.17,.31)),horizon=.5,keydir=(-.55,.5,.6),key=(.62,.8,1.45),fill=(.1,.14,.32),rim=(.85,1.0,1.8),amb=(.17,.21,.38),gnd=(.03,.04,.09),
        fog=(.055,.085,.19),fog0=55,fog1=170,fogmax=.75,shadow_size=14,ap=5,grain=.012,vignette=.6,stars=.85,clouds=.42,drift=.014),k)
def dawnE(t,**k):
    return _env(dict(sky=((.1,.12,.33),(.62,.34,.48),(1,.68,.4)),horizon=.5,keydir=(-.6,.34,.6),key=(2.1,1.35,.95),fill=(.22,.24,.5),rim=(2.0,.9,.45),amb=(.3,.25,.4),gnd=(.1,.08,.1),
        fog=(.72,.45,.45),fog0=45,fog1=160,fogmax=.8,shadow_size=14,ap=6,grain=.012,vignette=.54,clouds=.6,drift=.016),k)
def plank(F,pos,size,p,ry=0,rz=0,rx=0,**k):prop(F,'plank',pos,size,ry=ry,rz=rz,rx=rx,p=p,**k)
def bar(F,a,b,w,p,mesh='plank',**k):
    a,b=V(*a),V(*b);c=(a+b)/2;d=b-a;L=np.linalg.norm(d)
    if L<1e-4:return
    y=d/L;x=nz(np.cross(y,V(0,0,1) if abs(y[2])<.9 else V(1,0,0)));z=np.cross(x,y)
    F.add(mesh,basis(x*w,y*L,z*w,c),p,**k)
def flash(v,a=.25,d=.14):return a*max(0,1-v/d) if v>=0 else 0
def A_(at,hand='relax',f=(0,-1,.2),palm=(0,0,1),thumb=(0,1,0),pole=None):
    d=dict(at=tuple(at),hand=hand,f=tuple(f),palm=tuple(palm),thumb=tuple(thumb))
    if pole is not None:d['pole']=tuple(pole)
    return d
def loc(pos,s,yaw,wp,lift=5.3):
    """world point -> a standing character's own coordinates (for hand targets)"""
    d=np.array(wp,float)-V(pos[0],pos[1]+lift*s,pos[2]);c,sn=math.cos(yaw),math.sin(yaw)
    return (float((d[0]*c-d[2]*sn)/s),float(d[1]/s),float((d[0]*sn+d[2]*c)/s))
def stand(F,who,pos,t,s=1.0,yaw=0,e='neutral',legs=True,seed=None,**k):
    root=T(pos[0],pos[1]+5.3*s,pos[2])@Ry(yaw)@S(s)
    ee=expr(e) if isinstance(e,str) else e
    out=character(F,who,root,t,ee,seed=seed,**k)
    if legs:F.add('legs',root,WHO[who]['pal'])
    return out
def silhouette(F,pos,t,s=.9,yaw=0,arms=None,turn=0,nod=0,who='shadow',legs=True,**k):
    n=len(F.inst)
    stand(F,who,pos,t,s,yaw=yaw,arms=arms,turn=turn,nod=nod,legs=legs,**k)
    eyes={MESH[m] for m in('eye','lidu','lidu_f','lidd')}
    F.inst[n:]=[b for b in F.inst[n:] if struct.unpack_from('<i',b)[0] not in eyes]
def kneel_legs(F,root,who,floor):
    """thighs and shins folded under a kneeling figure; floor in the figure's own units"""
    P=WHO[who]['pal']
    for side in(-1,1):
        hip=V(side*.45,-2.6,-.05);knee=V(side*.55,floor+.3,1.0 if side<0 else .55);ank=V(side*.55,floor+.2,-.55)
        F.add('thigh',root@bone(hip,knee),P);F.add('shin',root@bone(knee,ank),P)
def dummy(F,M,p='dummy',hair=True,brows=True):
    """the papier-mache head: a character's head with the eyes shut. M = the neck joint"""
    F.add('head_m0',M,p)
    if hair:F.add('hair6',M,p)
    for side in(-1,1):
        C=M@T(side*.3,.82,.6)
        F.add('eye',C,p,cast=False);F.add('lidu',C@Rx(.12),p,cast=False);F.add('lidd',C@Rx(.27),p,cast=False)
        if brows:F.add('brow_thick',M@T(side*.31,1.14,.775)@S(side,1,1),p,cast=False)
def lamp_world(pos,s):return (pos[0],pos[1]+5.95*s,pos[2])
def sea(F,y,amp=1.0,z0=0):
    for z in(z0+96,z0,z0-96):F.add('sea',T(0,y,z),'base',deform=2,cast=False,prm=(amp,0,0,0))
def alcatraz(F,t,x,y,z,s=1.0,ry=0,aim=None,sweep=0.0,half=5.5,power=1.0,hills=True):
    """the island with its cell house, lighthouse, water tower and chimney. returns beams and point lights"""
    R=T(x,y,z)@Ry(ry)@S(s)
    F.add('isle',R,'rockp',cast=False)
    F.add('cellhouse',R@T(-.6,2.05,-.3)@S(1.0),'jail')
    F.add('lighthouse',R@T(6.6,2.25,.4)@S(.92),'light_h')
    F.add('watertower',R@T(-8.3,1.6,.6)@S(.95),'tower_w')
    F.add('chimney',R@T(9.6,.9,-.8)@S(.62),'chim')
    F.add('house1',R@T(-10.4,.6,1.6)@S(.34),'city',prm=(0,.3,0,0))
    F.add('house0',R@T(3.6,1.9,2.6)@S(.26),'city',prm=(0,.3,0,0))
    for i in range(9):
        a=i*2.3
        F.add('cypress',R@T(-9+i*2.15+math.sin(a),1.45+.3*math.sin(a*2),2.4+math.sin(a*3)*.8)@S(.32+.14*hsh(i)),'rockp')
    lp=(R@V(6.6,2.25+5.95*.92,.4,1))[:3]
    if aim is None:
        a=sweep
        aim=lp+V(math.sin(a)*30,-7,math.cos(a)*24)
    beams=[(tuple(lp),tuple(aim),half,power,70,(1.5,1.35,.95))]
    pts=[(tuple(lp+V(0,.1,.8)),(2.4*power,1.9*power,1.0*power),4)]
    F.add('bulb',T(*lp)@S(.36*s),'lampw',cast=False)
    return beams,pts
def cellroom(F,back=-4.0,sides=True,bricks=True):
    ground(F,'cobble',p='cellfloor')
    F.add('w_stone',T(0,GY,back),'cellwall',cast=False);F.add('w_stone',T(0,GY+17,back-.1),'cellwall',cast=False)
    if sides:
        plank(F,(0,GY+2.3,back+.12),(30,.14,.1),'black',cast=False)
def vent(F,x,y,z,s=1.0,off=0.0,rz=0.0):
    plank(F,(x,y,z-.02),(1.14*s,.8*s,.06),'black',cast=False)
    F.add('vent',T(x,y-off,z+.08+off*.1)@Rz(rz)@S(s),'vent_p')
def bed(F,x,y,z,s=1.0,person_=True,breathe=0.0,ry=0):
    R=T(x,y,z)@Ry(ry)@S(s)
    F.add('bed',R,'blanket')
    if person_:
        for dx,dy,rx_,ry_ in((-.55,1.08,.62,.3),(.25,1.08,.75,.32),(1.05,1.02,.7,.24),(1.65,1.0,.4,.2)):
            F.add('blob',R@T(dx,dy,0)@S(rx_,ry_+(breathe if dx<0 else 0),.66),'blanket')
def chips(F,origin,tt,n=24,p='cellwall',size=.07):
    o=V(*origin)
    for i in range(n):
        q=(tt*1.3+hsh(i))%1.0
        d=V(hsh(i+1)-.5,hsh(i+2)*.7,.4+hsh(i+3))
        pos=o+d*q*1.6+V(0,-3.4*q*q,0)
        if pos[1]>GY:F.add('chunk',T(*pos)@Rz(q*9+i)@Rx(q*7)@S(size*(.5+hsh(i+4))),p,cast=False)
def steam(x,y,t,k,n=1):return [('smoke',x,y,t,k)]
# ================= 0: the hook =================
def s0(u,d,t):
    F=Frame(None,t);cellroom(F,back=-5.2)
    tap=3.75;fall=4.95;land=fall+.62
    # the bars between the sleeper and the guard
    F.add('cellfront',T(-.2,GY,-1.75)@S(1.25,1.3,1),'bars_p')
    F.add('cellfront',T(-5.3,GY,-1.75)@S(1.25,1.3,1),'bars_p');F.add('cellfront',T(4.9,GY,-1.75)@S(1.25,1.3,1),'bars_p')
    br=.025*math.sin(t*2.2)
    bed(F,.35,GY,.15,1.25,breathe=br)
    hx,hy,hz=-1.55,GY+1.78,.28
    # the head on the pillow, then off the bed and onto the floor
    nudge=math.sin(cl((u-tap)/.5)*PI*3)*.13*(1-cl((u-tap)/.9)) if u>tap else 0
    q=max(0,u-fall)
    if q<=0:
        M=T(hx,hy,hz)@Rz(1.32+nudge)@Ry(.12)@T(0,-.75,0)
    else:
        tl=.62;v=min(q,tl);x=hx-1.0*v/tl;z=hz+2.1*v/tl;y=hy+1.3*v-((hy-(GY+.78))+1.3*tl)*(v/tl)**2
        ang=1.32+v*6.0
        if q>tl:
            a=q-tl;y=GY+.78+abs(math.sin(a*9))*.55*math.exp(-a*4.2);x-=.55*(1-math.exp(-a*2.2));z+=.3*(1-math.exp(-a*2.2));ang+=2.2*(1-math.exp(-a*2.6))
        M=T(x,y,z)@Rz(ang)@Ry(.12+min(q,1)*.3)@T(0,-.75,0)
    dummy(F,M)
    if q>.66:   # the broken nose chips off
        a=q-.66
        for i in range(8):
            F.add('chunk',T(hx-1.5+(hsh(i)-.5)*2.6*min(a,.5),GY+.1+abs(math.sin(min(a*5,PI)))*.6*hsh(i+2),hz+2.4+hsh(i+1)*min(a,.5)*1.4)@Rz(i)@S(.1),'dummy',cast=False)
    # the guard behind the bars
    gpos=(1.15,GY-1.5,-2.75);s=1.02;yaw=-.42
    reach=eio(cl((u-2.3)/(tap-2.45)))-eio(cl((u-tap-.3)/.5))*.55
    poke=math.sin(cl((u-tap+.12)/.24)*PI)*.16
    tip=V(lerp(.55,-.8,reach),lerp(GY+2.0,GY+2.45,reach)-poke,lerp(-2.0,-.25,reach))
    torch=(2.55,GY+2.65,-1.45)
    e=mix(u,[(0,'neutral'),(2.3,'stern'),(land,'shock'),(d-1.0,'o')])
    lean=.05*reach
    stand(F,'guard',gpos,t,s,yaw=yaw,e=e,legs=False,turn=.12-.28*reach,nod=.14*reach+.12*cl((u-land)*3),look=(-.05,-.06*cl((u-fall)*2)),
          arms=dict(R=A_(loc(gpos,s,yaw,tuple(tip)),'point',(-1,-.3,1.0),(0,-1,0),(0,0,1),(1,.1,-.4)),
                    L=A_(loc(gpos,s,yaw,torch),'grip',(-.2,0,1),(-1,0,0),(0,1,0),(1,-.8,-.2))))
    F.add('lantern',T(torch[0],torch[1]-.55,torch[2]+.2)@S(.5),'metal')
    k=ease(cl(u/(fall-.2)));kk=ease(cl((u-fall)/.9))
    punch=ease(cl((u-land)/.18))
    tg=V(lerp(lerp(0,-.55,k),-1.15,kk),lerp(lerp(-2.1,-2.4,k),-3.6,kk),lerp(-.4,1.2,kk))
    dist=lerp(lerp(31,24.5,k),23,kk)-punch*1.6
    c=cam(tg,dist,yaw=lerp(.14,-.04,k),pitch=lerp(.17,.23,kk),shake=.12*max(0,1-(u-land)/.35) if u>land else 0,t=t)
    torchpt=((torch[0]-.3,torch[1],torch[2]+.3),(1.25,.8,.3),5)
    F.env=cellE(t,**c,focus_at=(hx,hy,hz) if q<=0 else (hx-1.4,GY+.8,hz+2.2),ap=7,
        key=(1.05,.92,.84),amb=(.17,.18,.27),fill=(.12,.17,.34),points=[torchpt,((-4.5,GY+5.5,1.5),(.5,.75,1.5),9),((-1.0,GY+4.0,3.5),(.65,.52,.42),7)],flash=flash(u-land,.2,.2),
        beams=[((torch[0]-.2,torch[1],torch[2]+.25),(hx+.3,hy-.3,hz),9,.22,9,(1.5,1.2,.7))])
    ov=[('motes',t,30,(190,200,255),.25,9)]
    if u<fall-.3:ov.append(('tag','JUNE 12, 1962  ·  7:00 AM',360,pop(u,.15),60))
    if u>land:ov+=[('title',"IT'S A FAKE!",430,230,RED,pop(u,land+.3),-.04)]
    ov.append(('bars',ease(cl((u-(d-.28))/.26))))
    return F,ov
# ================= 1: the Rock =================
def s1(u,d,t):
    F=Frame(None,t);Y=GY
    sea(F,Y,1.1)
    k=eio(u/d)
    beams,pts=alcatraz(F,t,0,Y,-17,1.0,ry=lerp(.1,-.08,k),sweep=lerp(-.75,.5,k),power=1.0)
    for i,(x,z,sx) in enumerate(((-34,-95,30),(30,-100,34))):
        F.add('hill_rock',T(x,Y-2,z)@S(sx,11,10),'hills',cast=False)
    for i in range(30):
        x=-26+i*1.8+hsh(i)*1.2;F.add('orb',T(x,Y+.5+hsh(i+3)*1.6,-84)@S(.11),'gold_b' if i%4 else 'lampw',cast=False)
    for i in range(3):
        F.add('rock',T(-7+i*7.4,Y+.1,4-i*2)@Ry(i*2)@S(1.0+.4*hsh(i),.8,1.0),'rockp')
    c=cam((lerp(1.4,-.3,k),Y+lerp(2.2,4.4,k),-15),lerp(92,68,k),yaw=lerp(.3,-.1,k),pitch=lerp(.035,.16,k),t=t)
    F.env=nightE(t,**c,focus_at=(0,Y+3,-16),ap=3,moon=(205,330,62),beams=beams,points=pts+[((-3,Y+4,-13),(1.2,.8,.35),7),((8,Y+1.5,-11),(1.0,.7,.3),5)])
    ov=[('fogbank',t,.34,1040,1500,(120,140,190)),('title','THE ROCK',420,270,CREAM,pop(u,.5),-.02),('tag','ALCATRAZ · SAN FRANCISCO BAY',600,pop(u,1.0),52),
        ('stamp','NO ESCAPE',540,1700,112,pop(u,d*.66),-.06),('bars',1-ease(cl(u/.42)))]
    return F,ov
# ================= 2: the three =================
def s2(u,d,t):
    F=Frame(None,t)
    ground(F,'wood',p='wood_t')
    F.add('quad',T(0,GY+5.3,-2.6)@S(8.3,10.8,1),'base',tex='chart',cast=False)
    F.add('w_stone',T(0,GY,-2.75),'cellwall',cast=False);F.add('w_stone',T(0,GY+17,-2.8),'cellwall',cast=False)
    who=('frank','john','clar');xs=(-2.75,0,2.75);ts=(.75,2.05,2.85);tx=('p_fm','p_ja','p_ca')
    ov=[]
    fl=0
    for i,(w,x,tt) in enumerate(zip(who,xs,ts)):
        k=back(prog(u,tt-.45,.45))
        x0=x+(1-k)*(-7 if i==0 else 7 if i==2 else 0);y0=GY-(1-k)*(6 if i==1 else 0)-.55
        s=.76
        z=.1 if i==1 else -.15
        e=mix(u,[(0,'neutral'),(tt+.2,('stern','smirk','neutral')[i]),(d*.82,'smirk')])
        hl=(-.95,-2.05,1.2);hr=(.95,-2.05,1.2)
        stand(F,w,(x0,y0,z),t,s,yaw=0,e=e,seed=i*.3,turn=math.sin(t*1.3+i*2)*.08,
              arms=dict(L=A_(hl,'grip',(1,0,.3),(0,0,1),(0,1,0),(-1,-.6,-.3)),R=A_(hr,'grip',(-1,0,.3),(0,0,1),(0,1,0),(1,-.6,-.3))))
        F.add('quad',T(x0,y0+5.3*s-2.0*s,z+1.55*s)@S(2.3,1.16,1),'base',tex=tx[i])
        fl=max(fl,flash(u-tt,.34,.16))
    k=eio(u/d)
    c=cam((lerp(-.6,.4,k),lerp(-2.25,-1.95,k),0),lerp(28,30,k),yaw=lerp(.12,-.1,k),pitch=.03,t=t)
    F.env=cellE(t,**c,focus_at=(0,-1.5,.5),ap=5,key=(2.1,1.9,1.65),amb=(.28,.29,.36),points=[((0,GY+9,3.5),(1.3,1.15,.9),10)],flash=fl,shadow_size=10,vignette=.6)
    ov+=[('title','3 PRISONERS',330,190,CREAM,pop(u,.15),-.02),('title','1 PLAN',520,230,GOLD,pop(u,d*.68),-.02),('motes',t,20,(255,230,190),.25,8)]
    return F,ov
# ================= 3: digging =================
def s3(u,d,t):
    F=Frame(None,t);cellroom(F,back=-2.0)
    vx,vy,vz=1.35,GY+2.15,-1.92
    vent(F,vx,vy,vz,1.45)
    # the hole grows around the vent as months pass
    n=int(cl(u/(d-.6))*30)
    for i in range(30):
        side=i%4;a=(i//4)/7.0
        hx=vx+(-.98+1.96*a if side<2 else (-1.0 if side==2 else 1.0));hy=vy+((.72 if side==0 else -.72) if side<2 else -.68+1.36*a)
        if i<n:F.add('blob',T(hx,hy,vz-.01)@Rz(i)@S(.11,.08,.04),'black',cast=False)
    month=min(5,int(u/(d-.5)*6))
    names=('JAN','FEB','MAR','APR','MAY','JUNE')
    F.add('quad',T(-2.2,GY+5.3,-1.9)@Rz(.05)@S(1.9,2.1,1),'base',tex='cal_'+names[month])
    for m in range(month):
        a=u-(m+1)*(d-.5)/6
        if 0<a<1.1:
            F.add('quad',T(-2.2+a*(1.5 if m%2 else -1.8),GY+5.3-a*a*4.5,-1.6+a)@Rz(a*3*(1 if m%2 else -1))@Ry(a*4)@S(1.9,2.1,1),'base',tex='cal_'+names[m],cast=False)
    scr=math.sin(t*15)
    pos=(-1.25,GY-1.25,-.35);s=.86;yaw=2.05
    hand=V(vx-.98+.06*scr,vy+.1*math.sin(t*7.5),vz+.42)
    dr=prog(u,d*.62,.4)
    stand(F,'frank',pos,t,s,yaw=yaw,e=mix(u,[(0,'stern'),(d*.45,'sly')]),legs=False,turn=-.75+.5*cl((u-d*.8)*3),nod=.16,lean=-.08,
          arms=dict(R=A_(loc(pos,s,yaw,tuple(hand)),'grip',(0,0,1),(-1,0,0),(0,1,0),(1,-.6,-.5)),
                    L=A_(loc(pos,s,yaw,(vx-1.6,vy-1.0,vz+.5)),'open',(.2,.3,1),(0,0,1),(1,0,0),(-1,-.9,0))))
    kneel_legs(F,T(pos[0],pos[1]+5.3*s,pos[2])@Ry(yaw)@S(s),'frank',(GY-pos[1]-5.3*s)/s)
    tip=hand+V(.33,.07,-.2)
    bar(F,tuple(hand-V(.22,.04,-.14)),tuple(tip),.9,'metal',mesh='spoon') if dr<.5 else None
    chips(F,(vx-.9,vy+.1,vz+.2),t,26,size=.085)
    if dr>0:
        # the drill made from a vacuum cleaner motor
        ox=lerp(5.0,vx+1.05,back(dr));oy=vy+.62;j=math.sin(t*70)*.025
        F.add('tube',T(ox+.55,oy+j,vz+.75)@Ry(-.5)@Rz(PI/2)@S(.75,1.1,.75),'vent_p')
        F.add('tube',T(ox-.12,oy+j,vz+.52)@Ry(-.5)@Rz(PI/2)@S(.5,.45,.5),'metal')
        bar(F,(ox-.3,oy+j,vz+.45),(ox-.85,oy+j,vz+.12),.14,'metal',mesh='tube')
        for i in range(7):F.add('blob',T(ox+.2+i*.19,oy-.1-i*.02,vz+1.0)@S(.05),'black',cast=False)
        bar(F,(ox+1.0,oy,vz+.9),(ox+3.5,oy-2.4,vz+1.4),.09,'black')
        chips(F,(ox-.85,oy,vz+.2),t*1.9,20,size=.06)
    k=eio(u/d)
    c=cam((lerp(-.15,.45,k),lerp(-2.2,-2.45,k),-1),lerp(28.5,23.5,k),yaw=lerp(-.22,.16,k),pitch=.06,t=t)
    F.env=cellE(t,**c,focus_at=(vx-.6,vy,vz+.3),ap=6,points=[((-.5,GY+4.5,1.6),(2.0,1.45,.8),8),((4.0,GY+3,.8),(.45,.65,1.3),7),((vx,vy,vz+.5),(.5,.35,.15),2.2)])
    ov=[('title','MONTHS OF',320,180,CREAM,pop(u,.2),-.02),('title','DIGGING',495,240,GOLD,pop(u,.45),-.02),('tag','SHARPENED SPOONS',1680,pop(u,d*.4) if u<d*.64 else 0),
        ('tag','VACUUM-MOTOR DRILL',1680,pop(u,d*.68)),('motes',t,34,(220,210,190),.3,12)]
    return F,ov
# ================= 4: the fake heads =================
def s4(u,d,t):
    F=Frame(None,t);cellroom(F,back=-3.6,sides=False)
    ty=GY+2.0
    plank(F,(0,ty,0),(7.6,.26,3.0),'wood_t')
    for x in(-3.4,3.4):plank(F,(x,GY+1.0,0),(.26,2.0,2.6),'wood_t')
    cue=(.9,1.45,2.0,2.95)        # soap, toothpaste, toilet paper, hair
    def fly(i,target,start):
        k=prog(u,cue[i]-.4,.45);p=V(*start)+(V(*target)-V(*start))*ease(k)+V(0,math.sin(k*PI)*1.3,0)
        return p,k
    p,k=fly(0,(-2.7,ty+.36,.65),(-8,ty+3,2))
    if k>0:
        plank(F,tuple(p),(1.05,.46,.66),'soap',ry=.35+(1-k)*6)
        plank(F,(p[0]-.5,p[1]-.08,p[2]+.65),(.72,.34,.46),'soap',ry=-.5+(1-k)*5)
    p,k=fly(1,(2.45,ty+.38,.95),(8,ty+3,2))
    if k>0:F.add('paste',T(*p)@Ry(-.45+(1-k)*7)@Rx(-.2)@S(1.55),'paste_p')
    p,k=fly(2,(2.75,ty+.66,-.55),(7,ty+6,0))
    if k>0:
        F.add('roll',T(*p)@Ry((1-k)*5)@S(1.55),'roll_p')
        F.add('roll',T(p[0]+.35,p[1]+1.0*k,p[2]-.15)@S(1.35),'roll_p')
    p,k=fly(3,(-2.7,ty+.32,-.55),(-6,ty+6,1))
    if k>0:
        for i in range(3):F.add('hair6',T(p[0]+(i-1)*.35,p[1]-.42+i*.1,p[2]+i*.12)@Rz((i-1)*.7)@Ry(i*2)@S(.45),'dummy')
    # the head grows from paste, gets its colour, then its hair
    g=back(prog(u,d*.5,.55));col=u>d*.62;hairk=prog(u,d*.68,.35)
    if g>0:
        spin=(1-ease(prog(u,d*.5,d*.3)))*-4.5+math.sin(t*1.2)*.1
        sc=1.45*g
        H=T(0,ty+.35,.1)@Ry(spin)@S(sc)
        dummy(F,H,'dummy' if col else 'dummy_raw',hair=False,brows=col)
        if hairk>0:F.add('hair6',T(0,(1-back(hairk))*4.0,0)@H,'dummy')
        F.add('neck',H@T(0,.05,0),'dummy' if col else 'dummy_raw')
    # two more heads pop up behind
    for i,(x,tt) in enumerate(((-2.25,d*.8),(2.2,d*.86))):
        q=back(prog(u,tt,.35))
        if q>0:dummy(F,T(x,ty+.3,-1.0)@Ry(-x*.12)@S(.95*q),'dummy')
    for i in range(22):
        a=u-d*.5-hsh(i)*.3
        if 0<a<.7:F.add('chunk',T(math.cos(i*2.4)*a*3.6,ty+.8+math.sin(a*4.5)*hsh(i+2)*2,math.sin(i*2.4)*a*2.4+.3)@Rz(a*8+i)@S(.11),'dummy_raw',cast=False)
    k=eio(u/d)
    c=cam((0,lerp(-2.35,-2.0,k),0),lerp(33,26.5,k),yaw=lerp(.3,-.2,k),pitch=lerp(.3,.17,k),t=t)
    F.env=cellE(t,**c,focus_at=(0,ty+1,.6),ap=8,key=(2.0,1.7,1.35),points=[((-3,ty+3.5,2),(2.0,1.35,.65),7),((3.5,ty+2,1),(.6,.8,1.6),6),((0,ty+3,-2),(1.2,.8,.4),5)],
        flash=flash(u-d*.62,.25,.2))
    ov=[]
    for i,(txt,x,y) in enumerate((('SOAP',260,1620),('TOOTHPASTE',780,1620),('TOILET PAPER',300,1730),('REAL HAIR',790,1730))):
        ov.append(('tag',txt,y,pop(u,cue[i]),56,(255,196,61),x))
    ov+=[('title','FAKE HEADS',400,240,GOLD,pop(u,d*.52),-.03),('motes',t,30,(255,215,160),.3,10)]
    return F,ov
# ================= 5: the raincoats =================
def s5(u,d,t):
    F=Frame(None,t);ground(F,'cobble',p='cellfloor')
    F.add('w_stone',T(0,GY,-9),'cellwall',cast=False);F.add('w_stone',T(0,GY+17,-9.1),'cellwall',cast=False)
    merge=d*.55
    for i in range(56):
        a=i*2.39996;r=8.5+hsh(i)*5
        start=V(math.cos(a)*r*.8,math.sin(a)*r*.9+1.0,(hsh(i+1)-.5)*5)
        k=eio(prog(u,.1+i*.022,.7))
        row=i//8;col_=i%8
        dest=V(-2.45+col_*.7+(hsh(i+3)-.5)*.25,GY+.55+(6-row)*.2+hsh(i+2)*.2,-1.5+row*.52)
        m=eio(prog(u,merge-.15+hsh(i+7)*.2,.4))
        if m>=1:continue
        p=start+(dest-start)*k+V(0,math.sin(k*PI)*1.2,0)
        if k<=0:continue
        p=p+(V(0,GY+1.2,0)-p)*m
        spin=(1-k)*6
        F.add('raincoat',T(*p)@Ry(spin+(hsh(i+4)-.5)*k)@Rz(spin*.6+(hsh(i+5)-.5)*(1.3 if k>.9 else .4))@Rx(-PI/2*ease(prog(k,.7,.3))*.92)@S(.95*(1-m*.7)),f'coat{i%6}')
    r=back(prog(u,merge,.5))
    if r>0:
        F.add('raft',T(0,GY+.85,.1)@Ry(.42+.25*math.sin(u*.8))@S(r*1.0,r*1.0,r*1.0),'raft_p')
        for i,(x,ry) in enumerate(((-1.6,.6),(1.7,-.5))):
            F.add('paddle',T(x,GY+1.5,1.9)@Ry(ry)@Rz(PI/2*(1 if i else -1))@S(r),'paddle_p')
    # steam pipes that seal the seams
    for j,y in enumerate((GY+4.6,GY+5.5)):
        bar(F,(-9,y,-4.5),(9,y,-4.5),.55-j*.15,'pipe',mesh='tube')
        for x in(-4.5,0,4.5):F.add('ring',T(x,y,-4.5)@Rz(PI/2)@S(.32-j*.08,1.6,.32-j*.08),'vent_p')
    k=eio(u/d)
    c=cam((0,lerp(-1.6,-2.9,k),0),lerp(40,29,k),yaw=lerp(-.25,.2,k),pitch=lerp(.22,.46,k),t=t)
    F.env=cellE(t,**c,focus_at=(0,GY+1,0),ap=5,key=(2.0,1.7,1.4),amb=(.34,.34,.42),shadow_size=10,shadow_at=(0,GY,0),
        points=[((-4,GY+4,2),(2.0,1.3,.6),9),((5,GY+3,0),(.55,.75,1.5),9)],flash=flash(u-merge,.4,.22))
    cnt=int(min(1,u/(merge-.1))*52)+1
    ov=[('title',f'{cnt if cnt<50 else "50+"}',370,330,GOLD,1,-.02),('title','STOLEN RAINCOATS',560,130,CREAM,pop(u,.3),-.02),
        ('tag','SEAMS SEALED ON HOT STEAM PIPES',1690,pop(u,d*.66),52)]
    if u>d*.6:
        ov=[('smoke',250,700,t,.7),('smoke',830,660,t+1.3,.7)]+ov
    return F,ov
# ================= 6: the bellows =================
def s6(u,d,t):
    F=Frame(None,t);cellroom(F,back=-5,sides=False)
    pump=.5+.5*math.sin(u*7.6)
    infl=eio(prog(u,.5,d-1.1))
    half=lerp(.55,1.25,pump)
    cy=GY+4.0;cz=.7;cx=-1.1
    F.add('bellows',T(cx,cy,cz)@S(half*2,1.45,1.45),'conc')
    for side in(-1,1):F.add('conc_end',T(cx+side*(half+.08),cy,cz)@Ry(PI if side<0 else 0)@S(1.45),'conc')
    pos=(cx,GY-.55,-.75);s=.92
    stand(F,'clar',pos,t,s,e=mix(u,[(0,'stern'),(d*.45,'grin')]),turn=.15*math.sin(u*1.7),nod=.1+.05*pump,
          arms=dict(L=A_(loc(pos,s,0,(cx-half-.25,cy,cz)),'open',(0,.15,1),(1,0,0),(0,1,0),(-1,-.7,-.3)),
                    R=A_(loc(pos,s,0,(cx+half+.25,cy,cz)),'open',(0,.15,1),(-1,0,0),(0,1,0),(1,-.7,-.3))))
    ry=-.35
    F.add('raft',T(1.0,GY+.25+.5*infl,2.2)@Ry(ry)@S(.62,.1+.62*infl+.02*pump,.62),'raft_p')
    pts=[V(cx+half+.15,cy-.4,cz),V(cx+2.6,cy-1.8,cz+.6),V(cx+2.5,GY+1.0,cz+1.2),V(2.2,GY+.5+.5*infl,2.2)]
    seg=[]
    for i in range(3):
        for j in range(5):seg.append(pts[i]+(pts[i+1]-pts[i])*(j/5))
    seg.append(pts[-1])
    for a,b in zip(seg,seg[1:]):bar(F,tuple(a),tuple(b),.14,'hose',mesh='tube')
    bulge=(u*2.2)%1.0;i=int(bulge*(len(seg)-1))
    F.add('blob',T(*seg[i])@S(.17),'black')
    # music notes puffing out
    for i in range(9):
        q=(u*.6+i/9)%1
        if u*.6+i/9>=1:
            n=T(cx-2.0+math.sin(q*6+i)*.5-q*1.2,cy+.6+q*3.4,cz+.3)@Rz(.2*math.sin(t*3+i))
            F.add('orb',n@S(.19,.14,.11),'gold_b',cast=False);F.add('plank',n@T(.16,.33,0)@S(.05,.66,.05),'gold_b',cast=False);F.add('plank',n@T(.28,.6,0)@Rz(-.4)@S(.26,.07,.05),'gold_b',cast=False)
    k=eio(u/d)
    c=cam((lerp(-.3,.1,k),lerp(-1.55,-1.85,k),.5),lerp(32,28,k),yaw=lerp(.2,-.14,k),pitch=lerp(.1,.2,k),t=t)
    F.env=cellE(t,**c,focus_at=(cx,cy,cz),ap=6,key=(1.9,1.65,1.4),points=[((2.5,GY+6,3),(1.9,1.3,.65),8),((-4.5,GY+3,1),(.55,.75,1.5),8)])
    ov=[('title','A CONCERTINA',300,170,CREAM,pop(u,.2),-.02),('title','= A PUMP',455,200,GOLD,pop(u,d*.5),-.02),('motes',t,24,(255,220,170),.3,10)]
    return F,ov
# ================= 7: through the walls =================
ROUTE=[(-3.3,-2.45),(-1.5,-2.95),(-.35,-2.9),(.15,-1.7),(.15,4.9),(1.1,6.7),(2.6,7.0),(3.9,7.6),(3.95,9.05),(4.0,3.0),(4.1,-3.9),(5.6,-4.55),(7.4,-4.75)]
_RL=[0]
for a,b in zip(ROUTE,ROUTE[1:]):_RL.append(_RL[-1]+math.hypot(b[0]-a[0],b[1]-a[1]))
def route(q):
    L=cl(q)*_RL[-1]
    for i in range(len(ROUTE)-1):
        if L<=_RL[i+1]+1e-9:
            a,b=ROUTE[i],ROUTE[i+1];k=(L-_RL[i])/(_RL[i+1]-_RL[i])
            return (a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
    return ROUTE[-1]
def s7(u,d,t):
    F=Frame(None,t)
    # a slice through the cell house, seen side on
    def box_(x0,x1,y0,y1,z=0,dz=.4,p='jail_w'):plank(F,((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,dz),p)
    box_(-5.6,3.0,-5.3,6.2,-1.6,.3,'inner')
    for y0,y1 in((-5.3,-4.3),(5.7,6.25)):box_(-5.8,3.1,y0,y1,0,1.6)
    box_(-5.8,-5.35,-4.3,5.7,0,1.6);box_(2.55,3.05,-4.3,5.7,0,1.6)
    box_(-1.15,-.8,-1.9,5.7,0,1.5);box_(-1.15,-.8,-4.3,-3.55,0,1.5)
    for y in(-.5,2.6):box_(-5.35,-1.15,y,y+.3,0,1.5)
    for y in(-4.3,-.2,2.9):
        F.add('cellfront',T(-4.3,y,-.85)@S(.5,.5,.6),'bars_p')
    for y in(-.2,2.9):
        bed(F,-2.9,y,-.3,.62,person_=True)
        dummy(F,T(-3.98,y+.92,-.25)@Rz(1.4)@T(0,-.75,0)@S(.4))
    bed(F,-2.9,-4.3,-.3,.62,person_=True)
    dummy(F,T(-3.98,-3.38,-.25)@Rz(1.4)@T(0,-.75,0)@S(.4))
    F.add('vent',T(-.55,-4.0,.1)@Ry(1.2)@Rz(1.9)@S(.62),'vent_p')
    for x in(-.45,1.9):bar(F,(x,-4.3,-.9),(x,5.7,-.9),.28,'pipe_g',mesh='tube')
    for y in(-2.0,0.5,3.0):bar(F,(-.45,y,-.9),(1.9,y,-.9),.18,'pipe',mesh='tube')
    F.add('tube',T(2.55,6.6,0)@S(.75,.8,.75),'vent_p');F.add('ring',T(2.55,7.05,0)@S(.55,2,.55),'vent_p')
    F.add('chimney',T(3.95,-4.3,-.5)@S(1.0,1.86,1.0),'chim')
    ground(F,'cobble',y=-5.3,p='cellfloor') if False else None
    plank(F,(-3.5,-7.6,0),(13,4.6,3),'ground_r')
    for i in range(6):F.add('rock',T(3.4+i*.75,-5.6-.25*(i%2),.8)@Ry(i*1.7)@S(.9,.75,.9),'rockp')
    sea(F,-5.55,.45)
    for x in(-9,-6.6,8.5,11):F.add('cellfront',T(x,-5.3,-3.5)@S(.5,.55,1),'black')
    # three figures on the route, a dotted trail behind the first
    prog_=cl((u-.35)/(d-.75))
    q0=prog_*1.0
    nd=int(q0*46)
    for i in range(nd):
        x,y=route(i/46)
        F.add('orb',T(x,y,1.0)@S(.09),'gold_b',cast=False)
    for j,w in enumerate(('frank','john','clar')):
        q=q0-j*.085
        if q<=0:q=.0
        x,y=route(q);climb=abs(route(cl(q+.02))[1]-y)>abs(route(cl(q+.02))[0]-x)
        s=.3;sw=math.sin(t*11+j*2)
        if climb:arms=dict(R=A_((1.0,.6+sw*.7,.8),'grip',(0,1,0),(0,0,1),(-1,0,0),(1,-.6,-.2)),L=A_((-1.0,.6-sw*.7,.8),'grip',(0,1,0),(0,0,1),(1,0,0),(-1,-.6,-.2)))
        else:arms=dict(R=A_((1.3,-2.0,.2+sw*.7)),L=A_((-1.3,-2.0,.2-sw*.7)))
        yaw=PI if climb else (.9 if route(cl(q+.02))[0]>=x else -.9)
        stand(F,w,(x-(j==0)*0,y-2.6*s,1.15+j*.02),t,s,yaw=yaw,e='stern',arms=arms,seed=j*.4,legs=True)
    lead=route(q0)
    follow=eio(cl(u/.8));wide=eio(prog(u,d*.72,d*.25))
    ty=lerp(lerp(-2.2,min(max(lead[1],-1.8),5.5),follow),.9,wide)
    tx=lerp(lerp(-2.0,min(max(lead[0]*.6,-2),2.0),follow),.3,wide)
    c=cam((tx,ty,0),lerp(lerp(30,38,follow),62,wide),yaw=.07*math.sin(u*.9),pitch=.05,t=t)
    lx,ly=lead
    F.env=nightE(t,**c,focus_at=(tx,ty,.8),ap=3,moon=(905,330,56),fog0=70,fogmax=.3,key=(.95,1.05,1.45),amb=(.3,.32,.46),shadow_size=12,shadow_at=(0,0,0),
        points=[((lx,ly+.4,2.6),(2.3,1.6,.7),4.5),((-3.0,4.6,2.0),(1.0,.75,.4),5),((.6,1.0,.6),(.35,.5,.9),6),((5.5,-3.5,2),(.5,.7,1.2),6)])
    ov=[('title','JUNE 11, 1962',330,160,CREAM,pop(u,.2),-.02)]
    lab=(( 'THROUGH THE VENT',0,.2),('UP THE PIPES',.2,.46),('ACROSS THE ROOF',.46,.68),('DOWN TO THE SHORE',.68,1.01))
    for txt,a,b in lab:
        if a<=prog_<b:ov.append(('tag',txt,1700,pop(prog_,a,.06)))
    return F,ov
pal('jail_w',WOOD=(.45,.42,.37),WOOD2=(.36,.33,.3))
pal('inner',WOOD=(.12,.13,.17),WOOD2=(.1,.11,.14))
pal('ground_r',WOOD=(.16,.13,.12),WOOD2=(.12,.1,.09))
# ================= 8: left behind =================
def s8(u,d,t):
    F=Frame(None,t);cellroom(F,back=-3.0)
    vx,vy,vz=.5,GY+2.3,-2.9
    tug=1 if u<d*.62 else 0
    j=math.sin(t*23)*.045*tug*(1 if math.sin(t*3.1)>-.2 else 0)
    vent(F,vx+j,vy,vz,1.75,rz=j*.5)
    bed(F,-4.6,GY,-1.6,1.0,person_=False)
    up=eio(prog(u,d*.64,.7))
    pos=(lerp(-1.0,-.45,up),GY-lerp(1.6,.75,up),lerp(-.9,.2,up));s=.92;yaw=lerp(2.35,.25,up)
    r0=(vx-.55+j,vy+.1,vz+.55);l0=(vx-1.1+j,vy-.45,vz+.55)
    hr=V(*loc(pos,s,yaw,r0));hl=V(*loc(pos,s,yaw,l0))
    hr=hr+(V(1.25,-2.45,.3)-hr)*up;hl=hl+(V(-1.25,-2.45,.3)-hl)*up
    stand(F,'west',pos,t,s,yaw=yaw,e=mix(u,[(0,'stern'),(d*.25,'worry'),(d*.66,'sad')]),legs=False,
          turn=lerp(-1.0,0,up),nod=.05+.2*up*prog(u,d*.8,.5),look=(0,.06*up),
          arms=dict(R=A_(tuple(hr),'grip' if up<.4 else 'relax',(0,0,1) if up<.4 else (0,-1,.2),(-1,0,0),(0,1,0),(1,-.7,-.4)),
                    L=A_(tuple(hl),'grip' if up<.4 else 'relax',(0,0,1) if up<.4 else (0,-1,.2),(1,0,0),(0,1,0),(-1,-.7,-.4))))
    kneel_legs(F,T(pos[0],pos[1]+5.3*s,pos[2])@Ry(yaw)@S(s),'west',(GY-pos[1]-5.3*s)/s)
    F.add('cellfront',T(4.1,GY,.9)@S(.9,1.2,1),'bars_p')
    for i in range(14):
        F.add('chunk',T(vx-1.2+hsh(i)*2.4,GY+.1,vz+.3+hsh(i+2)*1.2)@Rz(i)@S(.1+.1*hsh(i+4)),'cellwall',cast=False)
    bar(F,(vx+.7,GY+.12,vz+1.4),(vx+1.5,GY+.12,vz+1.9),.9,'metal',mesh='spoon')
    k=eio(u/d)
    c=cam((lerp(.1,-.2,k),lerp(-2.6,-2.0,k),-1.2),lerp(25,28,k),yaw=lerp(.34,-.05,k),pitch=.08,t=t)
    F.env=cellE(t,**c,focus_at=(pos[0],pos[1]+4.6*s,pos[2]),ap=7,key=(1.0,1.05,1.3),points=[((2.8,GY+5,1.5),(.7,.95,1.8),8),((-2.0,GY+3.5,.8),(1.3,.9,.5),6)],sat=1.04-.34*up)
    ov=[('tag','ALLEN WEST',330,pop(u,.25),66),('title','STUCK',500,220,CREAM,pop(u,d*.3) if u<d*.62 else 0,-.02),('title','LEFT BEHIND',500,210,RED,pop(u,d*.68),-.03),('motes',t,26,(200,210,240),.3,9)]
    return F,ov
# ================= 9: into the black water =================
def paddler(F,who,M,t,ph,s=.46):
    """a kneeling paddler placed in the raft's own space"""
    pl=math.sin(t*3.4+ph)
    root=M@T(0,2.55*s,0)@S(s)
    hand=V(1.35,-1.3+max(0,math.cos(t*3.4+ph))*.5,.6+pl*.9);low=V(2.9,-2.35,.5+pl*1.6)
    character(F,who,root,t,expr('stern'),nod=.12+.06*pl,turn=.1*math.sin(t+ph),lean=.0,seed=ph*.2,
        arms=dict(R=A_(tuple(hand),'grip',(0,0,1),(-1,0,0),(0,1,0),(1,-.7,-.5)),L=A_((.55,hand[1]+.55,hand[2]-.05),'grip',(.3,0,1),(0,-1,0),(1,0,0),(-1,-.6,-.2))))
    grip=(root@V(hand[0],hand[1],hand[2],1))[:3];tip=(root@V(low[0],low[1],low[2],1))[:3]
    dv=nz(tip-grip)
    bar_to=grip+dv*1.25
    y=-dv;x=nz(np.cross(y,V(0,0,1)));z=np.cross(x,y)
    F.add('paddle',basis(x*1.25,y*1.3,z*1.25,grip+dv*1.85),'paddle_p')
def raft_men(F,t,x,y,z,ry,s=1.0,men=3):
    bob=math.sin(t*1.8+x)*.1
    M=T(x,y+bob,z)@Ry(ry)@Rz(math.sin(t*1.3)*.035)@S(s)
    F.add('raft',M,'raft_p')
    for i,(w,dx) in enumerate((('frank',-1.75),('john',.05),('clar',1.75))[:men]):
        paddler(F,w,M@T(dx,.2,-.15)@Ry(PI/2*.55),t,i*1.1)
    return M
def s9(u,d,t):
    F=Frame(None,t);Y=GY
    sea(F,Y,.9)
    beams,pts=alcatraz(F,t,-9,Y,-52,1.0,ry=.2,aim=V(lerp(-20,7,eio(prog(u,d*.3,d*.55))),Y-1,lerp(10,-8,eio(prog(u,d*.3,d*.55)))),half=3.8,power=1.15)
    go=eio(cl((u-.3)/(d-.3)))
    x=lerp(-1.2,4.2,go);z=lerp(2.5,-22,go)
    raft_men(F,t,x,Y+.45,z,lerp(1.05,1.25,go),1.0)
    for i in range(16):
        a=i/16
        F.add('blob',T(x-a*2.4+(hsh(i)-.5)*(1+a*2),Y+.14,z+a*7+1.4)@S(.3*(1-a)+.04,.07,.16),'foam',cast=False)
    k=eio(u/d)
    c=cam((lerp(-.4,1.6,k),Y+lerp(1.9,2.6,k),lerp(-.5,-9,k)),lerp(27,40,k),yaw=lerp(-.12,.1,k),pitch=lerp(.19,.13,k),t=t)
    F.env=nightE(t,**c,focus_at=(x,Y+1.5,z),ap=5,moon=(800,380,88),fog0=50,fog1=120,beams=beams,key=(.75,.95,1.65),
        points=pts+[((x-1.5,Y+3.5,z+4),(1.1,.9,.6),7),((x+3,Y+2,z-1),(.5,.8,1.6),6)])
    van=prog(u,d*.62,d*.36)
    ov=[('fogbank',t,.3+.55*van,880,1700,(126,148,196)),('tag','10:30 PM',340,pop(u,.3),62),('title','VANISHED',520,250,CREAM,pop(u,d*.72),-.02),('motes',t,30,(200,215,255),.3,7)]
    return F,ov
# ================= 10: the clues =================
def s10(u,d,t):
    F=Frame(None,t);Y=GY;cut=d*.53
    ov=[]
    if u<cut:
        sea(F,Y,.55)
        # the search boat and its lamp
        bx=lerp(-9,-3.3,eio(prog(u,0,cut)));bz=-8
        F.add('rowboat',T(bx,Y+.35+math.sin(t*1.7)*.12,bz)@Ry(-.25)@Rz(math.sin(t*1.4)*.04)@S(1.15),'boat_p')
        pos=(bx+.6,Y-1.2,bz);s=.6
        px,pz=.7,1.6;py=Y+.32+math.sin(t*2.0)*.07
        stand(F,'guard',pos,t,s,yaw=.75,e='stern',legs=False,arms=dict(R=A_((.9,-1.0,1.5),'grip',(0,0,1),(-1,0,0),(0,1,0),(1,-.8,-.3))))
        lh=(bx+1.55,Y+2.5,bz+.9);F.add('lantern',T(*lh)@S(.55),'metal')
        rel=prog(u,cut*.62,.45)
        M=T(px,py,pz)@Ry(.35+math.sin(t*.9)*.12)@Rz(math.sin(t*1.6)*.05)
        plank(F,(px,py,pz),(2.0,.3,1.35),'rubber',ry=.35+math.sin(t*.9)*.12) if rel<.5 else None
        if rel>0:
            F.add('quad',M@T(0,.2+1.5*back(rel),.1)@Rx(-PI/2*(1-ease(rel))-.12*rel)@S(2.4*rel,1.6*rel,1),'base',tex='env')
            plank(F,(px,py,pz),(2.2,.1,1.5),'rubber',ry=.35)
        for i in range(3):
            q=(t*.5+i/3)%1
            F.add('ring',T(px,Y+.12,pz)@S(1.25+q*1.8,.14*(1-q),1.25+q*1.8),'ripple',cast=False)
        k=eio(u/cut)
        c=cam((lerp(-1.0,.35,k),Y+lerp(1.7,1.5,k),lerp(-2,.6,k)),lerp(31,21,k),yaw=lerp(-.2,.06,k),pitch=lerp(.17,.29,k),t=t)
        F.env=dawnE(t,**c,focus_at=(px,py+.6*rel,pz),ap=6,sun=1,moon=(860,800,54),beams=[(lh,(px,py-.3,pz),7.5,.7,30,(1.6,1.35,.8))],
            points=[(lh,(2.0,1.5,.7),6),((px+.5,py+2.5,pz+2),(1.0,.8,.55),5)])
        ov=[('tag','2 DAYS LATER',330,pop(u,.15),66),('title','A PACKET OF',500,150,CREAM,pop(u,cut*.45),-.02),('title','LETTERS',660,210,GOLD,pop(u,cut*.62),-.02),('fogbank',t,.22,980,1480,(230,190,180))]
    else:
        v=u-cut
        sea(F,Y-.5,.45,z0=0)
        F.add('g_sand',T(0,Y,19.4)@S(1,1,.2),'beach',cast=False)
        roll=math.sin(v*2.1)
        for i in range(30):
            x=-8+i*.56+hsh(i)*.4;F.add('blob',T(x,Y+.02,3.1+roll*.5+math.sin(i*.9)*.25)@S(.55,.06,.24),'foam',cast=False)
        vz=lerp(3.2,5.6,eio(prog(v,0,1.3)));vy=Y+.38
        F.add('vest',T(.2,vy,vz)@Ry(.3*math.sin(v*1.4)*(1-prog(v,.4,.8)))@Rx(-1.25)@Rz(.5)@S(1.5),'vest_p')
        for i,(x,z,s) in enumerate(((-4.2,7.5,.7),(3.8,5.2,1.0),(4.9,8.2,.5),(-3.3,4.3,.45))):F.add('rock',T(x,Y+.2,z)@Ry(i*2.3)@S(s),'rockp')
        bar(F,(-3.0,Y+.12,8.6),(-1.2,Y+.12,9.2),.8,'paddle_p',mesh='paddle')
        F.add('hill_rock',T(-14,Y-1,-60)@S(20,13,10),'hills',cast=False);F.add('hill_rock',T(18,Y-1,-70)@S(26,16,10),'hills',cast=False)
        k=eio(v/(d-cut))
        c=cam((lerp(.8,.2,k),Y+lerp(1.5,1.0,k),lerp(4.6,5.8,k)),lerp(27,19,k),yaw=lerp(.3,-.05,k),pitch=lerp(.32,.48,k),t=t)
        F.env=dawnE(t,**c,focus_at=(.2,vy,vz),ap=8,flash=flash(v,.35,.2),points=[((1.5,Y+3,vz+2),(1.4,1.0,.6),6)])
        ov=[('tag','CRONKHITE BEACH',330,pop(v,.15),58),('title','A LIFE VEST',500,190,CREAM,pop(v,.4),-.02),('title','NO BODIES',700,200,RED,pop(v,(d-cut)*.6),-.02)]
    return F,ov
# ================= 11: still wanted =================
def s11(u,d,t):
    F=Frame(None,t);cut=d*.45
    if u<cut:
        cellroom(F,back=-3.2,sides=False)
        ty=GY+1.6
        plank(F,(0,ty,0),(9,.3,6),'wood_t')
        M=T(.0,ty+.2,.2)@Ry(-.08)@Rx(-PI/2)
        plank(F,(0,ty+.17,.2),(4.0,.06,4.9),'paperp',ry=-.08)
        F.add('quad',M@T(0,0,.02)@S(3.8,4.8,1),'base',tex='case')
        F.add('mug',T(3.1,ty+.15,-1.3)@S(1.5),'metal')
        plank(F,(-3.0,ty+.3,1.6),(1.5,.1,.14),'black',ry=.7)
        k=eio(u/cut)
        c=cam((0,lerp(ty+.1,ty+.3,k),.4),lerp(31,27,k),yaw=lerp(.22,-.06,k),pitch=lerp(.92,1.05,k),t=t)
        F.env=cellE(t,**c,focus_at=(0,ty+.3,.2),ap=5,key=(1.7,1.45,1.1),shadow_at=(0,ty,0),points=[((-2.5,ty+3,-1),(2.2,1.6,.8),7),((3,ty+2,2),(.5,.7,1.4),6)])
        ov=[('tag','FBI · 1979',330,pop(u,.2),66),('stamp','CASE CLOSED',540,1010,150,pop(u,cut*.58),-.13),('motes',t,24,(255,215,160),.3,8)]
    else:
        v=u-cut
        ground(F,'wood',p='wood_t')
        F.add('w_wood',T(0,GY,-2.6),'wood_t',cast=False);F.add('w_wood',T(0,GY+17,-2.7),'wood_t',cast=False)
        for i,(x,tx) in enumerate(((-2.5,'w_fm'),(0,'w_ja'),(2.5,'w_ca'))):
            q=back(prog(v,.1+i*.22,.35))
            if q>0:
                y=-1.0+(.35 if i==1 else -.15)
                F.add('quad',T(x,y,-2.3+(1-q)*5)@Rz((i-1)*-.05+(1-q)*.5)@S(2.3,3.07,1),'base',tex=tx)
                F.add('orb',T(x,y+1.42,-2.15)@S(.11),'red_b',cast=False)
        pos=(lerp(5.5,3.3,eio(prog(v,.7,1.0))),GY-1.1,1.4)
        silhouette(F,(-3.6,GY-2.6,2.6),t,.9,yaw=2.6,legs=False,who='shadow')
        k=eio(v/(d-cut))
        c=cam((0,lerp(-.35,-.1,k),-1),lerp(36,31,k),yaw=lerp(-.2,.12,k),pitch=.03,t=t)
        F.env=cellE(t,**c,focus_at=(0,-1,-2.3),ap=6,key=(1.6,1.35,1.05),flash=flash(v,.35,.2),points=[((0,2.5,1.5),(2.0,1.45,.75),7),((-4,-2,1),(.5,.7,1.5),7)])
        ov=[('tag','U.S. MARSHALS',330,pop(v,.2),60),('title','STILL',500,200,CREAM,pop(v,.6),-.02),('title','LOOKING',690,240,RED,pop(v,.85),-.02),('motes',t,24,(255,215,160),.25,8)]
    return F,ov
# ================= 12: drowned, or free? =================
def s12(u,d,t):
    F=Frame(None,t);Y=GY
    sea(F,Y,.8)
    k=eio(u/d)
    # the bridge and the sleeping city ahead
    for x in(-8.5,8.5):F.add('bridge_tower',T(x,Y,-62)@S(1.55),'bridge_o',cast=False)
    bar(F,(-30,Y+4.4,-62),(30,Y+4.4,-62),.55,'bridge_o_w')
    def cable(x):
        if abs(x)<8.5:return Y+5.0+(x/8.5)**2*10.0
        return Y+15.0-min(1,(abs(x)-8.5)/17)**.8*10.4
    xs=[-28+i*1.6 for i in range(36)]
    for a,b in zip(xs,xs[1:]):bar(F,(a,cable(a),-62),(b,cable(b),-62),.14,'bridge_o_w',cast=False)
    for a in xs:bar(F,(a,Y+4.4,-62),(a,cable(a),-62),.05,'bridge_o_w',cast=False)
    for i in range(34):F.add('orb',T(-27+i*1.62,Y+4.95,-61.4)@S(.15),'gold_b',cast=False)
    F.add('hill_rock',T(-30,Y-1,-84)@S(30,17,10),'hills',cast=False);F.add('hill_rock',T(34,Y-1,-88)@S(34,21,10),'hills',cast=False)
    for i in range(16):
        x=-15+i*2.0+hsh(i)
        F.add(f'house{i%3}',T(x,Y,-72-hsh(i+2)*6)@S(.55+hsh(i+4)*.45),'city',prm=(0,.45,0,0),cast=False)
    go=eio(cl(u/d))
    z=lerp(5.0,-13,go)
    raft_men(F,t,lerp(-.6,.9,go),Y+.45,z,lerp(1.25,1.45,go),.95)
    for i in range(18):
        a=i/18
        F.add('blob',T(lerp(-.6,.9,go)-a*1.3+(hsh(i)-.5)*(1+a*2.4),Y+.14,z+a*8+1.3)@S(.3*(1-a)+.04,.07,.16),'foam',cast=False)
    c=cam((0,Y+lerp(2.4,5.6,k),lerp(-6,-18,k)),lerp(34,52,k),yaw=lerp(.1,-.06,k),pitch=lerp(.15,.05,k),t=t)
    F.env=dawnE(t,**c,focus_at=(0,Y+2,z),ap=4,sun=1,moon=(540,lerp(1010,900,k),120),fog0=55,fog1=160,points=[((lerp(-.6,.9,go),Y+3.5,z+3),(1.2,.8,.5),6)],
        key=(1.8,1.05,.75),amb=(.28,.22,.38))
    ov=[('fogbank',t,.26,900,1350,(232,186,190)),('title','DROWNED?',350,200,CREAM,pop(u,d*.14),-.02),('title','OR FREE?',540,240,GOLD,pop(u,d*.34),-.02),
        ('stamp','TELL ME BELOW',540,1690,104,pop(u,d*.7),-.05),('motes',t,30,(255,205,150),.35,8)]
    return F,ov
pal('bridge_o_w',WOOD=(.7,.17,.06),WOOD2=(.55,.12,.05))
SCENES=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12]
def sound(A):
    at=A.at;D=A.D
    A.crickets(0,0,0) if False else None
    for k in range(6):A.add(A.sfx,at(0,.3+k*.5),A.noise(.05,2)*A.env(int(.05*A.SR),.002,70),.12)
    A.pop(at(0,.15),.3);A.pop(at(0,3.75),.5);A.add(A.sfx,at(0,4.95),A.whoosh(),.8);A.boom(at(0,5.57),1.1);A.rip(at(0,5.6),.35)
    A.boom(at(0,D[0]-.04),1.0);A.ding(at(0,D[0]-.04),.18,233)
    A.sea(at(1,0),D[1],.5,.35);A.boom(at(1,.5),.8);A.stamp(at(1,D[1]*.66));A.birds(at(1,1),D[1]-2,4,.04)
    for tt in(.75,2.05,2.85):A.add(A.sfx,at(2,tt),A.noise(.09,2)*A.env(int(.09*A.SR),.002,40),.55);A.ding(at(2,tt+.05),.12,1760)
    x=0.0
    while x<D[3]-.2:
        A.rip(at(3,x),.09);x+=.42
    for m in range(1,6):A.pop(at(3,m*(D[3]-.5)/6),.2)
    A.add(A.sfx,at(3,D[3]*.62),A.noise(1.9,3)*(np.sin(np.arange(int(1.9*A.SR))*2*PI*62/A.SR)>0)*A.env(int(1.9*A.SR),.05,.7),.14)
    for tt in(.9,1.45,2.0,2.95):A.pop(at(4,tt),.45)
    A.boom(at(4,D[4]*.5),.7);A.ding(at(4,D[4]*.62),.2,990);A.pop(at(4,D[4]*.8),.3);A.pop(at(4,D[4]*.86),.3)
    for i in range(14):A.add(A.sfx,at(5,.15+i*.13),A.whoosh(),.22)
    A.boom(at(5,D[5]*.55),1.0);A.add(A.sfx,at(5,D[5]*.62),A.swell(A.noise(1.6,2)),.14)
    k=0
    while .2+k*.827<D[6]-.2:
        a=at(6,.2+k*.827)
        for f in((220,277,330) if k%2 else (247,294,370)):
            n=int(.6*A.SR);tt=np.arange(n)/A.SR
            A.add(A.sfx,a,A.swell(np.sign(np.sin(2*PI*f*tt))*.3+np.sin(2*PI*f*2*tt)*.3,1),.07)
        k+=1
    for i in range(20):A.pop(at(7,.4+i*.2),.14)
    A.boom(at(7,.2),.6);A.sea(at(7,D[7]*.7),D[7]*.3,.4,.4)
    for i in range(6):A.add(A.sfx,at(8,.2+i*.42),A.noise(.16,3)*A.env(int(.16*A.SR),.003,18),.3)
    A.boom(at(8,D[8]*.68),.8)
    A.sea(at(9,0),D[9],.9,.55)
    for i in range(7):A.add(A.sfx,at(9,.4+i*.92),A.swell(A.noise(.5,8)),.3)
    A.boom(at(9,D[9]*.72),.9)
    cut=D[10]*.53
    A.sea(at(10,0),D[10],.55,.45);A.birds(at(10,0),D[10],7,.05);A.ding(at(10,cut*.62),.2,880);A.add(A.sfx,at(10,cut),A.whoosh(),.6);A.boom(at(10,cut+(D[10]-cut)*.6),.7)
    cut=D[11]*.45
    A.stamp(at(11,cut*.58))
    for i in range(3):A.pop(at(11,cut+.12+i*.22),.4)
    A.boom(at(11,cut+.85),.8)
    A.sea(at(12,0),D[12],.6,.4);A.birds(at(12,.5),D[12]-1,8,.06);A.boom(at(12,D[12]*.34),.8);A.stamp(at(12,D[12]*.7))
def thumb():
    t=2.4;F=Frame(None,t);Y=GY
    sea(F,Y,.9)
    beams,pts=alcatraz(F,t,.6,Y,-30,1.0,ry=.05,aim=V(-14,Y-1,6),half=4.2,power=1.2)
    dummy(F,T(-1.45,Y+.55,3.3)@Ry(.32)@Rz(.16)@S(2.25))
    raft_men(F,t,3.1,Y+.45,-5.5,1.0,.9)
    c=cam((0,Y+3.9,-1),31,yaw=0,pitch=.09,t=0)
    F.env=nightE(t,**c,focus_at=(-1.4,Y+2.5,3.6),ap=4,moon=(880,640,74),beams=beams,key=(1.15,1.2,1.6),
        points=pts+[((-4.5,Y+4,7),(2.6,1.7,.8),9),((2.5,Y+3,4),(.6,.9,1.9),8)],fog0=60)
    ov=[('title','THEY NEVER',300,210,CREAM,1,-.03),('title','FOUND THEM',520,230,GOLD,1,-.03),('stamp','ALCATRAZ 1962',540,1700,108,1,-.05)]
    return F,ov
