import numpy as np,subprocess,json,math
from scipy.signal import fftconvolve,butter,sosfilt
CUT=[0,2.30,4.10,9.30,12.85,15.13,19.08,20.42,23.0,26.33,28.62,33.65,35.70,37.15,39.06,41.12,45.95,50.18,53.82,56.87,60.0]
SR=48000;END=60.;ST=[(0,)];N=int((END+1)*SR);r=np.random.default_rng(3);M=np.zeros((2,N));F=np.zeros((2,N));VO=np.zeros(N);WET=np.zeros((2,N))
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
# 0 the button
room(0,2.4,.05);klax(0,2.3,.07);drone(0,2.4,29,.16);riser(.0,.8,.25,300,4000);breath(.15,.7,.12)
hit(.02,.35,44)
click(.80,.9,1500);metal(.81,.28,420,.5);hit(.82,.85,46);riser(1.2,1.1,.3)
for u in(1.5,1.9):pluck(u,hz(41),.05)
# 1 it exploded
loop(2.30,.8,flt(nz(.8),100,700),.035,.1,.05);bird(2.4,.0);blast(3.08,1.15);debris(3.3,1.0,26,.22);fire(3.1,1.1,.3);put(F,3.08,flt(nz(.4),1200,9000)*np.exp(-T(.4)*12),.5)
# 2..5 the shift
room(4.10,15.0,.055);drone(4.10,5.3,33,.10);chord(4.2,5.0,[45,52,57],.035,1.);drone(9.30,5.9,31,.10);chord(9.3,5.6,[43,50,58],.035,1.);drone(15.13,4.1,29,.11);chord(15.1,4.0,[41,48,56],.035,.8)
for k,u in enumerate(np.arange(4.25,8.3,.593)):step(u,.20,80,900,.35-.1*k)
pulse(4.3,19.0,33,.62,.55)
for u in np.arange(4.6,19,.37):
    if r.random()<.5:click(u,.05,r.uniform(1800,4200))
for u in(9.3,12.85,15.13):cut(u,.16)
for u in(15.9,16.35,17.5):click(u,.18,2100)
# 6,7 power collapses / unstable
hit(19.08,.6,48);x=T(.95);put(F,19.24,np.sin(2*np.pi*np.cumsum(900*np.exp(-x*2.1)+90)/SR)*env(.95,.02,.2),.16,0,.4);room(19.08,1.3,.05);hit(20.30,.45,40);cut(20.42,.2);room(20.42,2.6,.07);drone(20.42,2.6,30,.15);klax(21.7,1.3,.06);pulse(20.5,23.0,30,.33,.9)
for u in np.arange(20.5,22.9,.17):click(u,.10,r.uniform(1500,3600))
geiger(19.1,3.9,6,24,.10)
# 8 the order, 9 the emergency stop
hit(23.0,.5,46);klax(23.0,3.3,.06);drone(23.0,5.6,28,.16);pulse(23.05,26.3,28,.36,.9);tick(23.3,.2);tick(23.9,.2);whoosh(24.2,.5,.15);riser(25.0,2.25,.30);klax(26.33,2.3,.09,560);whoosh(26.9,.35,.2);click(27.25,1.0,1500);metal(27.26,.30,420,.5);hit(27.27,.9,44);boom(27.27,.55,44,1.4);breath(27.6,.5,.14)
for u in np.arange(27.7,28.6,.15):beep(u,.06,1900,.06,.3)
# 10 rods
boom(28.62,.5,36,2.);drone(28.62,5.1,26,.20);loop(28.62,5.0,flt(nz(5.0),60,260),.16,.5,.2,0,.4);x=T(3.);put(F,28.8,flt(np.sin(2*np.pi*(70+8*np.sin(2*np.pi*9*x))*x)+.5*nz(3.),60,800)*env(3.,.3,.3),.10,0,.5)
for u in np.arange(28.9,33.6,.42):drip(u,.05,r.uniform(500,1200))
for u in(29.2,30.0,30.8,31.5,32.1,32.6,33.0,33.3):metal(u,.10,180,.9,r.uniform(-.4,.4))
geiger(28.7,4.9,8,70,.16);riser(31.0,2.6,.42,200,6000);chord(28.7,4.8,[38,44,50],.04,1.2)
# 11 hall, 12 the shield
loop(33.65,1.0,flt(nz(1.0),30,160),.5,.05,.05);
for u in np.arange(33.7,34.7,.035):metal(u,.10+.12*(u-33.7),r.uniform(260,520),.18,r.uniform(-.7,.7))
splash(33.9,.25,1.2,900);splash(34.2,.25,1.2,700,.4);blast(34.58,1.1);debris(34.7,1.2,30,.25);boom(35.66,.9,34,2.4);fire(35.7,1.5,.34);debris(35.8,1.3,30,.24);whoosh(35.75,1.2,.35,90,900);drone(33.65,3.6,25,.2)
# 13,14 fire crews
hit(37.15,.6,45);fire(37.15,4.0,.26);siren(37.15,1.95,.045,430,610,.55,-.4);diesel(37.15,1.95,.10,.3);drone(37.15,4.1,33,.11);chord(37.15,4.1,[45,48,52,57],.045,.6)
for u in np.arange(37.2,39.0,.185):step(u,.22,70,1100,r.uniform(-.3,.3));splash(u+.02,.05,.3,1200)
cut(39.06,.2);loop(39.06,2.1,flt(nz(2.1),700,6000),.16,.12,.15,.3,.3);breath(39.3,.7,.15);breath(40.3,.7,.15);geiger(39.1,2.0,40,60,.10)
# 15 the commission
loop(41.12,4.85,flt(nz(4.85),120,700),.045,.4,.3);drone(41.12,4.9,29,.10);chord(41.2,4.9,[41,48,53,56],.05,1.1);rotor(43.9,2.05,.05,.5);pluck(41.2,hz(65),.07);pluck(43.7,hz(63),.07)
# 16 helicopter
rotor(45.95,4.25,.34,-.1);drone(45.95,4.3,31,.10);chord(46.0,4.3,[43,50,55,58],.045,.8);whoosh(47.5,1.2,.25,150,1500);boom(48.75,.5,46,1.4);splash(48.72,.22,1.6,250);fire(45.95,4.2,.10)
# 17,18 Pripyat
cut(50.18,.18);diesel(50.18,6.7,.11,-.35);crowd(50.2,6.6,.035);chord(50.2,6.8,[45,52,57,60],.055,1.2);drone(50.2,6.7,33,.07)
for u in(50.9,51.9,53.1,54.5,55.6):bird(u,.030)
for u in np.arange(50.3,53.8,.36):step(u,.10,90,900,r.uniform(-.5,.5))
x=T(.7);put(F,52.6,flt(nz(.7),1800,8000)*np.exp(-x*5),.10,-.4,.3)
for u,n in((50.3,69),(51.5,67),(52.7,64),(53.9,65),(55.1,64),(56.2,60)):pluck(u,hz(n),.085)
# 19 empty
loop(56.87,3.2,flt(nz(3.2),150,800)*(1+.5*np.sin(2*np.pi*.4*T(3.2))),.11,.4,.5,0,.5);drone(56.87,3.1,28,.13);chord(56.9,3.1,[40,47,52,55],.055,.7);bell(57.0,.06,hz(64),3.)
for u in(57.5,58.5,59.3):x=T(.7);put(F,u,np.sin(2*np.pi*np.cumsum(640+150*np.sin(2*np.pi*1.6*x)+40*np.sin(2*np.pi*23*x))/SR)*env(.7,.15,.3),.018,-.3,.9)

# --- extra weight for the drama
for u in(.05,.52,1.10,1.62):heart(u,.45)
sub(.82,70,30,1.2,.55);suck(2.62,.46,.55);sub(3.08,75,24,2.0,1.2);tinnitus(3.35,.9,.025)
for u in(19.08,20.42):sub(u,66,30,1.4,.55)
for u in np.arange(23.0,26.4,.62):heart(u,.38)
suck(26.95,.32,.4);sub(27.27,80,26,1.5,1.0);tinnitus(27.32,1.25,.035)
for u in(27.55,28.05):heart(u,.5)
sub(28.62,60,24,2.4,.8);groan(29.3,2.0,.22,58);groan(31.4,2.6,.30,70)
suck(33.95,.42,.7);sub(34.58,90,22,2.4,1.35);groan(34.7,1.2,.3,90);sub(35.70,70,24,1.6,.9)
sub(37.15,64,30,1.3,.6);sub(39.06,58,28,1.4,.5);sub(45.95,58,28,1.5,.5);sub(48.75,62,28,1.4,.6);sub(56.87,52,26,2.4,.7)

y=np.fromfile('vo.raw',np.float32).astype(float);y=flt(y,75);y=y/np.sqrt(np.mean(y[np.abs(y)>.02]**2))*.15;y=np.tanh(y*1.5)/1.5;j=int(.12*SR);VO[j:j+len(y)]+=y[:N-j]
ir=np.stack([flt(nz(2.4),200,6000)*np.exp(-T(2.4)*2.7) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));rv=np.stack([fftconvolve(WET[c],ir[c])[:N] for c in(0,1)])
vr=np.stack([fftconvolve(VO,ir[c])[:N] for c in(0,1)])*.03
import score
MG=.80
mu=score.score(END+1)[:,:N];hp=np.stack([flt(mu[c],lo=32) for c in(0,1)]);hall=np.stack([fftconvolve(hp[c],ir[c])[:N] for c in(0,1)]);mu=hp+hall*.050
t_=np.arange(N)/SR
def hole(a,b,lv,at=.02,re=.05):return 1-(1-lv)*np.clip((t_-a)/at,0,1)*np.clip((b-t_)/re,0,1)*((t_>=a)&(t_<=b))
cutm=hole(34.36,34.58,.0,.03,.004)*hole(27.62,28.60,.35,.25,.01)     # the music stops dead before the blast
w=int(.05*SR);e=np.convolve(np.abs(VO),np.ones(w)/w,'same');e=np.clip(e*16,0,1);rel=int(.16*SR);e=np.convolve(e,np.ones(rel)/rel,'same')
dm=1-.50*e;df=1-.48*e
MUS=mu*dm*cutm*MG;FX=(M*.5+F*.62+rv*.55)*.52*df*hole(34.37,34.56,.12,.03,.004)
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
