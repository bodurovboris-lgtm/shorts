from geom import *
rg=np.random.default_rng(8)
def lin(*c):return tuple((np.array(c)/255.)**2.2)
# ------------------------------------------------------------ control room
CC=np.array([0,0,40.]);RD=40.
def arc(a,r,y=0.):return CC+np.array([np.sin(a)*r,y,-np.cos(a)*r])
CP=[(33.6,0.3),(33.9,6.9),(33.2,7.1),(33.2,7.5),(40.6,9.5),(41.4,11.0),(43.2,11.3),(43.6,0)]   # console section (radius,y)
def console_pt(a,v):  # point and normal on the slanted desk, v 0 operator edge..1 far edge
    r=33.2+v*7.4;y=7.5+v*2.0;n=np.array([-np.sin(a)*-2.0*-1,7.4,0]);rad=np.array([np.sin(a),0,-np.cos(a)]);n=nz(np.array([0,7.4,0])-rad*2.0);return arc(a,r,y),n,rad
def control_room(alarm=False):
    m=Mesh();pan=M_('pan',(.5,.52,.47),.5,21,1.,(.25,.25,.22),.25);dk=M_('dk',(.07,.075,.07),.45,21);tx=M_('tx',(1,1,1),.42,28,85.,(.16,0,0),.82,em=1.1);txw=M_('txw',(1,1,1),.42,28,85.,(.20,0,0),.80,em=1.3);fl=M_('fl',(.30,.255,.19),.34,22,6.,(.16,.14,.11),.5);ce=M_('ce',(.80,.80,.76),.8,22,6.,(.30,.30,.28),.2);lampm=M_('lamp',(1.,.97,.88),.5,27,em=6.);steel=M_('steel',(.55,.56,.56),.28,21,metal=.9);blk=M_('blk',(.03,.03,.032),.4,20);wall=M_('wall',(.44,.47,.42),.7,20,1.,(.3,.3,.26),.3,bump=.01);wood=M_('wood',(.20,.11,.05),.4,20,2.,(.12,.06,.03),.6);alm=M_('alm%d'%alarm,(1,1,1),.5,28,85.,(.0,1.,0),.8,em=5. if alarm else .05);ivory=M_('ivory',(.62,.60,.50),.35,21)
    # desk arc
    n=90;A=np.linspace(-1.32,1.32,n+1);pr=CP
    for j in range(len(pr)-1):
        if j==3:continue
        (r0,y0),(r1,y1)=pr[j],pr[j+1];P0=np.array([arc(a,r0,y0) for a in A]);P1=np.array([arc(a,r1,y1) for a in A]);X=np.r_[P0,P1];i=np.arange(n);k=n+1;F=np.r_[np.c_[i,i+1,i+1+k],np.c_[i,i+1+k,i+k]];tg=np.array([arc(a+.01,r0)-arc(a,r0) for a in A]);d=np.array([arc(a,r1,y1)-arc(a,r0,y0) for a in A]);N=nz(np.cross(tg,d));N=np.r_[N,N]*(-1 if j not in(0,) else -1);N=N if (N[n//2]@np.array([0,.3,1.])>0 or j>=4) else -N
        m.add(X,F,pan if j not in(0,2) else (ivory if j==2 else pan),N)
    for a in np.linspace(-1.32,1.32,23):  # vertical joints on the apron
        p,q=arc(a,33.55,.3),arc(a,33.85,6.8);m.tube([p,q],.05,dk,6)
    seg=5;
    for s in range(seg):
        a0=-1.32+2.64*s/seg;a1=a0+2.64/seg;k=18;y0=2048+512*(s%2);AA=np.linspace(a0,a1,k+1);P0=[];P1=[];U=[]
        for i,a in enumerate(AA):P0.append(arc(a,33.2,7.5));P1.append(arc(a,40.6,9.5));U.append(((i/k*2040+4)/AT))
        X=np.r_[P0,P1];U=np.r_[np.c_[U,np.full(k+1,(y0+508)/AT)],np.c_[U,np.full(k+1,(y0+4)/AT)]];i=np.arange(k);F=np.r_[np.c_[i,i+1,i+2+k],np.c_[i,i+2+k,i+1+k]];N=np.array([console_pt(a,0)[1] for a in AA]);m.add(X,F,tx,np.r_[N,N],U)
        # real caps over the printed key rows
        for b in range(8):
            for (gx,gy,nx,ny,sx,sy,w,h_) in((34,384,6,3,37,38,26,.16),(34,126,7,4,31.5,46,21,.11)):
                if gy==126 and (s*8+b)%3==1:continue
                for ii in range(nx):
                    for jj in range(ny):
                        u=b*256+gx+ii*sx;v=gy+jj*sy;a=a0+(u/2048)*(a1-a0);vv=1-v/512;c,nn,rad=console_pt(a,vv);t=np.cross(nn,rad);hw=w/85/2*1.0;sl=nz(rad*7.4+np.array([0,2,0]));q=[c+t*x*hw+sl*z_*hw for x,z_ in((-1,-1),(1,-1),(1,1),(-1,1))];q2=[p+nn*h_-(p-c)*.14 for p in q];uu=(u+0)/AT;v2=(y0+v)/AT;e=6/AT;m.add(np.array(q+q2),[(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7),(4,5,6),(4,6,7)],tx,None,[(uu-e,v2+e),(uu+e,v2+e),(uu+e,v2-e),(uu-e,v2-e)]*2)
    # instrument ledge behind the desk top
    for a in np.linspace(-1.26,1.26,37):
        c=arc(a,41.1,10.35)
        with m.push(c,-np.degrees(a),-20.6):m.quad((-.85,-.55,.12),(1.7,0,0),(0,1.1,0),tx,UV(*[(100+rg.integers(6)*161-60),420+rg.integers(4)*175-64,128,140]));m.box((0,0,0),(1.9,1.3,.2),dk,.04)
    # panel wall
    Rw=78.;np_=20;wa=12./Rw
    for i in range(np_):
        a=(i-(np_-1)/2)*wa;c=arc(a,Rw);ry=-np.degrees(a)
        with m.push(c,ry):
            k=i%3
            if i in(6,13):m.quad((-6,8.6,0),(12,0,0),(0,12,0),txw,UV(3072,0,1024,1024));m.quad((-6,.6,0),(12,0,0),(0,8,0),txw,UV(0,1365,1024,683));m.quad((-6,20.6,0),(12,0,0),(0,4,0),txw,UV(0,0,1024,341))
            elif i in(7,12,9,10) :m.quad((-6,8.6,0),(12,0,0),(0,12,0),txw,UV(3072,1024,1024,1024));m.quad((-6,.6,0),(12,0,0),(0,8,0),txw,UV(1024,1365,1024,683));m.quad((-6,20.6,0),(12,0,0),(0,4,0),txw,UV(1024,0,1024,341))
            else:m.quad((-6,.6,0),(12,0,0),(0,24,0),txw,UV(k*1024,0,1024,2048))
            m.box((-6,12.6,.05),(.12,24,.2),dk);m.box((0,.3,.1),(12.,.6,.3),dk);m.box((0,25.0,-.6),(12.,1.,1.8),pan,.05);m.quad((-5.7,25.7,0.05),(11.4,0,0),(0,4.1,0),alm,UV(3072,2688,1024,384));m.box((0,27.8,-.7),(12,4.6,1.2),pan,.05);m.box((0,33,-1.),(12,5.8,1.),wall)
    m.box((0,31.2,-37.2),(13.,3.2,.8),dk,.1);m.quad((-6.,29.9,-36.75),(12,0,0),(0,2.6,0),M_('clk',(1,1,1),.4,28,85.,(.1,.0,0),.8,em=6.),UV(3072,2304,1024,128) if alarm else UV(0,3072,1024,128))
    # rear wall with cabinets, door, side walls
    for i in range(-7,8):
        with m.push((i*12,0,96),180):
            if i in(-1,):m.box((0,10.5,0),(9.5,21,.3),wood,.1);m.box((3.6,10,.25),(.3,1.2,.4),steel,.05)
            elif i in(0,1,2,-2,-3,4,5,-5,-6,7,-7):m.quad((-6,.6,.02),(12,0,0),(0,24,0),txw,UV((i%3)*1024,0,1024,2048));m.box((-6,12.6,.05),(.12,24,.2),dk)
            else:m.box((0,12.5,0),(11.8,24.,.3),pan,.08);[m.box((-3+6*q,12.,.2),(.25,2.,.3),steel,.04) for q in(0,1)];[m.box((0,20+q*.5,.2),(7,.18,.12),dk) for q in range(6)]
            m.box((0,31,-.6),(12,13,1.),wall)
    m.box((0,18,97),(190,40,1),wall);m.box((-92,18,40),(1,40,130),wall);m.box((92,18,40),(1,40,130),wall)
    m.quad((-95,0,98),(190,0,0),(0,0,-150),fl);m.quad((-95,37.5,-52),(190,0,0),(0,0,150),ce)
    for x in(-54,-27,0,27,54):
        for z in(-14,8,30,52,74):m.box((x,37.35,z),(13.6,.5,4.),ivory,.1);m.quad((x-6.4,37.05,z-1.6),(12.8,0,0),(0,0,3.2),lampm);[m.box((x,37.0,z+q),(12.8,.12,.07),steel) for q in(-.8,0,.8)]
    # things people leave on a desk
    for a,v in((.34,.2),(-.52,.15),(.72,.25),(-.05,-.0)):
        c,nn,rad=console_pt(a,v)
        if v==0:continue
        pq=nz(rad*7.4+np.array([0,2,0]));t=np.cross(nn,rad);m.quad(c+nn*.19-t*1.05-pq*.75,t*2.1,pq*1.5,M_('paper',(.72,.70,.62),.8,20,1,(.6,.58,.5),.2));[m.quad(c+nn*.20-t*.9+pq*(.55-.13*q),t*(1.3+.5*((q*7)%3)/3),pq*.025,blk) for q in range(9)]
    for a in(-.75,.18,.92):  # telephones
        c,nn,rad=console_pt(a,.93)
        with m.push(c+np.array([0,1.45,0])+rad*1.9,-np.degrees(a)):
            cl=M_('phone%d'%int(a*10),[(.45,.04,.03),(.55,.52,.42),(.03,.03,.035)][int(abs(a)*10)%3],.25,20);m.box((0,.45,0),(1.9,.9,1.8),cl,.2);m.box((0,1.2,0),(2.3,.35,.5),cl,.14);m.box((-.95,1.05,0),(.5,.5,.6),cl,.14);m.box((.95,1.05,0),(.5,.5,.6),cl,.14);m.cyl((0,.9,.35),(0,1.0,.35),.5,blk,20)
    for a in(-.62,.02,.62):   # chairs
        p=arc(a,27.)
        if a==.02:continue
        chair(m,p,np.degrees(-a)+12*a)
    return m.done()
def chair(m,p,ry):
    st=M_('chst',(.45,.46,.46),.3,21,metal=.9);se=M_('seat',(.16,.06,.035),.5,20,2.,(.1,.04,.03),.4)
    with m.push(p,ry):
        m.box((0,4.6,0),(4.4,.5,4.2),se,.18);m.box((0,8.2,2.05),(4.2,3.2,.45),se,.18,0)
        for x in(-1.9,1.9):m.tube([(x,0,-1.8),(x,4.3,-1.7)],.11,st);m.tube([(x,0,2.1),(x,4.5,1.95),(x,9.2,2.2)],.11,st);m.tube([(x,2,-1.75),(x,2,2.0)],.08,st)
def az5(m,a,v,press=0.):
    """the emergency button block; returned separately because the cap moves"""
    c,nn,rad=console_pt(a,v);sl=nz(rad*7.4+np.array([0,2,0]));t=np.cross(nn,rad);M=np.eye(4);M[:3,0]=-t if False else np.cross(nn,-sl)*1.;M[:3,1]=nn;M[:3,2]=-sl;M[:3,0]=np.cross(M[:3,1],M[:3,2]);M[:3,3]=c;return M
def az5_mesh():
    b=Mesh();iv=M_('iv2',(.58,.57,.49),.32,21,1.,(.3,.3,.25),.3);st=M_('steel2',(.60,.60,.58),.22,21,1,metal=.95);dk=M_('dk',(.07,.075,.07),.45);red=M_('red',(.62,.018,.012),.20,20,3.,(.4,.01,.01),.15,f0=.05);tx2=M_('tx',(1,1,1),.42,28,85.,(.16,0,0),.82,em=1.1);yel=M_('yel',(.70,.46,.04),.4,21,2.,(.3,.2,.05),.3)
    b.box((0,.10,0),(2.7,.34,3.2),iv,.07);b.box((0,.285,.25),(2.3,.03,2.3),yel,.0);b.box((0,.30,.25),(2.06,.03,2.06),iv,.0);b.quad((-.85,.32,-.85),(1.7,0,0),(0,0,-.425),M_('lab',(1,1,1),.45,28,500.,(9,0,0),.8,em=0),UV(3072,2048,1024,256))
    b.lathe((0,.30,.25),[(.0,.0),(.88,.0),(.90,.05),(.90,.16),(.82,.24),(.74,.24),(.71,.18),(.71,.02)],st,56)
    for x in(-1.16,1.16):
        for z in(-1.4,1.4):b.lathe((x,.26,z),[(.13,0),(.13,.045),(.09,.07),(.0,.07)],st,18);b.box((x,.335,z),(.19,.012,.035),dk,0,.5)
    k=Mesh();k.lathe((0,0,0),[(.66,-.4),(.66,.20),(.655,.30),(.62,.385),(.54,.43),(.36,.455),(.0,.462)],red,64);return b.done(),k.done()
# ------------------------------------------------------------ power plant
def stack(m,x,z,y0,y1,r0=47,r1=34):
    st=M_('stk',(.44,.025,.02),.6,20,.03,(.3,.3,.28),.25);wh=M_('stw',(.56,.55,.52),.6,20,.03,(.3,.28,.25),.3);la=M_('lat',(.30,.30,.30),.5,21,metal=.5);n=9;ys=np.linspace(y0,y1,n+1)
    for i in range(n):
        f=lambda y:r0+(r1-r0)*(y-y0)/(y1-y0);m.cyl((x,ys[i],z),(x,ys[i+1],z),f(ys[i]),st if i%2 else wh,40,f(ys[i+1]),i==n-1)
        m.torus((x,ys[i+1],z),f(ys[i+1])+9,2.2,la,24,6,'y');m.cyl((x,ys[i+1]-1,z),(x,ys[i+1]+1,z),f(ys[i+1])+9,la,24)
    R0,R1=r0+75,r1+20;c=[np.array([np.cos(a),0,np.sin(a)]) for a in np.arange(8)*np.pi/4+.39];lv=np.linspace(y0,y1-40,9);q=lambda a,y:np.array([x,y,z])+c[a%8]*(R0+(R1-R0)*((y-y0)/(y1-40-y0)))
    for i in range(8):
        m.tube([q(i,lv[0]),q(i,lv[-1])],3.4,la,6)
        for j in range(8):m.tube([q(i,lv[j]),q(i+1,lv[j+1])],1.9,la,5);m.tube([q(i+1,lv[j]),q(i,lv[j+1])],1.9,la,5);m.tube([q(i,lv[j+1]),q(i+1,lv[j+1])],2.2,la,5)
def wallbox(m,c,d,mt,uw=60.,uh=45.,roof=None):
    """box with window uv on its sides"""
    c=np.array(c,float);d=np.array(d,float);h=d/2;y=c[1]-h[1]
    for (p,u,w) in(((-h[0],0,h[2]),(d[0],0,0),d[0]),((h[0],0,h[2]),(0,0,-d[2]),d[2]),((h[0],0,-h[2]),(-d[0],0,0),d[0]),((-h[0],0,-h[2]),(0,0,d[2]),d[2])):
        m.quad(np.array([c[0],y,c[2]])+p,u,(0,d[1],0),mt,(0,round(d[1]/uh),round(w/uw),0))
    m.quad((c[0]-h[0],c[1]+h[1],c[2]+h[2]),(d[0],0,0),(0,0,-d[2]),roof or M_('roof',(.075,.075,.08),.85,20,.05,(.14,.13,.12),.5,bump=0))
def plant(ruin=False,lit=.0,lid=True):
    m=Mesh();con=M_('con',(.40,.40,.37),.8,20,.05,(.22,.21,.19),.7);hall=M_('hall',(.36,.38,.38),.6,24,.1,(.16,.15,.13),.5,em=lit);blok=M_('blok',(.25,.245,.23),.7,20,.05,(.24,.22,.19),.8);bw=M_('bw',(.43,.42,.39),.7,24,.1,(.18,.16,.14),.6,em=lit*.6);gr=M_('gr',(.085,.085,.085),.9,25,.06);tr=M_('trim',(.56,.55,.51),.7,20,.05,(.3,.28,.25),.6);la=M_('lat',(.3,.3,.3),.5,21)
    m.quad((-9000,0,9000),(18000,0,0),(0,0,-18000),gr)
    wallbox(m,(-500,160,500),(3600,320,500),hall,42,150);m.box((-500,322,500),(3620,10,520),tr)
    for x in range(-2200,1300,120):m.box((x,160,752),(9,320,8),tr)
    wallbox(m,(-500,215,205),(3600,430,90),bw,60,48)
    for s,ox in((1,420),(-1,-900)):
        wallbox(m,(ox,210,-150),(880,420,620),bw,70,60);
        for k in range(8):m.box((ox-440+125*k,210,162),(16,420,12),tr)
        if s==1 and ruin:continue
        m.box((ox,565,-150),(560,290,420),blok);m.box((ox,713,-150),(590,12,450),tr)
        for k in range(7):m.box((ox-280+93*k,565,62),(14,290,10),tr);m.box((ox+(282),565,-340+62*k),(10,290,12),tr)
        m.box((ox,440,-150),(700,40,520),blok);m.box((ox+330,470,-150),(160,100,300),blok)
        for k in range(5):m.quad((ox-220+95*k,640,62.5),(50,0,0),(0,38,0),M_('louv',(.10,.11,.12),.3,20))
    m.box((-240,300,-150),(440,600,300),blok);m.box((-240,604,-150),(460,10,320),tr);stack(m,-240,-150,600,1500)
    for k in range(26):x=rg.uniform(-2000,1300);m.box((x,8+325,rg.uniform(300,700)),(rg.uniform(20,60),rg.uniform(14,30),rg.uniform(20,50)),con)
    if ruin:
        X0=420;
        def steps_(a,b,f,n):
            e=np.sort(np.r_[a,b,rg.uniform(min(a,b),max(a,b),n-1)]);o=[]
            for x0,x1 in zip(e[:-1],e[1:]):y=f((x0+x1)/2)+rg.uniform(-26,26);o+=[(x0+.01,y),(x1-.01,y+rg.uniform(-9,9))]
            return o
        def jag(a,b,y0,lo,hi,n):return [(min(a,b),y0)]+steps_(a,b,lambda x:lo+(hi-lo)*(.5+.5*np.sin(x*.021+lo)),n)+[(max(a,b),y0)]
        p=jag(-340,40,420,470,660,13);m.extrude(p,X0-280,X0-262,blok,'x');p=jag(-340,-60,420,430,560,12);m.extrude(p,X0+262,X0+280,blok,'x')
        q=[(X0-280,420)]+steps_(X0-280,X0+280,lambda x:640-190*(x-X0+280)/560,15)+[(X0+280,420)];m.extrude(q,-360,-342,blok,'z')
        q=[(X0-280,420)]+steps_(X0-280,X0+280,lambda x:590-125*np.sin(np.pi*(x-X0+280)/560)**.5,15)+[(X0+280,420)];m.extrude(q,44,60,blok,'z')
        hot=M_('hot',(1.,.30,.06),.6,27,em=7.);rb=M_('rub',(.17,.16,.15),.9,20,.3,(.06,.055,.05),.8);rb2=M_('rub2',(.23,.22,.205),.9,20,.3,(.10,.09,.08),.8)
        for k in range(1500):
            a=rg.uniform(0,6.28);r=rg.uniform(0,1)**.6;x=X0+np.cos(a)*r*270;z=-150+np.sin(a)*r*190;y=425+75*(1-r)**.5*rg.uniform(.2,1)-60*(r<.28);s=rg.uniform(5,30)*(rg.random()**2*.9+.3)
            with m.push((x,y,z),rg.uniform(0,360),rg.uniform(-60,60),rg.uniform(-60,60)):m.box((0,0,0),(s*rg.uniform(.6,2.4),s*rg.uniform(.25,.9),s*rg.uniform(.5,1.2)),rb if rg.random()<.6 else rb2)
        for k in range(700):
            x=X0+rg.uniform(-420,620);z=rg.uniform(160,1000) if rg.random()<.4 else rg.uniform(170,300);y=435 if z<250 and z>160 else 331 if z<750 else 3;s=rg.uniform(3,14)
            with m.push((x,y+s*.2,z),rg.uniform(0,360),rg.uniform(-40,40)):m.box((0,0,0),(s*rg.uniform(.6,2.),s*.6,s),rb)
        for k in range(60):
            a=rg.uniform(0,6.28);p=np.array([X0+np.cos(a)*230,rg.uniform(430,520),-150+np.sin(a)*170]);d=np.array([rg.normal(),rg.uniform(.1,1.6),rg.normal()]);m.tube([p,p+nz(d)*rg.uniform(40,120)],rg.uniform(1.2,3.5),la,6)
        m.lathe((X0,455,-150),[(0,0),(70,2),(88,-8),(95,-30)],hot,24)
        if lid:
          with m.push((X0+15,492,-160),0,0,74):   # the displaced lid
            m.cyl((0,-15,0),(0,15,0),85,rb2,48);[m.tube([(x,15,z),(x+rg.normal()*3,15+rg.uniform(15,45),z+rg.normal()*4)],1.6,la,6) for x,z in rg.uniform(-60,60,(70,2)) if x*x+z*z<4900]
    for k in range(18):  # lamp posts on the apron
        x=-1900+k*200;m.tube([(x,0,960),(x,95,960),(x,100,950),(x,101,930)],1.3,la,6);m.box((x,101,925),(5,2,12),M_('flood',(1.,.86,.60),.5,27,em=14. if lit else .5))
    return m.done()
# ------------------------------------------------------------ vehicles
def wheel(m,c,r,w,hub=(.5,.5,.48)):
    ti=M_('tire',(.022,.022,.023),.85,20,2.,(.04,.04,.04),.4);hb=M_('hub%d'%int(hub[0]*100),hub,.4,21);c=np.array(c,float);sg=np.sign(c[0]) or 1;h=w/2
    m.lathe(c,[(r*.55,-h),(r*.93,-h),(r,-h*.7),(r,h*.7),(r*.93,h),(r*.55,h)],ti,36,'x');m.lathe(c,[(0,sg*h*.55),(r*.16,sg*h*.6),(r*.2,sg*h*.35),(r*.48,sg*h*.55),(r*.58,sg*h*.95),(r*.58,-sg*h*.9),(0,-sg*h*.9)],hb,28,'x')
    for k in range(8):a=k*np.pi/4;m.cyl(c+[sg*h*.3,np.cos(a)*r*.32,np.sin(a)*r*.32],c+[sg*h*.68,np.cos(a)*r*.32,np.sin(a)*r*.32],r*.045,hb,8)
def rrect(w,h,r,n=6):
    o=[];
    for cx,cy,a0 in((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)):
        for k in range(n+1):a=np.radians(a0+90*k/n);o.append((cx+r*np.cos(a),cy+r*np.sin(a)))
    return np.array(o)
def loft(m,secs,mt,smooth=True,caps=True):
    """list of (z, xy ring)"""
    P_=np.stack([np.c_[q,np.full(len(q),z)] for z,q in secs]);X,f=gridmesh(P_);ct=np.repeat(P_.mean(1),P_.shape[1],0);f=outward(X,f,ct);N=normals(X,f);m.add(X,tris(f),mt,N if smooth else None)
    if caps:
        for q,sg in((P_[0],-1),(P_[-1],1)):
            n=len(q);i=np.arange(n);s_=np.sign(secs[-1][0]-secs[0][0]);m.add(np.r_[q,q.mean(0)[None]],np.c_[i,(i+1)%n,np.full(n,n)],mt,np.tile([0,0,sg*s_],(n+1,1)))
def bus(col=(.62,.40,.05),low=(.60,.58,.50)):
    """city bus of the period, front towards +z, 110 x 25 x 30"""
    m=Mesh();k='b%d'%int(col[0]*100+col[2]*977);bd=M_(k,col,.26,21,.3,tuple(np.array(col)*.45),.5);lw=M_(k+'l',low,.28,21,.3,(.2,.18,.15),.6);gl=M_('glass',(.022,.028,.032),.05,20,f0=.07);bl=M_('blk',(.03,.03,.032),.4);ch=M_('chrome',(.6,.6,.6),.18,21,metal=.95);hl=M_('hlamp',(.75,.74,.68),.12,20);rd=M_('tail',(.5,.02,.015),.2,20);rf=M_('broof',(.56,.55,.50),.4,21,.3,(.3,.28,.25),.5)
    W_,L_=25.,110.;y0,y1,y2,y3=3.2,13.2,22.6,28.4
    for sg in(1,-1):
        x=sg*W_/2;wz=[-31.,27.]
        # lower panels with wheel arches
        zs=[-54]+[w+q for w in wz for q in(-7,7)]+[54]
        for a,b in((zs[0],zs[1]),(zs[2],zs[3]),(zs[4],zs[5])):m.box((x,(y0+y1)/2,(a+b)/2),(.5,y1-y0,b-a),lw,.05)
        for w in wz:
            m.box((x,12.4,w),(.5,1.6,14),lw);t=np.linspace(0,np.pi,17);p=[(w-7,y1-.9)]+[(w-6.2*np.cos(q),5.+6.2*np.sin(q)) for q in t]+[(w+7,y1-.9)];p=[(w-7,4.2)]+p[1:-1]+[(w+7,4.2),(w+7,y1-.6),(w-7,y1-.6)];m.extrude(p,x-.24,x+.24,lw,'x');m.torus((x+sg*.25,5.,w),6.2,.25,bl,20,6,'x',0,np.pi)
        m.box((x+sg*.05,y1+.1,0),(.62,1.0,108),bd,.1);m.box((x+sg*.1,y1-4.6,0),(.55,.35,108),ch,.05)
        # window band
        m.box((x-sg*.35,(y1+y2)/2,0),(.2,y2-y1,107),gl);n=9
        for j in range(n+1):z=-53+j*106/n;m.box((x,(y1+y2)/2,z),(.5,y2-y1,1.5),bd,.1)
        for j in range(n):z=-53+(j+.5)*106/n;m.box((x-sg*.1,y2-2.6,z),(.25,.28,10.6),bl)
        m.box((x,y2+1.1,0),(.55,2.4,108),bd,.15);wheel(m,(sg*(W_/2-2.3),4.8,wz[0]),4.8,3.);wheel(m,(sg*(W_/2-2.3),4.8,wz[1]),4.8,3.)
        if sg==1:
            for z in(41.5,2,-46):m.box((x+.12,(y0+y2)/2+.3,z),(.5,y2-y0-.5,9.),bd,.1);[m.box((x+.3,(y0+y2)/2+2,z+q),(.3,y2-y0-7,3.5),gl,.05) for q in(-2.2,2.2)];m.box((x+.42,(y0+y2)/2,z),(.2,y2-y0-1,.25),bl)
        m.box((x+sg*1.3,19.5,55.5),(1.6,3.2,.5),bl,.2);m.tube([(x,23,54.5),(x+sg*1.2,22.4,55.3),(x+sg*1.3,21,55.5)],.12,bl,6)
    R_=lambda w,h,cy,r:rrect(w,h,r)+[0,cy]
    loft(m,[(-54.5,R_(W_-1,3.,y2+3.6,1.4)),(-53,R_(W_+.2,5.4,y2+3.8,2.4)),(53,R_(W_+.2,5.4,y2+3.8,2.4)),(54.6,R_(W_-1,3.,y2+3.6,1.4))],rf)
    for z in(-30,8,34):m.box((0,y3+1.0,z),(9,1.,8),rf,.3)
    for z,sg in((54,1),(-54,-1)):
        m.box((0,(y0+y1)/2,z),(W_,y1-y0,1.2),lw,.4);m.box((0,y1+.1,z+.1*sg),(W_+.1,1.,1.3),bd,.1);m.box((0,y2+1.3,z),(W_,2.8,1.1),bd,.3);m.box((0,(y1+y2)/2,z-.2*sg),(W_-1,y2-y1,.6),gl,.1)
        for x in(-W_/2+.5,0,W_/2-.5):m.box((x,(y1+y2)/2,z),(1.0 if x else .5,y2-y1,.9),bd,.1)
        m.box((0,4.1,z+.9*sg),(W_+.6,1.9,1.),ch if sg==1 else bl,.3)
        for x in(-9,9):
            if sg==1:
                m.lathe((x,8.,z+.55),[(1.7,0),(1.7,.35),(1.45,.5)],ch,28,'z');m.lathe((x,8.,z+.9),[(1.5,.0),(1.2,.25),(0,.38)],hl,28,'z');m.lathe((x*.68,7.6,z+.5),[(1.1,0),(1.1,.35),(.9,.5),(0,.6)],hl,24,'z')
            else:m.box((x,8,z-.7),(2,4,.3),rd,.1)
        if sg==1:
            m.quad((-7.5,y2+.2,z+.62),(15,0,0),(0,1.9,0),M_('sign',(1,1,1),.4,28,70.,(9,0,0),.75,em=0),UV(3072,2432,1024,128));m.quad((-2.6,4.3,z+1.45),(5.2,0,0),(0,1.3,0),M_('sign',(1,1,1),.4),UV(3072,2560,512,128))
            for x in(-6,5):m.tube([(x,y1+.8,z+.5),(x+5,y1+5.4,z+.45)],.1,bl,6)
            for k_ in range(7):m.box((0,6.4+k_*.42,z+.7),(8,.14,.2),bl)
    m.box((0,2.6,0),(W_-2,1.,100),bl);return m.done()
def fire_truck():
    """ZIL-130 type fire engine, front +z"""
    m=Mesh();rd=M_('fred',(.42,.014,.012),.22,21,.5,(.16,.02,.015),.4);wh=M_('fwh',(.66,.66,.63),.3,21,.5,(.3,.28,.25),.4);gl=M_('glass',(.022,.028,.032),.05,20,f0=.07);bl=M_('blk',(.03,.03,.032),.4);ch=M_('chrome',(.6,.6,.6),.18,21,metal=.95);hl=M_('hl2',(1,.93,.76),.2,27,em=14.);be=M_('beac',(.08,.22,1.),.2,27,em=18.);wd=M_('lad',(.45,.45,.43),.35,21,metal=.8)
    loft(m,[(14,rrect(23,9.,1.6)+[0,11.]),(16,rrect(21,9.8,2.2)+[0,11.2]),(25,rrect(19,9.3,2.4)+[0,10.9]),(31,rrect(17.5,8.2,2.4)+[0,10.4]),(32.4,rrect(15.5,6.6,2.)+[0,10.2])],wh);m.box((0,11.2,32.6),(11,4.6,.5),bl,.1);[m.box((0,9.3+k*.75,32.95),(11,.3,.3),ch) for k in range(6)]
    for sg in(1,-1):
        t=np.linspace(0,np.pi,15);p=[(24-7.4*np.cos(q),5.5+6.*np.sin(q)) for q in t];p+=[(24+6.6*np.cos(q),5.5+5.2*np.sin(q)) for q in t];m.extrude(p,sg*6.5,sg*12.,wh,'x');m.lathe((sg*9.,10.2,30.6),[(1.8,0),(1.8,.6),(1.5,.8)],ch,26,'z');m.lathe((sg*9.,10.2,31.2),[(1.6,0),(1.1,.35),(0,.5)],hl,26,'z');wheel(m,(sg*10.,5.,24),5.,2.8,(.42,.014,.012));wheel(m,(sg*10.,5.,-20),5.,4.2,(.42,.014,.012));m.box((sg*9.5,4.2,8),(4,.5,9),bl,.1)
    loft(m,[(-6,rrect(24,18.5,1.6)+[0,14.]),(11,rrect(24,18.5,1.6)+[0,14.]),(13.6,rrect(23.4,15.,1.6)+[0,12.6])],rd);m.box((0,23.6,4),(23,1.,17),rd,.5)
    m.box((0,19.2,12.9),(20.6,5.6,1.2),gl,.3);m.box((0,19.2,13.2),(.7,5.8,.9),rd);m.box((0,9.5,2),(24.25,1.3,16),wh)
    for sg in(1,-1):
        for z in(7.5,-1.2):m.box((sg*12.,19.,z),(.25,5.,6.4),gl,.05);m.box((sg*12.05,10.8,z+2.4),(.3,.35,1.6),ch,.05)
        m.box((sg*12.04,14,3.2),(.12,16,.2),bl)
    m.box((0,13,-25),(24.6,14.5,37),rd,.5);m.box((0,9.5,-25),(24.9,1.5,36.9),wh);m.quad((12.48,12.3,-10),(0,0,-26),(0,3.2,0),M_('sign',(1,1,1),.4),UV(3072+512,2560,512,128));m.quad((-12.48,12.3,-36),(0,0,26),(0,3.2,0),M_('sign',(1,1,1),.4),UV(3072+512,2560,512,128))
    for sg in(1,-1):
        for z in(-14,-36):m.box((sg*12.35,16.6,z),(.15,5.6,9.5),M_('shut',(.5,.5,.48),.35,29,.5,(.35,.35,.34)),.0)
    for x in(-5,5):
        m.tube([(x,21.8,-43),(x,21.8,10)],.4,wd,6)
    for z in np.arange(-42,10,3.2):m.tube([(-5,21.8,z),(5,21.8,z)],.26,wd,6)
    m.box((0,3.9,33.5),(23.5,2.,1.),wh,.3);m.cyl((-7,24,6),(-7,26.6,6),1.5,be,18);m.cyl((7,24,6),(7,26.6,6),1.5,be,18);m.box((0,4.,-5),(9,2.,72),bl);return m.done()
def mi8():
    """medium transport helicopter, nose +z; returns body, main rotor, tail rotor"""
    m=Mesh();gr=M_('olive',(.115,.125,.062),.55,21,.25,(.06,.065,.04),.7);lb=M_('belly',(.30,.36,.38),.5,21,.25,(.2,.22,.22),.4);gl=M_('glass',(.022,.028,.032),.05,20,f0=.07);bl=M_('blk',(.03,.03,.032),.4);rd=M_('star',(.5,.02,.015),.4,20);st=M_('steel',(.55,.56,.56),.28,21,metal=.9)
    el=lambda w,h,cy,n=40:np.stack([w/2*np.sign(np.cos(a))*abs(np.cos(a))**.85,cy+h/2*np.sign(np.sin(a))*abs(np.sin(a))**.85] for a in np.arange(n)*2*np.pi/n) if False else np.array([[w/2*np.sign(np.cos(a))*abs(np.cos(a))**.85,cy+h/2*np.sign(np.sin(a))*abs(np.sin(a))**.85] for a in np.arange(n)*2*np.pi/n])
    loft(m,[(-62,el(7,8,9.)),(-45,el(17,18,4.)),(-30,el(25,25,0)),(20,el(25,25,0)),(34,el(24,24,-.4)),(44,el(20,19,-1.5)),(50,el(13,12,-2.8)),(53,el(4,4,-3.4))],gr)
    loft(m,[(-126,el(3.2,4.2,13.5,20)),(-100,el(5,6.4,11.8,20)),(-62,el(7,8.2,9.2,20)),(-50,el(8,9,7.5,20))],gr);loft(m,[(-38,el(7,6,15,24)),(-25,el(13,10,15,24)),(8,el(15,11,15,24)),(22,el(14,8,14.5,24)),(27,el(8,4,14,24))],gr)
    for sg in(1,-1):
        m.lathe((sg*3.9,15.4,23.5),[(2.6,0),(2.9,2.),(2.4,2.8),(1.9,1.)],bl,24,'z');loft(m,[(-26,rrect(5.2,6.4,2.2)+[sg*14.6,-7]),(-24,rrect(6,7.4,2.6)+[sg*14.6,-7]),(10,rrect(6,7.4,2.6)+[sg*14.6,-7]),(12,rrect(5,6.,2.2)+[sg*14.6,-7])],gr)
        for z in(-22,-13,-4,5,14):m.lathe((sg*12.45,2.6,z),[(2.5,0),(2.5,sg*.22),(2.15,sg*.3),(0,sg*.12)],bl,26,'x');m.lathe((sg*12.5,2.6,z),[(2.1,sg*.12),(0,sg*.2)],gl,26,'x')
        m.box((sg*9.4,2.6,37.),(5.6,7.2,7.),gl,1.6,-sg*24);m.box((sg*4.1,2.8,44.3),(7.4,6.6,1.2),gl,.5,sg*16)
        m.tube([(sg*11,-10,-12),(sg*19,-19.5,-13)],.7,st);m.tube([(sg*11,-6,-14),(sg*19,-19.5,-13)],.55,st);m.lathe((sg*19.8,-20,-13),[(1.5,-1),(4.3,-1.),(4.5,0),(4.3,1),(1.5,1)],bl,26,'x')
        m.add(np.array([[sg*12.72,6,-30],[sg*12.4,9,-31]]+[[0,0,0]]),[[0,1,2]],rd) if False else None
    m.box((0,-6.5,48.5),(8,4.6,4.),gl,1.);m.tube([(0,-11,38),(0,-20,40)],.7,st);[m.lathe((x,-20.6,40),[(1,-.8),(2.9,-.8),(3,0),(2.9,.8),(1,.8)],bl,22,'x') for x in(-1.6,1.6)]
    m.extrude([(-126,12),(-120,15),(-133,33),(-139,33)],-.9,.9,gr,'x');m.box((0,13,-112),(26,.8,7),gr,.2);m.cyl((0,20,-4),(0,27,-4),1.5,st,16)
    # five-pointed stars
    a=np.arange(10)*np.pi/5+np.pi/2;r=np.where(np.arange(10)%2==0,1.,.382)
    for sg in(1,-1):
        for z,y,R in((-40,2,5.4),):x=sg*10.9;P_=np.c_[np.full(10,x+sg*1.2),y+np.sin(a)*r*R,z+np.cos(a)*r*R*sg];m.add(np.r_[P_,[[x+sg*1.3,y,z]]],[(k,(k+1)%10,10) for k in range(10)],rd)
    rt=Mesh();rt.lathe((0,0,0),[(0,2.4),(2.2,2.),(3.2,0),(2.2,-1.4),(0,-1.6)],st,24)
    for k in range(5):
        with rt.push((0,0,0),72*k):rt.box((9,.2,0),(14,1.,1.6),st,.2);rt.box((60,-.4,0),(92,.34,5.2),M_('blade',(.05,.055,.05),.5,21),.1);rt.box((105,-.4,0),(3,.36,5.2),M_('tip',(.6,.42,.05),.5,21))
    tr=Mesh();tr.lathe((0,0,0),[(0,1.2),(1,1),(1.2,0),(0,-1)],st,16,'x')
    for k in range(3):
        with tr.push((0,0,0),0,120*k):tr.box((.3,10,0),(.35,18,2.6),M_('blade',(.05,.055,.05),.5,21),.1)
    return m.done(),rt.done(),tr.done()
# ------------------------------------------------------------ nature + town
def leaf_tree(seed,h=75.,spring=1.,n=5200,bare=.0):
    g=np.random.default_rng(seed);m=Mesh();bk=M_('bark',(.16,.13,.10),.9,20,1.5,(.35,.34,.32),.5,bump=.02);lf=M_('leaf%d'%int(spring*10),(.13,.22,.035) if spring>=1 else (.22,.17,.05),.55,31,1.,(.20,.30,.05) if spring>=1 else (.30,.20,.07));tips=[]
    def br(p,d,L,r,k):
        pts=[p];q=p.copy();dd=d.copy()
        for _ in range(4):dd=nz(dd+g.normal(0,.13,3)+np.array([0,.06,0]));q=q+dd*L/4;pts.append(q.copy())
        m.tube(pts,np.linspace(r,r*.62,5),bk,8 if k<2 else 5)
        if k>=3:tips.extend(pts[1:]);return
        for j in range(4 if k else 6):
            t=g.uniform(.45,1.) if k else g.uniform(.38,1.);i=min(3,int(t*4));e=pts[i]+(pts[i+1]-pts[i])*(t*4-i);nd=nz(dd*.7+nz(g.normal(0,1,3)*[1,.5,1])*.95);br(e,nd,L*g.uniform(.5,.72),r*.5,k+1)
    br(np.zeros(3),np.array([0,1.,0]),h*.52,h*.016,0);T=np.array(tips);i=g.integers(0,len(T),n);c=T[i]+g.normal(0,h*.022,(n,3));d=nz(g.normal(0,1,(n,3))+[0,-.3,0]);s=nz(np.cross(d,g.normal(0,1,(n,3))));L=g.uniform(1.3,2.6,n)[:,None]*(h/75);X=np.stack([c-d*L*.5,c+s*L*.33,c+d*L*.6,c-s*L*.33],1).reshape(-1,3);k=np.arange(n)*4;nn=np.repeat(nz(nz(np.cross(d,s))*.6+nz(c-np.array([0,h*.6,0]))*.8),4,0);m.add(X,np.r_[np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],lf,nn);m.done();A=m.arr[2];A[-n*4:,12]=np.repeat(g.random(n),4);A[-n*4:,13]=np.repeat(g.random(n),4);return m
def block(w=720,fl=9,col=(.46,.45,.42),bal=(.28,.40,.46),aged=.35):
    m=Mesh();h=fl*28+14;k='bl%d'%int(col[0]*1000+aged*10);wm=M_(k,col,.75,24,.1,(.17,.155,.13),aged);rf=M_('roof',(.075,.075,.08),.85);bm=M_('bal%d'%int(bal[0]*1000),bal,.7,20,.15,(.2,.19,.17),aged*1.5);tr=M_('trim',(.56,.55,.51),.7);dk=M_('dk',(.07,.075,.07),.45);n=w//30
    wallbox(m,(0,h/2,0),(w,h,120),wm,30,28);m.box((0,h+3,0),(w+4,8,124),tr)
    for i in range(1,n):m.box((-w/2+i*30,h/2,60.3),(.9,h,1.),dk) if i%2==0 else None
    for i in range(n):
        if i%4 in(1,2):
            for f in range(fl):
                x=-w/2+15+i*30;y=14+f*28;m.box((x,y+1.,66),(27,1.4,12),tr);m.box((x,y+6.5,72),(27,10.5,.9),bm);[m.box((x+s*13.2,y+6.5,66),(.8,10.5,12),bm) for s in(-1,1)]
    for i in range(1,n,8):x=-w/2+15+i*30+15;m.box((x,13,72),(34,2,26),tr,.2);m.box((x,6,61),(16,12,2),M_('door',(.16,.10,.06),.5,20));m.box((x,h+14,0),(40,18,60),bm)
    for i in range(6):x=rg.uniform(-w/2,w/2);m.tube([(x,h,0),(x,h+36,0)],.5,dk,5);[m.tube([(x-8,h+30-q*4,0),(x+8,h+30-q*4,0)],.3,dk,4) for q in range(3)]
    return m.done()
def ferris():
    m=Mesh();st=M_('fst',(.30,.25,.17),.6,21,.3,(.20,.075,.03),.9);w=Mesh();R=118.
    for z in(-9,9):
        w.torus((0,0,z),R,1.1,st,80,8);w.torus((0,0,z),R*.72,.8,st,64,6)
        for k in range(20):a=k*np.pi/10;c,s=np.cos(a),np.sin(a);b=a+np.pi/20;w.tube([(c*6,s*6,z*.6),(c*R,s*R,z)],.75,st,6);w.tube([(c*R*.72,s*R*.72,z),(np.cos(b)*R,np.sin(b)*R,z)],.45,st,5);w.tube([(np.cos(b-np.pi/10)*R,np.sin(b-np.pi/10)*R,z),(c*R*.72,s*R*.72,z)],.45,st,5)
    for k in range(20):a=k*np.pi/10;c,s=np.cos(a),np.sin(a);w.tube([(c*R,s*R,-9),(c*R,s*R,9)],.8,st,6);w.tube([(c*R*.72,s*R*.72,-9),(c*R*.72,s*R*.72,9)],.5,st,5)
    w.cyl((0,0,-16),(0,0,16),4.5,st,24);w.done();Y=138.
    for z,sg in((-22,-1),(22,1)):
        for x in(-62,62):m.tube([(x,0,z*1.6),(0,Y,z*.75)],2.6,st,8)
        for q in(.3,.55,.78):m.tube([(-62*(1-q),Y*q,z*(1.6-.85*q)),(62*(1-q),Y*q,z*(1.6-.85*q))],1.3,st,6);m.tube([(-62*(1-q),Y*q,z*(1.6-.85*q)),(62*(1-min(1,q+.23)),Y*min(1,q+.23),z*(1.6-.85*min(1,q+.23)))],.9,st,5)
    for s in(-62,62):m.tube([(s,0,-36),(s*.45,Y*.55,0),(s,0,36)],1.,st,6)
    m.box((0,2,0),(150,4,90),M_('conf',(.27,.27,.25),.85,20,.3,(.12,.14,.08),.9),.3)
    c=Mesh();ye=M_('cab',(.60,.36,.03),.5,21,.5,(.24,.11,.04),.9);yd=M_('cab2',(.52,.30,.03),.5,21,.5,(.22,.10,.04),1.);c.lathe((0,-17,0),[(0,0),(8,.3),(9.6,2.),(10,7.5),(9.7,7.9),(9.2,7.4),(8.8,2.4),(0,1.2)],ye,28);c.lathe((0,-2.6,0),[(11.4,-1.4),(11.2,-.6),(7,1.6),(0,2.8),(0,2.4),(7,1.2),(11.,-1.)],yd,28);c.cyl((0,-16,0),(0,0,0),.5,st,8);[c.tube([(np.cos(a)*9.6,-10,np.sin(a)*9.6),(np.cos(a)*9.6,-3.4,np.sin(a)*9.6)],.3,st,5) for a in np.arange(6)*np.pi/3];c.done();return m.done(),w,c,R,Y
def grass(m,n,x0,x1,z0,z1,h=3.,seed=1,dry=.5,keep=None,y=0.):
    g=np.random.default_rng(seed);x=g.uniform(x0,x1,n);z=g.uniform(z0,z1,n)
    if keep is not None:k=keep(x,z);x=x[k];z=z[k];n=len(x)
    a=g.uniform(0,6.28,n);H_=h*g.uniform(.4,1.3,n);w=.10+.05*h*.3;d=np.c_[np.cos(a),0*a,np.sin(a)];l=np.c_[g.normal(0,.35,n),np.ones(n),g.normal(0,.35,n)]*H_[:,None];p=np.c_[x,np.full(n,y),z];X=np.stack([p-d*w,p+d*w,p+l*.55+d*w*.6,p+l+np.c_[l[:,0],0*x,l[:,2]]*.5],1).reshape(-1,3);k=np.arange(n)*4;lf=M_('gr%d'%int(dry*10),(.15+.10*dry,.20-.02*dry,.04+.02*dry),.7,31,1.,(.24+.06*dry,.24-.03*dry,.07));m.add(X,np.r_[np.c_[k,k+1,k+2],np.c_[k,k+2,k+3]],lf,np.tile([0,1.,.1],(n*4,1)));m.gr=(n*4,np.repeat(g.random(n),4),np.tile([.1,.1,.7,1.],n))
def grassfix(m):
    n,a,b=m.gr;A=m.arr[2];N0=m.grat;A[N0:N0+n,12]=a;A[N0:N0+n,13]=b
