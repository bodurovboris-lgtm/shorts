import numpy as np,subprocess,json,math
from scipy.signal import fftconvolve,butter,sosfilt
CUT=[0,2.1,5.2,9.2,11.3,14.2,15.9,18.0,20.9,23.0,26.5,28.4,31.4,34.6,36.6,39.2,41.0,43.4,46.3,48.3,50.7,53.1,57.0,59.4,62.8]
SR=48000;END=62.8;ST=[(0,)];N=int((END+1)*SR);r=np.random.default_rng(3);M=np.zeros((2,N));F=np.zeros((2,N));VO=np.zeros(N);WET=np.zeros((2,N))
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
# ---- cues for the Hindenburg film
def rainb(t,d,g,lo=900,hi=9000):loop(t,d,flt(nz(d),lo,hi)*.5+flt(nz(d),250,900)*.25,g,.25,.3,0,.15);[put(F,t+r.uniform(0,d),flt(nz(.02),1800,7000)*np.exp(-T(.02)*260),g*r.uniform(.5,2.),r.uniform(-.9,.9),.2) for _ in range(int(d*40))]
def thunder(t,g=1.,near=True):
    if near:put(F,t,flt(nz(.35),700,9000)*np.exp(-T(.35)*16),.9*g,r.uniform(-.4,.4),.5)
    x=T(3.2);e=np.exp(-x*1.25)*(.6+.4*np.abs(flt(nz(3.2),hi=7))*8);put(F,t+.03,flt(nz(3.2),28,260)*np.clip(e,0,1.5)*2.4,g,0,.5);sub(t+.02,58,25,1.8,.5*g)
def motors(t,d,g,f=34):
    x=T(d);p=2*np.pi*f*x;s=sum(np.sin(p*k*(1+.004*j)+j)*a for j in range(3) for k,a in((1,.8),(2,.9),(3,.5),(4,.35),(6,.2)));loop(t,d,flt(s*(1+.25*np.sin(2*np.pi*2.7*x)),40,620)*.4+flt(nz(d),90,420)*.35,g,.35,.4,0,.2)
def zap(t,g=.4,d=.12,pan=0):
    x=T(d);n=nz(d);gt=(np.repeat(r.uniform(0,1,int(d*320)+2),SR//320)[:len(x)]>.45);put(F,t,(flt(n,1500,11000)*.9+np.sign(np.sin(2*np.pi*120*x))*.25)*gt*np.exp(-x*3/d),g,pan,.35)
def hum(t,d,g,f=60,rise=0):x=T(d);ff=f*(1+rise*x/d);s=np.tanh(2*np.sin(2*np.pi*np.cumsum(ff)/SR))+.5*np.sin(4*np.pi*np.cumsum(ff)/SR)+.3*np.sin(6*np.pi*np.cumsum(ff)/SR);loop(t,d,flt(s,60,1500),g,.3,.15,0,.15)
def roar(t,d,g,a=.2):x=T(d);loop(t,d,flt(nz(d),30,220)*2.3*(.8+.2*np.sin(x*7))+flt(nz(d),220,1500)*.55*(.75+.25*np.sin(x*11+1))+flt(nz(d),1500,6000)*.10,g,a,.35,0,.25);crackle(t,d,g*.8,40)
def scream(t,d,g):   # distant shouting, no words
    for _ in range(int(d*5)):
        q=r.uniform(.25,.6);x=T(q);f=r.uniform(330,720);s=np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.18*np.sin(np.pi*x/q)))/SR));put(F,t+r.uniform(0,max(.05,d-q)),flt(s,600,2400)*np.sin(np.pi*x/q)**1.3,g*r.uniform(.3,1),r.uniform(-.8,.8),1.)
def gas(t,d,g):x=T(d);loop(t,d,flt(nz(d),2600,11000)*(.85+.15*np.sin(2*np.pi*5*x)),g,.3,.2,.1,.3)
def rip2(t,d,g):x=T(d);am=(np.repeat(r.uniform(0,1,int(d*60)+2),SR//60)[:len(x)])**2;put(F,t,flt(nz(d),500,6000)*am*env(d,.02,.15),g,r.uniform(-.4,.4),.4)
WE=6.5
# 0 rope
rainb(0,2.1,.06);wind(0,2.1,.10);motors(0,2.1,.10);whoosh(.25,1.45,.55,140,2600);whoosh(1.0,.62,.5,400,5200);thunder(.42,.45);sub(1.62,70,26,1.3,.9);splash(1.62,.95,.9,180);hit(1.62,.9,46);put(F,1.62,flt(nz(.25),60,500)*np.exp(-T(.25)*20)*3,.9,0,.3)
# 1 inferno
suck(1.86,.24,.5);blast(2.10,.75);roar(2.1,3.2,.55,.05);groan(2.3,2.6,.40,48);groan(3.6,1.6,.35,62);scream(2.5,2.6,.05);rip2(2.6,2.0,.20)
for u in np.arange(2.3,5.1,.17):step(u,.16,90,900,r.uniform(-.7,.7))
# 2-3 cruise
cut(5.2,.2);motors(5.2,4.0,.20,31);wind(5.2,4.1,.08);cut(9.2,.14);motors(9.2,2.1,.07,31);room(9.2,2.1,.03);crowd(9.2,2.1,.035)
for u in(9.7,10.35):metal(u,.07,2600,.3,.4)
# 4 cells
cut(11.3,.14);motors(11.3,2.9,.06,31);groan(11.5,2.5,.10,58);drone(11.3,2.9,38,.10)
for u in np.arange(11.45,14.1,.6):step(u,.16,120,1400,.1);metal(u,.05,700,.3)
# 5 stamp
cut(14.2,.12);whoosh(14.42,.20,.25,400,3000);put(F,14.62,flt(nz(.22),50,420)*np.exp(-T(.22)*22)*3.2,1.1,0,.35);click(14.62,.5,900);sub(14.62,70,34,.8,.55);hit(14.62,.6,50);click(15.25,.15,1500)
# 6 hydrogen
whoosh(15.8,.9,.35,200,2600);rip2(15.95,.7,.16);gas(16.2,1.8,.16)
for i in range(16):u=16.2+i*.06;put(F,u,flt(nz(.3),60,300)*np.exp(-T(.3)*12)*2,.22+.012*i,-.6+i*.08,.4)
riser(16.9,1.1,.3);sub(17.9,56,28,.9,.5)
# 7 storm
rainb(18.0,2.9,.10);wind(18.0,2.9,.20);motors(18.0,2.9,.10)
for u,g_ in((18.50,1.),(19.28,.8),(19.95,1.05)):thunder(u,g_);zap(u,.30,.10)
# 8 captain
cut(20.9,.15);rainb(20.9,2.1,.07,1400,8000);motors(20.9,2.1,.09);groan(21.1,1.8,.12,66)
for u,g_ in((21.32,.8),(22.25,.95)):thunder(u,g_)
for u in np.arange(21.0,22.9,.36):click(u,.10,900);metal(u+.05,.03,500,.3)
# 9 ropes
cut(23.0,.14);rainb(23.0,3.5,.07);wind(23.0,3.5,.08);motors(23.0,3.5,.10);crowd(23.2,3.2,.03)
for a_,b_ in((23.25,25.05),(23.95,25.75)):whoosh(a_,b_-a_,.30,160,2400);splash(b_,.55,.8,200);put(F,b_,flt(nz(.25),60,500)*np.exp(-T(.25)*20)*3,.6,r.uniform(-.3,.3),.3)
for u in np.arange(25.1,26.5,.14):step(u,.10,150,1800,r.uniform(-.7,.7))
# 10 puddle
cut(26.5,.10);rainb(26.5,1.9,.11);crowd(26.5,1.9,.02)
for u in np.arange(26.55,28.1,.11):splash(u,.10,.25,500,r.uniform(-.6,.6))
for _ in range(16):drip(26.5+r.uniform(0,1.8),.10,r.uniform(700,1500))
# 11 wire
cut(28.4,.10);rainb(28.4,3.0,.05);hum(29.35,2.05,.10,60,.06)
for _ in range(14):drip(28.4+r.uniform(0,2.9),.14,r.uniform(600,1300))
sub(29.45,52,26,1.5,.6);zap(29.45,.45,.2)
for _ in range(16):zap(29.6+r.uniform(0,1.8),r.uniform(.10,.26),r.uniform(.04,.12),r.uniform(-.5,.5))
# 12 frame
whoosh(31.4,.7,.3,200,3000);hum(31.7,2.9,.11,60,.05);rainb(31.4,3.2,.05);motors(31.4,3.2,.05)
for _ in range(20):zap(31.9+r.uniform(0,2.6),r.uniform(.08,.22),r.uniform(.04,.12),r.uniform(-.6,.6))
# 13 skin
cut(34.6,.12);rainb(34.6,2.0,.09,600,5000);hum(34.8,1.8,.12,62,.08)
for _ in range(26):zap(34.8+r.uniform(0,1.75),r.uniform(.12,.32),r.uniform(.04,.14),r.uniform(-.7,.7))
# 14 leak
cut(36.6,.12);gas(36.6,2.6,.24);groan(36.8,2.2,.24,52);metal(37.4,.14,240,.9,-.3);rip2(36.7,.5,.16);heart(37.3,.35);heart(38.1,.42);heart(38.75,.5)
# 15 one spark (arc at 40.22)
gas(39.2,1.0,.05);heart(39.35,.55)
for h_,g_ in((39.38,.14),(39.62,.18),(39.78,.16),(39.94,.24),(40.06,.28)):zap(h_,g_,.05)
zap(40.22,1.3,.5);put(F,40.22,flt(nz(.10),2500,14000)*np.exp(-T(.10)*40),1.4,0,.6);sub(40.22,90,30,.6,.6);tinnitus(40.35,.7,.05);suck(40.45,.84,.75)
# 16 ignition
wind(41.0,.35,.04);blast(41.30,1.25);sub(41.30,92,20,3.2,1.5);roar(41.35,2.2,.62,.05);debris(41.5,1.8,46,.22);groan(41.9,1.8,.45,44);scream(42.1,1.4,.05);tinnitus(41.45,1.4,.03)
# 17 race
roar(43.3,3.2,.60,.1);rip2(43.4,2.8,.26);groan(43.6,2.8,.50,50);groan(44.9,1.6,.42,38);debris(43.8,2.5,40,.20);scream(43.6,2.6,.045);whoosh(44.6,1.6,.4,120,1800);metal(45.2,.25,130,1.4,-.3)
# 18 jump
cut(46.3,.15);roar(46.3,2.1,.38,.1);scream(46.4,1.9,.07);groan(46.5,1.8,.34,56)
for u in(46.9,47.25,47.65,48.0):put(F,u,flt(nz(.2),60,600)*np.exp(-T(.2)*24)*2.6,.34,r.uniform(-.4,.4),.3);splash(u,.15,.4,300)
for u in np.arange(46.4,48.3,.15):step(u,.14,90,1000,r.uniform(-.6,.6))
# 19 water
roar(48.3,2.5,.26,.05);breath(48.35,.3,.22);metal(48.60,.50,170,1.2);put(F,48.64,flt(nz(.3),80,2500)*np.exp(-T(.3)*12)*2,.8,0,.4);loop(48.66,2.0,flt(nz(2.0),300,7500)*.8+flt(nz(2.0),90,500)*.7,.55,.03,.35,0,.35);splash(48.66,.9,1.2,160);sub(48.66,64,30,1.,.5);breath(49.6,.45,.22)
# 20 escape
cut(50.7,.14);roar(50.7,2.4,.42,.1);groan(51.0,2.,.30,46)
for k,u in enumerate(np.arange(50.78,53.0,.266)):step(u,.55,70,900,.15*(-1)**k);splash(u,.20,.35,500)
for u in np.arange(50.8,53.0,.53):breath(u,.30,.20)
# 21 wreck
cut(53.1,.10);fire(53.1,4.0,.10);wind(53.1,4.0,.05);metal(54.9,.08,210,1.6,.4);groan(55.2,1.6,.10,40);sub(53.15,50,24,2.2,.5)
# 22 dawn
cut(57.0,.09);wind(57.0,2.5,.11);metal(58.1,.06,330,1.8,-.4)
for u,f_ in((57.5,2900),(58.5,3300),(58.9,2600)):bird(u,.018,f_)
# 23 rope
cut(59.4,.08);rainb(59.4,3.4,.09);fire(59.4,3.4,.05)
for _ in range(26):drip(59.4+r.uniform(0,3.2),.13,r.uniform(600,1500))
heart(61.35,.45);sub(61.5,56,25,1.2,.8);hum(61.5,1.2,.05,60,.1);zap(62.2,.16,.1);riser(61.9,.9,.20)

y=np.fromfile('vo.raw',np.float32).astype(float);y=flt(y,75);y=y/np.sqrt(np.mean(y[np.abs(y)>.02]**2))*.15;y=np.tanh(y*1.5)/1.5;j=int(.12*SR);VO[j:j+len(y)]+=y[:N-j]
ir=np.stack([flt(nz(2.4),200,6000)*np.exp(-T(2.4)*2.7) for _ in(0,1)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));rv=np.stack([fftconvolve(WET[c],ir[c])[:N] for c in(0,1)])
vr=np.stack([fftconvolve(VO,ir[c])[:N] for c in(0,1)])*.03
import score_h as score
MG=.80
mu=score.score(END+1)[:,:N];hp=np.stack([flt(mu[c],lo=32) for c in(0,1)]);hall=np.stack([fftconvolve(hp[c],ir[c])[:N] for c in(0,1)]);mu=hp+hall*.050
t_=np.arange(N)/SR
def hole(a,b,lv,at=.02,re=.05):return 1-(1-lv)*np.clip((t_-a)/at,0,1)*np.clip((b-t_)/re,0,1)*((t_>=a)&(t_<=b))
cutm=hole(40.12,41.31,.0,.05,.004)*hole(2.0,2.095,.1,.02,.004)*hole(61.05,61.48,.15,.1,.01)     # the music stops dead before the blast
w=int(.05*SR);e=np.convolve(np.abs(VO),np.ones(w)/w,'same');e=np.clip(e*16,0,1);rel=int(.16*SR);e=np.convolve(e,np.ones(rel)/rel,'same')
dm=1-.50*e;df=1-.48*e
MUS=mu*dm*cutm*MG;FX=(M*.5+F*.62+rv*.55)*.52*df*hole(41.22,41.295,.15,.02,.004)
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
