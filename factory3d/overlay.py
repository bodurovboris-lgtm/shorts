"""titles, stamps, captions and particles drawn over the rendered frames"""
import numpy as np,math,cv2,random
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
AN='/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
F=lru_cache(None)(lambda s:ImageFont.truetype(AN,s))
INK=(24,10,30)
CREAM=(255,240,210);GOLD=(255,196,61);RED=(255,106,77);MINT=(150,255,180)
def cl(v):return max(0.,min(1.,v))
def back(k):k=cl(k)-1;return 1+k*k*(2.9*k+1.9)
def arr(im):
    a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a  # premultiplied
def over(frame,spr,cx,cy,scale=1.0,rot=0.0,alpha=1.0):
    h,w=spr.shape[:2]
    if scale<=.02 or alpha<=.01:return
    M=cv2.getRotationMatrix2D((w/2,h/2),-math.degrees(rot),scale)
    cos,sin=abs(M[0,0]),abs(M[0,1]);nw,nh=int(h*sin+w*cos)+2,int(h*cos+w*sin)+2
    M[0,2]+=nw/2-w/2;M[1,2]+=nh/2-h/2
    x0,y0=int(round(cx-nw/2)),int(round(cy-nh/2));M[0,2]+=cx-nw/2-x0;M[1,2]+=cy-nh/2-y0
    s=cv2.warpAffine(spr,M,(nw,nh),flags=cv2.INTER_LINEAR)
    H,W=frame.shape[:2];ax,ay=max(0,x0),max(0,y0);bx,by=min(W,x0+nw),min(H,y0+nh)
    if bx<=ax or by<=ay:return
    s=s[ay-y0:by-y0,ax-x0:bx-x0];r=frame[ay:by,ax:bx]
    a=s[...,3:]*(alpha/255);r[:]=np.clip(s[...,:3]*alpha+r*(1-a),0,255).astype(np.uint8)
def shadowed(layer,off=(10,16),blur=12,strength=.6):
    sh=Image.new('RGBA',layer.size,(0,0,0,0));al=layer.split()[3]
    s=Image.new('L',layer.size,0);s.paste(al,off);s=s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*strength))
    sh.putalpha(s);sh.alpha_composite(layer);return sh
@lru_cache(None)
def letter(ch,size,color,dx=0):
    f=F(size);w=int(f.getlength(ch));pad=int(size*.45);W,H=w+pad*2,int(size*1.5)+pad*2
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im);c=(W/2,H/2);sw=max(7,int(size*.058))
    for k in range(int(size*.075),0,-2):d.text((c[0]+k*.55,c[1]+k),ch,font=f,anchor='mm',fill=INK+(255,),stroke_width=sw,stroke_fill=INK+(255,))
    d.text(c,ch,font=f,anchor='mm',fill=INK+(255,),stroke_width=sw,stroke_fill=INK+(255,))
    m=Image.new('L',(W,H),0);ImageDraw.Draw(m).text(c,ch,font=f,anchor='mm',fill=255)
    y=np.linspace(0,1,H);top=(H/2-size*.5)/H;bot=(H/2+size*.5)/H;k=np.clip((y-top)/(bot-top),0,1)
    hi=np.array((255,255,250));base=np.array(color);lo=base*np.array((.93,.72,.55))
    col=np.where((k<.45)[:,None],hi+(base-hi)*np.clip(k/.45,0,1)[:,None],base+(lo-base)*np.clip((k-.55)/.45,0,1)[:,None])
    g=Image.fromarray(np.repeat(col[:,None,:],W,1).astype(np.uint8)).convert('RGBA');g.putalpha(m);im.alpha_composite(g)
    return arr(shadowed(im,(8,14),10,.55))
def title(frame,text,y,size,color,k,rot=0.0,cx=540):
    if k<=0:return
    f=F(size);W=f.getlength(text);fit=min(1,1000/W);n=len(text);x=-W/2;c,s=math.cos(rot),math.sin(rot)
    for i,ch in enumerate(text):
        w=f.getlength(ch);q=cl(k*1.9-i/n*.9)
        if q>0 and ch!=' ':
            px=(x+w/2)*fit;drop=(1-back(q))*-90*fit
            over(frame,letter(ch,size,color),cx+px*c-drop*s,y+px*s+drop*c,fit*(2-back(q)),rot,cl(q*3))
        x+=w
@lru_cache(None)
def stamp_sprite(text,size,color):
    f=F(size);w=int(f.getlength(text))+64;h=int(size*1.55);pad=30
    im=Image.new('RGBA',(w+pad*2,h+pad*2),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((pad,pad,pad+w,pad+h),radius=18,fill=(251,238,219,255))
    d.rounded_rectangle((pad+11,pad+11,pad+w-11,pad+h-11),radius=8,outline=color+(255,),width=8)
    d.text((pad+w/2,pad+h/2+2),text,font=f,anchor='mm',fill=color+(255,))
    r=random.Random(len(text))
    for _ in range(int(w*h/420)):
        x,y=r.randrange(pad+8,pad+w-8),r.randrange(pad+8,pad+h-8);q=r.randrange(1,4);d.ellipse((x,y,x+q,y+q),fill=(251,238,219,255))
    return arr(shadowed(im,(8,14),9,.5))
def stamp(frame,text,x,y,size,k,rot=-.1,color=(190,44,44)):
    if k<=0:return
    q=cl(k*1.5);spr=stamp_sprite(text,size,color);fit=min(1,1000/spr.shape[1])
    over(frame,spr,x,y,(2.6-1.6*back(q))*fit,rot,cl(q*2.5))
# ---- captions: short word groups, the spoken word in gold ----
@lru_cache(None)
def word(text,gold):
    f=F(88);w=int(f.getlength(text));im=Image.new('RGBA',(w+60,170),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((im.width/2,82),text,font=f,anchor='mm',fill=(255,217,61,255) if gold else (255,255,255,255),stroke_width=10,stroke_fill=INK+(255,))
    return arr(shadowed(im,(5,9),7,.6)),w
def caption(frame,TL,t,y=1420):   # above the Shorts channel name and title overlay
    l=next((l for l in TL['lines'] if l['start']-.05<=t<l['end']+.12),None)
    if not l:return
    ws=l['text'].split(' ');ln=[len(w)+2+(5 if w[-1] in '.,?' else 0) for w in ws];tot=sum(ln);acc=0;times=[]
    for n in ln:times.append(l['start']+(l['end']-l['start'])*acc/tot);acc+=n
    groups=[[]]
    for i,w in enumerate(ws):
        G=groups[-1];G.append(i)
        if i<len(ws)-1 and (len(G)>=3 or w[-1] in '.,?' or sum(len(ws[j])+1 for j in G)>12):groups.append([])
    cur=0
    for i,tm in enumerate(times):
        if t>=tm:cur=i
    G=next(g for g in groups if cur in g)
    items=[word(ws[i].upper(),i==cur) for i in G];sp=26;allw=sum(w for _,w in items)+sp*(len(items)-1);sc=min(1,990/allw);x=540-allw*sc/2
    pop=1+.08*(1-cl((t-times[G[0]])/.12))
    for (spr,w),i in zip(items,G):
        over(frame,spr,x+w*sc/2,y,sc*pop*(1.05 if i==cur else 1));x+=(w+sp)*sc
# ---- particles ----
def rain(frame,t,amount=260,alpha=.34):
    lay=np.zeros(frame.shape[:2],np.uint8);r=random.Random(7)
    for i in range(amount):
        near=r.random()<.12;sp=r.uniform(1900,2600)*(1.4 if near else 1);x=r.uniform(-100,1250);y=(r.uniform(0,2100)+t*sp)%2100-90;L=r.uniform(40,80)*(2 if near else 1)
        cv2.line(lay,(int(x),int(y)),(int(x-L*.22),int(y+L)),int(255*(1 if near else r.uniform(.4,.8))),3 if near else 1,cv2.LINE_AA)
    a=(lay.astype(np.float32)/255*alpha)[...,None];frame[:]=(frame*(1-a)+np.array((195,218,255),np.float32)*a).astype(np.uint8)
@lru_cache(None)
def dot(rad,color):
    s=rad*4+1;y,x=np.mgrid[0:s,0:s]-rad*2;d=np.hypot(x,y)
    a=np.clip(rad*.7-d+1,0,1)+np.exp(-(d/rad)**2)*.55;a=np.clip(a,0,1)*255
    out=np.zeros((s,s,4),np.float32);out[...,3]=a;out[...,:3]=np.array(color)*(a/255)[...,None];return out.astype(np.float32)
def motes(frame,t,n=26,color=(255,228,170),alpha=.55,rise=26,seed=3):
    r=random.Random(seed)
    for i in range(n):
        x=r.uniform(0,1080)+math.sin(t*r.uniform(.5,1.3)+i)*30;y=(r.uniform(0,1920)-t*rise*r.uniform(.5,1.8))%1920;rad=r.choice((3,4,5,7))
        over(frame,dot(rad,color),x,y,alpha=alpha*(.4+.6*abs(math.sin(t*r.uniform(.7,2)+i))))
@lru_cache(None)
def star():
    s=101;y,x=np.mgrid[0:s,0:s]-50.0;a=np.clip(1-(np.abs(x)**.5+np.abs(y)**.5)/6.6,0,1)*2.2+np.exp(-(x*x+y*y)/40)
    a=np.clip(a,0,1)*255;out=np.zeros((s,s,4),np.float32);out[...,3]=a;out[...,:3]=np.array((255,246,200))*(a/255)[...,None];return out.astype(np.float32)
def sparkle(frame,x,y,size,k=1.0):
    if k>0:over(frame,star(),x,y,size/50*k,0,cl(k*1.5))
def bolt(frame,x,y,k,seed=1,x0=None):
    """a lightning strike from the top of the picture down to (x,y); k runs 0..1 over its life"""
    if k<=0 or k>=1:return
    r=random.Random(seed+int(k*9));x0=x+r.uniform(-260,260) if x0 is None else x0
    def jag(a,b,d,n):
        if n==0:return [a,b]
        m=((a[0]+b[0])/2+r.uniform(-d,d),(a[1]+b[1])/2+r.uniform(-d,d)*.3)
        return jag(a,m,d*.55,n-1)[:-1]+jag(m,b,d*.55,n-1)
    main=jag((x0,-40),(x,y),170,6);H,W=frame.shape[:2];q=4
    glow=np.zeros((H//q,W//q),np.uint8);core_=np.zeros((H,W),np.uint8)
    lines=[(main,17)]
    for i in(14,29,44):
        a=main[i];lines.append((jag(a,(a[0]+r.uniform(-260,260),a[1]+r.uniform(120,330)),90,4),7))
    for pts,w in lines:
        cv2.polylines(glow,[(np.array(pts)/q).astype(np.int32)],False,255,max(2,w*2//q),cv2.LINE_AA)
        cv2.polylines(core_,[np.array(pts).astype(np.int32)],False,255,w,cv2.LINE_AA)
    g=cv2.resize(cv2.GaussianBlur(glow,(0,0),9),(W,H)).astype(np.float32)/255;fade=1 if k<.6 else (1-k)/.4
    add=g[...,None]*np.array((150,185,255),np.float32)*2.2*fade
    out=frame.astype(np.float32)+add;c=(core_.astype(np.float32)/255*fade)[...,None]
    frame[:]=np.clip(out*(1-c)+np.array((255,255,255),np.float32)*c,0,255).astype(np.uint8)
def smoke(frame,x,y,t,k=1.0,n=14,seed=5):
    if k<=0:return
    r=random.Random(seed);lay=np.zeros((frame.shape[0]//4,frame.shape[1]//4),np.uint8)
    for i in range(n):
        ph=(r.random()+t*r.uniform(.35,.6))%1;px=x+math.sin(t*2+i)*30*ph+r.uniform(-60,60);py=y-ph*320
        cv2.circle(lay,(int(px/4),int(py/4)),int((14+ph*34)/4)+1,int(190*(1-ph)),-1,cv2.LINE_AA)
    a=(cv2.resize(cv2.GaussianBlur(lay,(0,0),3),(frame.shape[1],frame.shape[0])).astype(np.float32)/255*k*.8)[...,None]
    frame[:]=(frame*(1-a)+np.array((70,66,74),np.float32)*a).astype(np.uint8)
# ---- pocket watch (13 minutes) ----
@lru_cache(None)
def watch_face(r):
    q=3;R=r*q;s=int(R*2.9);c=s//2
    im=Image.new('RGBA',(s,s),(0,0,0,0));d=ImageDraw.Draw(im)
    el=lambda rad,fill,dy=0:d.ellipse((c-rad,c-rad+dy,c+rad,c+rad+dy),fill=fill)
    d.ellipse((c-R*.2,c-R*1.36,c+R*.2,c-R*.96),outline=(214,160,50,255),width=int(R*.08))
    d.rounded_rectangle((c-R*.14,c-R*1.14,c+R*.14,c-R*.94),R*.05,fill=(240,188,66,255))
    el(R*1.05,(24,10,30,255));el(R,(226,170,56,255));el(R*.94,(255,213,100,255));el(R*.87,(150,100,30,255));el(R*.83,(250,240,220,255))
    for i in range(60):
        a=i/60*2*math.pi;big=i%5==0;r0=R*(.64 if big else .73);r1=R*.78
        d.line((c+math.sin(a)*r0,c-math.cos(a)*r0,c+math.sin(a)*r1,c-math.cos(a)*r1),fill=(30,16,34,255),width=int(R*(.045 if big else .016)))
    return arr(shadowed(im,(12,24),18,.6))
def watch(frame,mins,x,y,r,k,target=21*60+20,label=True,pulse=0.0):
    """mins since midnight; the red wedge shows the time left until target"""
    if k<=0:return
    q=3;R=r*q;face=watch_face(r);s=face.shape[0];c=s//2
    lay=Image.new('RGBA',(s,s),(0,0,0,0));d=ImageDraw.Draw(lay)
    left=target-mins
    if 0<left<=59.99:
        a0=(mins%60)*6-90;d.pieslice((c-R*.62,c-R*.62,c+R*.62,c+R*.62),a0,a0+left*6,fill=(235,62,45,150))
    def hand(a,ln,w,col):
        d.line((c-math.sin(a)*R*.14,c+math.cos(a)*R*.14,c+math.sin(a)*ln,c-math.cos(a)*ln),fill=col,width=int(w))
    hand((mins/720)*2*math.pi,R*.45,R*.09,(30,16,34,255));hand((mins%60)/60*2*math.pi,R*.72,R*.06,(30,16,34,255))
    hand((mins*60%60)/60*2*math.pi,R*.76,R*.022,(200,40,34,255))
    d.ellipse((c-R*.08,c-R*.08,c+R*.08,c+R*.08),fill=(226,170,56,255),outline=(30,16,34,255),width=int(R*.02))
    a=face.copy();h=arr(lay);al=h[...,3:]/255;a=h+a*(1-al)
    sc=k*(1+pulse)/q;small=cv2.resize(a,(int(s/q),int(s/q)),interpolation=cv2.INTER_AREA)
    over(frame,small,x,y,k*(1+pulse),0,cl(k*1.4))
    if label:
        m=int(mins+1e-6);stamp_sprite_=timetag(f'{m//60:02d}:{m%60:02d}',int(r*.62),0<left<=13.01)
        over(frame,stamp_sprite_,x,y+r*1.33,k*(1+pulse),0,cl(k*1.4))
@lru_cache(64)
def timetag(text,size,hot):
    f=F(size);w=int(f.getlength('00:00'))+44;h=int(size*1.38)
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,20,20+w,20+h),radius=16,fill=(24,10,30,235),outline=((235,62,45) if hot else (226,170,56))+(255,),width=5)
    d.text((20+w/2,20+h/2+2),text,font=f,anchor='mm',fill=((255,120,100) if hot else (255,240,210))+(255,))
    return arr(shadowed(im,(5,9),7,.5))
def vignette_red(frame,k):
    if k<=0:return
    a=(_edge()*k)[...,None];frame[:]=(frame*(1-a)+np.array((190,20,10),np.float32)*a).astype(np.uint8)
@lru_cache(None)
def _edge():
    y,x=np.mgrid[0:1920,0:1080].astype(np.float32);d=np.hypot((x-540)/760,(y-960)/1260);return np.clip((d-.55)/.45,0,1)*.85
_FOG=None
def fogbank(frame,t,alpha=.6,y0=900,y1=1920,color=(196,204,222)):
    """slow drifting mist, drawn from one blurred noise tile"""
    global _FOG
    if _FOG is None:
        import cv2
        r=np.random.RandomState(7).rand(44,9).astype(np.float32)
        a=cv2.resize(np.tile(r,(1,2)),(2160,1920),interpolation=cv2.INTER_CUBIC)
        _FOG=np.clip((cv2.GaussianBlur(a,(0,0),18)-.28)*1.7,0,1)
    h,w=frame.shape[:2]
    yy=np.arange(h,dtype=np.float32)
    band=np.clip((yy-y0)/260,0,1)*np.clip((y1-yy)/360,0,1)
    a=np.zeros((h,w),np.float32)
    for sp,off,gain in((60,0,1.0),(-35,500,.7)):
        x=int(t*sp+off)%1080
        a=a+_FOG[:h,x:x+w]*gain
    a=np.clip(a*band[:,None]*alpha,0,.92)[:,:,None]
    frame[...,:3]=(frame[...,:3]*(1-a)+np.array(color,np.float32)*a).astype(np.uint8)
def glow(frame,x,y,r,color,k):
    """soft additive light bloom"""
    if k<=0:return
    h,w=frame.shape[:2]
    yy,xx=np.ogrid[0:h:8,0:w:8]
    g=np.exp(-((xx-x)**2+(yy-y)**2)/(r*r)).astype(np.float32)*k
    import cv2
    g=cv2.resize(g,(w,h))[:,:,None]
    frame[...,:3]=np.clip(frame[...,:3]+g*np.array(color,np.float32),0,255).astype(np.uint8)
def vhs(frame,t):
    """rewind look: scan lines and two tearing bands"""
    frame[::6]=(frame[::6]*.62).astype(np.uint8)
    for i in range(2):
        y=int((t*(-900)+i*930)%1860);h=44
        frame[y:y+h]=np.clip(np.roll(frame[y:y+h],34 if i else -46,axis=1).astype(np.int16)+38,0,255).astype(np.uint8)
@lru_cache(None)
def tag_sprite(text,size,color):
    f=F(size);w=int(f.getlength(text))+66;h=int(size*1.5)
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,20,20+w,20+h),radius=h//2,fill=(20,12,28,232),outline=color+(255,),width=5)
    d.text((20+w/2,20+h/2+2),text,font=f,anchor='mm',fill=(255,240,210,255))
    return arr(shadowed(im,(5,9),8,.5))
def tag(frame,text,y,k,size=58,color=(255,196,61),cx=540):
    if k<=0:return
    q=cl(k);spr=tag_sprite(text,size,color);fit=min(1,1000/spr.shape[1])
    over(frame,spr,cx,y-(1-back(q))*70,fit,0,cl(q*3))
@lru_cache(None)
def bars_sprite():
    W,H=1080,1920;im=np.zeros((H,W,4),np.uint8)
    xx=np.arange(W,dtype=np.float32)
    for i in range(7):
        cx=78+i*154;u=(xx-cx)/34;m=np.abs(u)<1
        sh=np.sqrt(np.clip(1-u*u,0,1));light=14+92*sh**3+70*np.exp(-((u+.45)/.14)**2)
        col=np.stack([light*.92,light*.95,light*1.12],1)
        im[:,m,:3]=col[m].astype(np.uint8)[None];im[:,m,3]=255
    for y in(150,1010,1760):
        yy=np.arange(-30,31);sh=np.sqrt(np.clip(1-(yy/31.)**2,0,1))
        for j,v in enumerate(sh):
            im[y+j,:,:3]=(np.array([13,14,18])+np.array([80,82,95])*v**3).astype(np.uint8);im[y+j,:,3]=255
    return im
def bars(frame,k):
    """a cell door slamming: k 0 = away above, 1 = shut"""
    if k<=0:return
    spr=bars_sprite();off=int((1-min(1,k))*1920)
    a=spr[off:,:,3:4].astype(np.uint16);h=1920-off
    if h<=0:return
    reg=frame[:h,:,:3]
    frame[:h,:,:3]=np.where(a>0,spr[off:,:,:3],(reg*(1-.35*min(1,k))).astype(np.uint8))
@lru_cache(4)
def _porthole(cx,cy,r):
    y,x=np.mgrid[0:1920,0:1080].astype(np.float32);d=np.hypot(x-cx,y-cy)
    dark=np.clip((d-r)/6+.5,0,1);ring=np.clip(1-np.abs(d-r-16)/18,0,1);edge=np.clip(1-(r-d)/130,0,1)*(1-dark)
    return dark[...,None],ring,edge[...,None]
def porthole(frame,k,cx=540,cy=960,r=520):
    """the view through a telescope: black outside a brass-rimmed circle; k closes it in from wide open"""
    if k<=0:return
    rr=int(r+(1-min(1,k))*900)//4*4
    dark,ring,edge=_porthole(cx,cy,rr)
    f=frame.astype(np.float32)*(1-edge*.6)
    f=f*(1-dark)+np.array((8,5,14),np.float32)*dark
    sh=ring[...,None];y=np.linspace(1.25,.55,1920,dtype=np.float32)[:,None,None]
    f=f*(1-sh)+np.array((214,164,62),np.float32)*y*sh
    frame[:]=np.clip(f,0,255).astype(np.uint8)
@lru_cache(None)
def bubble_sprite(text,size,side):
    f=F(size);w=int(f.getlength(text))+80;h=int(size*1.7)
    im=Image.new('RGBA',(w+60,h+100),(0,0,0,0));d=ImageDraw.Draw(im)
    tx=30+(w*.25 if side<0 else w*.75)
    d.polygon([(tx-26,30+h-12),(tx+26,30+h-12),(tx+side*36,30+h+44)],fill=(255,250,236,255),outline=INK+(255,))
    d.rounded_rectangle((30,30,30+w,30+h),radius=h//2,fill=(255,250,236,255),outline=INK+(255,),width=7)
    d.rectangle((tx-20,30+h-18,tx+20,30+h-7),fill=(255,250,236,255))
    d.text((30+w/2,30+h/2+2),text,font=f,anchor='mm',fill=INK+(255,))
    return arr(shadowed(im,(6,10),9,.45))
def bubble(frame,text,x,y,k,size=64,side=-1):
    if k<=0:return
    over(frame,bubble_sprite(text,size,side),x,y,back(k),0,cl(k*3))
def plume(frame,x,y,t,k=1.0,h=460,color=(205,200,222),size=1.0,seed=0):
    """a thick rising column of smoke from (x,y)"""
    if k<=0:return
    H,W=frame.shape[:2];lay=np.zeros((H//4,W//4),np.float32)
    for i in range(13):
        ph=(i/13+t*.3+seed*.37)%1
        px=x+math.sin(ph*7+i+seed)*44*ph+ph*70;py=y-ph*h;rad=(18+ph*68)*size
        m=np.zeros_like(lay);cv2.circle(m,(int(px/4),int(py/4)),int(rad/4)+1,float((1-ph)*min(1,ph*7)*.8),-1,cv2.LINE_AA)
        lay=1-(1-lay)*(1-m)
    a=(cv2.resize(cv2.GaussianBlur(lay,(0,0),3.2),(W,H))*min(1,k))[...,None]
    frame[:]=(frame*(1-a)+np.array(color,np.float32)*a).astype(np.uint8)
def ring(frame,x,y,r,color,k,w=12):
    """a fading sound-wave circle"""
    if k<=0:return
    lay=frame.copy();cv2.circle(lay,(int(x),int(y)),int(r),color,max(2,int(w*(.4+k*.6))),cv2.LINE_AA)
    cv2.addWeighted(lay,min(1,k),frame,1-min(1,k),0,frame)
def apply(frame,ov,t):
    for o in ov:
        kind,a=o[0],o[1:]
        globals()[kind](frame,*a)
def fireworks(frame,t,bursts,seed=2):
    """bursts: [(start time, x, y, radius, colour)] - additive sparks that open, fall and fade"""
    H,W=frame.shape[:2];lay=np.zeros((H//2,W//2,3),np.uint8);any_=False
    for j,(a,x,y,R,col) in enumerate(bursts):
        v=t-a
        if v<0 or v>1.7:continue
        any_=True;r=random.Random(seed*31+j)
        fade=max(0,1-v/1.7)**1.2
        for i in range(90):
            an=r.uniform(0,6.283);sp=r.uniform(.35,1.0)
            def pos(tt):
                k=1-math.exp(-tt*3.4);return (x+math.cos(an)*R*sp*k,y+math.sin(an)*R*sp*k+110*tt*tt)
            p0,p1=pos(max(0,v-.09)),pos(v)
            c=tuple(int(min(255,cc*fade*(1.15 if i%5 else 1.6))) for cc in col)
            cv2.line(lay,(int(p0[0]/2),int(p0[1]/2)),(int(p1[0]/2),int(p1[1]/2)),c,3,cv2.LINE_AA)
    if not any_:return
    glow_=cv2.GaussianBlur(lay,(0,0),9)
    add=cv2.resize(lay,(W,H)).astype(np.float32)*1.1+cv2.resize(glow_,(W,H)).astype(np.float32)*2.4
    frame[:]=np.clip(frame+add,0,255).astype(np.uint8)
def embers(frame,t,n=130,k=1.0,seed=9,speed=420,color=(255,150,60)):
    """hot ash drifting down"""
    if k<=0:return
    r=random.Random(seed)
    for i in range(int(n)):
        x=r.uniform(-60,1140)+math.sin(t*r.uniform(1,3)+i)*26;y=(r.uniform(0,2000)+t*speed*r.uniform(.6,1.4))%2000-40;rad=r.choice((3,3,4,6))
        over(frame,dot(rad,color),x,y,alpha=k*(.55+.45*abs(math.sin(t*r.uniform(3,9)+i))))
@lru_cache(None)
def paperbit(w,h,color):
    out=np.zeros((h,w,4),np.float32);out[...,:3]=color;out[...,3]=255;return out
def confetti(frame,t,n=120,k=1.0,seed=4):
    if k<=0:return
    r=random.Random(seed);cols=((255,196,61),(255,90,90),(120,220,255),(150,255,180),(230,150,255),(255,255,255))
    for i in range(int(n)):
        x=r.uniform(0,1080)+math.sin(t*r.uniform(.8,2.2)+i)*60;y=(r.uniform(0,2100)+t*r.uniform(160,420))%2100-90
        over(frame,paperbit(14,26,cols[i%6]),x,y,.6+.7*abs(math.sin(t*r.uniform(2,6)+i)),t*r.uniform(-4,4)+i,k)
def snow(frame,t,n=150,k=1.0,seed=12):
    if k<=0:return
    r=random.Random(seed)
    for i in range(n):
        x=(r.uniform(0,1080)+math.sin(t*r.uniform(.6,1.6)+i)*40+t*30)%1100;y=(r.uniform(0,1960)+t*r.uniform(110,300))%1960-20
        over(frame,dot(r.choice((3,4,4,6)),(240,246,255)),x,y,alpha=k*.85)
def punct(frame,t,start,n=80,seed=6,color=(255,217,61)):
    """a shower of commas, dots and marks from above"""
    v=t-start
    if v<0:return
    r=random.Random(seed);marks=',.!?;:,.,'
    for i in range(n):
        d=r.uniform(0,1.6);x=r.uniform(60,1020);sp=r.uniform(600,1000);ch=marks[i%len(marks)];rot=r.uniform(-1,1);sz=r.choice((120,150,190))
        a=v-d
        if a<0:continue
        y=-80+a*sp
        if y<2000:over(frame,letter(ch,sz,color),x+math.sin(a*5+i)*24,y,1,rot+a*2*(1 if i%2 else -1))
