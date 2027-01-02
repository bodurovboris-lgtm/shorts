import numpy as np,subprocess,json,math
from scipy.signal import fftconvolve,butter,sosfilt
CUT=[0,2.7,5.6,7.85,9.15,11.9,15.5,18.9,22.0,25.0,26.6,28.9,30.7,32.6,34.4,36.6,38.5,41.7,44.9,48.1,53.1,56.2,63.0]
SR=48000;END=63.;ST=[(0,)];N=int((END+1)*SR);r=np.random.default_rng(3);M=np.zeros((2,N));F=np.zeros((2,N));VO=np.zeros(N);WET=np.zeros((2,N))
def flt(x,lo=None,hi=None,o=2):
    if lo and hi:s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo:s=butter(o,lo,'high',fs=SR,output='sos')
    else:s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
def put(B,t,x,g=1.,pan=0.,wet=0.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];L=np.cos((pan+1)*np.pi/4)*1.414;R_=np.sin((pan+1)*np.pi/4)*1.414
    for c,k in((0,L),(1,R_)):
        B[c,i:i+len(x)]+=x*g*k
        if wet:WET[c,i:i+len(x)]+=x*g*k*wet
def T(d):return np.arange(int(d*SR))/SR
def nz(d):return r.standard_normal(int(d*SR))
def env(d,a,rel):t=T(d);return np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(d-t)/rel))
def boom(t,g=1.,f=42,d=2.6):
    x=T(d);put(F,t,np.sin(2*np.pi*(f*x+38/9*(1-np.exp(-x*9))))*np.exp(-x*2.1),1.0*g,wet=.25);put(F,t,flt(nz(d),hi=170)*np.exp(-x*2.6)*3.2,g,wet=.4);put(F,t,flt(nz(.35),300,3000)*np.exp(-T(.35)*18),.5*g,wet=.4)
def hit(t,g=.6,f=58):x=T(1.2);put(M,t,np.sin(2*np.pi*(f*x+30/14*(1-np.exp(-x*14))))*np.exp(-x*4.5)+.4*flt(nz(1.2),hi=400)*np.exp(-x*12),g,wet=.35)
def riser(t,d,g=.35,lo=300,hi=5000):
    n=nz(d);x=T(d)/d;a=flt(n,lo,lo*3)*(1-x)+flt(n,hi/3,hi)*x;put(F,t,a*x**2.5,g,wet=.3)
def loop(t,d,x,g,a=.3,rel=.4,pan=0,wet=0):put(F,t,x*env(d,min(a,d/2),min(rel,d/2)),g,pan,wet)
def crackle(t,d,g=.3,rate=26):
    x=np.zeros(int(d*SR))
    for _ in range(int(rate*d)):
        i=r.integers(0,len(x)-900);m=r.integers(60,700);x[i:i+m]+=r.standard_normal(m)*np.exp(-np.arange(m)/(m*.18))*r.uniform(.1,1)**2.5
    loop(t,d,flt(x,900,9000)*1.3+flt(nz(d),80,420)*.35,g)
def note(t,f,d,g=.1,a=.6,rel=1.2,br=.35,pan=0):
    x=T(d);s=sum(np.sin(2*np.pi*f*h*x*(1+.0012*k)+r.uniform(0,6))*br**(h-1)/h for h in range(1,7) for k in(-1,0,1))/3;s*=1+.06*np.sin(2*np.pi*5.1*x);put(M,t,s*env(d,a,rel),g,pan,.5)
def pluck(t,f,g=.2,pan=0,d=3.):
    x=T(d);put(M,t,(np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2.003*f*x)*np.exp(-x*2)+.12*np.sin(2*np.pi*4.01*f*x)*np.exp(-x*6))*np.exp(-x*1.7)*np.minimum(1,x/.004),g,pan,.7)
S=lambda i,u=0:ST[i][0]+u
hz=lambda n:440*2**((n-69)/12)
def chord(t,d,ns,g=.05,a=.8):
    for k,n in enumerate(ns):note(t,hz(n),d,g,a,1.3,.36,(-.6,.5,-.2,.3)[k%4])
def bird(t,g=.05,f0=2600):
    for j in range(r.integers(2,5)):
        d=.09;x=T(d);put(F,t+j*.13,np.sin(2*np.pi*(f0*x+r.uniform(-9000,9000)*x*x))*np.sin(np.pi*x/d)**2,g,r.uniform(-.8,.8),.6)
# helpers for this film
def bass(t,n,g=.22,d=.5):x=T(d);put(M,t,(np.sin(2*np.pi*hz(n)*x)+.35*np.sin(4*np.pi*hz(n)*x))*np.exp(-x*4.5)*np.minimum(1,x/.006),g)
def tick(t,g=.12,f=2100):x=T(.05);put(M,t,(np.sin(2*np.pi*f*x)+.5*flt(nz(.05),3000,9000))*np.exp(-x*95),g,r.uniform(-.3,.3),.25)
def siren(t,d,g,f0=430,f1=610,p=.7,pan=0):
    x=T(d);f=np.where((x/p)%2<1,f0,f1);s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5;put(F,t,flt(s,300,2400)*env(d,.02,.12),g,pan,.45)
def beep(t,g=.12,f=1250,d=.09,pan=0):x=T(d);put(F,t,(np.sin(2*np.pi*f*x)+.25*np.sin(4*np.pi*f*x))*env(d,.004,.02),g,pan,.3)
def geiger(t,d,rate0,rate1,g=.25):
    u=0
    while u<d:
        put(F,t+u,flt(nz(.006),1500,9000)*np.exp(-T(.006)*600),g*r.uniform(.5,1.),r.uniform(-.3,.3),.05);u+=r.exponential(1/(rate0+(rate1-rate0)*u/d))
def step(t,g=.3,lo=60,hi=500,pan=0):put(F,t,flt(nz(.16),lo,hi)*np.exp(-T(.16)*26)*2,g,pan,.15);put(F,t,flt(nz(.05),1200,5000)*np.exp(-T(.05)*70),g*.25,pan,.1)
def splash(t,g,d=1.0,lo=350,pan=0):x=T(d);put(F,t,flt(nz(d),lo,6500)*(np.exp(-x*5)*.8+np.exp(-x*22)),g,pan,.4)
def drip(t,g=.12,f=900):x=T(.16);put(F,t,np.sin(2*np.pi*(f*x+2600*x*x))*np.exp(-x*32),g,r.uniform(-.7,.7),.9)
def fire(t,d,g=.2):loop(t,d,flt(nz(d),40,300)*2*(.8+.2*np.sin(T(d)*5))+flt(nz(d),400,2500)*.25,g,.15,.25);crackle(t,d,g*.9,22)
def metal(t,g=.4,f=310,d=1.2,pan=0):x=T(d);put(F,t,sum(np.sin(2*np.pi*f*q*x+q)*np.exp(-x*(4+2.2*k))/(k+1) for k,q in enumerate((1,1.52,2.31,3.17,4.4,5.9)))*np.minimum(1,x/.002),g,pan,.45)
def breath(t,d,g=.16,pan=0):x=T(d)/d;put(F,t,flt(nz(d),500,1900)*np.sin(np.pi*x)**1.5,g,pan,.35)
def bell(t,g,f=220,d=4.5):x=T(d);put(M,t,sum(np.sin(2*np.pi*f*h*x)*a*np.exp(-x*q) for h,a,q in((1,.9,.9),(2.004,.5,1.3),(3.01,.35,1.9),(4.23,.2,2.8),(6.,.12,3.6)))*np.minimum(1,x/.003),g,0,.8)
def blast(t,g=1.):boom(t,1.2*g,38,3.6);boom(t+.05,.7*g,55,2.0);x=T(2.8);put(F,t,flt(nz(2.8),30,900)*np.exp(-x*1.5)*1.6,.9*g,0,.5);put(F,t,flt(nz(.5),700,6000)*np.exp(-T(.5)*11),.8*g,0,.4)
def debris(t,d,n,g=.2):
    for _ in range(n):u=r.uniform(0,1)**.8*d;put(F,t+u,flt(nz(.18),120,r.uniform(700,3500))*np.exp(-T(.18)*28),g*r.uniform(.2,1),r.uniform(-.9,.9),.4)
K=lambda k,u=0:CUT[k]+u
DK=lambda k:CUT[k+1]-CUT[k]
def pulse(t0,t1,n,b=.36,lvl=1.):
    k=0;t=t0
    while t<t1-.05:
        bass(t,n+(12 if k%8==6 else 0),.20*lvl);tick(t+b/2,.07*lvl)
        if k%4==0:hit(t,.30*lvl,52)
        t+=b;k+=1
import math
def hammer(t,g=.5,pan=0,far=False):
    x=T(.5);f=r.uniform(.95,1.05);put(F,t,(flt(nz(.5),60 if far else 120,420 if far else 3800)*np.exp(-x*(30 if not far else 22))*1.6+np.sin(2*np.pi*95*f*x)*np.exp(-x*26)*.9),g,pan,.5)
    if not far:metal(t,g*.30,1450*f,.5,pan)
def engine(t,d,g,rpm0,rpm1,pan=0,wet=.35):
    x=T(d);f=np.interp(x,[0,min(.5,d*.4),d],[rpm0,rpm1,rpm1*1.05])*(1+.02*np.sin(2*np.pi*5.3*x));ph=2*np.pi*np.cumsum(f)/SR;s=np.tanh(2.6*(np.sin(ph)+.6*np.sin(.5*ph+.4)+.35*np.sin(2*ph)))*(.75+.25*np.sin(.5*ph));put(F,t,(flt(s,55,1700)+flt(nz(d),300,2600)*.10)*env(d,.06,.12),g,pan,wet)
def rails(t,d,g,v):
    loop(t,d,flt(nz(d),90,700)*.8,g*.5,.05,.1,0,.3);u=0
    while u<d:
        for q in(0,.055):put(F,t+u+q,flt(nz(.07),200,2600)*np.exp(-T(.07)*55),g,r.uniform(-.3,.3),.35)
        u+=.62*2/v
def glass(t,g=.4,pan=0):
    put(F,t,flt(nz(.05),2500,12000)*np.exp(-T(.05)*70),g*1.6,pan,.5)
    for _ in range(16):
        d=r.uniform(.08,.35);x=T(d);f=r.uniform(2300,7800);put(F,t+r.exponential(.09),np.sin(2*np.pi*f*x)*np.exp(-x*r.uniform(14,40)),g*r.uniform(.05,.22),r.uniform(-.7,.7),.5)
def room(t,d,g=.04):loop(t,d,flt(np.sign(np.sin(2*np.pi*60*T(d))),50,500)*.6+flt(nz(d),60,400)*.5,g,.2,.3)
def tv(t,d,g,rise=False):
    x=T(d);syl=np.repeat(r.uniform(0,1,int(d*7)+2),SR//7)[:len(x)];syl=flt(syl,hi=9);y=flt(np.sign(np.sin(2*np.pi*np.cumsum(150+60*syl)/SR)),350,2600)*np.clip(syl-.25,0,1)+flt(nz(d),900,3000)*.12*np.clip(.6-syl,0,1);put(F,t,y*env(d,.05,.08)*((.35+.9*x/d) if rise else 1),g,.25,.12)
def whoosh(t,d=.5,g=.3,lo=250,hi=3000):put(F,t,flt(nz(d),lo,hi)*np.sin(np.pi*T(d)/d)**2,g,0,.3)

def klax(t,d,g,f=520):   # control room alarm horn
    x=T(d);s=np.sign(np.sin(2*np.pi*f*x))*.5+np.sign(np.sin(2*np.pi*f*1.26*x))*.35;gt=((x*2.1)%1<.55).astype(float);gt=np.convolve(gt,np.ones(600)/600,'same');put(F,t,flt(s,300,2200)*gt*env(d,.03,.1),g,.15,.5)
def drone(t,d,n,g=.10):
    x=T(d);f=hz(n);s=sum(np.sin(2*np.pi*f*q*x+k+.3*np.sin(2*np.pi*.11*(k+1)*x))/(k+1) for k,q in enumerate((1,1.003,1.5,2.002,2.997)));put(M,t,s*env(d,min(1.2,d/3),min(1.,d/3)),g,0,.3)
def rotor(t,d,g,pan=0):
    x=T(d);p=(x*11.5)%1;b=np.exp(-p*9)*np.sin(2*np.pi*62*x)+flt(nz(d),80,900)*np.exp(-p*7)*.9;loop(t,d,b+flt(nz(d),200,1800)*.18,g,.25,.35,pan,.25)
def diesel(t,d,g,pan=0):x=T(d);loop(t,d,flt(np.sign(np.sin(2*np.pi*27*x+.6*np.sin(2*np.pi*4*x))),40,420)*.7+flt(nz(d),60,700)*.35,g,.3,.4,pan,.2)
def crowd(t,d,g):
    x=T(d);s=np.zeros(len(x))
    for k in range(9):f=r.uniform(110,260);e_=flt(np.repeat(r.uniform(0,1,int(d*5)+3),SR//5)[:len(x)],hi=6);s+=flt(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.12*e_))/SR)),300,1700)*np.clip(e_-.4,0,1)
    loop(t,d,s*.5,g,.4,.5,0,.6)
def click(t,g=.3,f=2400):x=T(.06);put(F,t,(flt(nz(.06),900,8000)+.6*np.sin(2*np.pi*f*x))*np.exp(-x*110),g,r.uniform(-.2,.2),.25)
def cut(t,g=.16):whoosh(t-.14,.34,g,250,2600)
# --- the orchestra (score.py) replaces the synth chords, pulses and plucks
def chord(*a,**k):pass
def pluck(*a,**k):pass
def pulse(*a,**k):pass
def sub(t,f0=62,f1=27,d=1.9,g=.9):   # falling sub drop, felt more than heard
    x=T(d);f=f1+(f0-f1)*np.exp(-x*3.2);p=2*np.pi*np.cumsum(f)/SR;put(F,t,(np.sin(p)+.28*np.sin(2*p)+.10*np.sin(3*p))*np.exp(-x*1.5)*np.minimum(1,x/.004),g,0,.1)
def heart(t,g=.5):
    for u,q in((0,1),(.20,.7)):x=T(.32);put(F,t+u,(np.sin(2*np.pi*(46+30*np.exp(-x*30))*x)+.35*flt(nz(.32),hi=220)*2)*np.exp(-x*13),g*q,0,.12)
def tinnitus(t,d,g=.05):x=T(d);put(F,t,(np.sin(2*np.pi*3350*x)+.5*np.sin(2*np.pi*3361*x))*np.minimum(1,x/.03)*np.exp(-x*2.2/d),g,0,.2)
def suck(t,d=.5,g=.5):x=T(d)/d;put(F,t,flt(nz(d),300,7000)*x**4,g,0,.2)   # air pulled in before a blast
def groan(t,d,g=.3,f=70):x=T(d);put(F,t,flt(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.25*np.sin(2*np.pi*.9*x)+.1*np.sin(2*np.pi*3.7*x)))/SR)),60,600)*env(d,.3,.5),g,r.uniform(-.4,.4),.8)
# ---- cues for the Titanic film
def sea_(t,d,g,lo=90,hi=900,sw=.35):x=T(d);loop(t,d,flt(nz(d),lo,hi)*(1+.55*np.sin(2*np.pi*sw*x+1))*(1+.25*np.sin(2*np.pi*.13*x)),g,.4,.5,0,.35)
def wind(t,d,g):x=T(d);n=flt(nz(d),180,700);loop(t,d,n*(.6+.4*np.sin(2*np.pi*.27*x+.6))+flt(nz(d),900,2200)*.12*(.5+.5*np.sin(2*np.pi*.41*x)),g,.4,.5,0,.5)
def shipbell(t,g=.5,f=620):
    x=T(3.2);put(F,t,sum(np.sin(2*np.pi*f*h*x+q)*a*np.exp(-x*k) for q,(h,a,k) in enumerate(((.5,.30,1.0),(1,.9,1.2),(1.19,.5,1.6),(1.56,.35,2.2),(2.0,.5,2.6),(2.66,.3,3.8),(3.76,.2,6.),(5.1,.12,9.))))*np.minimum(1,x/.0015),g,.1,.5);put(F,t,flt(nz(.03),2000,9000)*np.exp(-T(.03)*150),g*.6)
def steam(t,d,g,hz_=2.4):x=T(d);b=np.abs(np.sin(np.pi*hz_*x))**3;loop(t,d,np.sin(2*np.pi*41*x)*b*1.2+flt(nz(d),40,260)*b*1.1+flt(nz(d),40,120)*.5,g,.3,.3,0,.2)
def horn(t,d,g):x=T(d);s=sum(np.sign(np.sin(2*np.pi*f*x+.02*np.sin(2*np.pi*4*x)))/3 for f in(98,123.5,147));put(F,t,flt(s,60,900)*env(d,.12,.5),g,-.2,.9)
def gull(t,g=.05,pan=0):
    for k in range(3):d=.24;x=T(d);put(F,t+k*.33,flt(np.sign(np.sin(2*np.pi*np.cumsum(1250+500*np.sin(np.pi*x/d)-300*x/d)/SR)),900,5200)*np.sin(np.pi*x/d)**1.5,g,pan,.8)
def jingle(t,g=.12,n=5):
    for k in range(n):
        u=t+k*r.uniform(.03,.09);x=T(.5);f=r.uniform(3000,6400);put(F,u,(np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.47*x))*np.exp(-x*r.uniform(9,22)),g*r.uniform(.4,1),r.uniform(-.3,.3),.4)
def ice(t,d,g,n=60):
    for _ in range(n):u=t+r.uniform(0,1)**.8*d;x=T(.22);f=r.uniform(900,4200);put(F,u,(flt(nz(.22),f*.7,f*1.5)*1.6+np.sin(2*np.pi*f*x)*.4)*np.exp(-x*r.uniform(22,50)),g*r.uniform(.2,1),r.uniform(-.8,.8),.45)
def bubbles(t,d,g,rate=60):
    u=0
    while u<d:x=T(.07);f=r.uniform(260,1100);put(F,t+u,np.sin(2*np.pi*(f*x+f*3*x*x))*np.exp(-x*45),g*r.uniform(.2,1),r.uniform(-.7,.7),.4);u+=r.exponential(1/rate)
def rip(t,d,g):
    x=T(d);f=90+60*np.sin(2*np.pi*.7*x)+35*np.sin(2*np.pi*5.3*x);s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))+.7*np.sign(np.sin(2*np.pi*np.cumsum(f*2.41)/SR));am=.55+.45*np.abs(flt(nz(d),hi=14))*6;put(F,t,(flt(s,90,1900)*.8+flt(nz(d),200,2600)*.9)*np.clip(am,0,1.6)*env(d,.03,.5),g,0,.55)
    for _ in range(int(d*5)):metal(t+r.uniform(0,d),g*r.uniform(.15,.5),r.uniform(140,420),.9,r.uniform(-.6,.6))
# 0 key over the water
sea_(0,2.8,.10);wind(0,2.8,.05);jingle(.0,.16,7);jingle(1.0,.09,4);heart(.02,.5);heart(.85,.5);riser(.5,1.,.22);sub(1.45,66,26,1.8,.9);hit(1.45,.6,42);groan(1.7,1.2,.18,58)
# 1-5 harbour
cut(2.7,.15);sea_(2.7,12.8,.045,120,1400,.5);crowd(2.7,3.0,.05);crowd(5.6,9.8,.025);horn(2.75,1.5,.16)
for t_,p_ in((3.5,-.5),(5.0,.6),(7.1,.3),(9.9,-.6),(12.6,.5)):gull(t_,.035,p_)
for u in np.arange(2.8,5.5,.43):step(u,.10,90,900,r.uniform(-.6,.6))
cut(5.6,.13)
for k,u in enumerate(np.arange(7.9,9.15,.32)):step(u,.26,80,900,.1)
cut(7.85,.13);cut(9.15,.13)
for k,u in enumerate(np.arange(9.25,11.9,.405)):step(u,.20,80,900,0);jingle(u+.03,.085,3)
cut(11.9,.13);hit(14.0,.35,44)
# 6-7 dead calm
sea_(15.5,6.5,.035,80,500,.2);wind(15.5,6.5,.03);steam(15.5,3.4,.05);sub(15.5,50,26,2.2,.5);drone(15.5,6.5,24,.14)
for u in(19.4,20.6,21.3):drip(u,.10,800)
groan(19.3,2.3,.10,46);heart(18.95,.28);heart(20.1,.34);heart(21.1,.42)
# 8 racing on
whoosh(21.85,.5,.35,120,2500);steam(22.,3.,.42,3.6);loop(22.,3.,flt(nz(3.),250,5200),.30,.1,.2,0,.3)
for u in np.arange(22.,25.,.5):splash(u,.16,.9,300,r.uniform(-.5,.5))
sub(22.0,64,28,1.3,.6)
# 9 the clock
room(25.,1.6,.03)
for k,u in enumerate((25.25,25.75,26.25)):click(u,.9 if k%2==0 else .6,2300);metal(u,.14,1900,.25)
hit(25.0,.45,44)
# 10 the face
wind(26.6,4.1,.07);breath(27.0,.7,.14);breath(28.05,.35,.20);heart(26.7,.45);heart(27.35,.5);heart(27.95,.6);heart(28.45,.65);riser(27.6,1.25,.25)
# 11 three bells
for u in(29.0,29.32,29.64):shipbell(u,.80);metal(u,.15,1300,.4)
# 12-15 run at the ice
steam(30.7,7.6,.24,3.8);wind(30.7,7.8,.06)
for u in np.arange(30.7,37.0,.48):heart(u,.35)
loop(32.6,1.8,flt(nz(1.8),60,500),.40,.1,.2,0,.3);splash(32.7,.25,1.8,220);groan(32.9,1.5,.35,52);cut(32.6,.2);cut(34.4,.2);splash(34.5,.2,1.6,250);loop(34.4,2.2,flt(nz(2.2),200,3800),.16,.1,.3)
cut(36.6,.2);ice(37.3,1.2,.22,26);groan(36.7,1.7,.30,40);suck(38.02,.46,.6)
# 16 steel against ice
blast(38.50,.75);sub(38.50,86,22,2.6,1.3);rip(38.55,3.15,.34);ice(38.55,3.0,.24,70);loop(38.5,3.2,flt(nz(3.2),40,420),.42,.05,.3,0,.4);bubbles(38.6,3.1,.14,120);sub(40.2,66,24,1.6,.8);groan(39.6,2.2,.4,64)
# 17-18 she is gone
cut(41.7,.15);sea_(41.7,6.4,.07,90,800,.3);groan(42.0,2.6,.30,38);groan(44.4,2.4,.34,44);crowd(41.8,3.0,.035)
for u in(45.35,45.52,45.60,45.74,45.80):click(u,.22,700);put(F,u,flt(nz(.05),1500,8000)*np.exp(-T(.05)*80),.25)
rip(45.3,1.6,.10);sub(45.0,54,24,2.4,.8);splash(46.6,.30,1.8,120);bubbles(46.0,2.0,.08,50);wind(44.9,3.2,.06)
# 19-20 inquiry
cut(48.1,.12);room(48.1,8.1,.025);crowd(48.1,1.3,.020)
for u in np.arange(48.4,56.1,1.):click(u,.16,1700)
step(48.7,.06,200,1500);heart(53.95,.35);sub(54.3,56,26,1.8,.7)
# 21 auction
cut(56.2,.14);room(56.2,6.5,.018);jingle(56.4,.05,4);crowd(59.2,1.4,.018);riser(59.7,.95,.18)
for u in(60.65,60.95,61.70):click(u,.35,3200);put(F,u,flt(nz(.10),2500,9000)*np.exp(-T(.10)*30),.16)
hit(60.65,.6,44);sub(60.65,60,26,1.8,.7);hammer(61.95,.5);sea_(61.9,1.1,.08);jingle(62.45,.10,5)

y=np.fromfile('vo.raw',np.float32).astype(float);y=flt(y,75);y=y/np.sqrt(np.mean(y[np.abs(y)>.02]**2))*.15;y=np.tanh(y*1.5)/1.5;j=int(.12*SR);VO[j:j+len(y)]+=y[:N-j]
ir=np.stack([flt(nz(2.4),200,6000)*np.exp(-T(2.4)*2.7) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));rv=np.stack([fftconvolve(WET[c],ir[c])[:N] for c in(0,1)])
vr=np.stack([fftconvolve(VO,ir[c])[:N] for c in(0,1)])*.03
import score_t as score
MG=.80
mu=score.score(END+1)[:,:N];hp=np.stack([flt(mu[c],lo=32) for c in(0,1)]);hall=np.stack([fftconvolve(hp[c],ir[c])[:N] for c in(0,1)]);mu=hp+hall*.050
t_=np.arange(N)/SR
def hole(a,b,lv,at=.02,re=.05):return 1-(1-lv)*np.clip((t_-a)/at,0,1)*np.clip((b-t_)/re,0,1)*((t_>=a)&(t_<=b))
cutm=hole(28.92,30.70,.10,.04,.004)*hole(38.28,38.52,.0,.03,.004)*hole(53.95,54.28,.15,.1,.01)     # the music stops dead before the blast
w=int(.05*SR);e=np.convolve(np.abs(VO),np.ones(w)/w,'same');e=np.clip(e*16,0,1);rel=int(.16*SR);e=np.convolve(e,np.ones(rel)/rel,'same')
dm=1-.50*e;df=1-.48*e
MUS=mu*dm*cutm*MG;FX=(M*.5+F*.62+rv*.55)*.52*df*hole(38.40,38.50,.25,.02,.004)
out=(MUS+FX+VO*1.3+vr)[:,:int(END*SR)];f=int(.01*SR);out[:,:f]*=np.linspace(0,1,f);f=int(.30*SR);out[:,-f:]*=np.linspace(1,0,f)
v=VO!=0;q=lambda z:round(20*np.log10(np.sqrt((z**2).mean())+1e-9),1)
sp=e[:out.shape[1]]>.6;print('dB under speech: voice',q((VO*1.3)[:len(sp)][sp]),'music',q(MUS[:,:len(sp)][:,sp]),'fx',q(FX[:,:len(sp)][:,sp]),'| gaps: music',q(MUS[:,:len(sp)][:,~sp]),'fx',q(FX[:,:len(sp)][:,~sp]))
# loudness by ONE gain and a limiter (loudnorm would flatten the drama)
out.T.astype(np.float32).tofile('mix.raw');IN='-f f32le -ar 48000 -ac 2 -i mix.raw'
def lufs(f_):
    z=subprocess.run(f'ffmpeg -hide_banner {IN} -af {f_}ebur128=peak=true -f null -',shell=True,capture_output=True,text=True).stderr;z=z[z.rindex('Summary'):];g=lambda k:float(z.split(k)[1].split()[0]);return g('I:'),g('LRA:'),g('Peak:')
gn=-14-lufs('')[0]
for _ in range(4):
    ch=f'volume={gn:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=3:release=70:level=false,aresample=48000,';L_=lufs(ch);gn+=-14-L_[0]
print('final I/LRA/peak',L_);subprocess.run(f'ffmpeg -v error -y {IN} -af {ch[:-1]} -c:a pcm_s16le mix.wav',shell=True,check=True)
