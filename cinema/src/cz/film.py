from perf import *
import subprocess,json
W,H,FPS=1080,1920,30
WD=json.load(open('/home/claude/cz/words.json'))
# ---- post
def puffarr(l):return C(np.array(l,f32)) if len(l) else np.zeros((0,16),f32)
VX,VY=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));
class Shot:
    spp=2;ae=.10;as_=.18;taa=.80;it=5;ex=1.;ap=0.;foc=None;mb=.5;bloom=.5;fade=0.;tint=(1,1,1);sat=1.06
    am=(0,1,0,.2,.2,.2,.1,.1,.12);pl=(0,0,0,0,0,0,1);vig=.34
    def __init__(s):s.obj=[];s.puf=[];s.stk=[];s.build()
    def draw(s,t,n,W,H,prev=None,clean=False):
        """t seconds inside the shot"""
        s.puf=[];s.stk=[];c=s.frame(t);ids=s.obj+sum([i.objs() for i in s.cast if getattr(i,'on',True)],[]);active(ids);cp=prev if prev is not None else c
        g=dict(s.glob);setglobals(s.fov,H,**g);o,d,mv=render(c,cp,W,H,s.spp,n+1,s.ae,s.as_,s.taa,s.it)
        o=np.ascontiguousarray(np.nan_to_num(o,nan=0,posinf=20,neginf=0),f32)
        q=puffarr(s.puf)
        if len(q):Rt.puffs(P(o),P(d),P(c),W,H,P(q),len(q),P(C(s.am)),P(C(s.pl)))
        foc=s.foc if s.foc is not None else 50.
        cf=ctypes.c_float
        if s.ap>0:x=np.empty_like(o);Rt.dof(P(o),P(d),W,H,cf(float(c[12])),cf(float(foc)),cf(s.ap),cf(W/1080*26.),P(x));o=x
        if s.mb>0 and prev is not None:x=np.empty_like(o);Rt.mblur(P(o),P(mv),P(d),W,H,cf(s.mb),P(x));o=x
        if len(s.stk):q=C(np.array(s.stk,f32));Rt.streaks(P(o),P(d),P(c),P(cp),W,H,P(q),len(q),cf(float(foc)),cf(s.ap))
        return o,c
def grade(s,im,n,cap=None):
    H_,W_=im.shape[:2];im=im*s.ex;q=cv2.resize(im,(W_//4,H_//4),interpolation=cv2.INTER_AREA);b=np.minimum(np.maximum(q-.95,0),7);sc=W_/1080;bl=cv2.GaussianBlur(b,(0,0),4*sc)*.42+cv2.GaussianBlur(b,(0,0),15*sc)*.30+cv2.GaussianBlur(b,(0,0),46*sc)*.26;im=im+cv2.resize(bl,(W_,H_),interpolation=cv2.INTER_LINEAR)*s.bloom
    vx,vy=(VX,VY) if W_==W else np.meshgrid(np.linspace(-1,1,W_),np.linspace(-1,1,H_));im=im*(1-s.vig*np.clip(vx*vx*.5+vy*vy*.6,0,1.3)**1.5)[...,None]
    im=aces(np.maximum(im*np.array(s.tint,f32),0)*.82)**(1/2.2);l=im.mean(2,keepdims=True);im=l+(im-l)*s.sat;im=im+np.float32([-.010,.001,.012])*(1-l)**3+np.float32([.014,.004,-.018])*l*l;im=im+(l-.44)*.045
    if W_==W:im=im+.35*(im-cv2.GaussianBlur(im.astype(f32),(0,0),1.1))
    im=im*(1-s.fade)+getattr(s,'flash',0.);im=np.clip(im,0,1).astype(f32)
    if cap:im=cap(im)
    im=im+np.random.default_rng(n).normal(0,.0075,(H_,W_,1)).astype(f32);return (np.clip(im,0,1)*255+.5).astype(np.uint8)
exec(open('/home/claude/cz/shots.py').read())
# ---- captions (established style: heavy condensed caps, key words in yellow)
KEYW=set('pressed button exploded. Chernobyl. 1986. safety wrong. Dyatlov, charge, Akimov shift. Toptunov. 25. power collapses. unstable. 1:23, order. emergency stop. graphite feed 1,000 tons air. Firefighters glow, radiation. Shcherbina, Legasov. 5,000 Helicopters 36 Pripyat evacuated. 49,000 few days. never empty.'.split())
def chunks():
    o=[];cur=[]
    for i,(w,a,b) in enumerate(WD):
        cur.append((a,w));L_=sum(len(x[1])+1 for x in cur);nx=WD[i+1] if i+1<len(WD) else None
        if nx is None or w[-1] in '.,:' or L_+len(nx[0])>16 or len(cur)==4:o.append([cur,b if b else (nx[1] if nx else 60.)]);cur=[]
    for i,c in enumerate(o):
        nx=o[i+1][0][0][0] if i+1<len(o) else 61.;c[1]=min(max(c[1]+.22,c[0][0][0]+.5),nx-.0) if nx-c[1]>.25 else nx
    return o
CH_=chunks();_fc={}
def fo(sz,w=900,wd=88):
    k=(int(sz),w,wd)
    if k not in _fc:_fc[k]=fnt(*k)
    return _fc[k]
def over(im,fn):
    o=Image.new('RGBA',(W,H),(0,0,0,0));fn(ImageDraw.Draw(o));o=np.asarray(o,np.float32)/255;a=o[...,3:];return im*(1-a)+o[...,:3]*a
def caption(im,T):
    c=[c for c in CH_ if c[0][0][0]-.05<=T]
    if not c:return im
    cur,end=c[-1]
    if T>end+.02:return im
    sz=104;f=fo(sz);sp=f.getlength(' ')*1.35;ws=[w.upper().rstrip(':') for _,w in cur];wd=[f.getlength(w) for w in ws];lines=[[]];x=0
    for j,w in enumerate(wd):
        if x+w>930 and lines[-1]:lines.append([]);x=0
        lines[-1].append(j);x+=w+sp
    q0=T-cur[0][0]+.05;fa=min(1,max(0,(end+.02-T)/.07));sh=Image.new('L',(W//2,H//2),0);sd=ImageDraw.Draw(sh);ov=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(ov)
    for li,js in enumerate(lines):
        W_=sum(wd[j] for j in js)+sp*(len(js)-1);x=W/2-W_/2;y=1400+li*116-58*(len(lines)-1)
        for j in js:
            q=T-cur[j][0];on=q>=-.03;al=int(255*min(1,q0/.07)*fa);k=1+.10*math.exp(-max(q,0)*13)*math.cos(q*24) if on else 1.;k*=.88+.12*min(1,q0/.10);key=cur[j][1] in KEYW and on;col=(255,206,38) if key else (255,255,255) if on else (205,205,205);cx=x+wd[j]/2
            d.text((cx,y),ws[j],(*col,al),font=fo(round(sz*k)),anchor='mm',stroke_width=7,stroke_fill=(8,8,10,al));sd.text((cx/2,y/2+3),ws[j],int(200*al/255),font=fo(sz//2),anchor='mm',stroke_width=7,stroke_fill=int(170*al/255));x+=wd[j]+sp
    h=cv2.resize(cv2.GaussianBlur(np.asarray(sh),(0,0),9),(W,H)).astype(np.float32)/255;im=im*(1-.45*h)[...,None];o=np.asarray(ov,np.float32)/255;a=o[...,3:];return im*(1-a)+o[...,:3]*a
import math
TAGS=[(4.35,8.9,'26 APRIL 1986','Chernobyl, Reactor 4 control room'),(9.75,12.75,'ANATOLY DYATLOV','Deputy chief engineer'),(13.15,15.0,'ALEXANDER AKIMOV','Shift leader'),(16.3,18.95,'LEONID TOPTUNOV','Senior reactor engineer'),(23.15,26.2,'1:23 AM','The order to shut down'),(29.3,33.3,'GRAPHITE TIPS','A flaw in the reactor design'),(41.55,43.45,'BORIS SHCHERBINA','Head of the state commission'),(43.75,45.85,'VALERY LEGASOV','Chemist, Kurchatov Institute'),(46.6,50.0,'27 APRIL 1986','Helicopter drops begin'),(50.6,53.7,'PRIPYAT','3 km from the reactor'),(57.15,59.8,'PRIPYAT TODAY','Inside the exclusion zone')]
def tag(im,T):
    for a,b,big,sm in TAGS:
        if a<=T<b:
            k=float(E((T-a)/.28)*(1-E((T-b+.22)/.22)));al=int(255*k);X,Y=78,246
            def f(d):d.rectangle((X,Y+62-int(62*k),X+9,Y+62+int(62*k)),fill=(255,206,38,al));d.text((X+32+int(18*(1-k)),Y-6),big,(255,255,255,al),font=fo(76,850,86),stroke_width=4,stroke_fill=(8,8,10,int(al*.8)));d.text((X+33+int(28*(1-k)),Y+82),sm,(232,228,220,al),font=fo(42,600,90),stroke_width=3,stroke_fill=(8,8,10,int(al*.8)))
            im=over(im,f)
    if T<2.2:
        al=int(190*E(T/.3)*(1-E((T-1.95)/.25)));im=over(im,lambda d:d.text((W/2,1790),'Dramatized reconstruction',(235,235,230,al),font=fo(36,600,92),anchor='mm',stroke_width=3,stroke_fill=(8,8,10,int(al*.7))))
    return im
def render_shot(k,a=None,b=None,out=None):
    n0=round(SHOTS[k][0]*FPS);n1_=round(SHOTS[k][1]*FPS);out=out or f'seg/{k:02d}.mp4';a=0 if a is None else a;b=n1_-n0 if b is None else b
    if os.path.exists(out):return
    os.makedirs('seg',exist_ok=True);s=SHOTS[k][2]();Rt.newshot();prev=None;p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -crf 13 -preset veryfast -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}.part.mp4'.split(),stdin=subprocess.PIPE);t0=time.time()
    for i in range(-14,a-14):
        if a>0:s.puf=[];s.stk=[];prev=s.frame(max(0,i/FPS))
    for i in range(a-14,b):
        im,prev=s.draw(max(0,i/FPS),(n0+i)*3+50,W,H,prev)
        if i<a:continue
        T=(n0+i)/FPS;p.stdin.write(grade(s,im,n0+i,lambda x:tag(caption(x,T),T)).tobytes())
        if i%20==0:print(k,i,round((time.time()-t0)/(i-a+15),2),flush=True)
    p.stdin.close();assert p.wait()==0;os.rename(out+'.part.mp4',out)
def still(k,ts,w=540,h=960,pre=4):
    s=SHOTS[k][2]();o=[]
    for t in ts:
        Rt.newshot();prev=None
        for i in range(pre,-1,-1):im,prev=s.draw(max(0,t-i/FPS),100-i,w,h,prev)
        o.append(grade(s,im,0))
    return o
if __name__=='__main__':
    atlas()
    if sys.argv[1]=='still':
        w=int(sys.argv[2])
        for a in sys.argv[3:]:
            k,ts=a.split(':');k=int(k);D=SHOTS[k][1]-SHOTS[k][0];t0=time.time();r=still(k,[float(u)*(D-1/FPS) for u in ts.split(',')],w,w*16//9);cv2.imwrite(f'pv_{k:02d}.jpg',np.hstack(r)[...,::-1],[1,92]);print(k,SHOTS[k][2].__name__,round(D,2),round(time.time()-t0,1),flush=True)
    if sys.argv[1]=='shot':
        for k in sys.argv[2:]:render_shot(int(k))
    if sys.argv[1]=='test':render_shot(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5])
    if sys.argv[1]=='crop':   # k u x y w h scale
        k=int(sys.argv[2]);D=SHOTS[k][1]-SHOTS[k][0];im=still(k,[float(sys.argv[3])*(D-1/FPS)],1080,1920,int(sys.argv[8]) if len(sys.argv)>8 else 6)[0];x,y,w,h=map(int,sys.argv[4:8]);cv2.imwrite('crop.jpg',im[y:y+h,x:x+w][...,::-1],[1,93])

    if sys.argv[1]=='anim':
        os.makedirs('an',exist_ok=True);w,h=360,640
        for k in map(int,sys.argv[2:]):
            s=SHOTS[k][2]();Rt.newshot();prev=None;n=round(SHOTS[k][1]*FPS)-round(SHOTS[k][0]*FPS);o=[]
            for i in range(-4,n,2):
                im,prev=s.draw(max(0,i/FPS),i+50,w,h,prev)
                if i>=0:o.append(grade(s,im,i))
            m=8;idx=np.linspace(0,len(o)-1,m*2).astype(int);sh=np.vstack([np.hstack([o[j] for j in idx[r*m:r*m+m]]) for r in(0,1)]);cv2.imwrite(f'an/{k:02d}.jpg',cv2.resize(sh[...,::-1],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA),[1,90]);np.savez_compressed(f'an/{k:02d}.npz',o=np.array(o)[:,::2,::2]);print(k,n,flush=True)
