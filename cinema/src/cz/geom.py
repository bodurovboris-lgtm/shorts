from eng import *
from PIL import Image,ImageDraw,ImageFont
MB={};ML=[];BASE=1000
def M_(name,*a,**k):
    if name not in MB:MB[name]=len(ML)+1;ML.append(envm(*a,**k))
    return MB[name]
def upmats():q=C(np.stack([np.zeros(16,f32)]+ML));Rt.mats(P(q),BASE,len(q))
class Mesh:
    def __init__(s):s.X=[];s.N=[];s.U=[];s.F=[];s.Mi=[];s.n=0;s.st=[np.eye(4)]
    def T(s):return s.st[-1]
    def push(s,pos=(0,0,0),ry=0.,rx=0.,rz=0.,sc=1.):
        M=np.eye(4);M[:3,:3]=yawm(np.radians(ry))@r_(XA,rx)@r_(ZA,rz)*sc;M[:3,3]=pos;s.st.append(s.T()@M);return s
    def pop(s):s.st.pop()
    def __enter__(s):return s
    def __exit__(s,*a):s.pop()
    def add(s,X,F,m,N=None,U=None,W=None):
        X=np.asarray(X,float);F=np.asarray(F,int);T=s.T()
        if N is None:   # flat: split vertices
            X=X[F].reshape(-1,3);n=np.cross(X[1::3]-X[::3],X[2::3]-X[::3]);N=np.repeat(nz(n),3,0);U=None if U is None else np.asarray(U)[F].reshape(-1,2);F=np.arange(len(X)).reshape(-1,3)
        R=T[:3,:3];s.X.append(X@R.T+T[:3,3]);s.N.append(nz(np.asarray(N)@R.T));s.U.append(np.zeros((len(X),2)) if U is None else np.asarray(U,float));s.F.append(F+s.n);s.Mi.append(np.full(len(F),m,np.uint8));s.n+=len(X)
    def box(s,c,d,m,b=0.,ry=0.):
        c=np.array(c,float);d=np.array(d,float)/2;V_=np.array([[x,y,z] for x in(-1,1) for y in(-1,1) for z in(-1,1)],float)
        if b<=0:
            X=V_*d;Q=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)];F=[t for a,b_,c_,e in Q for t in((a,b_,c_),(a,c_,e))]
        else:   # chamfered
            X=[];ix={}
            for i,v in enumerate(V_):
                for k in range(3):q=v*(d-b);q[k]=v[k]*d[k];ix[i,k]=len(X);X.append(q)
            X=np.array(X);F=[]
            for k in range(3):
                o=[a for a in range(3) if a!=k]
                for sg in(-1,1):
                    q=[i for i in range(8) if V_[i][k]==sg];q.sort(key=lambda i:np.arctan2(V_[i][o[1]],V_[i][o[0]]));f=[ix[i,k] for i in q];F+=[(f[0],f[1],f[2]),(f[0],f[2],f[3])]
            for i in range(8):
                F.append((ix[i,0],ix[i,1],ix[i,2]))
                for k in range(3):
                    j=next(j for j in range(8) if (V_[j]!=V_[i]).sum()==1 and V_[j][k]!=V_[i][k])
                    if j>i:a,b_=[q for q in range(3) if q!=k];F+=[(ix[i,a],ix[i,b_],ix[j,b_]),(ix[i,a],ix[j,b_],ix[j,a])]
            F=np.array(F);n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]);fl=(n*X[F].mean(1)).sum(1)<0;F[fl]=F[fl][:,::-1]
        if ry:X=X@yawm(np.radians(ry)).T
        s.add(X+c,F,m)
    def quad(s,p0,pu,pv,m,uv=(0,0,1,1),two=False):
        p0,pu,pv=[np.array(q,float) for q in(p0,pu,pv)];X=np.array([p0,p0+pu,p0+pu+pv,p0+pv]);n=nz(np.cross(pu,pv));a,b,c,d=uv;s.add(X,[[0,1,2],[0,2,3]],m,np.tile(n,(4,1)),[[a,d],[c,d],[c,b],[a,b]])
    def cyl(s,p0,p1,r,m,n=16,r1=None,cap=True,smooth=True):
        p0=np.array(p0,float);p1=np.array(p1,float);r1=r if r1 is None else r1;d=nz(p1-p0);u=nz(np.cross(d,[.01,1,.02] if abs(d[1])<.9 else [1,.01,0]));v=np.cross(d,u);a=np.arange(n)*2*np.pi/n;D=u*np.cos(a)[:,None]+v*np.sin(a)[:,None];X=np.r_[p0+D*r,p1+D*r1];i=np.arange(n);j=(i+1)%n;F=np.r_[np.c_[i,j,j+n],np.c_[i,j+n,i+n]];s.add(X,F,m,np.r_[D,D] if smooth else None)
        if cap:
            for p,q,sg in((p0,r,-1),(p1,r1,1)):
                if q>0:s.add(np.r_[p+D*q,p[None]],np.c_[i,j,np.full(n,n)],m,np.tile(d*sg,(n+1,1)))
    def lathe(s,c,prof,m,n=32,ax='y'):
        pr=np.array(prof,float);a=np.arange(n)*2*np.pi/n;X=np.stack([np.stack([r*np.cos(a),0*a+y,r*np.sin(a)],1) for r,y in pr]);X,f=gridmesh(X);f=outward(X,f,np.repeat(np.c_[0*pr[:,0],pr[:,1],0*pr[:,0]],n,0));N=normals(X,f)
        if ax=='z':X=X[:,[0,2,1]];N=N[:,[0,2,1]]
        if ax=='x':X=X[:,[1,0,2]];N=N[:,[1,0,2]]
        s.add(X+np.array(c),tris(f),m,N)
    def tube(s,pts,r,m,n=8):X,N,A,F,_=tube(pts,r,0,n);s.add(X,F,m,N)
    def torus(s,c,R,r,m,n=48,k=10,ax='z',a0=0,a1=2*np.pi):
        full=a1-a0>6.28;a=np.linspace(a0,a1,n,endpoint=not full);b=np.linspace(0,2*np.pi,k,endpoint=False);A_,B=np.meshgrid(a,b,indexing='ij');e={'z':(0,1,2),'x':(1,2,0),'y':(0,2,1)}[ax];X=np.zeros((n,k,3));N=np.zeros((n,k,3))
        X[...,e[0]]=np.cos(A_)*(R+r*np.cos(B));X[...,e[1]]=np.sin(A_)*(R+r*np.cos(B));X[...,e[2]]=r*np.sin(B);N[...,e[0]]=np.cos(A_)*np.cos(B);N[...,e[1]]=np.sin(A_)*np.cos(B);N[...,e[2]]=np.sin(B)
        I=np.arange(n*k).reshape(n,k);q=n if full else n-1;u=(np.arange(q)+1)%n;f=np.stack([I[:q],np.roll(I[:q],-1,1),np.roll(I[u],-1,1),I[u]],-1).reshape(-1,4);X=X.reshape(-1,3);N=N.reshape(-1,3);fn=np.cross(X[f[:,1]]-X[f[:,0]],X[f[:,3]]-X[f[:,0]]);fl=(fn*N[f[:,0]]).sum(1)<0;f[fl]=f[fl][:,::-1];s.add(X+np.array(c),tris(f),m,N)
    def extrude(s,poly,z0,z1,m,ax='x'):
        """polygon (a,b) extruded; ax x: poly in (z,y)"""
        p=np.array(poly,float);n=len(p);import cv2 as _c
        def to(q,z):return np.c_[np.full(len(q),z),q[:,1],q[:,0]] if ax=='x' else np.c_[q[:,0],q[:,1],np.full(len(q),z)]
        i=np.arange(n);j=(i+1)%n;X=np.r_[to(p,z0),to(p,z1)];F=list(np.c_[i,j,j+n])+list(np.c_[i,j+n,i+n]);T_=earclip(p);F+=[(a,b,c) for a,b,c in T_]+[(c+n,b+n,a+n) for a,b,c in T_];s.add(X,F,m)
    def done(s):
        X=np.concatenate(s.X);N=np.concatenate(s.N);U=np.concatenate(s.U);A=np.zeros((len(X),16),f32);A[:,:3]=X;A[:,10:12]=U;s.arr=(X.astype(f32),N.astype(f32),A,np.concatenate(s.F).astype(np.int32),np.concatenate(s.Mi));return s
    def up(s,o=None):
        if not hasattr(s,'arr'):s.done()
        o=Rt.newobj() if o is None else o;X,N,A,F,Mi=s.arr;Rt.mesh(o,P(C(X)),P(C(N)),P(C(A)),len(X),P(C(F,np.int32)),P(C(Mi,np.uint8)),len(F),BASE,None);return o
    def inst(s,mesh,pos=(0,0,0),ry=0.,sc=1.,swap=None):
        if not hasattr(mesh,'arr'):mesh.done()
        X,N,A,F,Mi=mesh.arr
        with s.push(pos,ry,sc=sc):s.X.append(X@s.T()[:3,:3].T+s.T()[:3,3]);s.N.append(nz(N@s.T()[:3,:3].T));s.U.append(A[:,10:12]);s.F.append(F+s.n);Mi2=Mi.copy()
        for a,b in (swap or {}).items():Mi2[Mi==a]=b
        s.Mi.append(Mi2);s.n+=len(X)
def earclip(p):
    n=len(p);idx=list(range(n));A=sum(p[i][0]*p[(i+1)%n][1]-p[(i+1)%n][0]*p[i][1] for i in range(n));
    if A<0:idx=idx[::-1]
    T=[];cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);g=0
    while len(idx)>3 and g<500:
        g+=1
        for k in range(len(idx)):
            a,b,c=idx[k-1],idx[k],idx[(k+1)%len(idx)]
            if cr(p[a],p[b],p[c])<=1e-9:continue
            if any(q not in(a,b,c) and cr(p[a],p[b],p[q])>=0 and cr(p[b],p[c],p[q])>=0 and cr(p[c],p[a],p[q])>=0 for q in idx):continue
            T.append((a,b,c));idx.pop(k);break
    T.append(tuple(idx[:3]));return T
def xfm(M):return np.concatenate([M[:3,0],M[:3,1],M[:3,2],M[:3,3]]).astype(f32)
def mtx(pos=(0,0,0),ry=0,rx=0,rz=0):M=np.eye(4);M[:3,:3]=yawm(np.radians(ry))@r_(XA,rx)@r_(ZA,rz);M[:3,3]=pos;return M
FONT='/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
def fnt(sz,w=700,wd=100):f=ImageFont.truetype(FONT,sz);f.set_variation_by_axes([w,wd] if f.get_variation_axes()[0]['name'] in(b'Weight','Weight') else [wd,w]);return f
# ---------- texture atlas: instrument panels of a 1980s Soviet reactor control room
AT=4096
def atlas():
    fn='/home/claude/cz/cache/atlas.png'
    if not os.path.exists(fn):
        im=Image.new('RGB',(AT,AT),(60,60,60));d=ImageDraw.Draw(im);g=np.random.default_rng(4);f1=fnt(13,500,80);f2=fnt(20,600,80)
        LAB=['ГЦН-%d','ТГ-%d','БС-%d','ПК-%d','АР-%d','РР-%d','ЛАР-%d','НВД-%d','КМПЦ','САОР','СУЗ','ПЭН-%d']
        def lab(x,y,f=f1,c=(40,40,38)):t=LAB[g.integers(len(LAB))];d.text((x,y),t%g.integers(1,9) if '%' in t else t,c,font=f,anchor='mm')
        def dial(x,y,r,v=None,face=(226,222,206)):
            d.rectangle((x-r,y-r,x+r,y+r),(28,30,30));d.rectangle((x-r+4,y-r+4,x+r-4,y+r-4),face);a0=np.radians(215);
            for k in range(21):a=a0-np.radians(k*12.5-0);a=np.radians(200-k*11);q=r*1.25;cx,cy=x,y+r*.55;l=.10 if k%5 else .2;d.line((cx+np.cos(a)*q,cy-np.sin(a)*q,cx+np.cos(a)*q*(1-l),cy-np.sin(a)*q*(1-l)),(20,20,20),2 if k%5==0 else 1)
            v=g.uniform(.1,.9) if v is None else v;a=np.radians(200-220*v);cx,cy=x,y+r*.55;d.line((cx,cy,cx+np.cos(a)*r*1.15,cy-np.sin(a)*r*1.15),(190,30,20),3);d.rectangle((x-r+4,y+r*.62,x+r-4,y+r-4),(28,30,30))
        def lamp(x,y,w,h,on=None):
            C_=[(200,40,30),(40,170,70),(230,170,40),(225,225,210),(60,110,200)];c=C_[g.choice(5,p=[.14,.34,.16,.28,.08])];on=g.random()<.55 if on is None else on;c=c if on else tuple(int(q*.28+20) for q in c);d.rectangle((x-w/2-2,y-h/2-2,x+w/2+2,y+h/2+2),(30,32,32));d.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),c)
        def knob(x,y,r):d.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),(150,152,148));d.ellipse((x-r,y-r,x+r,y+r),(24,24,24));a=g.uniform(-.8,.8);d.line((x,y,x+np.sin(a)*r,y-np.cos(a)*r),(235,235,225),3)
        def rec(x,y,w,h):   # strip chart recorder
            d.rectangle((x,y,x+w,y+h),(36,40,40));d.rectangle((x+8,y+8,x+w-8,y+h-30),(222,224,208));n=40;yy=np.linspace(y+10,y+h-32,n);xx=x+w/2+np.cumsum(g.normal(0,2.2,n))*(w/90);
            for k in range(9):d.line((x+8+k*(w-16)/8,y+8,x+8+k*(w-16)/8,y+h-30),(170,190,170),1)
            d.line([(float(np.clip(a,x+12,x+w-12)),float(b)) for a,b in zip(xx,yy)],(180,30,30),2);d.rectangle((x+w*.3,y+h-22,x+w*.7,y+h-8),(90,92,88))
        PC=(178,184,172)
        for p in range(3):     # wall panels 1024x2048 at y 0
            X0=p*1024;d.rectangle((X0,0,X0+1024,2048),PC);d.rectangle((X0,0,X0+6,2048),(95,100,94));d.rectangle((X0+1017,0,X0+1024,2048),(95,100,94));d.rectangle((X0,0,X0+1024,8),(95,100,94))
            d.rectangle((X0+40,40,X0+984,110),(60,66,62));d.text((X0+512,75),['СУЗ  ЗОНА 1','ГЛАВНЫЙ КОНТУР','ТУРБОГЕНЕРАТОРЫ'][p],(228,230,220),font=fnt(38,700,90),anchor='mm')
            for j in range(4):
                for i in range(16):lamp(X0+72+i*58.5,160+j*42,48,30)
            if p==0:
                for j in range(4):
                    for i in range(6):dial(X0+110+i*161,420+j*175,64);lab(X0+110+i*161,420+j*175+80,f2)
                for j in range(3):
                    for i in range(5):rec(X0+50+i*190,1120+j*240,165,215)
            elif p==1:
                d.rectangle((X0+50,350,X0+974,1050),(196,200,188));L_=[(0,90,160),(20,120,60),(170,60,30)]
                for k in range(9):
                    c=[(30,90,160),(30,130,70),(190,110,30)][k%3];x=X0+110+k*98;d.line((x,390,x,1010),c,7);y=g.integers(420,980);d.line((x,int(y),min(x+98,X0+940),int(y)),c,7)
                    for q in range(5):y=int(g.integers(420,990));d.polygon((x-17,y-13,x-17,y+13,x+17,y-13,x+17,y+13),(238,238,230),(20,20,20));lamp(x+36,y,18,18)
                for j in range(4):
                    for i in range(7):dial(X0+105+i*136,1160+j*165,54)
                for i in range(16):knob(X0+70+i*59,1810,17);lab(X0+70+i*59,1845)
            else:
                for j in range(2):
                    for i in range(3):rec(X0+50+i*318,350+j*330,290,300)
                for j in range(5):
                    for i in range(8):dial(X0+90+i*121,1080+j*140,48)
                for i in range(20):lamp(X0+60+i*47.5,1790,34,24)
            for i in range(12):
                for j in range(2):knob(X0+80+i*78,1900+j*62,14)
        # core mimic 1024x1024 at (3072,0): square channel lattice in a circle
        X0=3072;d.rectangle((X0,0,X0+1024,1024),PC);d.ellipse((X0+20,20,X0+1004,1004),(44,48,48));d.ellipse((X0+34,34,X0+990,990),(104,108,104));n=48;c0=X0+512;
        for i in range(n):
            for j in range(n):
                x=(i+.5-n/2)*19.4;y=(j+.5-n/2)*19.4
                if x*x+y*y>466**2:continue
                k=(i*3+j*5)%16;c=(196,198,186) if k not in(0,7) else (210,60,44) if k==0 else (70,150,90)
                if (i%8==4 and j%8==4):c=(60,110,190)
                if (i+2*j)%23==0:c=(232,190,60)
                s_=g.uniform(.78,1.05);d.rectangle((c0+x-8,512+y-8,c0+x+8,512+y+8),tuple(int(min(255,q*s_)) for q in c))
        # selsyn board 1024x1024 at (3072,1024): round dials in a lattice
        d.rectangle((X0,1024,X0+1024,2048),PC)
        for i in range(15):
            for j in range(15):
                x=X0+62+i*64.3;y=1024+62+j*64.3
                if np.hypot(x-X0-512,y-1536)>485:continue
                d.ellipse((x-27,y-27,x+27,y+27),(36,38,38));d.ellipse((x-22,y-22,x+22,y+22),(232,230,216));a=g.uniform(-2.2,2.2);d.line((x,y,x+np.sin(a)*19,y-np.cos(a)*19),(180,24,20),3);d.ellipse((x-4,y-4,x+4,y+4),(20,20,20));c=[(200,40,30),(40,170,70),(230,180,60)][g.integers(3)];d.ellipse((x+14,y+14,x+26,y+26),c if g.random()<.5 else (70,60,55))
        # console tops 2048x512 at y=2048,2560 (24 x 6 dm)
        for q in range(2):
            Y0=2048+q*512;d.rectangle((0,Y0,2048,Y0+512),(190,194,182))
            for b in range(8):
                x=b*256;d.rectangle((x+5,Y0+8,x+251,Y0+504),(200,204,192),(120,124,116),2);t=g.integers(3)
                for i in range(5):dial(x+38+i*45,Y0+42,20)
                for i in range(10):lamp(x+26+i*22.6,Y0+86,16,14)
                for j in range(4):
                    for i in range(7):
                        x1=x+34+i*31.5;y1=Y0+126+j*46
                        if t==0:lamp(x1,y1,21,21)
                        elif t==1:knob(x1,y1,10)
                        else:(lamp if (i+j)%2 else knob)(x1,y1,*((20,20) if (i+j)%2 else (10,)))
                        lab(x1,y1+19,fnt(9,500,76))
                for i in range(6):d.rectangle((x+20+i*37,Y0+318,x+48+i*37,Y0+350),(36,38,38));d.rectangle((x+26+i*37,Y0+322,x+42+i*37,Y0+338),(200,200,190));
                for i in range(6):
                    for j in range(3):lamp(x+34+i*37,Y0+384+j*38,26,26)
        # round meter 1024x1024 at (2048,2048): reactor power
        X0,Y0=2048,2048;d.rectangle((X0,Y0,X0+1024,Y0+1024),(30,33,33));d.rectangle((X0+40,Y0+40,X0+984,Y0+984),(233,229,212));
        for k in range(33):
            a=np.radians(200-k*220/32);q0=430;l=70 if k%4==0 else 36;cx,cy=X0+512,Y0+640;d.line((cx+np.cos(a)*q0,cy-np.sin(a)*q0,cx+np.cos(a)*(q0-l),cy-np.sin(a)*(q0-l)),(24,24,24),9 if k%4==0 else 4)
            if k%4==0:d.text((cx+np.cos(a)*(q0-118),cy-np.sin(a)*(q0-118)),str(k*100),(24,24,24),font=fnt(50,600,88),anchor='mm')
        for k in range(28,33):a=np.radians(200-k*220/32);a2=np.radians(200-min(k+1,32)*220/32);d.line((cx+np.cos(a)*446,cy-np.sin(a)*446,cx+np.cos(a2)*446,cy-np.sin(a2)*446),(196,34,26),16)
        d.text((cx,cy-170),'МВт',(24,24,24),font=fnt(74,700,100),anchor='mm');d.text((cx,cy+230),'МОЩНОСТЬ РЕАКТОРА',(24,24,24),font=fnt(46,600,90),anchor='mm')
        # labels at (3072,2048..)
        X0=3072;d.rectangle((X0,2048,X0+1024,2304),(226,224,212));d.rectangle((X0+10,2058,X0+1014,2294),(226,224,212),(40,40,40),6);d.text((X0+512,2176),'АЗ-5',(170,22,16),font=fnt(190,900,100),anchor='mm')
        d.rectangle((X0,2304,X0+1024,2432),(20,20,22));d.text((X0+512,2368),'1:23:40',(255,60,36),font=fnt(118,700,100),anchor='mm')
        d.rectangle((X0,2432,X0+1024,2560),(238,236,226));d.text((X0+512,2496),'ПРИПЯТЬ – КИЕВ',(24,24,28),font=fnt(100,800,90),anchor='mm')
        d.rectangle((X0,2560,X0+512,2688),(240,240,236));d.text((X0+256,2624),'07-32 КИА',(18,18,20),font=fnt(92,700,86),anchor='mm')
        d.rectangle((X0+512,2560,X0+1024,2688),(165,24,18));d.text((X0+768,2624),'ПОЖАРНАЯ ОХРАНА',(245,242,232),font=fnt(56,800,80),anchor='mm')
        # alarm tiles
        d.rectangle((X0,2688,X0+1024,3072),(28,30,30));T_=['АЗМ','АЗС','ПРЕВЫШЕНИЕ\nМОЩНОСТИ','РАЗРЫВ КМПЦ','СНИЖЕНИЕ\nРАСХОДА','ОТКАЗ АР','УРОВЕНЬ БС','ДАВЛЕНИЕ БС','НЕИСПРАВНОСТЬ\nСУЗ','ЗАПАС\nРЕАКТИВНОСТИ','ОТКЛ. ГЦН','АВАРИЯ']
        for k,t in enumerate(T_):x=X0+14+(k%4)*253;y=2700+(k//4)*122;c=(255,70,40) if k in(0,2,4,8,9,11) else (255,190,70);d.rectangle((x,y,x+238,y+108),c);d.multiline_text((x+119,y+54),t,(40,8,4),font=fnt(30,700,80),anchor='mm',align='center')
        # dirt, aged paint
        a=np.asarray(im).astype(f32);ns_=cv2.resize(g.normal(0,1,(512,512)).astype(f32),(AT,AT),interpolation=cv2.INTER_CUBIC);ns_=cv2.GaussianBlur(ns_,(0,0),6);a*=(1+.05*ns_/ns_.std())[...,None];im=np.clip(a,0,255).astype(np.uint8);cv2.imwrite(fn,im[...,::-1])
    im=cv2.imread(fn)[...,::-1].copy()
    q=Image.new('RGB',(1024,1024),(20,20,22));d=ImageDraw.Draw(q);d.text((512,64),'1:22',(255,60,36),font=fnt(118,700,100),anchor='mm');d.rectangle((0,128,1024,256),(232,228,214));d.text((512,192),'ЧЕРНОБЫЛЬСКАЯ АЭС',(150,20,16),font=fnt(92,800,80),anchor='mm');im[3072:4096,0:1024]=np.asarray(q)
    Rt.atlas(P(np.ascontiguousarray(im)),AT,AT)
UV=lambda x,y,w,h:(x/AT,y/AT,(x+w)/AT,(y+h)/AT)
