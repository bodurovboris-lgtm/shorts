"""math, palettes, rig and the pipe to the renderer"""
import numpy as np,struct,subprocess,math,os
from PIL import Image
import textures
OW,OH=1080,1920
listing=subprocess.run(['./r3d','list'],capture_output=True,text=True,check=True).stdout.split('\n')
MESH={};MAT=[]
for l in listing:
    if l.startswith('M '):MESH[l[2:]]=len(MESH)
    elif l.startswith('T '):MAT.append(l[2:])
MID={m:i for i,m in enumerate(MAT)}
TEXN=[];TEX={};TEXDATA={}
def add_texture(name,img):
    """a PIL image that a mesh can show by name; add them all before the first Renderer"""
    if name not in TEX:TEX[name]=len(TEXN);TEXN.append(name)
    TEXDATA[name]=img
for _n,_im in textures.all_textures().items():add_texture(_n,_im)
# ---------------- maths ----------------
def T(x,y,z):M=np.eye(4);M[:3,3]=(x,y,z);return M
def S(x,y=None,z=None):
    y=x if y is None else y;z=x if z is None else z;return np.diag([x,y,z,1.0])
def Rx(a):c,s=math.cos(a),math.sin(a);return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
def Ry(a):c,s=math.cos(a),math.sin(a);return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def Rz(a):c,s=math.cos(a),math.sin(a);return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def V(*a):return np.array(a,float)
def nz(v):n=np.linalg.norm(v);return v/n if n>1e-9 else v
def basis(x,y,z,p):M=np.eye(4);M[:3,0]=x;M[:3,1]=y;M[:3,2]=z;M[:3,3]=p;return M
def cl(v,a=0.,b=1.):return max(a,min(b,v))
def lerp(a,b,k):return a+(b-a)*k
def ease(k):k=cl(k);return k*k*(3-2*k)
def eio(k):k=cl(k);return k*k*k*(k*(k*6-15)+10)
def back(k,s=1.9):k=cl(k)-1;return 1+k*k*((s+1)*k+s)
def prog(u,a,d):return cl((u-a)/d)
def kf(u,keys,f=ease):
    """keys: [(time, value or tuple)]"""
    if u<=keys[0][0]:return keys[0][1]
    for (a,va),(b,vb) in zip(keys,keys[1:]):
        if u<=b:
            k=f((u-a)/(b-a))
            if isinstance(va,(tuple,list,np.ndarray)):return np.array(va,float)*(1-k)+np.array(vb,float)*k
            return va+(vb-va)*k
    return keys[-1][1]
def hsh(n):return (math.sin(n*127.1+311.7)*43758.5453)%1.0
def wob(t,seed,f=1.0):return math.sin(t*f*1.3+seed*7.1)*.6+math.sin(t*f*2.9+seed*3.3)*.4
# ---------------- palettes ----------------
BASE=dict(SKIN=(.91,.65,.5),EYE=(.24,.48,.62),HAIR=(.24,.13,.08),HAT=(.09,.08,.17),BAND=(.66,.08,.08),GOLD=(.96,.68,.24),COAT=(.07,.14,.34),VEST=(.55,.07,.08),
 WHITE=(.92,.89,.82),LIP=(.68,.32,.3),MOUTH=(.2,.03,.05),TEETH=(.93,.9,.82),TONGUE=(.72,.25,.28),LAPEL=(.1,.19,.42),CUFF=(.09,.08,.17),PANTS=(.24,.2,.22),BOOT=(.12,.08,.06),
 WOOD=(.45,.25,.12),WOOD2=(.3,.17,.09),IRON=(.09,.08,.11),STONE=(.55,.48,.5),HOUSE=(.42,.2,.28),HOUSE2=(.3,.2,.4),HOUSE3=(.5,.27,.22),WINDOW=(1,.72,.34),FRAME=(.62,.52,.45),ROOF=(.2,.13,.22),
 LAMP=(1,.8,.42),GLASS=(.5,.7,.8),COBBLE=(.33,.27,.36),SAND=(.86,.7,.46),GRASS=(.27,.45,.16),LEAF=(.16,.47,.2),LEAF2=(.11,.36,.19),TRUNK=(.42,.28,.16),ROCK=(.42,.38,.36),
 CANVAS=(.74,.68,.52),CLOTH=(.45,.27,.14),CLOTH2=(.86,.72,.5),LEATHER=(.45,.25,.12),ROPE=(.72,.58,.34),TEX=(.8,.7,.5),SEA=(.05,.22,.34),FLAG=(.9,.9,.85),SAIL=(.93,.87,.72),
 FLAME=(1,.7,.3),WAX=(.93,.88,.74),MARBLE=(.82,.76,.7),CURTAIN=(.55,.06,.1),PAPER=(.9,.8,.6),FUR=(.9,.88,.84),GEM=(.1,.55,.6),CLOUD=(1,.93,.9),MOUNT=(.3,.36,.34),
 FALL=(.6,.8,.85),CONC=(.6,.57,.54),COPPER=(.72,.42,.26),REDGLASS=(.85,.04,.05),WBAND=(1,.74,.4))
PALS=[];PID={}
def pal(name,**o):
    d=dict(BASE);d.update(o);a=np.zeros((len(MAT),3),np.float32)
    for k,v in d.items():a[MID[k]]=v
    PID[name]=len(PALS);PALS.append(a);return name
pal('base')
pal('gent');pal('prince',COAT=(.62,.06,.09),LAPEL=(.62,.06,.09),BAND=(.1,.2,.55),CUFF=(.1,.13,.34),PANTS=(.92,.89,.82),HAT=(.1,.2,.55),GEM=(.1,.5,.75))
pal('banker',SKIN=(.9,.6,.48),HAIR=(.62,.6,.58),COAT=(.09,.08,.1),LAPEL=(.14,.12,.15),VEST=(.14,.34,.24),BAND=(.45,.1,.3),HAT=(.07,.06,.08),EYE=(.3,.36,.3))
pal('lady',SKIN=(.95,.72,.6),HAIR=(.62,.24,.08),COAT=(.38,.1,.42),HAT=(.3,.08,.34),BAND=(.95,.66,.25),CLOTH2=(.95,.76,.4),EYE=(.2,.5,.34),LIP=(.75,.2,.24),CUFF=(.3,.08,.34),GEM=(.8,.1,.2))
pal('old',SKIN=(.88,.6,.46),HAIR=(.82,.8,.77),COAT=(.5,.34,.2),VEST=(.33,.2,.12),BAND=(.6,.16,.1),HAT=(.27,.2,.16),LAPEL=(.24,.14,.09),EYE=(.3,.42,.55),CUFF=(.3,.2,.12))
pal('settler',SKIN=(.86,.57,.42),HAIR=(.42,.21,.08),COAT=(.2,.34,.3),VEST=(.36,.24,.14),BAND=(.72,.2,.1),HAT=(.32,.25,.2),LAPEL=(.22,.15,.1),EYE=(.34,.24,.14),PANTS=(.27,.24,.26))
pal('woman',SKIN=(.94,.69,.55),HAIR=(.33,.17,.08),COAT=(.14,.34,.5),HAT=(.8,.55,.26),BAND=(.72,.2,.22),CLOTH2=(.9,.84,.7),EYE=(.32,.22,.12),LIP=(.74,.28,.28),CUFF=(.14,.34,.5),GEM=(.2,.3,.7))
pal('child',SKIN=(.95,.7,.55),HAIR=(.7,.44,.16),COAT=(.55,.2,.12),VEST=(.24,.36,.2),BAND=(.16,.3,.6),LAPEL=(.14,.22,.12),EYE=(.22,.44,.66),PANTS=(.34,.25,.18))
pal('ceau',SKIN=(.87,.6,.47),HAIR=(.83,.83,.83),EYE=(.28,.24,.2),COAT=(.06,.07,.1),LAPEL=(.1,.11,.16),BAND=(.66,.05,.07),CUFF=(.06,.07,.1),PANTS=(.09,.09,.12),FUR=(.13,.11,.1),GOLD=(.7,.6,.4))
VOL=dict(smoke=1,fire=2,glow=3,fog=4)
# ---------------- a frame ----------------
ENVKEYS=256
class Frame:
    def __init__(s,env,t):
        s.env=env;s.inst=[];s.t=t
    def add(s,mesh,M,p='base',tex=-1,deform=0,cast=True,prm=(0,0,0,0),):
        if isinstance(tex,str):tex=TEX[tex]
        s.inst.append(struct.pack('<5i16f',MESH[mesh],PID[p],tex,deform,1 if cast else 0,*prm,*M[:3,:].astype(np.float32).ravel()))
    def bytes(s):
        e=s.env;E=np.zeros(ENVKEYS,np.float32)
        E[0:3]=e['eye'];E[3:6]=e['target'];E[6]=e.get('fov',30);E[7]=e.get('roll',0)
        d=np.linalg.norm(np.array(e['eye'])-np.array(e.get('focus_at',e['target'])))
        E[8]=e.get('focus',d);E[9]=e.get('ap',14);E[10]=e.get('maxcoc',22)
        E[11:14]=e['sky'][0];E[14:17]=e['sky'][1];E[17:20]=e['sky'][2];E[20]=e.get('horizon',.66)
        E[21:24]=e['keydir'];E[24:27]=e['key'];E[27:30]=e['fill'];E[30:33]=e['rim'];E[33:36]=e['amb'];E[36:39]=e['gnd']
        E[39:42]=e['fog'];E[42]=e.get('fog0',18);E[43]=e.get('fog1',60);E[44]=e.get('fogmax',.75)
        E[45]=e.get('exposure',1);E[46]=e.get('vignette',.42);E[47]=e.get('stars',0)
        m=e.get('moon',(0,0,0));E[48:51]=m;E[51]=e.get('sun',0);E[52]=e.get('clouds',0);E[53]=e.get('drift',.02)
        E[54:57]=e.get('shadow_at',(0,-1,0));E[57]=e.get('shadow_size',7.5);E[58]=e.get('sat',1.08);E[59]=s.t
        for i,(p,c,r) in enumerate(e.get('points',[])[:4]):E[60+i*7:67+i*7]=(*p,*c,r)
        E[88]=e.get('flash',0);E[89]=e.get('grain',.022)
        # up to two search lights: (apex, aim point, half angle in degrees, shaft strength, reach, colour)
        for i,(p,aim,half,inten,reach,col) in enumerate(e.get('beams',[])[:2]):
            d=np.array(aim,float)-np.array(p,float);d/=np.linalg.norm(d)
            E[96+i*10:106+i*10]=(*p,*d,math.cos(math.radians(half)),inten,0,reach);E[116+i*3:119+i*3]=col
        # up to eight volumes: (kind, centre, radii, density, colour, strength, noise scale, rise speed)
        for i,(kind,ctr,rad,dens,col,power,scale,speed) in enumerate(e.get('volumes',[])[:8]):
            E[128+i*14:142+i*14]=(VOL[kind],*ctr,*rad,dens,*col,power,scale,speed)
        g=e.get('godrays')            # (position, strength)
        if g:E[240]=g[1];E[241:244]=g[0]
        return E.tobytes()+struct.pack('<i',len(s.inst))+b''.join(s.inst)
class Renderer:
    def __init__(s,threads=2):
        env=dict(os.environ,OMP_NUM_THREADS=str(threads))
        s.p=subprocess.Popen(['./r3d','render'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,env=env,bufsize=0)
        s.w(struct.pack('<i',len(PALS)));s.w(np.stack(PALS).astype(np.float32).tobytes())
        s.w(struct.pack('<i',len(TEXN)))
        for n in TEXN:
            im=TEXDATA[n].convert('RGB');s.w(struct.pack('<2i',*im.size)+im.tobytes())
    def w(s,b):
        v=memoryview(b)
        while v:v=v[s.p.stdin.write(v):]
    def render(s,frame):
        data=frame.bytes();n=OW*OH*3
        for attempt in range(4):
            buf=bytearray(n);v=memoryview(buf);got=0
            try:
                s.w(data)
                while got<n:
                    k=s.p.stdout.readinto(v[got:])
                    if not k:break
                    got+=k
            except BrokenPipeError:pass
            if got==n:break
            print('renderer restarted',flush=True);s.p.kill();s.p.wait();s.__init__()
        else:raise RuntimeError('renderer stopped')
        return np.frombuffer(buf,np.uint8).reshape(OH,OW,3)
    def close(s):s.p.stdin.close();s.p.wait()
# ---------------- characters ----------------
WHO=dict(
 ceau=dict(sh='o',pal='ceau',hair='hair6',hat=None,face=None,torso='torso_suit',upper='upper',fore='fore',brow='brow_thick'),
 gent=dict(sh='m',pal='gent',hair='hair0',hat='tophat',face='mus0',torso='torso_gent',upper='upper',fore='fore',brow='brow'),
 prince=dict(sh='m',pal='prince',hair='hair0',hat='crown',face='mus0',torso='torso_prince',upper='upper',fore='fore',brow='brow'),
 banker=dict(sh='m',pal='banker',hair='hair2',hat='tophat',face='mus1',torso='torso_banker',upper='upper',fore='fore',brow='brow_thick'),
 lady=dict(sh='f',pal='lady',hair='hair4',hat='ladyhat',face=None,torso='torso_woman',upper='upper_puff',fore='fore_lace',brow='brow_thin'),
 old=dict(sh='o',pal='old',hair='hair2',hat='cap',face='beard',torso='torso_man',upper='upper',fore='fore',brow='brow_thick'),
 settler=dict(sh='m',pal='settler',hair='hair5',hat='cap',face=None,torso='torso_man',upper='upper',fore='fore_shirt',brow='brow'),
 woman=dict(sh='f',pal='woman',hair='hair1',hat='bonnet',face=None,torso='torso_woman',upper='upper_puff',fore='fore_lace',brow='brow_thin'),
 child=dict(sh='c',pal='child',hair='hair3',hat=None,face=None,torso='torso_man',upper='upper',fore='fore_shirt',brow='brow_thin'))
#            mouth lid brow browR angle squint
EXPR=dict(neutral=(0,.82,0,0,0,0),smile=(0,.82,.02,.02,-.02,.25),smirk=(1,.66,-.01,.07,.06,.25),pitch=(3,.95,.08,.08,-.06,0),grin=(5,.72,.04,.05,.02,.45),
 happy=(5,.7,.06,.06,-.06,.4),worry=(6,.92,.04,.04,-.34,0),shock=(7,1.25,.15,.15,-.16,0),sad=(6,.55,.0,.0,-.38,0),sick=(2,.22,-.02,-.02,-.36,0),sly=(1,.52,-.04,.06,.16,.3),stern=(6,.7,-.04,-.04,.2,.1),o=(4,1.1,.12,.12,-.08,0))
def expr(name):return np.array(EXPR[name],float)
def mix(u,keys):
    """keys [(time,name)] -> blended expression; mouth switches halfway"""
    cur=expr(keys[0][1]);m=cur[0]
    for tm,nm in keys[1:]:
        k=ease((u-tm)/.22)
        if k<=0:break
        e=expr(nm);cur=cur*(1-k)+e*k
        if k>.45:m=e[0]
    cur[0]=m;return cur
def blink(t,seed):
    per=2.6+hsh(seed)*1.6;x=(t+hsh(seed+1)*per)%per
    return 1 if x>.17 else abs(x-.085)/.085
def talk_mouth(t,seed=0):
    n=int(t*9+seed);return (2,3,2,4,0,3,2,3)[int(hsh(n+seed*13)*8)%8]
def two_bone(s_,t_,l1,l2,pole):
    d=t_-s_;D=np.linalg.norm(d);dn=d/max(D,1e-6);D=cl(D,abs(l1-l2)+.05,l1+l2-.01)
    a=(l1*l1-l2*l2+D*D)/(2*D);h=math.sqrt(max(l1*l1-a*a,0));pp=nz(pole-dn*np.dot(pole,dn))
    return s_+dn*a+pp*h, s_+dn*D
def bone(a,b,hint=V(0,0,1)):
    y=nz(a-b);z=nz(hint-y*np.dot(hint,y))
    if np.linalg.norm(z)<.5:z=nz(np.cross(V(1,0,0),y))
    return basis(np.cross(y,z),y,z,a)
def hand_basis(p,f,palm,thumb):
    y=nz(-V(*f));z=V(*palm);z=nz(z-y*np.dot(z,y));x=np.cross(y,z)
    if np.dot(x,V(*thumb))<0:x=-x
    return basis(x,y,z,p)
L1,L2=1.12,1.0
def character(F,who,root,t,e=None,turn=0,nod=0,tilt=0,look=(0,0),arms=None,talk=False,seed=None,hat=True,hat_off=(0,0,0),hat_rot=0,breathe=1,legs=False,lean=0,lod=False,hatmesh=None,facemesh=None,wink=0):
    c=WHO[who];P=c['pal'];seed=hsh(len(who)*7+ord(who[0])) if seed is None else seed
    e=expr('smile') if e is None else e
    mouth,lid,brL,brR,ang,squint=e;mouth=int(mouth)
    if talk:mouth=talk_mouth(t,int(seed*97))
    sh=c['sh'];br=math.sin(t*2.1+seed*9)*.5+.5
    R=root@T(0,-1.4,0)@Rz(lean)@T(0,1.4,0)
    TR=R@T(0,-1.0,0)@S(1+.008*br*breathe,1+.006*br*breathe,1+.02*br*breathe)@T(0,1.0,0)
    F.add(c['torso'],TR,P)
    F.add('neck',R,P)
    hb=.012*br*breathe
    H=R@T(0,.35+hb,0)@Ry(turn+.035*wob(t,seed,.7))@Rx(nod+.02*wob(t,seed+2,.9))@Rz(tilt+.025*wob(t,seed+4,.6))@S(c.get('headsc',1.0))   # headsc > 1: child proportions
    F.add(f'head_{sh}{mouth}',H,P)
    if c['hair']:F.add(c['hair'],H,P)
    fm=facemesh if facemesh is not None else c['face']
    if fm:
        lift=.012 if mouth in(3,4,7) else 0
        F.add(fm,H@T(0,lift,0),P)
    hm=hatmesh if hatmesh is not None else c['hat']
    if hat and hm:
        F.add(hm,H@T(*hat_off)@T(0,1.45,0)@Rz(hat_rot)@T(0,-1.45,0),P)
    es=1.12 if sh=='c' else 1.07 if sh=='f' else 1.0
    bl=blink(t,seed*11)
    gx=look[0]+.035*(hsh(int(t*1.7+seed*9))-.5);gy=look[1]+.025*(hsh(int(t*1.3+seed*5))-.5)
    for side in(-1,1):
        op=lid*c.get('lid',1.0)*bl*(1-wink if side>0 else 1)
        th_up=.12-op*.56;th_dn=.55-squint*.28-max(0,.3-op)*.9-(.2*wink if side>0 else 0)
        C=H@T(side*.3,.82,.6)@S(es)
        F.add('eye',C@Ry(gx-side*.025)@Rx(-gy),P,cast=False)
        F.add('lidu_f' if sh in('f',) else 'lidu',C@Rx(th_up)@Rz(-side*ang*.12),P,cast=False)
        F.add('lidd',C@Rx(th_dn),P,cast=False)
        raise_=brR if side>0 else brL
        B=H@T(side*.31,1.14+raise_+(.04 if sh in('f','c') else 0),.775)@S(side,1,1)@Rz(ang)
        if c['brow']:F.add(c['brow'],B,P,cast=False)
    # arms
    arms=arms or {}
    out={}
    wx=.96 if c['torso']=='torso_woman' else 1.05
    for side,key in((-1,'L'),(1,'R')):
        a=arms.get(key,{})
        Sh=V(side*wx,-.56+.01*br,-.05)
        tg=V(*a.get('at',(side*1.42,-2.45,.18)))
        pole=V(*a.get('pole',(side*1,-.5,-.6)))
        El,Wr=two_bone(Sh,tg,L1,L2,pole)
        F.add(c['upper'],R@bone(Sh,El),P)
        f=a.get('f',tuple(nz(Wr-El)));palm=a.get('palm',(-side,0,.15));thumb=a.get('thumb',(0,0,1))
        F.add(c['fore'],R@bone(El,Wr),P)
        HB=R@hand_basis(Wr,f,palm,thumb)@S(a.get('size',1.04))
        F.add('hand_'+a.get('hand','relax'),HB,P)
        out[key]=HB
    if legs:
        F.add('skirt' if c['torso']=='torso_woman' else 'legs',root,P)
    out['head']=H;out['root']=R
    return out
